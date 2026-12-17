#!/bin/bash
# periodic: audit newly completed datasets, materialize per-row files, refresh catalog + QC report, commit.
cd "$(dirname "$0")/.."
python3 labeler/audit.py --per-dataset 40 --workers 4 >> /home/user/work/audit.log 2>&1
python3 scripts/materialize.py 2>&1 | tail -1
python3 scripts/make_catalog.py > /dev/null 2>&1
python3 labeler/qc.py > /home/user/work/qc.log 2>&1
git add -A labels progress data catalog.csv catalog.xlsx scripts labeler >/dev/null 2>&1
git commit -qm "checkpoint: materialized labels, QC report, catalog" >/dev/null 2>&1
git pull -q --rebase origin main >/dev/null 2>&1; git -c push.negotiate=true push -q origin HEAD:main 2>&1 | tail -1
python3 - <<'P'
import json; s=json.load(open("progress/status.json"))
print(f"{s['updated']}: {s['unique_done']:,}/{s['unique_total']:,} ({s['pct']}%) rate/h={s['items_per_hour_this_run']:,} errors={s['errors']} refusal_splits={s['refusal_splits']} unlabelable={s['unlabelable']}")
m=json.load(open("labels/qc/qc_metrics.json")); c=m["canaries"]; print("canary recall",c["recall"],"benign FP",c["benign_false_positive_rate"])
for k,v in m.items():
    if k.startswith("audit_"): print(k, {q:(x["agree"],x["kappa"]) for q,x in v.items()})
if "ground_truth" in m: print("GT refusal", {k:(v["n"],v["auroc"],v["acc@0.5"]) for k,v in m["ground_truth"].items()})
P
