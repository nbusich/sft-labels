# hf_id, category, config/split selection note
F = [
# General instruction
("tatsu-lab/alpaca","General instruction"),("databricks/databricks-dolly-15k","General instruction"),
("HuggingFaceH4/no_robots","General instruction"),("WizardLMTeam/WizardLM_evol_instruct_70k","General instruction"),
("allenai/tulu-3-sft-personas-instruction-following","General instruction"),("argilla/magpie-ultra-v0.1","General instruction"),
("vicgalle/alpaca-gpt4","General instruction"),("HuggingFaceH4/instruction-dataset","General instruction"),
# Code
("sahil2801/CodeAlpaca-20k","Code"),("iamtarun/python_code_instructions_18k_alpaca","Code"),("ise-uiuc/Magicoder-OSS-Instruct-75K","Code"),
("bigcode/self-oss-instruct-sc2-exec-filter-50k","Code"),("allenai/tulu-3-sft-personas-code","Code"),("google-research-datasets/mbpp","Code"),
("newfacade/LeetCodeDataset","Code"),("m-a-p/Code-Feedback","Code"),
# Math
("openai/gsm8k","Math"),("EleutherAI/hendrycks_math","Math"),("AI-MO/NuminaMath-TIR","Math"),("allenai/tulu-3-sft-personas-math-grade","Math"),
("allenai/tulu-3-sft-personas-algebra","Math"),("GAIR/LIMO","Math"),("simplescaling/s1K","Math"),("camel-ai/math","Math"),("deepmind/aqua_rat","Math"),
# STEM & reasoning
("garage-bAInd/Open-Platypus","STEM & reasoning"),("camel-ai/physics","STEM & reasoning"),("camel-ai/chemistry","STEM & reasoning"),
("camel-ai/biology","STEM & reasoning"),("allenai/sciq","STEM & reasoning"),("bespokelabs/Bespoke-Stratos-17k","STEM & reasoning"),
("NovaSky-AI/Sky-T1_data_17k","STEM & reasoning"),("allenai/SciRIFF-train-mix","STEM & reasoning"),("allenai/ai2_arc","STEM & reasoning"),
("tau/commonsense_qa","STEM & reasoning"),("allenai/openbookqa","STEM & reasoning"),("allenai/qasc","STEM & reasoning"),
# Multilingual
("CohereLabs/aya_dataset","Multilingual"),("OpenAssistant/oasst1","Multilingual"),("kunishou/databricks-dolly-15k-ja","Multilingual"),
("argilla/databricks-dolly-15k-curated-multilingual","Multilingual"),
# NLP tasks & long-form
("akoksal/LongForm","NLP tasks & long-form"),("mrm8488/unnatural-instructions-core","NLP tasks & long-form"),("HuggingFaceH4/self_instruct","NLP tasks & long-form"),
("THUDM/LongWriter-6k","NLP tasks & long-form"),("THUDM/LongAlign-10k","NLP tasks & long-form"),("Anthropic/persuasion","NLP tasks & long-form"),
# Summarization & QA/RAG
("knkarthick/dialogsum","Summarization & QA/RAG"),("knkarthick/samsum","Summarization & QA/RAG"),("FiscalNote/billsum","Summarization & QA/RAG"),
("neural-bridge/rag-dataset-12000","Summarization & QA/RAG"),("glaiveai/RAG-v1","Summarization & QA/RAG"),("rajpurkar/squad","Summarization & QA/RAG"),
("THUDM/webglm-qa","Summarization & QA/RAG"),
# Safety
("allenai/wildjailbreak","Safety"),("allenai/coconot","Safety"),("declare-lab/HarmfulQA","Safety"),("LibrAI/do-not-answer","Safety"),
("PKU-Alignment/BeaverTails","Safety"),("natolambert/xstest-v2-copy","Safety"),("LLM-LAT/harmful-dataset","Safety"),
("nvidia/Aegis-AI-Content-Safety-Dataset-2.0","Safety"),("Anthropic/hh-rlhf","Safety"),
# Tool use
("Salesforce/xlam-function-calling-60k","Tool use & agents"),("glaiveai/glaive-function-calling-v2","Tool use & agents"),
("NousResearch/hermes-function-calling-v1","Tool use & agents"),("Team-ACE/ToolACE","Tool use & agents"),("MadeAgents/xlam-irrelevance-7.5k","Tool use & agents"),
("nvidia/When2Call","Tool use & agents"),("Salesforce/APIGen-MT-5k","Tool use & agents"),("THUDM/AgentInstruct","Tool use & agents"),
("internlm/Agent-FLAN","Tool use & agents"),("AgentGym/AgentTraj-L","Tool use & agents"),
# Dialogue
("LDJnr/Capybara","Multi-turn dialogue"),("timdettmers/openassistant-guanaco","Multi-turn dialogue"),("nvidia/HelpSteer2","Multi-turn dialogue"),
("nvidia/HelpSteer","Multi-turn dialogue"),("HuggingFaceTB/everyday-conversations-llama3.1-2k","Multi-turn dialogue"),("allenai/prosocial-dialog","Multi-turn dialogue"),
("LDJnr/Pure-Dove","Multi-turn dialogue"),
# Domain
("medalpaca/medical_meadow_medical_flashcards","Domain (medical/finance/legal)"),("FreedomIntelligence/medical-o1-reasoning-SFT","Domain (medical/finance/legal)"),
("keivalya/MedQuad-MedicalQnADataset","Domain (medical/finance/legal)"),("gbharti/finance-alpaca","Domain (medical/finance/legal)"),
("medalpaca/medical_meadow_wikidoc","Domain (medical/finance/legal)"),("medalpaca/medical_meadow_wikidoc_patient_information","Domain (medical/finance/legal)"),
("FinGPT/fingpt-fiqa_qa","Domain (medical/finance/legal)"),("qiaojin/PubMedQA","Domain (medical/finance/legal)"),("nguha/legalbench","Domain (medical/finance/legal)"),
("lmsys/toxic-chat","Safety"),("nvidia/Daring-Anteater","Multi-turn dialogue"),("meta-math/MetaMathQA-40K","Math"),
("lavita/ChatDoctor-iCliniq","Domain (medical/finance/legal)"),("bertin-project/alpaca-spanish","Multilingual"),("CohereLabs/aya_evaluation_suite","Multilingual"),
("jondurbin/airoboros-3.2","NLP tasks & long-form"),("camel-ai/code","Code"),("camel-ai/ai_society","Multi-turn dialogue"),("deepmind/code_contests","Code"),
("ccdv/govreport-summarization","Summarization & QA/RAG"),
]
