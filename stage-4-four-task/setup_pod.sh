#!/usr/bin/env bash
# Run once per training pod. Installs the official SADL requirements into the
# container image (code and data are on /workspace/stage4).
set -euo pipefail
ROOT=/workspace/stage4
cd "$ROOT/sadl"
python -m pip install --quiet --no-cache-dir -r requirements.txt
echo "$(date -u) setup_pod done"
