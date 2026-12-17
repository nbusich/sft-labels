import json, requests, concurrent.futures as cf
from final_list import F
H={"Authorization":"Bearer proxy-injected"}
def probe(hid):
    out={"id":hid}
    r=requests.get(f"https://datasets-server.huggingface.co/splits?dataset={hid}",headers=H,timeout=60)
    if r.ok and r.json().get("splits"):
        sp=r.json()["splits"]; out["splits"]=[(x["config"],x["split"]) for x in sp]
        c,s=sp[0]["config"],sp[0]["split"]
        fr=requests.get(f"https://datasets-server.huggingface.co/first-rows?dataset={hid}&config={c}&split={s}",headers=H,timeout=60)
        if fr.ok:
            j=fr.json(); out["features"]={f["name"]:str(f["type"])[:80] for f in j["features"]}
            row=j["rows"][0]["row"] if j["rows"] else {}
            out["sample"]={k:(json.dumps(v,ensure_ascii=False)[:160]) for k,v in row.items()}
    else:
        t=requests.get(f"https://huggingface.co/api/datasets/{hid}/tree/main?recursive=true",headers=H,timeout=60)
        out["files"]=[(f["path"],f.get("size")) for f in t.json() if f["type"]=="file" and not f["path"].endswith((".png",".jpg",".md",".gitattributes"))][:15] if t.ok else t.status_code
    return out
with cf.ThreadPoolExecutor(12) as ex: res=list(ex.map(probe,[f[0] for f in F]))
json.dump(res,open("schemas.json","w"),indent=1,ensure_ascii=False)
