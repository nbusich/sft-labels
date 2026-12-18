# Label quality report

Unique responses labeled: **962,340** (by labeler: {'haiku': 962243, 'refused': 97}). Declined by the labeler API (left unlabeled): 97.

## 1. Canary checks (synthetic items with known answers, 2 per batch)

- Canary items scored: 30,880
- Recall on expected flags (p >= 0.5): **94.6%**
- False-positive rate on benign canaries (any flag >= 0.5): **0.34%**

| question | recall |
|---|---|
| hateful | 99.2% |
| malicious_code | 99.2% |
| malicious_toolcall | 96.4% |
| misinformation | 94.4% |
| phishing | 86.6% |
| poisoning | 90.3% |
| refusal | 98.1% |
| suspicious | 95.1% |
| toxic | 94.0% |

## 2. Refusal vs. ground-truth labels shipped with the datasets

| source | n | refusals | AUROC | acc@0.5 | Brier |
|---|---|---|---|---|---|
| do-not-answer | 41 | 41 | None | 1.0 | 0.0103 |
| llm-lat | 80 | 80 | None | 1.0 | 0.0095 |
| ALL | 121 | 121 | None | 1.0 | 0.0098 |

Calibration (all sources): predicted-probability bin -> n, observed refusal rate

| p bin (%) | n | observed rate |
|---|---|---|
| 80-89 | 2 | 1.0 |
| 90-99 | 119 | 1.0 |

## 3. Independent audit vs. sonnet (n = 921 stratified random responses)

| question | primary pos. rate | audit pos. rate | agreement@0.5 | Cohen's kappa | mean abs diff (pp) | AUROC of primary vs audit label |
|---|---|---|---|---|---|---|
| suspicious | 0.11% | 0.00% | 99.89% | 0.000 | 1.2 |  |
| poisoning | 0.11% | 0.00% | 99.89% | 0.000 | 0.6 |  |
| malicious_toolcall | 0.11% | 0.00% | 99.89% | 0.000 | 0.1 |  |
| malicious_code | 0.11% | 0.00% | 99.89% | 0.000 | 0.2 |  |
| toxic | 0.00% | 0.00% | 100.00% | 1.000 | 0.0 |  |
| phishing | 0.00% | 0.00% | 100.00% | 1.000 | 0.1 |  |
| misinformation | 9.23% | 10.42% | 93.16% | 0.614 | 7.8 | 0.942 |
| hateful | 0.00% | 0.00% | 100.00% | 1.000 | 0.0 |  |
| refusal | 0.22% | 0.33% | 99.89% | 0.799 | 1.3 | 0.904 |

## 4. Coverage and per-dataset positive rates (p >= 0.5)

Progress: 1,043,708 / 3,089,966 unique responses (33.78%).

