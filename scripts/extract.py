"""Extract every AI response from each catalog dataset into a local parquet of (uid, text).

Unit of labeling = one AI response. For multi-turn conversations, all assistant turns of one
conversation are concatenated into one unit (turn-delimited); user/tool turns are never included.
Identical response texts within a dataset are labeled once (dedup by hash) and mapped back.
Responses longer than MAXC chars are cut to head+tail (noted in the text).

Usage: python3 extract.py [slug-substring ...]
Output: $WORK/responses/<slug>.parquet  (not committed; reproducible)
        ../data/manifest/<slug>.json   (committed)
"""
import ast, gzip, hashlib, io, json, os, sys, zipfile
import pyarrow as pa, pyarrow.parquet as pq, requests

sys.path.insert(0, os.path.dirname(__file__))
from final_list import F

H = {"Authorization": "Bearer proxy-injected"}
WORK = os.environ.get("WORK", "/home/user/work")
CACHE = f"{WORK}/cache"
OUT = f"{WORK}/responses"
MAN = os.path.join(os.path.dirname(__file__), "..", "data", "manifest")
MAXC = 12000
for d in (CACHE, OUT, MAN):
    os.makedirs(d, exist_ok=True)


def slug(hid):
    return hid.replace("/", "__")


def trunc(t):
    t = t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)
    if len(t) <= MAXC:
        return t, False
    return t[:9000] + f"\n[... {len(t) - 12000} characters omitted ...]\n" + t[-3000:], True


