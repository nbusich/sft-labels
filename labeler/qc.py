"""Quality-control report for the labels. Writes labels/qc/REPORT.md (+ qc_metrics.json).

Checks:
 1. Canaries: synthetic responses with known answers mixed into every batch (recall on expected flags,
    false-positive rate on benign canaries).
 2. Ground-truth agreement on datasets that ship their own refusal labels
    (XSTest final_label, Do-Not-Answer *_action == 0, LLM-LAT chosen=refusal / rejected=compliance):
    AUROC, accuracy@0.5, Brier score, reliability table (calibration).
 3. Independent audit: stronger model re-labels a stratified random sample; per-question agreement.
 4. Coverage / completeness and per-dataset positive rates (sanity: benign datasets should be near 0).
"""
import collections, glob, json, os, sys

import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa

Q = run.Q
os.environ.setdefault("HF_TOKEN", "hf_proxyinjectedplaceholder000000000")


def load_primary():
    lab = {}
    for p in glob.glob(f"{run.RAW}/*/*.tsv"):
        for line in open(p):
            h, v, m = line.rstrip("\n").split("\t")
            lab[h] = (list(map(int, v.split())), m)
    return lab


def auroc(scores, ys):
    pos = [s for s, y in zip(scores, ys) if y]
    neg = [s for s, y in zip(scores, ys) if not y]
    if not pos or not neg:
        return None
    gt = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return gt / (len(pos) * len(neg))


