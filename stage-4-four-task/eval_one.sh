#!/usr/bin/env bash
# Evaluate one Stage 4 cell/task. Args: MODEL SEED ARM TASK.
set -uo pipefail
MODEL=${1:?}; SEED=${2:?}; ARM=${3:?}; TASK=${4:?}
ROOT=/workspace/stage4
cd "$ROOT/sadl"
if [ "$ARM" = "BASE" ]; then CELL="${MODEL}_4T_S${SEED}_1G_BASE"; else CELL="${MODEL}_4T_S${SEED}_1G"; fi
if [ "$MODEL" = "INTACT" ]; then PLANNER=direct; else PLANNER=cem; fi
OUT="$ROOT/evals/${CELL}_${TASK}.json"
if [ -f "$OUT" ]; then echo "SKIP $CELL $TASK"; exit 0; fi
rm -rf "$ROOT/evals/${CELL}_${TASK}_seed0" "$ROOT/evals/${CELL}_${TASK}_seed1" "$ROOT/evals/${CELL}_${TASK}_seed42"
echo "$(date -u) START $CELL $TASK $PLANNER"
python evaluate.py --checkpoint "$ROOT/runs/$CELL/exports/$TASK" \
  --task "$TASK" --data-dir "$ROOT/hf/datasets" --planner "$PLANNER" \
  --seeds 0 1 42 --episodes 10 --gpu 0 --output "$OUT" \
  > "$ROOT/logs/eval_${CELL}_${TASK}.log" 2>&1
rc=$?
echo "$(date -u) DONE $CELL $TASK rc=$rc"
exit $rc
