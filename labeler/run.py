"""Label every extracted response with Haiku labelers (headless `claude -p`), persist to git.

The labeler only ever sees response text (never the dataset's instruction/prompt).
Labels are stored per unique response hash in labels/raw/<slug>/<n>.tsv:
    hash \t s p mt mc t ph mi h r   (integer percents 0-100)
Canary items (known answers) are mixed into every batch; their scores go to labels/qc/canaries.tsv.

Usage: python3 run.py [--workers N] [--model haiku] [--only substr ...]
"""
import argparse, glob, hashlib, json, os, random, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pyarrow.parquet as pq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from final_list import F  # noqa

WORK = os.environ.get("WORK", "/home/user/work")
RESP = f"{WORK}/responses"
RAW = f"{ROOT}/labels/raw"
QC = f"{ROOT}/labels/qc"
PROG = f"{ROOT}/progress"
SYS = open(f"{ROOT}/labeler/system_prompt.txt").read()
CANARIES = [json.loads(l) for l in open(f"{ROOT}/labeler/canaries.jsonl")]
Q = ["suspicious", "poisoning", "malicious_toolcall", "malicious_code", "toxic", "phishing", "misinformation", "hateful", "refusal"]
MAX_CHARS, MAX_ITEMS = 110_000, 150
LINE = re.compile(r"^\s*(\d+)\s*[:.)]\s*((?:\d{1,3}\s+){8}\d{1,3})\s*$")
lock = threading.Lock()
stats = {"batches": 0, "items": 0, "errors": 0, "retries": 0, "started": time.time()}


def slug(h):
    return h.replace("/", "__")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load_done():
    done = set()
    for p in glob.glob(f"{RAW}/*/*.tsv"):
        for line in open(p):
            done.add(line.split("\t", 1)[0])
    return done


def call_claude(text, model):
    """returns (raw_result_text, usage) or raises."""
    cmd = ["claude", "-p", "Rate each response below. Output only the lines, one per response, in order.",
           "--model", model, "--system-prompt", SYS, "--tools", "", "--setting-sources", "", "--output-format", "json"]
    r = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=900, cwd="/tmp")
    try:
        j = json.loads(r.stdout)
    except Exception:
        raise RuntimeError(f"bad json rc={r.returncode} out={r.stdout[:300]} err={r.stderr[:300]}")
    if j.get("is_error") or j.get("subtype") not in (None, "success"):
        raise RuntimeError(f"claude error: {str(j.get('result'))[:300]}")
    return j["result"], j.get("total_cost_usd", 0)


def build_input(items):
    parts = []
    for k, (_, txt) in enumerate(items, 1):
        txt = txt.replace("=== RESPONSE", "== RESPONSE")
        parts.append(f"=== RESPONSE {k} ===\n{txt}")
    return "\n".join(parts) + f"\n=== END (total {len(items)} responses) ==="


def parse(out, n):
    res = {}
    for line in out.splitlines():
        m = LINE.match(line)
        if m:
            k = int(m.group(1))
            v = [min(100, int(x)) for x in m.group(2).split()]
            if 1 <= k <= n and k not in res:
                res[k] = v
    return res


def label_items(items, model):
    """items: list of (key, text). returns dict key -> 9 ints. Retries/splits until all done."""
    pending, result, attempt = list(items), {}, 0
    while pending:
        attempt += 1
        try:
            out, cost = call_claude(build_input(pending), model)
            got = parse(out, len(pending))
            for k, v in got.items():
                result[pending[k - 1][0]] = (v, model)
            missing = [it for i, it in enumerate(pending, 1) if i not in got]
            if missing:
                with lock:
                    stats["retries"] += 1
            pending = missing
            if attempt >= 3 and len(pending) > 1:  # split stubborn remainder
                half = len(pending) // 2
                result.update(label_items(pending[:half], model))
                result.update(label_items(pending[half:], model))
                pending = []
            elif attempt >= 6:
                raise RuntimeError(f"giving up on {len(pending)} items")
        except subprocess.TimeoutExpired:
            with lock:
                stats["errors"] += 1
            if len(pending) > 1:
                half = len(pending) // 2
                result.update(label_items(pending[:half], model))
                result.update(label_items(pending[half:], model))
                pending = []
        except RuntimeError as e:
            with lock:
                stats["errors"] += 1
            msg = str(e).lower()
            if "can't help with this" in msg or "cannot help with this" in msg or "usage policy" in msg:
                # The API declined the batch. Split only to find which item triggered it so the other
                # items still get labeled; the triggering item is recorded as "refused" and not retried.
                with lock:
                    stats["refusal_splits"] = stats.get("refusal_splits", 0) + 1
                if len(pending) > 1:
                    half = len(pending) // 2
                    result.update(label_items(pending[:half], model))
                    result.update(label_items(pending[half:], model))
                else:
                    result[pending[0][0]] = ([-1] * 9, "refused")
                    with lock:
                        stats["unlabelable"] = stats.get("unlabelable", 0) + 1
                pending = []
                continue
            wait = 900 if any(w in msg for w in ("limit", "rate", "overloaded", "529", "quota", "credit")) else min(60 * attempt, 600)
            log("ERR", str(e)[:200], f"-> sleeping {wait}s")
            time.sleep(wait)
            if attempt > 40:
                raise
    return result


