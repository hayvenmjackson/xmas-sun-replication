# Off-machine backups

Two public copies of this research folder are maintained:

- **GitHub**: <https://github.com/hayvenmjackson/xmas-sun-replication>
- **Hugging Face**: <https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication>

They are not byte-identical, for size reasons:

| Content | GitHub | Hugging Face |
|---|---|---|
| Reports, protocol, configs, scripts, metrics, eval JSONs, sidecars | yes | yes |
| Stage 1 tiny model checkpoints | yes (small, LFS) | yes |
| Stage 2 TI-JEPA and pilot checkpoints | no | yes |
| Stage 2b historical INTACT/LeWM checkpoints | no | yes (extracted INTACT weights + LeWM) |
| Stage 3 results, per-seed artifacts, toy grids, TI-JEPA exploratory results | yes | yes |
| Stage 3 arm weights (28 checkpoints) | no | no — sha256 only (`weights_sha256.txt`); raw weights were not copied off the ephemeral pods |
| Paper (English PDF, French DOCX, figure, stats, sources) | yes | yes (PDF and French DOCX; sources on GitHub) |
| Stage 4 four-task results, configs, logs, evals | yes | yes |
| Stage 4 four-task checkpoints (12 cells, 35 MB each) and 243 GiB data | no | no (on network volume `m7r6xwanzb`; weights pending a later public upload; see `MODELS.md`) |
| Raw `intact-goal-e1-single-seed42.tar.gz` (296 MB) | no | no — duplicate of the extracted INTACT weights; source: `INTACT-JEPA/INTACT` |
| Local `.git` metadata | n/a | no |

The raw INTACT tarball was left out of the Hugging Face upload after a slow
sequential LFS transfer; its extracted weights (`weights_epoch_1.pt`, 80 MB) are
present and SHA-256-verified against the tarball's Hugging Face LFS object.

Stage 3 artifacts (reports, per-seed eval JSONs/sidecars, training metrics,
contracts, logs, exported configs, toy grids, TI-JEPA exploratory JSONs, all 28
weight SHA-256 hashes) are included in both repos. The Stage 3 checkpoints
themselves were not copied off the ephemeral training pods; all pods were
deleted after their artifacts were collected. Re-training is reproducible from
the archived configs and seeds, with the caveat that raw weights are gone.

**Stage 4:** complete. The reports, 48 eval JSONs/sidecars, summary, logs and
weight hashes are in both repos (GitHub commit and HF dataset commit at
completion). The 300 GB high-performance volume `m7r6xwanzb` (CA-MTL-1,
~$42/month) still holds the 243 GiB four-task data, training runs and the 12
four-task checkpoint sets (35 MB each). Those weights are **not yet in the
public repos**; they are pending a later upload, and the volume is currently the
only copy, so preserve it. See `MODELS.md` for the full inventory. All
training/eval pods are stopped/terminated. The English paper is the author's
edited PDF; the French draft is the DOCX in `paper/`.

**Public release:** the GitHub repository and Hugging Face dataset were made
public on December 18, 2026. The website source repository remains private
under Krummholz's standing rule; the public pages were merged in PR #54
(`2323a1d`) but not redeployed.
