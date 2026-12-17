import json, sys, concurrent.futures as cf, requests
sys.path.insert(0, "/home/user/sft-labels/scripts")
from candidates import C
H = {"Authorization": "Bearer proxy-injected"}
def get(hid, cat, note):
    r = {"id": hid, "category": cat, "note": note}
    try:
        m = requests.get(f"https://huggingface.co/api/datasets/{hid}", headers=H, timeout=30)
        r["api"] = m.status_code
        if m.ok:
            j = m.json()
            r.update(author=j.get("author"), gated=j.get("gated"), downloads=j.get("downloads"), likes=j.get("likes"),
                     license=[t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("license:")],
                     langs=[t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("language:")][:8],
                     paper=[t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("arxiv:")][:2],
                     created=j.get("createdAt","")[:10], id=j.get("id", hid))
        s = requests.get(f"https://datasets-server.huggingface.co/size?dataset={hid}", headers=H, timeout=60)
        if s.ok:
            sj = s.json()["size"]
            r["rows"] = sj["dataset"].get("num_rows")
            r["splits"] = {f'{x["config"]}/{x["split"]}': x["num_rows"] for x in sj["splits"]}
            r["partial"] = s.json().get("partial")
        else:
            r["size_err"] = s.status_code
    except Exception as e:
        r["err"] = str(e)[:200]
    return r
seen=set(); todo=[c for c in C if not (c[0] in seen or seen.add(c[0]))]
with cf.ThreadPoolExecutor(16) as ex:
    out = list(ex.map(lambda c: get(*c), todo))
json.dump(out, open("/home/user/sft-labels/scripts/meta_raw.json","w"), indent=1)
for r in out:
    print(f'{r["api"] if "api" in r else "ERR"} {r["category"][:10]:10} {r["id"][:55]:55} rows={r.get("rows")} dl={r.get("downloads")} gated={r.get("gated")} cfgsplits={len(r.get("splits",{}))} {r.get("size_err","")}')
