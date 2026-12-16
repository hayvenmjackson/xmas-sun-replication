#!/usr/bin/env bash
# Run once on the downloader pod with the 300 GB Stage 4 network volume mounted
# at /workspace/stage4. Clones official SADL, downloads the four HDF5 datasets,
# and writes datasets.json.  Idempotent: existing files are skipped/reused.
set -euo pipefail
ROOT=/workspace/stage4
mkdir -p "$ROOT"/{hf,logs,runs,evals,scripts}
cd "$ROOT"

if [ ! -d "$ROOT/sadl/.git" ]; then
  git init -q "$ROOT/sadl"
  git -C "$ROOT/sadl" fetch --depth 1 https://github.com/zju3dv/SADL.git dc19e23622091251d84ce31cf69b6f8c9e5c493c
  git -C "$ROOT/sadl" checkout --detach FETCH_HEAD
fi

python -m pip install --quiet --no-cache-dir huggingface_hub hf_transfer || true
export HF_HUB_ENABLE_HF_TRANSFER=1

echo "$(date -u) downloading datasets"
python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download(
    "DavidSunok/SADL",
    repo_type="model",
    allow_patterns=["datasets/*.h5"],
    local_dir="/workspace/stage4/hf",
)
print("snapshot download finished")
PY

python "$ROOT/sadl/tools/prepare_datasets.py" \
  --root "$ROOT/hf/datasets" --output "$ROOT/datasets.json"

echo "$(date -u) recording sizes"
ls -lh "$ROOT/hf/datasets"
du -sh "$ROOT/hf/datasets"
echo "$(date -u) hashing (may take several minutes)"
sha256sum "$ROOT/hf/datasets"/*.h5 > "$ROOT/datasets_sha256.txt"
cat "$ROOT/datasets_sha256.txt"
echo "$(date -u) setup_volume done"
