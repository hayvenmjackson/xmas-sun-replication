#!/bin/bash
# Wait for the four training cells of one seed, then evaluate each on PushT.
set -u
SEED="${1:?seed}"
BASE=/workspace/stage3
cd "$BASE/sadl" || exit 1
while ! grep -q "runner done $SEED" "$BASE/logs/runner_s${SEED}.log" 2>/dev/null; do sleep 30; done
mkdir -p "$BASE/evals"
for cell in "INTACT_PUSHT_S${SEED}_1G_BASE" "INTACT_PUSHT_S${SEED}_1G" "LEWM_PUSHT_S${SEED}_1G_BASE" "LEWM_PUSHT_S${SEED}_1G"; do
  case "$cell" in
    INTACT*) planner=direct ;;
    LEWM*) planner=cem ;;
  esac
  echo "$(date -u) eval $cell $planner" >> "$BASE/logs/eval_s${SEED}.log"
  python evaluate.py --checkpoint "$BASE/runs/$cell/exports/pusht" --task pusht \
    --data-dir "$BASE/data" --planner "$planner" --seeds 0 1 42 --episodes 10 \
    --gpu 0 --output "$BASE/evals/${cell}.json" \
    > "$BASE/logs/eval_${cell}.log" 2>&1
  echo "$(date -u) eval_rc=$? $cell" >> "$BASE/logs/eval_s${SEED}.log"
done
echo "$(date -u) eval done $SEED" >> "$BASE/logs/eval_s${SEED}.log"
