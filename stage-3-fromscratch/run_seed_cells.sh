#!/bin/bash
# Run the four from-scratch Stage 3 cells for one seed on one A40.
set -u
SEED="${1:?seed required}"
WAIT_CELL="${2:-}"
BASE=/workspace/stage3
cd "$BASE/sadl" || exit 1
export CUDA_VISIBLE_DEVICES=0
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=4
export INTACT_HDF5_STRIDED_READ=1
export INTACT_SKIP_UNUSED_PATCH_MEAN=1
export PYTHONPATH="$BASE/sadl/src:$BASE/sadl/src/model"
export TORCHINDUCTOR_CACHE_DIR="$BASE/.cache/inductor"
export TRITON_CACHE_DIR="$BASE/.cache/triton"
export MPLCONFIGDIR="$BASE/.cache/mpl"

if [ -n "$WAIT_CELL" ]; then
  echo "$(date -u) waiting for $WAIT_CELL" >> "$BASE/logs/runner_s${SEED}.log"
  while [ ! -f "$BASE/runs/$WAIT_CELL/COMPLETE.json" ]; do sleep 20; done
fi

for cell in "INTACT_PUSHT_S${SEED}_1G_BASE" "INTACT_PUSHT_S${SEED}_1G" "LEWM_PUSHT_S${SEED}_1G_BASE" "LEWM_PUSHT_S${SEED}_1G"; do
  out="$BASE/runs/$cell"
  if [ -f "$out/COMPLETE.json" ]; then
    echo "$(date -u) skip complete $cell" >> "$BASE/logs/runner_s${SEED}.log"
    continue
  fi
  extra=""
  if [ -f "$out/last.ckpt" ]; then
    extra="--resume"
  elif [ -f "$out/contract.json" ]; then
    extra="--restart-unstarted"
  fi
  echo "$(date -u) start $cell $extra" >> "$BASE/logs/runner_s${SEED}.log"
  python -m torch.distributed.run --standalone --nproc_per_node=1 src/train_mixed.py \
    --matrix src/matrix_stage3.json --cell "$cell" \
    --datasets "$BASE/datasets.json" --output "$out" $extra \
    > "$BASE/logs/train_${cell}.log" 2>&1
  rc=$?
  echo "$(date -u) end $cell rc=$rc" >> "$BASE/logs/runner_s${SEED}.log"
  if [ "$rc" -ne 0 ]; then
    break
  fi
done
echo "$(date -u) runner done seed $SEED" >> "$BASE/logs/runner_s${SEED}.log"
