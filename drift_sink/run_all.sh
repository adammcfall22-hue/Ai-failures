#!/usr/bin/env bash
# Full real run against the local model in /workspace/local-llm/endpoint.json. Outputs -> results/ (dryrun/ untouched).
set -euo pipefail
cd /workspace/drift-sink-test
export DS_BACKEND=local DS_WORKERS=1 DS_REPS=1
python3 select_model.py
python3 run_conditions.py
python3 blind.py
python3 evaluate_blinded.py
python3 unblind_and_analyze.py
