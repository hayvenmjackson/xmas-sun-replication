#!/usr/bin/env bash
# Launch every missing Stage 4 evaluation (baseline cube/reacher + all SADL
# tasks) with bounded parallelism. Safe to rerun; completed JSONs are skipped.
set -uo pipefail
ROOT=/workspace/stage4
SCRIPT="$ROOT/scripts/eval_one.sh"
JOBS=/tmp/stage4_eval_jobs.txt
: > "$JOBS"
for MODEL in INTACT LEWM; do
  for SEED in 3072 3073 3074; do
    for ARM in BASE SADL; do
      for TASK in pusht cube reacher tworoom; do
        echo "$MODEL $SEED $ARM $TASK" >> "$JOBS"
      done
    done
  done
done
echo "queued $(wc -l < "$JOBS") jobs"
xargs -P 8 -n 4 bash "$SCRIPT" < "$JOBS"
echo "$(date -u) all missing evals finished"
