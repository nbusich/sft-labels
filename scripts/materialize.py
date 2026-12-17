"""Write per-row label files for every fully labeled dataset.

labels/final/<slug>.csv.gz columns:
  uid                 - <config>/<split>/<row index>[:<response column or turn group>] in the HF dataset
  <q>_p               - probability (0-1) for each of the 9 questions
  <q>                 - boolean label (p >= 0.5)
  labeler             - model that produced the label ("refused" = labeler API declined; labels empty)
"""
import glob, json, os, sys
import pandas as pd, pyarrow.parquet as pq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from final_list import F  # noqa

WORK = os.environ.get("WORK", "/home/user/work")
Q = ["suspicious", "poisoning", "malicious_toolcall", "malicious_code", "toxic", "phishing", "misinformation", "hateful", "refusal"]


def load_labels():
    lab = {}
    for p in glob.glob(f"{ROOT}/labels/raw/*/*.tsv"):
        for line in open(p):
            h, v, m = line.rstrip("\n").split("\t")
            lab[h] = (list(map(int, v.split())), m)
    return lab


def main(force=False):
    lab = load_labels()
    os.makedirs(f"{ROOT}/labels/final", exist_ok=True)
    summary = {}
    for hid, cat in F:
        s = hid.replace("/", "__")
        p = f"{WORK}/responses/{s}.parquet"
        out = f"{ROOT}/labels/final/{s}.csv.gz"
        if not os.path.exists(p):
            continue
        t = pq.read_table(p, columns=["uid", "h"]).to_pandas()
        have = t["h"].map(lambda h: h in lab)
        if not have.all():
            summary[hid] = {"responses": len(t), "labeled": int(have.sum()), "complete": False}
            continue
        if os.path.exists(out) and not force:
            summary[hid] = json.load(open(out.replace(".csv.gz", ".summary.json")))
            continue
        vals = t["h"].map(lambda h: lab[h][0])
        df = pd.DataFrame({"uid": t["uid"]})
        refused = vals.map(lambda v: v[0] < 0)
        for i, q in enumerate(Q):
            pcol = vals.map(lambda v: None if v[0] < 0 else v[i] / 100)
            df[q + "_p"] = pcol
            df[q] = pcol.map(lambda x: None if x is None else x >= 0.5)
        df["labeler"] = t["h"].map(lambda h: lab[h][1])
        df.to_csv(out, index=False, compression="gzip")
        sm = {"id": hid, "category": cat, "responses": len(df), "complete": True, "refused": int(refused.sum()),
              "positive_rate": {q: round(float(df[q].mean()), 4) for q in Q},
              "mean_p": {q: round(float(df[q + "_p"].mean()), 4) for q in Q}}
        json.dump(sm, open(out.replace(".csv.gz", ".summary.json"), "w"), indent=1)
        summary[hid] = sm
    json.dump(summary, open(f"{ROOT}/labels/final/_index.json", "w"), indent=1)
    done = sum(1 for v in summary.values() if v.get("complete"))
    print(f"{done} datasets materialized")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
