# Xmas 2026 SADL Replication Experiment

Experiments testing SADL (Sun et al., [arXiv:2611.21596](https://arxiv.org/abs/2611.21596))
using the official [zju3dv/SADL](https://github.com/zju3dv/SADL) implementation.
Stages 1 and 2 ran on local CPU. Stages 2b (one A40) and 3 (seven A40s plus a
short TI-JEPA A40) ran on RunPod; all eight pods have been deleted and no Runpod
resources are active. Stage 3 is complete; no arXiv submission, website update,
or X post has been made.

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
on PushT. Stage 3 (below) later tested the from-scratch single-task question.

Final arm weights were not copied off the ephemeral pod; the pod was deleted.
Configs, logs, eval sidecars, metadata and SHA-256 hashes of the four arm
weights are preserved. See
[stage-2b-intact-lewm/PROTOCOL.md](stage-2b-intact-lewm/PROTOCOL.md) and
[stage-2b-intact-lewm/RESULTS.md](stage-2b-intact-lewm/RESULTS.md).

### Stage 3 — from-scratch single-task INTACT/LeWM, toy tuning, TI-JEPA (complete)

**3a (primary, n=7, one epoch, official SIGReg/SADL 0.015/0.01, single-task
PushT): no SADL gain.** Matched baseline/SADL, seeds 3072–3078, one A40 per
seed, 30 evaluation episodes per checkpoint:

| Model | Baseline | SADL | Difference | Exact McNemar |
|---|---:|---:|---:|---:|
| INTACT | 192/210 = 91.43% | 194/210 = 92.38% | +0.95 pp | p = 0.754 |
| LeWM | 181/210 = 86.19% | 177/210 = 84.29% | −1.90 pp | p = 0.644 |

The bridge was active every step and reduced the training capacity gap, but
planning did not improve; both single-task baselines were already strong. **The
published epoch-1 headline (INTACT 28–54 → 95%, LeWM 24–48 → 63–75%) is joint
four-task training, not single-task PushT.** Four-task data total ~260 GB and one
epoch is 22,782 steps, so 4T did not fit this overnight/100 GB-pod budget. The
headline 4T claim therefore remains untested; Stage 3a is a single-task null, not
a refutation of it.

**3b (toy tuning):** official anchor reproduced exactly (2.33%, p = 0.0273).
Best pre-specified grid cell 11.48% (output 0.0025/bridge 0.1, 10/10, p =
0.001953); post-hoc refinement best 12.27% (0.001/0.4, 10/10, p = 0.001953).
This is mostly a *relative* gain from weakening SIGReg: the absolute SADL probe
is still best at the official setting (0.220413 vs 0.222253). Multiple
comparisons apply. Continuation remains non-significant (p = 0.119).

**3c (exploratory from-scratch TI-JEPA, official SIGReg):** three seeds, 512
updates; mean `v_t` probe baseline 0.522744 vs SADL 0.528681 (SADL 1.14%
worse; 2/3 improved; p = 1.0). `q_t` worse, `h_t` better. Not a positive.

Details: [stage-3-fromscratch/RESULTS.md](stage-3-fromscratch/RESULTS.md),
[TOY_RESULTS.md](stage-3-fromscratch/TOY_RESULTS.md),
[TIJEPA_RESULTS.md](stage-3-fromscratch/TIJEPA_RESULTS.md).
Raw weights were not copied off the pods; all 28 SHA-256 hashes are in
[stage-3-fromscratch/weights_sha256.txt](stage-3-fromscratch/weights_sha256.txt).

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
- `stage-3-fromscratch/` — from-scratch 3a, toy 3b, TI-JEPA 3c.
  - `PROTOCOL.md`, `RESULTS.md`, `TOY_RESULTS.md`, `TIJEPA_RESULTS.md`
  - `stage3_summary.json`, `weights_sha256.txt`
  - `artifacts/s3072..s3078/` — per-seed eval JSONs, per-episode sidecars,
    training metrics, contracts, logs, exported configs
  - `toy_sweep/`, `toy_refine/` — 42-cell and 12-cell grids
  - `tijepa/`, `logs/`, `make_stage3_matrix.py`, `run_seed_cells.sh`,
    `eval_seed_cells.sh`, `toy_sweep.py`, `run_toy_sweep.py`,
    `run_toy_refine.py`, `tijepa_official_sigreg.py`
- `sadl-official/` — official SADL source at commit
  `dc19e23622091251d84ce31cf69b6f8c9e5c493c`
- `old-void-tiny-run/` — prior compromised tiny-run files, clearly void.
- `MANIFEST.json` (top level) — hashes of the main reports, code, results, and
  the Stage 2 checkpoint.
- `BACKUP.md` — what is mirrored to the private GitHub and Hugging Face repos,
  and which large files live where.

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
- Stage 3 pods: seven A40s (seeds 3072–3078, 100 GB disk, $0.59/hr each; ids
  `sktyhce1mc9r4b`, `q7v68shpevfx5w`, `69sokd241ilfti`, `uw755iisey3nd5`,
  `fn1t89v6u0kb66`, `xdk5boupmiu81i`, `4atjinm0a8fm8w`) plus TI-JEPA pod
  `s8hjq9n1vi9cgo`; all deleted. All 28 arm-weight SHA-256 hashes are in
  `stage-3-fromscratch/weights_sha256.txt`.
- Stage 3 one-GPU deviation: official single-task cells with `world_size=1`,
  `micro_batch=256`, `global_batch=256`; A40 used the official portable
  `sadl_fast` fallback (`sm80`, no FlashAttention-4). Global BN/SIGReg/CCM batch
  preserved.
- Stage 3 scope caveat: single-task PushT, not the README's joint four-task
  epoch-1 headline; 4T needs ~260 GB of datasets and 22,782 steps per cell.
- No arXiv submission, website update, or X post has been made.

## Immediate next step

Stage 3a is a single-task null, not a refutation of the four-task headline. The
next clean experiment for Sun et al.'s initial-training claim is the **joint
four-task** matched baseline/SADL cells (22,782 steps, n=3 published seeds) with
the four official datasets (~260 GB) on a network volume or multi-GPU node. If
the goal is SADL as an add-on, the remaining lever is a longer continuation
and/or a pre-collapse checkpoint with headroom. Do not mix either with the
single-task Stage 3a result, the Stage 1 toy, or the Stage 2b continuation.

For a write-up: report Stage 2b, Stage 3a, Stage 3b, and Stage 3c separately;
the defensible claim is that SADL did not help in the tested single-task/continuation
regimes and strongly helped the toy only when SIGReg was weakened, while the
four-task initial-training claim was not tested. The four-task data/storage
barrier should be stated explicitly.
