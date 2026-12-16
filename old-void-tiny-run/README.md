# Void prior tiny-model run

These are the original `krummholz-sadl-2026-12-15` tiny-model files, kept only
for provenance. They are **not** evidence for SADL.

The prior run used a hand-written VICReg-style demand and a hand-written
supply term. It did not use Sun et al.'s official `SIGReg` and
`CanonicalCapacityMatching` implementation. The clean official rerun is in
`../stage-1-tiny/`; its report is `../stage-1-tiny/RESULTS.md`.

The old reported result was 10.85% gain (10/10 seeds) for scratch and 10.44%
for continuation. The clean official rerun found 2.33% (7/10, p = 0.0273) for
scratch and 0.70% (7/10, p = 0.119) for continuation. The old result was not
reproduced and is treated as void.

These files were not modified. The large E5/TI-JEPA candidate archives under
the original folder are not part of the clean SADL replication and are not
duplicated here; the TI-JEPA CartPole checkpoint used for Stage 2 is archived
under `../stage-2-trained/checkpoint/`.
