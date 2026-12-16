# Xmas 2026 SADL Replication Experiment

Local CPU experiments testing SADL (Sun et al., [arXiv:2611.21596](https://arxiv.org/abs/2611.21596))
using the official [zju3dv/SADL](https://github.com/zju3dv/SADL) implementation.
Stage 2b used one A40 RunPod GPU for the historical-checkpoint replication; that
pod has been deleted. No Runpod resources are active; Stages 1 and 2 ran on
local CPU.

## Status at a glance

### Stage 1 — tiny visual JEPA, clean official-SADL rerun

The previous `krummholz-sadl-2026-12-15` tiny-model result is void: it used a
hand-written VICReg-style demand and custom supply term, not Sun et al.'s
`SIGReg` + `CanonicalCapacityMatching`. The old files are kept in
`old-void-tiny-run/` only as provenance and are not evidence.

Clean run: 31,688-parameter visual JEPA, 10 paired seeds, 64 CPU updates.
Official SADL (SIGReg 0.015, bridge 0.01) improved the held-out frozen probe by
**2.33%** (7/10 seeds, exact paired sign-flip p = 0.0273). The old 10.85% /
10-of-10 claim did not reproduce. Post-hoc continuation: 0.70% (7/10 seeds,
p = 0.119), also not the old 10.44%. See [stage-1-tiny/RESULTS.md](stage-1-tiny/RESULTS.md).

### Stage 2 — trained, non-SADL TI-JEPA checkpoint (pilot complete; primary negative)

Pilot only: TI-JEPA ViT-Tiny CartPole checkpoint (5000 steps, SHA-256 matches
Hugging Face LFS, non-SADL), one paired continuation of 32 updates.

- Pre-specified primary (held-out velocity probe from `v_t`): **negative**.
  Before 0.080812; baseline after 0.086409; SADL after 0.108567
  (SADL 25.6% worse than baseline).
- The official SADL bridge was active on all 32 steps and changed the encoder:
  `h_t` velocity probe improved 5.7% vs baseline, `q_t` improved 5.4%, and
  encoder energy rose sharply, but the motion branch and latent prediction
  degraded.
- This is n=1, 32 updates, a linear probe, and native TI-JEPA SIGReg as the
  demand term—not the paper's full LeWM/INTACT training setup. No population
  claim, no p-value, no publication.

See [stage-2-trained/PROTOCOL.md](stage-2-trained/PROTOCOL.md) and
[stage-2-trained/RESULTS.md](stage-2-trained/RESULTS.md).

### Stage 2b — historical INTACT E1 / LeWM, matched continuation (pilot complete; negative add-on)

The user selected the old, non-SADL Hugging Face releases (`IMPACT` interpreted
as `INTACT`): INTACT E1 seed 42 and LeWM March 2026, both hash-verified and
loaded strictly into the current official SADL model classes. On one A40:
128 matched continuation steps per arm (global batch 256 as 2 x 128), official
single-task SIGReg endpoint weight 0.03 and SADL bridge 0.01.

PushT planning, seeds 0/1/42 x 10 episodes (30 per checkpoint):

| Model | Old | Baseline continuation | SADL continuation |
|---|---:|---:|---:|
| INTACT E1 | 90.00% | 83.33% | 80.00% |
| LeWM March 2026 | 83.33% | 86.67% | 73.33% |

SADL was numerically below the matched baseline for both models (-3.33 pp
INTACT, -13.33 pp LeWM; paired exact McNemar p = 1.0 and 0.125). The official
bridge was active on every step; INTACT joint health 0.938, LeWM 0.966. This is
an add-on test from already-strong checkpoints, not a from-scratch replication
of Sun et al.'s initial-training claim; the old checkpoints have little headroom
on PushT. No Stage 3 work has started.

Final arm weights were not copied off the ephemeral pod; the pod was deleted.
Configs, logs, eval sidecars, metadata and SHA-256 hashes of the four arm
weights are preserved. See
[stage-2b-intact-lewm/PROTOCOL.md](stage-2b-intact-lewm/PROTOCOL.md) and
[stage-2b-intact-lewm/RESULTS.md](stage-2b-intact-lewm/RESULTS.md).

## Directory map

- `stage-1-tiny/` — clean tiny-model rerun: protocol, report, scripts, raw JSON,
  checkpoints, initializations, audit manifest.
  - `PROTOCOL.md`, `RESULTS.md`
  - `run_official_sadl.py`, `run_official_sadl_continuation.py`
  - `results_official_sadl.json`, `results_official_sadl_continuation.json`
  - `MANIFEST.json` (SHA-256 hashes of official code, init, data, code, results)
- `stage-2-trained/` — TI-JEPA trained-checkpoint pilot.
  - `PROTOCOL.md`, `RESULTS.md`
  - `preflight_results.json` (native parity + bridge diagnostics)
  - `pilot_results.json` / `pilot_results.md`
  - `run_tijepa_sadl_pilot.py`, `stage2_common.py`
  - `checkpoint/ti-jepa-vit-tiny-cartpole.pt` (69,265,092 bytes, SHA-256
    `62717a29698f588d7d10013f95b96a3f80ec5df68043d64d2a793eaeed377392`)
  - `ti-jepa/` — TI-JEPA source at commit `147db381a6d46897fb82ba50d641c96f6c9ff4af`
  - `models/` — final pilot weights
- `stage-2b-intact-lewm/` — historical INTACT E1 + LeWM matched-continuation
  replication.
  - `PROTOCOL.md`, `RESULTS.md`
  - `stage2b_summary.json`, `stage2b_artifacts.tar.gz`, `artifacts/`
    (evaluation JSONs, per-episode sidecars, training metadata, logs, configs,
    patch, weight hashes)
  - `config/`, `patches/`, `prepare_historical.py`, `hf_pretrained/` (old
    checkpoints, hash-verified)
- `sadl-official/` — official SADL source at commit
  `dc19e23622091251d84ce31cf69b6f8c9e5c493c`
- `old-void-tiny-run/` — prior compromised tiny-run files, clearly void.
- `MANIFEST.json` (top level) — hashes of the main reports, code, results, and
  the Stage 2 checkpoint.

## Provenance and integrity

- Official SADL commit: `dc19e23622091251d84ce31cf69b6f8c9e5c493c`.
- Stage 1 official components imported directly: `module.py::SIGReg` and
  `collapse_study/regularizers.py::CanonicalCapacityMatching`.
- Stage 2 checkpoint: `TingheOliver/TI-JEPA-checkpoints` →
  `official_scale/cartpole_tijepa.pt`; local SHA-256 equals the Hugging Face LFS
  SHA-256.
- The TI-JEPA checkpoint args contain no SADL parameter, and the TI-JEPA release
  has no SADL training code; it is treated as an untreated non-SADL checkpoint.
- Stage 1 init hashes are recorded in `stage-1-tiny/init/manifest.json` and
  checked before every arm.
- Stage 2b historical checkpoints:
  - INTACT `intact-goal-e1-single-seed42.tar.gz`, SHA-256
    `b5535232e79e7672832dc824c4b19111c18f4fd43f692f3db49aff0fb562343c`.
  - LeWM `quentinll/lewm-pusht/weights.pt`, SHA-256
    `48938400ae3464c9680731287f583a9cb516f55a8ec64ea13a91be47fb15b607`.
  - Both load strictly into the current SADL classes after a pure key rename of
    the March-2026 LeWM ViT/predictor; neither contains SADL parameters.
- Stage 2b pod: RunPod `5ypezlyfkvvr5t`, A40 48 GB, CA-MTL-1, 100 GB disk,
  $0.59/hr, deleted after the run. Trained arm weights were not copied off the
  pod; their SHA-256 hashes and full configs/logs are archived.
- No arXiv submission, website update, or X post has been made.

## Immediate next step

Stages 2 and 2b are both negative on their pre-specified outcomes. Stage 2b is a
negative add-on result from strong historical checkpoints, not a refutation of
Sun et al.'s from-scratch initial-training claim. Stage 3 has not been started.

If the goal is to replicate the initial-training claim, the next clean experiment
is a **from-scratch** matched baseline/SADL run on the historical INTACT/LeWM
model families (not a continuation from trained checkpoints). If the goal is
SADL as an add-on, the next clean test is a longer continuation and/or a
pre-collapse checkpoint with headroom. Do not mix either with the Stage 1 or
Stage 2b results.
