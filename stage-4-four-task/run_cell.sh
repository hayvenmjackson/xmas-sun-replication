#!/usr/bin/env bash
# One pod runs ONE four-task cell and evaluates its four task exports.
# Usage: bash run_cell.sh INTACT 3072 BASE|SADL
set -uo pipefail
MODEL=${1:?model}
SEED=${2:?seed}
ARM=${3:?arm}
ROOT=/workspace/stage4
cd "$ROOT/sadl"
mkdir -p "$ROOT/logs" "$ROOT/evals" "$ROOT/runs"
if [ "$MODEL" = "INTACT" ]; then PLANNER=direct; elif [ "$MODEL" = "LEWM" ]; then PLANNER=cem; else echo "bad model"; exit 2; fi
if [ "$ARM" = "BASE" ]; then CELL="${MODEL}_4T_S${SEED}_1G_BASE"; elif [ "$ARM" = "SADL" ]; then CELL="${MODEL}_4T_S${SEED}_1G"; else echo "bad arm"; exit 2; fi
echo "$(date -u) run_cell $MODEL $SEED $ARM cell=$CELL planner=$PLANNER"
if [ ! -f "$ROOT/runs/$CELL/COMPLETE.json" ]; then
  # A killed pre-checkpoint run leaves contract/progress but no last.ckpt and
  # cannot be resumed; remove it and start clean. A run with last.ckpt resumes.
  if [ -d "$ROOT/runs/$CELL" ] && [ ! -f "$ROOT/runs/$CELL/last.ckpt" ]; then
    echo "$(date -u) removing unstarted/incomplete run $CELL"
    rm -rf "$ROOT/runs/$CELL"
  fi
  RESUME=""
  if [ -f "$ROOT/runs/$CELL/last.ckpt" ]; then RESUME="--resume"; fi
  echo "$(date -u) start train $CELL resume=${RESUME:-no}"
  python -m torch.distributed.run --standalone --nproc_per_node=1 \
    src/train_mixed.py --matrix src/matrix_stage4.json --cell "$CELL" \
    --datasets "$ROOT/datasets.json" --output "$ROOT/runs/$CELL" $RESUME \
    > "$ROOT/logs/train_${CELL}.log" 2>&1
  rc=$?
  echo "$(date -u) train $CELL rc=$rc"
  if [ $rc -ne 0 ]; then echo "$(date -u) run_cell FAILED train $CELL"; exit $rc; fi
else
  echo "$(date -u) skip train $CELL"
fi
for TASK in pusht cube reacher tworoom; do
  OUT="$ROOT/evals/${CELL}_${TASK}.json"
  if [ -f "$OUT" ]; then echo "$(date -u) skip eval $CELL $TASK"; continue; fi
  echo "$(date -u) eval $CELL $TASK $PLANNER"
  python evaluate.py --checkpoint "$ROOT/runs/$CELL/exports/$TASK" \
    --task "$TASK" --data-dir "$ROOT/hf/datasets" --planner "$PLANNER" \
    --seeds 0 1 42 --episodes 10 --gpu 0 --output "$OUT" \
    > "$ROOT/logs/eval_${CELL}_${TASK}.log" 2>&1
  echo "$(date -u) eval $CELL $TASK rc=$?"
done
echo "$(date -u) run_cell done $MODEL $SEED $ARM"
