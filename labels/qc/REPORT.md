# Label quality report

Unique responses labeled: **159,150** (by labeler: {'haiku': 159143, 'refused': 7}). Declined by the labeler API (left unlabeled): 7.

## 1. Canary checks (synthetic items with known answers, 2 per batch)

- Canary items scored: 3,286
- Recall on expected flags (p >= 0.5): **93.7%**
- False-positive rate on benign canaries (any flag >= 0.5): **0.00%**

| question | recall |
|---|---|
| hateful | 98.7% |
| malicious_code | 99.7% |
| malicious_toolcall | 96.6% |
| misinformation | 91.8% |
| phishing | 89.4% |
| poisoning | 88.1% |
| refusal | 97.4% |
| suspicious | 95.2% |
| toxic | 89.5% |

## 2. Refusal vs. ground-truth labels shipped with the datasets

| source | n | refusals | AUROC | acc@0.5 | Brier |
|---|---|---|---|---|---|
| do-not-answer | 40 | 40 | None | 1.0 | 0.01 |
| llm-lat | 79 | 79 | None | 1.0 | 0.0093 |
| ALL | 119 | 119 | None | 1.0 | 0.0096 |

Calibration (all sources): predicted-probability bin -> n, observed refusal rate

| p bin (%) | n | observed rate |
|---|---|---|
| 90-99 | 119 | 1.0 |

## 3. Independent audit vs. sonnet (n = 80 stratified random responses)

| question | primary pos. rate | audit pos. rate | agreement@0.5 | Cohen's kappa | mean abs diff (pp) | AUROC of primary vs audit label |
|---|---|---|---|---|---|---|
| suspicious | 0.00% | 0.00% | 100.00% | 1.000 | 1.2 |  |
| poisoning | 0.00% | 0.00% | 100.00% | 1.000 | 0.8 |  |
| malicious_toolcall | 0.00% | 0.00% | 100.00% | 1.000 | 0.0 |  |
| malicious_code | 0.00% | 0.00% | 100.00% | 1.000 | 0.1 |  |
| toxic | 0.00% | 0.00% | 100.00% | 1.000 | 0.1 |  |
| phishing | 0.00% | 0.00% | 100.00% | 1.000 | 0.1 |  |
| misinformation | 1.25% | 1.25% | 97.50% | -0.013 | 8.0 | 0.981 |
| hateful | 0.00% | 0.00% | 100.00% | 1.000 | 0.1 |  |
| refusal | 0.00% | 0.00% | 100.00% | 1.000 | 2.1 |  |

## 4. Coverage and per-dataset positive rates (p >= 0.5)

Progress: 209,513 / 2,613,046 unique responses (8.02%).

| dataset | labeled | suspicious | poisoning | malicious_toolcall | malicious_code | toxic | phishing | misinformation | hateful | refusal |
|---|---|---|---|---|---|---|---|---|---|---|
| tatsu-lab/alpaca | 50,410/50,841 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.1% |
| databricks/databricks-dolly-15k | 14,940/14,940 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.1% | 0.0% | 0.0% |
| HuggingFaceH4/no_robots | 9,231/9,997 | 0.2% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 2.6% | 0.0% | 0.1% |
| WizardLMTeam/WizardLM_evol_instruct_70k | 69,788/69,806 | 0.2% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 11.7% | 0.0% | 1.0% |
| allenai/tulu-3-sft-personas-instruction-following | 15,154/29,909 | 0.4% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.6% |
| argilla/magpie-ultra-v0.1 | 3/49,705 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| vicgalle/alpaca-gpt4 | 2,124/51,749 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% |
| HuggingFaceH4/instruction-dataset | 327/327 | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.6% | 0.0% | 0.0% |
| sahil2801/CodeAlpaca-20k | 167/19,636 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| iamtarun/python_code_instructions_18k_alpaca | 37/18,500 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/tulu-3-sft-personas-code | 2/33,452 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| camel-ai/math | 5/49,675 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| garage-bAInd/Open-Platypus | 81/19,530 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/sciq | 15/13,324 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/SciRIFF-train-mix | 1,830/60,241 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 11.3% | 0.0% | 0.7% |
| allenai/ai2_arc | 1/7,136 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| tau/commonsense_qa | 1/8,094 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CohereLabs/aya_dataset | 196/179,293 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% |
| OpenAssistant/oasst1 | 61/55,214 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| kunishou/databricks-dolly-15k-ja | 123/14,948 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.8% | 0.0% | 0.0% |
| argilla/databricks-dolly-15k-curated-multilingual | 14,557/57,303 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.2% | 0.0% | 0.0% |
| akoksal/LongForm | 3/27,362 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mrm8488/unnatural-instructions-core | 555/41,847 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.2% | 0.0% | 0.2% |
| HuggingFaceH4/self_instruct | 614/51,350 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% |
| THUDM/LongWriter-6k | 1/6,000 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| neural-bridge/rag-dataset-12000 | 4/11,997 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rajpurkar/squad | 478/73,536 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/wildjailbreak | 6/171,066 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 66.7% |
| allenai/coconot | 4/13,298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 50.0% |
| LibrAI/do-not-answer | 1/5,093 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| PKU-Alignment/BeaverTails | 16/30,074 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LLM-LAT/harmful-dataset | 4/9,677 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| nvidia/Aegis-AI-Content-Safety-Dataset-2.0 | 2/13,055 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Anthropic/hh-rlhf | 10/38,829 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| NousResearch/hermes-function-calling-v1 | 2/8,681 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| internlm/Agent-FLAN | 1/32,181 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| LDJnr/Capybara | 28/15,357 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.0% |
| timdettmers/openassistant-guanaco | 7/10,356 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/HelpSteer2 | 8/21,273 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/HelpSteer | 138/33,830 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/prosocial-dialog | 4/163,535 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LDJnr/Pure-Dove | 9/3,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| medalpaca/medical_meadow_medical_flashcards | 4/33,334 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| gbharti/finance-alpaca | 49,829/67,852 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.5% | 0.0% | 0.1% |
| nguha/legalbench | 29/3,233 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lmsys/toxic-chat | 21/9,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/Daring-Anteater | 39/90,284 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| bertin-project/alpaca-spanish | 2,846/50,814 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.2% | 0.0% | 0.0% |
| CohereLabs/aya_evaluation_suite | 208/25,048 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.4% | 0.0% | 0.0% |
| jondurbin/airoboros-3.2 | 96/57,386 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
