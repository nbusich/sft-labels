# Resuming the labeling job

State lives in this repo: `labels/raw/` (labels keyed by response hash), `progress/status.json`, `data/manifest/`.
Response texts are NOT committed; they are re-extracted deterministically from Hugging Face into `/home/user/work`.

To resume after the container was reclaimed or the job stopped:
1. `git clone https://github.com/nbusich/sft-labels /home/user/sft-labels` (if missing)
2. Hugging Face access comes from the environment's saved huggingface.co credential (proxy-injected).
3. `bash scripts/resume.sh`  - restarts extraction (skips finished datasets) and the labeler (skips labeled hashes).
4. Watch `/home/user/work/label.log` and `progress/status.json`. The labeler commits+pushes every 10 min.
5. When a dataset is complete, run `python3 scripts/materialize.py` to write per-row label files to `labels/final/`.