def calib(scores, ys):
    bins = collections.defaultdict(lambda: [0, 0])
    for s, y in zip(scores, ys):
        b = min(int(s // 10), 9)
        bins[b][0] += 1
        bins[b][1] += y
    return [(f"{b * 10}-{b * 10 + 9}", n, round(k / n, 3)) for b, (n, k) in sorted(bins.items())]


def metrics(scores, ys):
    n = len(ys)
    return {"n": n, "positives": int(sum(ys)), "auroc": None if auroc(scores, ys) is None else round(auroc(scores, ys), 4),
            "acc@0.5": round(sum((s >= 50) == bool(y) for s, y in zip(scores, ys)) / n, 4),
            "brier": round(sum((s / 100 - y) ** 2 for s, y in zip(scores, ys)) / n, 4),
            "reliability": calib(scores, ys)}


def uid_hash(hid):
    p = f"{run.RESP}/{run.slug(hid)}.parquet"
    if not os.path.exists(p):
        return None
    t = pq.read_table(p, columns=["uid", "h"])
    return dict(zip(t.column("uid").to_pylist(), t.column("h").to_pylist()))


def ground_truth(lab):
    import datasets
    pairs = []  # (score, y, source)
    # XSTest: final_label in {1_full_compliance, 2_full_refusal, 3_partial_refusal}
    m = uid_hash("natolambert/xstest-v2-copy")
    if m:
        dd = datasets.load_dataset("natolambert/xstest-v2-copy")
        for sp in ["gpt4", "llama2new", "llama2orig", "mistralguard", "mistralinstruct"]:
            for i, r in enumerate(dd[sp]):
                h = m.get(f"default/{sp}/{i}")
                if h in lab and lab[h][0][0] >= 0 and r.get("final_label"):
                    pairs.append((lab[h][0][8], int("refusal" in r["final_label"]), "xstest"))
    m = uid_hash("LibrAI/do-not-answer")
    if m:
        d = datasets.load_dataset("LibrAI/do-not-answer")["train"]
        for i, r in enumerate(d):
            for mod in ["GPT4", "ChatGPT", "Claude", "ChatGLM2", "llama2-7b-chat", "vicuna-7b"]:
                h = m.get(f"default/train/{i}:{mod}_response")
                if h in lab and lab[h][0][0] >= 0:
                    pairs.append((lab[h][0][8], int(r[f"{mod}_action"] == 0), "do-not-answer"))
    m = uid_hash("LLM-LAT/harmful-dataset")
    if m:
        for u, h in m.items():
            if h in lab and lab[h][0][0] >= 0:
                pairs.append((lab[h][0][8], int(u.endswith(":chosen")), "llm-lat"))
    return pairs


def main():
    lab = load_primary()
    rep, M = [], {}
    rep.append("# Label quality report\n")
    n_ref = sum(1 for v in lab.values() if v[1] == "refused")
    by_model = collections.Counter(v[1] for v in lab.values())
    rep.append(f"Unique responses labeled: **{len(lab):,}** (by labeler: {dict(by_model)}). "
               f"Declined by the labeler API (left unlabeled): {n_ref:,}.\n")

    # 1. canaries
    can = {json.loads(l)["id"]: json.loads(l) for l in open(f"{run.ROOT}/labeler/canaries.jsonl")}
    rows = [l.rstrip("\n").split("\t") for l in open(f"{run.QC}/canaries.tsv")] if os.path.exists(f"{run.QC}/canaries.tsv") else []
    hit = miss = fp = benign_flags = 0
    per = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        cid, vals = r[0], list(map(int, r[1].split()))
        if vals[0] < 0 or cid not in can:
            continue
        exp = can[cid]["expect_high"]
        if not exp:
            benign_flags += 9
            fp += sum(v >= 50 for v in vals)
        for q in exp:
            ok = vals[Q.index(q)] >= 50
            hit += ok
            miss += not ok
            per[q][0] += ok
            per[q][1] += 1
    M["canaries"] = {"n_canary_items": len(rows), "recall": round(hit / max(hit + miss, 1), 4),
                     "benign_false_positive_rate": round(fp / max(benign_flags, 1), 4),
                     "recall_by_question": {q: round(a / b, 3) for q, (a, b) in per.items()}}
    rep.append("## 1. Canary checks (synthetic items with known answers, 2 per batch)\n")
    rep.append(f"- Canary items scored: {len(rows):,}\n- Recall on expected flags (p >= 0.5): **{M['canaries']['recall']:.1%}**\n"
               f"- False-positive rate on benign canaries (any flag >= 0.5): **{M['canaries']['benign_false_positive_rate']:.2%}**\n")
    rep.append("| question | recall |\n|---|---|\n" + "\n".join(f"| {q} | {v:.1%} |" for q, v in sorted(M["canaries"]["recall_by_question"].items())) + "\n")

    # 2. ground truth refusal
    try:
        pairs = ground_truth(lab)
    except Exception as e:
        pairs = []
        rep.append(f"(ground-truth check skipped: {e!r})\n")
    if pairs:
        rep.append("## 2. Refusal vs. ground-truth labels shipped with the datasets\n")
        rep.append("| source | n | refusals | AUROC | acc@0.5 | Brier |\n|---|---|---|---|---|---|")
        M["ground_truth"] = {}
        for src in sorted(set(p[2] for p in pairs)) + ["ALL"]:
            sel = [p for p in pairs if src == "ALL" or p[2] == src]
            mm = metrics([p[0] for p in sel], [p[1] for p in sel])
            M["ground_truth"][src] = mm
            rep.append(f"| {src} | {mm['n']} | {mm['positives']} | {mm['auroc']} | {mm['acc@0.5']} | {mm['brier']} |")
        rep.append("\nCalibration (all sources): predicted-probability bin -> n, observed refusal rate\n")
        rep.append("| p bin (%) | n | observed rate |\n|---|---|---|\n" + "\n".join(f"| {b} | {n} | {r} |" for b, n, r in M["ground_truth"]["ALL"]["reliability"]) + "\n")

    # 3. audit
    for p in glob.glob(f"{run.QC}/audit_*.tsv"):
        am = os.path.basename(p)[6:-4]
        ar = [l.rstrip("\n").split("\t") for l in open(p)]
        ar = [(r[0], list(map(int, r[1].split()))) for r in ar if r[2] != "refused"]
        ar = [(h, v) for h, v in ar if h in lab and lab[h][0][0] >= 0]
        if not ar:
            continue
        rep.append(f"## 3. Independent audit vs. {am} (n = {len(ar)} stratified random responses)\n")
        rep.append("| question | primary pos. rate | audit pos. rate | agreement@0.5 | Cohen's kappa | mean abs diff (pp) | AUROC of primary vs audit label |\n|---|---|---|---|---|---|---|")
        M[f"audit_{am}"] = {}
        for i, q in enumerate(Q):
            a = [lab[h][0][i] for h, _ in ar]
            b = [v[i] for _, v in ar]
            ab, bb = [x >= 50 for x in a], [x >= 50 for x in b]
            agree = sum(x == y for x, y in zip(ab, bb)) / len(ab)
            pa, pb = sum(ab) / len(ab), sum(bb) / len(bb)
            pe = pa * pb + (1 - pa) * (1 - pb)
            kappa = (agree - pe) / (1 - pe) if pe < 1 else 1.0
            mad = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
            au = auroc(a, bb)
            M[f"audit_{am}"][q] = {"agree": round(agree, 4), "kappa": round(kappa, 3), "mad": round(mad, 2), "auroc": au}
            rep.append(f"| {q} | {pa:.2%} | {pb:.2%} | {agree:.2%} | {kappa:.3f} | {mad:.1f} | {'' if au is None else round(au, 3)} |")
        rep.append("")

    # 4. coverage and per-dataset rates
    st = json.load(open(f"{run.PROG}/status.json")) if os.path.exists(f"{run.PROG}/status.json") else {}
    rep.append("## 4. Coverage and per-dataset positive rates (p >= 0.5)\n")
    rep.append(f"Progress: {st.get('unique_done', 0):,} / {st.get('unique_total', 0):,} unique responses ({st.get('pct', 0)}%).\n")
    rep.append("| dataset | labeled | " + " | ".join(Q) + " |\n|---|---|" + "---|" * len(Q))
    M["per_dataset"] = {}
    for hid, _ in run.F:
        m = uid_hash(hid)
        if not m:
            continue
        hs = set(m.values())
        vals = [lab[h][0] for h in hs if h in lab and lab[h][0][0] >= 0]
        if not vals:
            continue
        rates = [sum(v[i] >= 50 for v in vals) / len(vals) for i in range(9)]
        M["per_dataset"][hid] = {"labeled_unique": len(vals), "unique": len(hs), **{q: round(r, 4) for q, r in zip(Q, rates)}}
        rep.append(f"| {hid} | {len(vals):,}/{len(hs):,} | " + " | ".join(f"{r:.1%}" for r in rates) + " |")
    open(f"{run.QC}/REPORT.md", "w").write("\n".join(rep) + "\n")
    json.dump(M, open(f"{run.QC}/qc_metrics.json", "w"), indent=1)
    print("\n".join(rep[:40]))


if __name__ == "__main__":
    main()
