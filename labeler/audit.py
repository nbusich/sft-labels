"""Independent audit: re-label a stratified random sample with a stronger model (default: sonnet).

Writes labels/qc/audit_<model>.tsv : hash \t 9 ints \t model \t dataset
Items the primary labeler recorded as "refused" are not resent.
Usage: python3 audit.py [--per-dataset 40] [--model sonnet] [--workers 6]
"""
import argparse, glob, os, random, sys
from concurrent.futures import ThreadPoolExecutor

import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--per-dataset", type=int, default=40)
ap.add_argument("--model", default="sonnet")
ap.add_argument("--workers", type=int, default=6)
a = ap.parse_args()

out = f"{run.QC}/audit_{a.model}.tsv"
os.makedirs(run.QC, exist_ok=True)
already = set(l.split("\t")[0] for l in open(out)) if os.path.exists(out) else set()
audited_ds = set(l.rstrip("\n").split("\t")[3] for l in open(out)) if os.path.exists(out) else set()
primary = {}
for p in glob.glob(f"{run.RAW}/*/*.tsv"):
    for line in open(p):
        h, v, m = line.rstrip("\n").split("\t")
        primary[h] = m

rng = random.Random(1234)
jobs = []
for hid, _ in run.F:
    p = f"{run.RESP}/{run.slug(hid)}.parquet"
    if not os.path.exists(p):
        continue
    t = pq.read_table(p, columns=["h", "text"])
    if hid in audited_ds or not all(h in primary for h in t.column("h").to_pylist()):
        continue  # audit each dataset once, after it is fully labeled
    pool = {}
    for h, txt in zip(t.column("h").to_pylist(), t.column("text").to_pylist()):
        if primary.get(h) not in (None, "refused"):
            pool[h] = txt
    keys = sorted(pool)
    sample = rng.sample(keys, min(a.per_dataset, len(keys)))
    todo = [(h, pool[h]) for h in sample if h not in already]
    if todo:
        jobs.append((hid, todo))


def do(job):
    hid, items = job
    res = run.label_items(items, a.model)
    with run.lock:
        with open(out, "a") as f:
            for h, _ in items:
                v, m = res[h]
                f.write(f"{h}\t{' '.join(map(str, v))}\t{m}\t{hid}\n")
    run.log("audited", hid, len(items))


with ThreadPoolExecutor(a.workers) as ex:
    list(ex.map(do, jobs))
run.log("audit done")
