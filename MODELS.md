# Models and weights

This file records what exists, where it lives, and what is missing. It is written for someone who wants to inspect, evaluate or retrain the models, not just read the paper.

The public release is split across two repositories because of size:

- **GitHub**: <https://github.com/hayvenmjackson/xmas-sun-replication> â€” code, protocols, reports, paper, eval artifacts, Stage 1 weights, and this documentation.
- **Hugging Face dataset**: <https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication> â€” all mirrored artifacts plus the larger Stage 2 and Stage 2b weights.

The four-task data are the official SADL HDF5 files. They are not redistributed here; see the [SADL repository](https://github.com/zju3dv/SADL) and the [SADL Hugging Face release](https://huggingface.co/DavidSunok/SADL). Their SHA-256 values are in `stage-4-four-task/datasets_sha256.txt`.

## Untrained initializations

Only Stage 1 saved the untrained initial weights as standalone files.

| Stage | Untrained artifact | Count | Location |
|---|---|---:|---|
| Stage 1 tiny visual JEPA | `stage-1-tiny/init/seed_*.f32` | 10 | GitHub and Hugging Face |
| Stage 2 TI-JEPA | none saved | â€” | Trained checkpoint only |
| Stage 2b historical models | none; these are external trained checkpoints | â€” | Hugging Face copies of the upstream weights |
| Stage 3 from-scratch arms | none saved | â€” | Not available |
| Stage 4 four-task cells | none saved | â€” | Random initializations were not checkpointed; only final weights and `last.ckpt` exist on the volume |

The Stage 1 initializations are raw `float32` arrays of the 31,688-parameter model. `stage-1-tiny/init/manifest.json` records their shape, dtype, seeds and hashes. They are the initialization used before the 64 CPU updates, not the trained checkpoints.

## Trained models

| Stage | Model | Files | Size each | Where |
|---|---|---|---:|---|
| Stage 1 tiny visual JEPA | baseline and SADL, 10 seeds, initial training | `stage-1-tiny/models/seed_*_{baseline,sadl}.pt` | 135 KB | GitHub LFS and Hugging Face |
| Stage 1 tiny visual JEPA | baseline and SADL, 10 seeds, matched continuation | `stage-1-tiny/models/continuation_seed_*_{baseline,sadl}.pt` | 135 KB | GitHub LFS and Hugging Face |
| Stage 2 TI-JEPA | trained non-SADL CartPole checkpoint | `stage-2-trained/checkpoint/ti-jepa-vit-tiny-cartpole.pt` | 69 MB | Hugging Face |
| Stage 2 TI-JEPA | pilot baseline and pilot SADL | `stage-2-trained/models/pilot_{baseline,sadl}.pt` | 69 MB | Hugging Face |
| Stage 2b INTACT | historical INTACT E1 seed 42 weights | `stage-2b-intact-lewm/hf_pretrained/.../weights_epoch_1.pt` | 84 MB | Hugging Face |
| Stage 2b LeWM | historical LeWM PushT weights | `stage-2b-intact-lewm/hf_pretrained/lewm-pusht-weights.pt` | 72 MB | Hugging Face |
| Stage 3 single-task | 28 arm checkpoints | not preserved | 0 | SHA-256 hashes only; see `stage-3-fromscratch/weights_sha256.txt` |
| Stage 4 four-task | 12 final shared models | not yet mirrored | 36 MB | Volume `m7r6xwanzb`; hashes in `stage-4-four-task/weights_sha256.txt` |

### Stage 1

The Stage 1 repository calls these "initializations" and "models". The trained `seed_*`, `continuation_*`, baseline and SADL files are all present in GitHub LFS and in the Hugging Face mirror. The Stage 1 run was a 31,688-parameter visual JEPA on CPU, 10 paired seeds, 64 updates; it is not a SADL LeWM/INTACT cell. See `stage-1-tiny/RESULTS.md`.

### Stage 2 and Stage 2b

The Stage 2 TI-JEPA checkpoint and the two pilot models are in the Hugging Face dataset. The historical INTACT and LeWM weights in Stage 2b are copies of the upstream public checkpoints; their provenance and hashes are in `stage-2b-intact-lewm/`. The four matched-continuation arm weights from Stage 2b were not copied off the ephemeral pod.

### Stage 3

The 28 from-scratch arm checkpoints were not copied off the ephemeral training pods. The repository has the per-seed eval JSONs, sidecars, metrics, contracts, logs, exported configs, toy grids and all 28 SHA-256 hashes (`stage-3-fromscratch/weights_sha256.txt`). Retraining is possible from the archived configs and seeds, but the raw weights are gone.

### Stage 4

The twelve final four-task models are 35-36 MB each and are on the network volume `m7r6xwanzb` in `/workspace/stage4/runs/<cell>/shared_weights_epoch_1.pt`. Their SHA-256 values are in `stage-4-four-task/weights_sha256.txt`; the 12 cells and their configs are in `stage-4-four-task/configs/`. The final models are not yet mirrored to Hugging Face or GitHub. This is a deliberate staging decision: the first upload attempt was slow, so the weights will be added in a later release. The `last.ckpt` files (about 104 MB per cell, training state) and the 243 GiB of data remain on the volume as well.

No untrained Stage 4 snapshot exists. Training started from the released code's random initialization for each seed; the initial state was not checkpointed. The final weights are the trained models. The Stage 4 per-task exports are configs, not separate weight files: `exports/<task>/weights_epoch_1.pt` was a symlink to the shared weight. The configs are in `stage-4-four-task/configs/`.

To evaluate a Stage 4 cell after the weights are available, use the official `evaluate.py` with the matching `exports/<task>` configs and a `weights_epoch_1.pt` symlink or copy in that directory. The original run used `MUJOCO_GL=osmesa` for Cube and Reacher because EGL hung on the original image.

## Checksums and provenance

- Stage 4 weights: `stage-4-four-task/weights_sha256.txt` (12 entries).
- Stage 3 weights: `stage-3-fromscratch/weights_sha256.txt` (28 entries; hashes of files that are no longer present).
- Stage 1 and Stage 2: per-folder manifests and the hashes in `stage-1-tiny/MANIFEST.json`, `stage-2-trained/`, and `stage-2b-intact-lewm/`.
- Baseline and SADL arms differ only in the bridge weight. All 12 Stage 4 cells use the released-code defaults described in the paper and in `stage-4-four-task/PROTOCOL.md`. The paper's reported configuration (1,024 clips, 5,695 updates, SIGReg 0.03, task-specific modules) was not run; see `stage-4-four-task/RESULTS.md`.

## License

Original code and documentation in this repository are released under the MIT License; see `LICENSE`. Third-party code, data and checkpoints retain their upstream licenses; see `NOTICE.md`. No warranty is provided.

