#!/usr/bin/env bash
# Wait for all 48 Stage 4 evaluation JSONs, write the summary to the volume,
# then stop this collector pod. StopAt/sleep are the backstop if evals fail.
set -uo pipefail
cd /workspace/stage4
while true; do
  n=$(ls evals/*.json 2>/dev/null | wc -l)
  if [ "$n" -ge 48 ] && ! pgrep -f 'run_missing_evals.sh' >/dev/null; then
    date -u
    echo "48 evals complete; writing summary"
    python scripts/analyze_stage4.py --root /workspace/stage4 \
      --output /workspace/stage4/stage4_summary.json \
      > logs/analyze_stage4.log 2>&1
    echo "analysis_rc=$?" | tee -a logs/analyze_stage4.log
    cp -f stage4_summary.json stage4_summary.latest.json 2>/dev/null || true
    date -u
    echo "stopping collector"
    kill -TERM 1 2>/dev/null || true
    pkill -9 -f '^sleep 3600' 2>/dev/null || true
    exit 0
  fi
  sleep 15
done
