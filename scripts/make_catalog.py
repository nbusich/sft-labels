"""Build catalog.xlsx + catalog.csv: 100 datasets with metadata, rows, and labeling progress."""
import json, os, glob, collections
import pandas as pd
from final_list import F
from catalog_notes import N
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
meta={m["id"]:m for m in json.load(open(f"{ROOT}/scripts/final_meta.json"))}
st={}
if os.path.exists(f"{ROOT}/progress/status.json"):
    st=json.load(open(f"{ROOT}/progress/status.json")).get("datasets",{})
rows=[]
for i,(hid,cat) in enumerate(F,1):
    m=meta.get(hid,{}); n=N[hid]
    man=f"{ROOT}/data/manifest/{hid.replace('/','__')}.json"
    mf=json.load(open(man)) if os.path.exists(man) else {}
    s=st.get(hid,{})
    rows.append({"#":i,"Dataset":hid.split("/")[1],"HF ID":m.get("canonical",hid),"Creator":n[0],"Category":cat,
        "Description":n[1],"HF rows (all splits)":m.get("hf_rows"),"Responses to label":mf.get("responses"),
        "Unique responses":mf.get("unique_responses"),"Subset used":n[2],"License":m.get("license"),"Languages":m.get("languages"),
        "Downloads (30d)":m.get("downloads"),"Likes":m.get("likes"),"Gated":m.get("gated"),"arXiv":m.get("arxiv"),
        "Created":m.get("created"),"URL":f"https://huggingface.co/datasets/{m.get('canonical',hid)}",
        "Labeled (unique)":s.get("done"),"Label status":("complete" if s.get("unique") and s.get("done")==s.get("unique") else ("in progress" if s.get("done") else "pending"))})
df=pd.DataFrame(rows)
cat=df.groupby("Category").agg(Datasets=("#","count"),Responses=("Responses to label","sum"),HF_rows=("HF rows (all splits)","sum")).reset_index()
cat["Share of responses %"]=(100*cat["Responses"]/cat["Responses"].sum()).round(1)
df.to_csv(f"{ROOT}/catalog.csv",index=False)
with pd.ExcelWriter(f"{ROOT}/catalog.xlsx",engine="openpyxl") as w:
    df.to_excel(w,sheet_name="Datasets",index=False); cat.to_excel(w,sheet_name="Category balance",index=False)
    for ws in w.book.worksheets:
        ws.freeze_panes="B2"
        for col in ws.columns:
            L=max(len(str(c.value or "")) for c in col[:60]); ws.column_dimensions[col[0].column_letter].width=min(max(10,L+2),60)
print(cat.to_string()); print("total responses:", df["Responses to label"].sum())
