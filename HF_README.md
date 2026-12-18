---
license: mit
language:
  - en
  - fr
pretty_name: "Xmas 2026 SADL four-task replication"
tags:
  - sadl
  - jepa
  - lewm
  - intact
  - world-models
  - representation-collapse
  - replication
  - arxiv:2611.21596
task_categories:
  - reinforcement-learning
---

# Xmas 2026 SADL four-task replication

This is the Hugging Face mirror of <https://github.com/hayvenmjackson/xmas-sun-replication>, the public record of a from-scratch joint four-task replication of [SADL](https://arxiv.org/abs/2611.21596) (Sun et al., 2026) on LeWorldModel (LeWM) and INTACT.

The repository contains the draft paper, experiment protocols, code, per-episode evaluation artifacts, Stage 1 initializations and trained models, Stage 2 TI-JEPA models, Stage 2b historical checkpoint copies, and the Stage 4 reports and hashes. The Stage 4 four-task weights are not yet mirrored here; see "Models and weights" below.

## Headline

| Model | Baseline macro | SADL macro | Difference | Paired exact McNemar |
|---|---:|---:|---:|---:|
| INTACT | 92.50% | 93.33% | +0.83 pp | p = 0.728 |
| LeWM | 54.17% | 72.22% | **+18.06 pp** | **p = 1.21e-9** |

- Twelve cells: INTACT and LeWM, baseline and SADL, training seeds 3072-3074.
- One epoch of the released code: 22,782 optimizer updates at a global batch of 256.
- 48 task evaluations: 30 episodes per task (3 evaluation seeds x 10), INTACT Direct, LeWM CEM.
- All three LeWM seed differences are positive (+2.50, +30.83, +20.83 pp). With three seeds the seed-level sign-flip test reaches only p = 0.25; the episode-level exact McNemar p is not a seed-level test.
- INTACT is a ceiling result in the released-code configuration: its baseline is already 92.50%, not a refutation of SADL. The like-for-like published SIGReg baseline is 28.2%.
- Release versus paper: 256 vs 1,024 clips per joint batch, 22,782 vs 5,695 updates, SIGReg 0.015 vs 0.03, shared vs task-specific predictor and actor, two-layer vs six-block predictor. The fourfold update budget is the leading candidate for the strong INTACT baseline. The paper's reported configuration was not run.
- The toy sweep is a separate project and is not part of this replication. No four-task TI-JEPA model was run.

## Paper

- English draft: [`paper/SADL_FOUR_TASK_REPLICATION_DRAFT_EN.pdf`](paper/SADL_FOUR_TASK_REPLICATION_DRAFT_EN.pdf) (also `paper/SADL_FOUR_TASK_REPLICATION_DRAFT_EN.pdf`)
- French draft: [`paper/SADL_FOUR_TASK_REPLICATION_DRAFT_FR.docx`](paper/SADL_FOUR_TASK_REPLICATION_DRAFT_FR.docx)
- GitHub copies and the editable sources are in the [GitHub repository](https://github.com/hayvenmjackson/xmas-sun-replication/tree/main/paper).

The drafts are dated December 17, 2026, are not peer reviewed, and are not an arXiv submission. Author: Hayven Jackson, Krummholz AI. The English file is the author's edited PDF. Its abstract states the claim is supported directionally for LeWM and INTACT, while its body and the results say INTACT is a ceiling/null; the repository documentation treats INTACT as a ceiling result. The LeWM p-value in the abstract is 1.21e-9.

## Models and weights

The full inventory, including what is missing, is in [`MODELS.md`](MODELS.md) and on GitHub. Summary:

- **Stage 1 tiny visual JEPA**: ten untrained initializations (`stage-1-tiny/init/seed_*.f32`) and the trained baseline/SADL and continuation checkpoints (`stage-1-tiny/models/*.pt`), 10 paired seeds, 64 CPU updates.
- **Stage 2 TI-JEPA**: trained CartPole checkpoint and pilot baseline/SADL models, about 69 MB each.
- **Stage 2b**: historical INTACT E1 and LeWM PushT checkpoint copies, 84 MB and 72 MB.
- **Stage 3**: 28 arm checkpoints were not preserved; the eval JSONs, sidecars, configs and 28 SHA-256 hashes are here. Retraining is reproducible from the archived configs and seeds, but the raw weights are gone.
- **Stage 4**: twelve final four-task weights (35-36 MB each) are on the network volume `m7r6xwanzb` and are **not yet mirrored here**. Their hashes are in `stage-4-four-task/weights_sha256.txt`. They will be added in a later release. No untrained Stage 4 snapshot was saved; the training random initialization was not checkpointed.
- The 243 GiB of official four-task data are not redistributed here; use the [SADL Hugging Face release](https://huggingface.co/DavidSunok/SADL) and verify the hashes in `stage-4-four-task/datasets_sha256.txt`.

## Repository map

- `paper/` â€” English and French drafts, figures, build sources, statistics.
- `stage-1-tiny/` â€” tiny visual JEPA: protocol, results, initializations, trained weights, audit manifest.
- `stage-2-trained/` â€” TI-JEPA pilot: protocol, results, checkpoint, pilot weights.
- `stage-2b-intact-lewm/` â€” matched-continuation pilot from historical INTACT and LeWM checkpoints.
- `stage-3-fromscratch/` â€” single-task from-scratch study, toy sweep data, TI-JEPA exploratory probe, weight hashes.
- `stage-4-four-task/` â€” four-task protocol, results, summary, 48 evals and 144 sidecars, configs, weight hashes.
- `MODELS.md` â€” the model and weight inventory.
- `PUBLIC_LINKS.md` â€” copyable links and post text.
- `LICENSE`, `NOTICE.md`, `CITATION.cff` â€” license, third-party terms and citation metadata.

## License and citation

Original code and documentation are MIT licensed; third-party code, data and checkpoints retain their upstream licenses. See `LICENSE` and `NOTICE.md`. If you use this work, cite the draft paper and the SADL paper; machine-readable metadata is in `CITATION.cff`.

Paper: "When Does SADL Help? A Four-Task Replication on LeWM and INTACT" (Hayven Jackson, Krummholz AI, 2026, draft).

## Links

- GitHub: <https://github.com/hayvenmjackson/xmas-sun-replication>
- Hugging Face: <https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication>
- Results: <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/stage-4-four-task/RESULTS.md>
- Models: <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/MODELS.md>
- Website source was updated in the Krummholz website repository, but the public pages have not been redeployed at the time of this card.

