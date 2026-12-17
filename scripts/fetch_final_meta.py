import json, requests, concurrent.futures as cf
from final_list import F
H={"Authorization":"Bearer proxy-injected"}
def get(hid):
    r={"id":hid}
    j=requests.get(f"https://huggingface.co/api/datasets/{hid}",headers=H,timeout=30).json()
    r.update(author=j.get("author"), gated=j.get("gated"), downloads=j.get("downloads"), likes=j.get("likes"),
             license=",".join(t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("license:")),
             languages=",".join(t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("language:"))[:120],
             arxiv=",".join(t.split(":",1)[1] for t in j.get("tags",[]) if t.startswith("arxiv:"))[:60],
             created=(j.get("createdAt") or "")[:10], canonical=j.get("id",hid))
    s=requests.get(f"https://datasets-server.huggingface.co/size?dataset={hid}",headers=H,timeout=60)
    r["hf_rows"]=s.json()["size"]["dataset"]["num_rows"] if s.ok else None
    return r
with cf.ThreadPoolExecutor(16) as ex: out=list(ex.map(get,[f[0] for f in F]))
json.dump(out,open("final_meta.json","w"),indent=1)
print(sum(1 for o in out if o["hf_rows"] is None), "without hf_rows")
for o in out:
    if o["canonical"]!=o["id"]: print("renamed", o["id"], "->", o["canonical"])
