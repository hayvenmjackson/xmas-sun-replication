#!/usr/bin/env bash
# One training pod runs one model/seed pair: baseline arm then SADL arm, each
# 22,782-step four-task epoch, with four-task evaluation after each arm.
# Usage: bash run_seed.sh INTACT 3072   (or LEWM 3072)
set -uo pipefail
MODEL=${1:?model}
SEED=${2:?seed}
ROOT=/workspace/stage4
cd "$ROOT/sadl"
mkdir -p "$ROOT/logs" "$ROOT/evals" "$ROOT/runs"
TASKS=(pusht cube reacher tworoom)
if [ "$MODEL" = "INTACT" ]; then
  PLANNER=direct
elif [ "$MODEL" = "LEWM" ]; then
  PLANNER=cem
else
  echo "unknown model $MODEL"; exit 2
fi
echo "$(date -u) run_seed $MODEL $SEED planner=$PLANNER"

for ARM in BASE SADL; do
  if [ "$ARM" = "BASE" ]; then
    CELL="${MODEL}_4T_S${SEED}_1G_BASE"
  else
    CELL="${MODEL}_4T_S${SEED}_1G"
  fi
  if [ ! -f "$ROOT/runs/$CELL/COMPLETE.json" ]; then
    echo "$(date -u) start train $CELL"
    python -m torch.distributed.run --standalone --nproc_per_node=1 \
      src/train_mixed.py --matrix src/matrix_stage4.json --cell "$CELL" \
      --datasets "$ROOT/datasets.json" --output "$ROOT/runs/$CELL" \
      > "$ROOT/logs/train_${CELL}.log" 2>&1
    rc=$?
    echo "$(date -u) train $CELL rc=$rc"
    if [ $rc -ne 0 ]; then
      echo "$(date -u) run_seed FAILED train $MODEL $SEED $CELL"
      exit $rc
    fi
  else
    echo "$(date -u) skip train $CELL (COMPLETE exists)"
  fi
  for TASK in "${TASKS[@]}"; do
    OUT="$ROOT/evals/${CELL}_${TASK}.json"
    if [ -f "$OUT" ]; then
      echo "$(date -u) skip eval $CELL $TASK (exists)"
      continue
    fi
    echo "$(date -u) eval $CELL $TASK $PLANNER"
    python evaluate.py \
      --checkpoint "$ROOT/runs/$CELL/exports/$TASK" \
      --task "$TASK" --data-dir "$ROOT/hf/datasets" \
      --planner "$PLANNER" --seeds 0 1 42 --episodes 10 --gpu 0 \
      --output "$OUT" \
      > "$ROOT/logs/eval_${CELL}_${TASK}.log" 2>&1
    rc=$?
    echo "$(date -u) eval $CELL $TASK rc=$rc"
    if [ $rc -ne 0 ]; then
      echo "$(date -u) run_seed WARN eval failed $CELL $TASK"
    fi
  done
done
echo "$(date -u) run_seed done $MODEL $SEED"
