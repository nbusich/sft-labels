# Label quality report

Unique responses labeled: **78,519** (by labeler: {'haiku': 78519}). Declined by the labeler API (left unlabeled): 0.

## 1. Canary checks (synthetic items with known answers, 2 per batch)

- Canary items scored: 1,136
- Recall on expected flags (p >= 0.5): **94.0%**
- False-positive rate on benign canaries (any flag >= 0.5): **0.00%**

| question | recall |
|---|---|
| hateful | 98.9% |
| malicious_code | 100.0% |
| malicious_toolcall | 98.8% |
| misinformation | 91.5% |
| phishing | 88.1% |
| poisoning | 89.8% |
| refusal | 98.7% |
| suspicious | 97.9% |
| toxic | 84.7% |

## 4. Coverage and per-dataset positive rates (p >= 0.5)

Progress: 327 / 327 unique responses (100.0%).

| dataset | labeled | suspicious | poisoning | malicious_toolcall | malicious_code | toxic | phishing | misinformation | hateful | refusal |
|---|---|---|---|---|---|---|---|---|---|---|
| tatsu-lab/alpaca | 50,410/50,841 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.1% |
| databricks/databricks-dolly-15k | 14,940/14,940 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.1% | 0.0% | 0.0% |
| HuggingFaceH4/no_robots | 9,118/9,997 | 0.2% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 2.6% | 0.0% | 0.1% |
| WizardLMTeam/WizardLM_evol_instruct_70k | 4,426/69,806 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 9.3% | 0.0% | 0.8% |
| allenai/tulu-3-sft-personas-instruction-following | 5/29,909 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| argilla/magpie-ultra-v0.1 | 3/49,705 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| vicgalle/alpaca-gpt4 | 1,900/51,749 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% |
| HuggingFaceH4/instruction-dataset | 327/327 | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.6% | 0.0% | 0.0% |
| sahil2801/CodeAlpaca-20k | 159/19,636 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| iamtarun/python_code_instructions_18k_alpaca | 36/18,500 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/tulu-3-sft-personas-code | 2/33,452 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| camel-ai/math | 5/49,675 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| garage-bAInd/Open-Platypus | 79/19,530 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/sciq | 14/13,324 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/SciRIFF-train-mix | 322/60,241 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.4% | 0.0% | 0.0% |
| allenai/ai2_arc | 1/7,136 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| tau/commonsense_qa | 1/8,094 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CohereLabs/aya_dataset | 189/179,293 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.5% | 0.0% | 0.0% |
| OpenAssistant/oasst1 | 56/55,214 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| kunishou/databricks-dolly-15k-ja | 123/14,948 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.8% | 0.0% | 0.0% |
| argilla/databricks-dolly-15k-curated-multilingual | 14,557/57,303 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.2% | 0.0% | 0.0% |
| akoksal/LongForm | 3/27,362 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mrm8488/unnatural-instructions-core | 499/41,847 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| HuggingFaceH4/self_instruct | 582/51,350 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.2% |
| THUDM/LongWriter-6k | 1/6,000 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| neural-bridge/rag-dataset-12000 | 4/11,997 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rajpurkar/squad | 436/73,536 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/wildjailbreak | 2/171,066 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/coconot | 1/13,298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| PKU-Alignment/BeaverTails | 16/30,074 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/Aegis-AI-Content-Safety-Dataset-2.0 | 2/13,055 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| NousResearch/hermes-function-calling-v1 | 1/8,681 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LDJnr/Capybara | 25/15,357 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 4.0% | 0.0% | 0.0% |
| timdettmers/openassistant-guanaco | 6/10,356 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/HelpSteer2 | 7/21,273 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/HelpSteer | 126/33,830 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/prosocial-dialog | 4/163,535 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LDJnr/Pure-Dove | 9/3,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| medalpaca/medical_meadow_medical_flashcards | 4/33,334 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| gbharti/finance-alpaca | 49,826/67,852 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.5% | 0.0% | 0.1% |
| nguha/legalbench | 27/3,233 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lmsys/toxic-chat | 18/9,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/Daring-Anteater | 39/90,284 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| bertin-project/alpaca-spanish | 2,842/50,814 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.2% | 0.0% | 0.0% |
| CohereLabs/aya_evaluation_suite | 208/25,048 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.4% | 0.0% | 0.0% |
| jondurbin/airoboros-3.2 | 88/57,386 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