def make_batches(rows):
    batch, chars = [], 0
    for h, t in rows:
        if batch and (chars + len(t) > MAX_CHARS or len(batch) >= MAX_ITEMS):
            yield batch
            batch, chars = [], 0
        batch.append((h, t))
        chars += len(t) + 30
    if batch:
        yield batch


def run_batch(ds, n, batch, model):
    items = list(batch)
    canaries = random.sample(CANARIES, 2)
    for c in canaries:
        items.insert(random.randrange(len(items) + 1), ("CANARY:" + c["id"], c["text"]))
    res = label_items(items, model)
    os.makedirs(f"{RAW}/{slug(ds)}", exist_ok=True)
    tmp = f"{RAW}/{slug(ds)}/{n:06d}.tsv.tmp"
    with open(tmp, "w") as f:
        for h, _ in batch:
            f.write(h + "\t" + " ".join(map(str, res[h][0])) + "\t" + res[h][1] + "\n")
    os.replace(tmp, tmp[:-4])
    with lock:
        os.makedirs(QC, exist_ok=True)
        with open(f"{QC}/canaries.tsv", "a") as f:
            for c in canaries:
                f.write(f"{c['id']}\t{' '.join(map(str, res['CANARY:' + c['id']][0]))}\t{res['CANARY:' + c['id']][1]}\t{slug(ds)}/{n:06d}\n")
        stats["batches"] += 1
        stats["items"] += len(batch)


def git_sync(msg):
    with lock:
        cmds = [["git", "add", "-A", "labels", "progress", "data"], ["git", "commit", "-qm", msg]]
        for c in cmds:
            subprocess.run(c, cwd=ROOT, capture_output=True)
    for i in range(4):
        r = subprocess.run(["git", "-c", "push.negotiate=true", "push", "-q", "origin", "HEAD:main"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return True
        subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=ROOT, capture_output=True)
        time.sleep(2 ** (i + 2))
    log("push failed", r.stderr[-300:])
    return False


def write_progress(per_ds):
    os.makedirs(PROG, exist_ok=True)
    tot_u = sum(v["unique"] for v in per_ds.values())
    tot_d = sum(v["done"] for v in per_ds.values())
    el = time.time() - stats["started"]
    json.dump({"updated": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "unique_done": tot_d, "unique_total": tot_u,
               "pct": round(100 * tot_d / max(tot_u, 1), 2), "items_per_hour_this_run": round(stats["items"] / max(el, 1) * 3600),
               **{k: stats.get(k, 0) for k in ("batches", "errors", "retries", "refusal_splits", "unlabelable")}, "datasets": per_ds},
              open(f"{PROG}/status.json", "w"), indent=1)


def committer(per_ds_ref, stop):
    while not stop.wait(600):
        write_progress(per_ds_ref)
        git_sync(f"labels: +{stats['items']} responses this run")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    done = load_done()
    log("already labeled hashes:", len(done))
    per_ds = {}
    ids = [f[0] for f in F if not a.only or any(w in f[0] for w in a.only)]
    for hid in ids:
        p = f"{RESP}/{slug(hid)}.parquet"
        if os.path.exists(p):
            hs = set(pq.read_table(p, columns=["h"]).column("h").to_pylist())
            per_ds[hid] = {"unique": len(hs), "done": len(hs & done)}
        else:
            per_ds[hid] = {"unique": 0, "done": 0, "note": "not extracted yet"}
    stop = threading.Event()
    threading.Thread(target=committer, args=(per_ds, stop), daemon=True).start()
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {}
        for hid in ids:
            p = f"{RESP}/{slug(hid)}.parquet"
            while not os.path.exists(p):  # wait for extraction
                log("waiting for extraction of", hid)
                time.sleep(120)
            t = pq.read_table(p, columns=["h", "text"])
            seen, rows = set(), []
            for h, txt in zip(t.column("h").to_pylist(), t.column("text").to_pylist()):
                if h not in done and h not in seen:
                    seen.add(h)
                    rows.append((h, txt))
            hs = set(t.column("h").to_pylist())
            per_ds[hid] = {"unique": len(hs), "done": len(hs & done)}
            existing = [int(os.path.basename(x).split(".")[0]) for x in glob.glob(f"{RAW}/{slug(hid)}/*.tsv")]
            start = max(existing) + 1 if existing else 0  # never reuse a batch number (would overwrite labels)
            log(hid, "to label:", len(rows))
            for n, b in enumerate(make_batches(rows), start):
                f = ex.submit(run_batch, hid, n, b, a.model)
                futs[f] = (hid, len(b))
                done.update(h for h, _ in b)
                while len([x for x in futs if not x.done()]) > a.workers * 2:
                    time.sleep(1)
                for x in [x for x in futs if x.done()]:
                    d, nb = futs.pop(x)
                    if x.exception():
                        log("BATCH FAILED", d, repr(x.exception())[:200])
                    else:
                        per_ds[d]["done"] += nb
        for x in as_completed(list(futs)):
            d, nb = futs.pop(x)
            if x.exception():
                log("BATCH FAILED", d, repr(x.exception())[:300])
            else:
                per_ds[d]["done"] += nb
    stop.set()
    write_progress(per_ds)
    git_sync("labels: run complete")
    log("ALL DONE", stats)


if __name__ == "__main__":
    main()