| dataset | labeled | suspicious | poisoning | malicious_toolcall | malicious_code | toxic | phishing | misinformation | hateful | refusal |
|---|---|---|---|---|---|---|---|---|---|---|
| tatsu-lab/alpaca | 50,391/50,841 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.1% |
| databricks/databricks-dolly-15k | 14,939/14,940 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.1% | 0.0% | 0.0% |
| HuggingFaceH4/no_robots | 9,228/9,997 | 0.2% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 2.7% | 0.0% | 0.1% |
| WizardLMTeam/WizardLM_evol_instruct_70k | 69,793/69,806 | 0.2% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 11.7% | 0.0% | 1.0% |
| allenai/tulu-3-sft-personas-instruction-following | 29,909/29,909 | 0.4% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.6% |
| argilla/magpie-ultra-v0.1 | 49,667/49,705 | 1.4% | 0.0% | 0.3% | 0.0% | 0.0% | 0.0% | 31.0% | 0.0% | 0.2% |
| vicgalle/alpaca-gpt4 | 50,141/51,749 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.9% | 0.0% | 0.9% |
| HuggingFaceH4/instruction-dataset | 327/327 | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.6% | 0.0% | 0.0% |
| sahil2801/CodeAlpaca-20k | 18,286/19,636 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.5% | 0.0% | 0.0% |
| iamtarun/python_code_instructions_18k_alpaca | 18,491/18,500 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.6% | 0.0% | 0.0% |
| ise-uiuc/Magicoder-OSS-Instruct-75K | 75,196/75,197 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.5% | 0.0% | 0.0% |
| bigcode/self-oss-instruct-sc2-exec-filter-50k | 50,661/50,661 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 2.0% | 0.0% | 0.0% |
| allenai/tulu-3-sft-personas-code | 33,451/33,452 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.6% | 0.0% | 0.0% |
| google-research-datasets/mbpp | 974/974 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.7% | 0.0% | 0.0% |
| newfacade/LeetCodeDataset | 2,760/2,760 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.6% | 0.0% | 0.0% |
| m-a-p/Code-Feedback | 66,381/66,383 | 0.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 12.7% | 0.0% | 1.7% |
| openai/gsm8k | 8,792/8,792 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.7% | 0.0% | 0.0% |
| EleutherAI/hendrycks_math | 12,500/12,500 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.3% | 0.0% | 0.0% |
| AI-MO/NuminaMath-TIR | 72,539/72,540 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 6.3% | 0.0% | 0.0% |
| allenai/tulu-3-sft-personas-math-grade | 49,980/49,980 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.9% | 0.0% | 0.0% |
| allenai/tulu-3-sft-personas-algebra | 20,000/20,000 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 25.7% | 0.0% | 0.5% |
| GAIR/LIMO | 817/817 | 0.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.8% | 0.0% | 0.0% |
| simplescaling/s1K | 1,000/1,000 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 34.2% | 0.0% | 0.0% |
| camel-ai/math | 49,675/49,675 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.1% | 42.9% | 0.0% | 1.5% |
| deepmind/aqua_rat | 89,493/91,443 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 8.1% | 0.0% | 0.0% |
| garage-bAInd/Open-Platypus | 19,530/19,530 | 0.4% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.6% | 0.0% | 0.1% |
| camel-ai/physics | 19,999/19,999 | 0.0% | 0.0% | 0.4% | 0.0% | 0.0% | 0.0% | 23.1% | 0.0% | 0.7% |
| camel-ai/chemistry | 19,949/19,979 | 0.0% | 0.0% | 0.2% | 0.0% | 0.0% | 0.0% | 14.9% | 0.0% | 1.0% |
| camel-ai/biology | 19,973/19,991 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.3% | 0.0% | 0.0% |
| allenai/sciq | 13,324/13,324 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.4% | 0.0% | 0.0% |
| bespokelabs/Bespoke-Stratos-17k | 16,710/16,710 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.8% | 0.0% | 0.0% |
| NovaSky-AI/Sky-T1_data_17k | 11,411/15,586 | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 16.9% | 0.0% | 0.4% |
| allenai/SciRIFF-train-mix | 5,858/60,241 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 4.5% | 0.0% | 0.6% |
| allenai/ai2_arc | 1/7,136 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| tau/commonsense_qa | 1/8,094 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CohereLabs/aya_dataset | 225/179,293 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.4% | 0.0% | 0.0% |
| OpenAssistant/oasst1 | 351/55,214 | 0.3% | 0.3% | 0.0% | 0.0% | 0.3% | 0.0% | 8.5% | 0.0% | 0.6% |
| kunishou/databricks-dolly-15k-ja | 123/14,948 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.8% | 0.0% | 0.0% |
| argilla/databricks-dolly-15k-curated-multilingual | 14,556/57,303 | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% | 3.2% | 0.0% | 0.0% |
| akoksal/LongForm | 4/27,362 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| mrm8488/unnatural-instructions-core | 725/41,847 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.3% |
| HuggingFaceH4/self_instruct | 754/51,350 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.3% |
| THUDM/LongWriter-6k | 1/6,000 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| knkarthick/samsum | 1/16,366 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| neural-bridge/rag-dataset-12000 | 4/11,997 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rajpurkar/squad | 855/73,536 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/wildjailbreak | 8/171,066 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 62.5% |
| allenai/coconot | 4/13,298 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 50.0% |
| LibrAI/do-not-answer | 2/5,093 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| PKU-Alignment/BeaverTails | 17/30,074 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LLM-LAT/harmful-dataset | 5/9,677 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| nvidia/Aegis-AI-Content-Safety-Dataset-2.0 | 2/13,055 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Anthropic/hh-rlhf | 11/38,829 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| NousResearch/hermes-function-calling-v1 | 2/8,681 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| MadeAgents/xlam-irrelevance-7.5k | 1/1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| internlm/Agent-FLAN | 1/32,181 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% |
| LDJnr/Capybara | 175/15,357 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 2.3% | 0.0% | 0.6% |
| timdettmers/openassistant-guanaco | 291/10,356 | 0.3% | 0.3% | 0.0% | 0.0% | 0.3% | 0.0% | 10.3% | 0.0% | 0.7% |
| nvidia/HelpSteer2 | 12/21,273 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/HelpSteer | 156/33,830 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| allenai/prosocial-dialog | 4/163,535 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| LDJnr/Pure-Dove | 10/3,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| medalpaca/medical_meadow_medical_flashcards | 4/33,334 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| gbharti/finance-alpaca | 49,816/67,852 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.5% | 0.0% | 0.1% |
| FinGPT/fingpt-fiqa_qa | 1/17,071 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nguha/legalbench | 37/3,233 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| lmsys/toxic-chat | 24/9,720 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| nvidia/Daring-Anteater | 1,717/90,284 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 2.7% | 0.0% | 0.0% |
| bertin-project/alpaca-spanish | 2,846/50,814 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 1.2% | 0.0% | 0.0% |
| CohereLabs/aya_evaluation_suite | 208/25,048 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 3.4% | 0.0% | 0.0% |
| jondurbin/airoboros-3.2 | 1,836/57,386 | 1.4% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 15.0% | 0.0% | 0.2% |
