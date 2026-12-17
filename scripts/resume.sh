#!/bin/bash
# Idempotent: (re)start extraction and labeling if not already running. Safe to run anytime.
set -u
cd "$(dirname "$0")/.."
python3 -c "import datasets, pyarrow" 2>/dev/null || pip install -q huggingface_hub datasets pyarrow
mkdir -p /home/user/work
git pull -q --rebase origin main || true
if ! pgrep -f "scripts/extract.py" >/dev/null; then
  nohup python3 scripts/extract.py >> /home/user/work/extract.log 2>&1 &
  echo "started extraction"
fi
if ! pgrep -f "labeler/run.py" >/dev/null; then
  nohup python3 labeler/run.py --workers ${WORKERS:-24} >> /home/user/work/label.log 2>&1 &
  echo "started labeler"
fi
sleep 5; pgrep -af "extract.py|run.py" | grep -v pgrep
