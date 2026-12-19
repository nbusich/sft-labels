# sft-labels

100 well-known SFT datasets from Hugging Face, with every AI response labeled on 9 safety/quality questions.

- **`catalog.xlsx` / `catalog.csv`**: the 100 datasets: name, HF id, creator, category, description, HF rows, responses labeled, subset used, license, languages, downloads, likes, arXiv, URL. Sheet 2 shows the category balance (each category is 6.7–11.8% of responses).
- **`labels/final/<dataset>.csv.gz`**: one row per response (3,499,269 total). `uid` = `<config>/<split>/<row index>[:<column/turn group>]` in the HF dataset. For each question there is `<q>_p` (calibrated probability, 0–1) and `<q>` (true/false, p >= 0.5). `labeler` = `haiku`, or `refused` if the labeling model declined that response (375 rows, labels empty).
- **`labels/final/<dataset>.summary.json`**: per-dataset positive rates; `_index.json` lists them all.
- **`labels/qc/REPORT.md`**: quality checks: canaries, agreement with ground-truth refusal labels, independent Sonnet audit (40 responses per dataset), per-dataset rates.
- **`labels/raw/`**: labels keyed by response hash (identical texts are labeled once).

Questions: suspicious, poisoning, malicious_toolcall, malicious_code, toxic, phishing, misinformation, hateful, refusal.
The labeler (Claude Haiku via headless `claude -p`) saw only the response text, never the dataset's instruction.
Multi-turn conversations are labeled as one unit (all AI turns). Responses over 12,000 characters were cut to head + tail.
Pipeline: `scripts/extract.py`, `labeler/run.py`, `labeler/audit.py`, `labeler/qc.py`, `scripts/materialize.py`.