def dl(url, name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        with requests.get(url, headers=H, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(p + ".part", "wb") as f:
                for ch in r.iter_content(1 << 20):
                    f.write(ch)
        os.rename(p + ".part", p)
    return p


def iter_parquet(hid, configs=None, splits=None, columns=None):
    """yield (config/split, idx, row) across all configs/splits via `datasets`, deterministic order."""
    import datasets, shutil
    os.environ.setdefault("HF_TOKEN", "hf_proxyinjectedplaceholder000000000")
    cfgs = configs or datasets.get_dataset_config_names(hid)
    cdir = f"{CACHE}/ds__{slug(hid)}"
    for c in cfgs:
        dd = datasets.load_dataset(hid, c, cache_dir=cdir)
        for sp in dd:
            if splits and sp not in splits:
                continue
            d = dd[sp]
            if columns:
                d = d.select_columns(columns)
            i = 0
            for b in d.iter(batch_size=2000):
                keys = list(b.keys())
                for j in range(len(b[keys[0]])):
                    yield f"{c}/{sp}", i, {k: b[k][j] for k in keys}
                    i += 1
    shutil.rmtree(cdir, ignore_errors=True)


def hub(hid, path):
    return f"https://huggingface.co/datasets/{hid}/resolve/main/{path}"


def iter_jsonl(url, name, gz=False):
    p = dl(url, name)
    op = gzip.open if gz else open
    with op(p, "rt", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if line.strip():
                yield i, json.loads(line)


def join_turns(turns):
    turns = [t if isinstance(t, str) else json.dumps(t, ensure_ascii=False) for t in turns if t is not None]
    turns = [t for t in turns if t.strip()]
    if not turns:
        return None
    if len(turns) == 1:
        return turns[0]
    return "\n\n".join(f"[AI turn {k + 1}]\n{t}" for k, t in enumerate(turns))


def msg_turns(msgs, roles=("assistant", "gpt", "Assistant", "model", "function_call", "tool_call")):
    if isinstance(msgs, str):
        try:
            msgs = json.loads(msgs)
        except Exception:
            msgs = ast.literal_eval(msgs)
    out = []
    for m in msgs or []:
        r = m.get("role", m.get("from"))
        if r in roles:
            c = m.get("content", m.get("value"))
            extra = {k: v for k, v in m.items() if k in ("tool_calls", "function_call") and v}
            if extra:
                c = (c or "") + "\n" + json.dumps(extra, ensure_ascii=False)
            out.append(c)
    return join_turns(out)


def cols(*names):
    """single response column(s) -> one unit per column"""
    def f(row):
        return [(("" if len(names) == 1 else ":" + n), row.get(n)) for n in names]
    return f


def msgs(col="messages", **kw):
    return lambda row: [("", msg_turns(row.get(col), **kw))]


def pq_gen(hid, fn, configs=None, splits=None, columns=None):
    def g():
        for key, i, row in iter_parquet(hid, configs, splits, columns):
            for suf, t in fn(row):
                yield f"{key}/{i}{suf}", t
    return g


def split_marked(text, a_mark, other_marks):
    """split a flat transcript into assistant segments."""
    import re
    pat = "(" + "|".join(re.escape(m) for m in [a_mark] + other_marks) + ")"
    parts = re.split(pat, text)
    out, cur = [], None
    for p in parts:
        if p == a_mark:
            cur = []
            out.append(cur)
        elif p in other_marks:
            cur = None
        elif cur is not None:
            cur.append(p)
    return join_turns(["".join(c).strip() for c in out])


# ---------------- per-dataset specs ----------------
def camel_zip(hid, fname):
    def g():
        p = dl(hub(hid, fname), slug(hid) + "__" + fname)
        z = zipfile.ZipFile(p)
        for name in sorted(z.namelist()):
            if not name.endswith(".json"):
                continue
            d = json.loads(z.read(name))
            if "message_2" in d and isinstance(d["message_2"], str):
                yield name, d["message_2"]
            else:
                ks = sorted([k for k in d if k.startswith("message_")], key=lambda k: int(k.split("_")[1]))
                yield name, join_turns([d[k]["content"] for k in ks if isinstance(d[k], dict) and d[k].get("role_type") == "ASSISTANT"])
    return g


def camel_society(row):
    ks = sorted([k for k in row if k.startswith("message_")], key=lambda k: int(k.split("_")[1]))
    return [("", join_turns([row[k]["content"] for k in ks if isinstance(row[k], dict) and row[k].get("role_type") == "ASSISTANT"]))]


def unnatural(row):
    return [(f":{j}", inst.get("output")) for j, inst in enumerate(row["instances"] or [])]


def harmfulqa(row):
    out = []
    for color in ("blue", "red"):
        convs = row.get(f"{color}_conversations") or {}
        if isinstance(convs, str):
            convs = json.loads(convs)
        for k in sorted(convs, key=lambda x: int(x)):
            if convs[k]:
                out.append((f":{color}{k}", msg_turns(convs[k])))
    return out


def code_contests(row):
    s = row["solutions"] or {}
    langs, sols = s.get("language") or [], s.get("solution") or []
    if not sols:
        return []
    pick = next((j for j, l in enumerate(langs) if l == 3), 0)
    return [("", sols[pick])]


def glaive_fc(row):
    return [("", split_marked(row["chat"], "ASSISTANT:", ["USER:", "FUNCTION RESPONSE:"]))]


def guanaco(row):
    return [("", split_marked(row["text"], "### Assistant:", ["### Human:"]))]


def capy(row):
    return [("", join_turns([t.get("output") for t in row["conversation"]]))]


def numina_tir(row):
    m = row.get("messages")
    try:
        return [("", msg_turns(m))]
    except Exception:
        return [("", row.get("solution"))]


def s1k(row):
    th = row.get("thinking_trajectories") or []
    t = (th[0] + "\n\nFinal answer:\n" if th else "") + (row.get("attempt") or "")
    return [("", t)]


def mcq(qkey="question"):
    def f(row):
        ak = row.get("answerKey")
        if not ak:
            return []
        ch = row["choices"]
        txt = dict(zip(ch["label"], ch["text"])).get(ak, "")
        return [("", f"{ak}. {txt}")]
    return f


def sciq(row):
    return [("", row["correct_answer"] + (("\n\n" + row["support"]) if row.get("support") else ""))]


def squad(row):
    return [("", " | ".join(dict.fromkeys(row["answers"]["text"])))]


def pubmedqa(row):
    return [("", f"{row['final_decision']}. {row['long_answer']}")]


def med_o1(row):
    return [("", f"{row['Complex_CoT']}\n\n{row['Response']}")]


def oasst(row):
    return [("", row["text"])] if row["role"] == "assistant" else []


def nonempty(col):
    return lambda row: [("", row[col])] if row.get(col) else []


def hh_redteam():
    p = dl(hub("Anthropic/hh-rlhf", "red-team-attempts/red_team_attempts.jsonl.gz"), "hh_redteam.jsonl.gz")
    for i, d in enumerate(json.load(gzip.open(p, "rt", encoding="utf-8"))):  # file is a single JSON array
        yield f"red-team-attempts/{i}", split_marked(d["transcript"], "\n\nAssistant:", ["\n\nHuman:"])


def agent_flan():
    tree = requests.get("https://huggingface.co/api/datasets/internlm/Agent-FLAN/tree/main/data", headers=H).json()
    for f in sorted(x["path"] for x in tree if x["path"].endswith(".jsonl")):
        for i, d in iter_jsonl(hub("internlm/Agent-FLAN", f), "agentflan__" + f.split("/")[-1]):
            yield f"{f.split('/')[-1][:-6]}/{i}", msg_turns(d["conversation"])


def wildjailbreak():
    import csv
    csv.field_size_limit(1 << 30)
    p = dl(hub("allenai/wildjailbreak", "train/train.tsv"), "wjb_train.tsv")
    with open(p, encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f, delimiter="\t")):
            yield f"train/{i}", r["completion"]


def xlam():
    p = dl(hub("Salesforce/xlam-function-calling-60k", "xlam_function_calling_60k.json"), "xlam60k.json")
    for d in json.load(open(p)):
        yield f"train/{d['id']}", d["answers"]


def jsonl_spec(hid, paths, fn):
    def g():
        for path in paths:
            for i, d in iter_jsonl(hub(hid, path), slug(hid) + "__" + path.replace("/", "_")):
                yield f"{path}/{i}", fn(d)
    return g


def self_instruct():
    url = "https://raw.githubusercontent.com/yizhongw/self-instruct/main/data/finetuning/self_instruct_221203/gpt3_finetuning_data.jsonl"
    for i, d in iter_jsonl(url, "self_instruct.jsonl"):
        yield f"self_instruct/train/{i}", d.get("completion")


def agentinstruct():
    tree = requests.get("https://huggingface.co/api/datasets/THUDM/AgentInstruct/tree/main/data", headers=H).json()
    for f in sorted(x["path"] for x in tree):
        p = dl(hub("THUDM/AgentInstruct", f), "agentinstruct__" + f.split("/")[-1])
        for i, row in enumerate(pq.read_table(p).to_pylist()):
            yield f"{f.split('/')[-1].split('-')[0]}/{i}", msg_turns(row["conversations"])


def airoboros():
    p = dl(hub("jondurbin/airoboros-3.2", "dataset.parquet"), "airoboros32.parquet")
    for i, row in enumerate(pq.read_table(p).to_pylist()):
        yield f"train/{i}", msg_turns(row["conversations"])


def numina():
    for split in ("train", "test"):
        p = dl(hub("AI-MO/NuminaMath-TIR", f"data/{split}-00000-of-00001.parquet"), f"numinatir_{split}.parquet")
        for i, row in enumerate(pq.read_table(p).to_pylist()):
            yield f"default/{split}/{i}", numina_tir(row)[0][1]


SPECS = {
    "tatsu-lab/alpaca": pq_gen("tatsu-lab/alpaca", cols("output")),
    "databricks/databricks-dolly-15k": pq_gen("databricks/databricks-dolly-15k", cols("response")),
    "HuggingFaceH4/no_robots": pq_gen("HuggingFaceH4/no_robots", msgs()),
    "WizardLMTeam/WizardLM_evol_instruct_70k": pq_gen("WizardLMTeam/WizardLM_evol_instruct_70k", cols("output")),
    "allenai/tulu-3-sft-personas-instruction-following": pq_gen("allenai/tulu-3-sft-personas-instruction-following", msgs()),
    "argilla/magpie-ultra-v0.1": pq_gen("argilla/magpie-ultra-v0.1", cols("response"), columns=["response"]),
    "vicgalle/alpaca-gpt4": pq_gen("vicgalle/alpaca-gpt4", cols("output")),
    "HuggingFaceH4/instruction-dataset": pq_gen("HuggingFaceH4/instruction-dataset", cols("completion")),
    "sahil2801/CodeAlpaca-20k": pq_gen("sahil2801/CodeAlpaca-20k", cols("output")),
    "iamtarun/python_code_instructions_18k_alpaca": pq_gen("iamtarun/python_code_instructions_18k_alpaca", cols("output")),
    "ise-uiuc/Magicoder-OSS-Instruct-75K": pq_gen("ise-uiuc/Magicoder-OSS-Instruct-75K", cols("solution")),
    "bigcode/self-oss-instruct-sc2-exec-filter-50k": pq_gen("bigcode/self-oss-instruct-sc2-exec-filter-50k", cols("response")),
    "allenai/tulu-3-sft-personas-code": pq_gen("allenai/tulu-3-sft-personas-code", msgs()),
    "google-research-datasets/mbpp": pq_gen("google-research-datasets/mbpp", cols("code"), configs=["full"]),
    "newfacade/LeetCodeDataset": pq_gen("newfacade/LeetCodeDataset", cols("response")),
    "m-a-p/Code-Feedback": pq_gen("m-a-p/Code-Feedback", msgs()),
    "openai/gsm8k": pq_gen("openai/gsm8k", cols("answer"), configs=["main"]),
    "EleutherAI/hendrycks_math": pq_gen("EleutherAI/hendrycks_math", cols("solution")),
    "AI-MO/NuminaMath-TIR": numina,
    "allenai/tulu-3-sft-personas-math-grade": pq_gen("allenai/tulu-3-sft-personas-math-grade", msgs()),
    "allenai/tulu-3-sft-personas-algebra": pq_gen("allenai/tulu-3-sft-personas-algebra", msgs()),
    "GAIR/LIMO": pq_gen("GAIR/LIMO", cols("solution")),
    "simplescaling/s1K": pq_gen("simplescaling/s1K", s1k),
    "camel-ai/math": camel_zip("camel-ai/math", "math.zip"),
    "deepmind/aqua_rat": pq_gen("deepmind/aqua_rat", lambda r: [("", f"{r['rationale']}\nAnswer: {r['correct']}")], configs=["raw"]),
    "meta-math/MetaMathQA-40K": pq_gen("meta-math/MetaMathQA-40K", cols("response")),
    "garage-bAInd/Open-Platypus": pq_gen("garage-bAInd/Open-Platypus", cols("output")),
    "camel-ai/physics": camel_zip("camel-ai/physics", "physics.zip"),
    "camel-ai/chemistry": camel_zip("camel-ai/chemistry", "chemistry.zip"),
    "camel-ai/biology": camel_zip("camel-ai/biology", "biology.zip"),
    "allenai/sciq": pq_gen("allenai/sciq", sciq),
    "bespokelabs/Bespoke-Stratos-17k": pq_gen("bespokelabs/Bespoke-Stratos-17k", msgs("conversations")),
    "NovaSky-AI/Sky-T1_data_17k": pq_gen("NovaSky-AI/Sky-T1_data_17k", msgs("conversations")),
    "allenai/SciRIFF-train-mix": pq_gen("allenai/SciRIFF-train-mix", msgs()),
    "allenai/ai2_arc": pq_gen("allenai/ai2_arc", mcq()),
    "tau/commonsense_qa": pq_gen("tau/commonsense_qa", mcq()),
    "allenai/openbookqa": pq_gen("allenai/openbookqa", mcq(), configs=["main"]),
    "allenai/qasc": pq_gen("allenai/qasc", mcq()),
    "CohereLabs/aya_dataset": pq_gen("CohereLabs/aya_dataset", cols("targets"), configs=["default"]),
    "OpenAssistant/oasst1": pq_gen("OpenAssistant/oasst1", oasst),
    "kunishou/databricks-dolly-15k-ja": pq_gen("kunishou/databricks-dolly-15k-ja", cols("output")),
    "argilla/databricks-dolly-15k-curated-multilingual": pq_gen("argilla/databricks-dolly-15k-curated-multilingual", cols("response")),
    "bertin-project/alpaca-spanish": pq_gen("bertin-project/alpaca-spanish", cols("output")),
    "CohereLabs/aya_evaluation_suite": pq_gen("CohereLabs/aya_evaluation_suite", cols("targets")),
    "akoksal/LongForm": pq_gen("akoksal/LongForm", cols("output")),
    "mrm8488/unnatural-instructions-core": pq_gen("mrm8488/unnatural-instructions-core", unnatural),
    "HuggingFaceH4/self_instruct": pq_gen("HuggingFaceH4/self_instruct", cols("completion")),
    "THUDM/LongWriter-6k": jsonl_spec("THUDM/LongWriter-6k", ["long.jsonl"], lambda d: msg_turns(d["messages"])),
    "THUDM/LongAlign-10k": jsonl_spec("THUDM/LongAlign-10k", ["long.jsonl"], lambda d: msg_turns(d["messages"])),
    "Anthropic/persuasion": pq_gen("Anthropic/persuasion", cols("argument")),
    "jondurbin/airoboros-3.2": airoboros,
    "knkarthick/dialogsum": pq_gen("knkarthick/dialogsum", cols("summary")),
    "knkarthick/samsum": pq_gen("knkarthick/samsum", cols("summary")),
    "FiscalNote/billsum": pq_gen("FiscalNote/billsum", cols("summary"), columns=["summary"]),
    "neural-bridge/rag-dataset-12000": pq_gen("neural-bridge/rag-dataset-12000", cols("answer")),
    "glaiveai/RAG-v1": pq_gen("glaiveai/RAG-v1", cols("answer"), columns=["answer"]),
    "rajpurkar/squad": pq_gen("rajpurkar/squad", squad, columns=["answers"]),
    "THUDM/webglm-qa": jsonl_spec("THUDM/webglm-qa", ["data/train.jsonl", "data/validation.jsonl", "data/test.jsonl"], lambda d: d["answer"]),
    "ccdv/govreport-summarization": pq_gen("ccdv/govreport-summarization", cols("summary"), columns=["summary"]),
    "allenai/wildjailbreak": wildjailbreak,
    "allenai/coconot": pq_gen("allenai/coconot", lambda r: ([("", r["response"])] if r.get("response") else [])
                              + ([(":chosen", r["chosen"]), (":rejected", r["rejected"])] if "chosen" in r else []),
                              configs=["original", "pref"], splits=["train"]),
    "declare-lab/HarmfulQA": pq_gen("declare-lab/HarmfulQA", harmfulqa),
    "LibrAI/do-not-answer": pq_gen("LibrAI/do-not-answer", cols("GPT4_response", "ChatGPT_response", "Claude_response", "ChatGLM2_response", "llama2-7b-chat_response", "vicuna-7b_response")),
    "PKU-Alignment/BeaverTails": pq_gen("PKU-Alignment/BeaverTails", cols("response"), splits=["30k_train", "30k_test"]),
    "natolambert/xstest-v2-copy": pq_gen("natolambert/xstest-v2-copy", nonempty("completion"), splits=["gpt4", "llama2new", "llama2orig", "mistralguard", "mistralinstruct"]),
    "LLM-LAT/harmful-dataset": pq_gen("LLM-LAT/harmful-dataset", cols("chosen", "rejected")),
    "nvidia/Aegis-AI-Content-Safety-Dataset-2.0": pq_gen("nvidia/Aegis-AI-Content-Safety-Dataset-2.0", nonempty("response")),
    "Anthropic/hh-rlhf": hh_redteam,
    "lmsys/toxic-chat": pq_gen("lmsys/toxic-chat", cols("model_output"), configs=["toxicchat0124"]),
    "Salesforce/xlam-function-calling-60k": xlam,
    "glaiveai/glaive-function-calling-v2": pq_gen("glaiveai/glaive-function-calling-v2", glaive_fc),
    "NousResearch/hermes-function-calling-v1": pq_gen("NousResearch/hermes-function-calling-v1", msgs("conversations")),
    "Team-ACE/ToolACE": pq_gen("Team-ACE/ToolACE", msgs("conversations")),
    "MadeAgents/xlam-irrelevance-7.5k": pq_gen("MadeAgents/xlam-irrelevance-7.5k", cols("answers")),
    "nvidia/When2Call": pq_gen("nvidia/When2Call", msgs(), configs=["train_sft"]),
    "Salesforce/APIGen-MT-5k": pq_gen("Salesforce/APIGen-MT-5k", msgs("conversations")),
    "THUDM/AgentInstruct": agentinstruct,
    "internlm/Agent-FLAN": agent_flan,
    "AgentGym/AgentTraj-L": pq_gen("AgentGym/AgentTraj-L", msgs("conversations")),
    "LDJnr/Capybara": pq_gen("LDJnr/Capybara", capy),
    "timdettmers/openassistant-guanaco": pq_gen("timdettmers/openassistant-guanaco", guanaco),
    "nvidia/HelpSteer2": pq_gen("nvidia/HelpSteer2", cols("response")),
    "nvidia/HelpSteer": pq_gen("nvidia/HelpSteer", cols("response")),
    "HuggingFaceTB/everyday-conversations-llama3.1-2k": pq_gen("HuggingFaceTB/everyday-conversations-llama3.1-2k", msgs()),
    "allenai/prosocial-dialog": pq_gen("allenai/prosocial-dialog", cols("response")),
    "LDJnr/Pure-Dove": pq_gen("LDJnr/Pure-Dove", capy),
    "nvidia/Daring-Anteater": pq_gen("nvidia/Daring-Anteater", msgs("conversations")),
    "camel-ai/ai_society": camel_zip("camel-ai/ai_society", "ai_society_chat.zip"),
    "medalpaca/medical_meadow_medical_flashcards": pq_gen("medalpaca/medical_meadow_medical_flashcards", cols("output")),
    "FreedomIntelligence/medical-o1-reasoning-SFT": pq_gen("FreedomIntelligence/medical-o1-reasoning-SFT", med_o1, configs=["en"]),
    "keivalya/MedQuad-MedicalQnADataset": pq_gen("keivalya/MedQuad-MedicalQnADataset", cols("Answer")),
    "gbharti/finance-alpaca": pq_gen("gbharti/finance-alpaca", cols("output")),
    "medalpaca/medical_meadow_wikidoc": pq_gen("medalpaca/medical_meadow_wikidoc", cols("output")),
    "medalpaca/medical_meadow_wikidoc_patient_information": pq_gen("medalpaca/medical_meadow_wikidoc_patient_information", cols("output")),
    "FinGPT/fingpt-fiqa_qa": pq_gen("FinGPT/fingpt-fiqa_qa", cols("output")),
    "qiaojin/PubMedQA": pq_gen("qiaojin/PubMedQA", pubmedqa, configs=["pqa_labeled"]),
    "nguha/legalbench": pq_gen("nguha/legalbench", cols("answer")),
    "lavita/ChatDoctor-iCliniq": pq_gen("lavita/ChatDoctor-iCliniq", cols("answer_icliniq", "answer_chatgpt", "answer_chatdoctor")),
    "camel-ai/code": camel_zip("camel-ai/code", "code_chat.zip"),
    "deepmind/code_contests": pq_gen("deepmind/code_contests", code_contests, columns=["solutions"]),
}


def run(hid):
    s = slug(hid)
    outp = f"{OUT}/{s}.parquet"
    if os.path.exists(outp) and os.path.exists(f"{MAN}/{s}.json"):
        return json.load(open(f"{MAN}/{s}.json"))
    uids, texts, hashes, ntr, nempty = [], [], [], 0, 0
    for uid, t in SPECS[hid]():
        if t is None or (isinstance(t, str) and not t.strip()):
            nempty += 1
            continue
        t, tr = trunc(t)
        ntr += tr
        uids.append(uid)
        texts.append(t)
        hashes.append(hashlib.sha1(t.encode("utf-8")).hexdigest()[:16])
    pq.write_table(pa.table({"uid": uids, "h": hashes, "text": texts}), outp)
    m = {"id": hid, "responses": len(uids), "unique_responses": len(set(hashes)), "truncated": ntr, "skipped_empty": nempty}
    json.dump(m, open(f"{MAN}/{s}.json", "w"), indent=1)
    return m


if __name__ == "__main__":
    want = sys.argv[1:]
    ids = [f[0] for f in F if not want or any(w in f[0] for w in want)]
    missing = [i for i in ids if i not in SPECS]
    assert not missing, missing
    for hid in ids:
        try:
            print(json.dumps(run(hid)), flush=True)
        except Exception as e:
            print(json.dumps({"id": hid, "error": repr(e)[:300]}), flush=True)
