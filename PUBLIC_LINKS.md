# Public links

Copy-paste links for the X post and related posts. All links point to the public repositories as of December 18, 2026.

## Repositories and paper

- GitHub repository: <https://github.com/hayvenmjackson/xmas-sun-replication>
- Hugging Face dataset and model mirror: <https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication>
- Paper, English (author's edited PDF): <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/paper/SADL_FOUR_TASK_REPLICATION_DRAFT_EN.pdf>
- Paper, French (draft, DOCX): <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/paper/SADL_FOUR_TASK_REPLICATION_DRAFT_FR.docx>
- Paper, English on Hugging Face: <https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication/blob/main/paper/SADL_FOUR_TASK_REPLICATION_DRAFT_EN.pdf>
- Model and weight inventory: <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/MODELS.md>
- Results report: <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/stage-4-four-task/RESULTS.md>
- Protocol: <https://github.com/hayvenmjackson/xmas-sun-replication/blob/main/stage-4-four-task/PROTOCOL.md>

The SADL paper is <https://arxiv.org/abs/2611.21596>.

## Short post text

> We ran the joint four-task SADL headline from scratch: 12 cells (INTACT and LeWM, baseline and SADL, 3 seeds), 48 evaluations. LeWM went from 54.17% to 72.22% macro success (+18.06 pp; exact McNemar p = 1.21e-9 over 360 paired episodes; all 3 seeds positive). INTACT did not: 92.50% to 93.33% (+0.83 pp, p = 0.728), a ceiling result because its baseline was already high.
>
> Important: the released code differs from the paper's reported configuration (256 vs 1,024 clips per batch; 22,782 vs 5,695 updates; SIGReg 0.015 vs 0.03). We test the released configuration. With three seeds the seed-level sign-flip test reaches only p = 0.25, so the LeWM result is directional, not seed-level significant.
>
> Draft paper, protocol and artifacts: https://github.com/hayvenmjackson/xmas-sun-replication
> Models and data notes: https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication

## Shorter post text

> A from-scratch four-task replication of SADL, 12 cells and 3 seeds. LeWM: 54.17% -> 72.22% (+18.06 pp; episode-level exact McNemar p = 1.21e-9; all 3 seeds positive). INTACT: 92.50% -> 93.33% (+0.83 pp, p = 0.728), a ceiling result in the released-code configuration.
>
> The released code differs from the paper's reported settings on batch, steps and SIGReg weight; the paper's configuration is still untested. Seed-level test with 3 seeds: p = 0.25.
>
> Paper and artifacts: https://github.com/hayvenmjackson/xmas-sun-replication
> Models: https://huggingface.co/datasets/krummholz-ai/xmas-sun-replication

## Notes before posting

- The website's Investor "Training results" page and R&D page have the same result and caveats in English and French, merged in the website repository, but the public site has not been redeployed. Do not link the live pages as if they contain this update until they are deployed.
- Stage 4 four-task weights are not yet mirrored. Stage 1 initializations and trained models, Stage 2 TI-JEPA models and Stage 2b historical checkpoints are already in the public repos. Stage 3 single-task arm weights were not preserved. See `MODELS.md` for the exact inventory.
- The canonical English paper is the author's edited PDF. Its abstract still says the claim is supported directionally for LeWM and INTACT, while its body and the results say INTACT is a ceiling/null. The repository documentation treats INTACT as a ceiling result. If the X post says the INTACT claim was supported, it will conflict with the paper's own results section. The LeWM p-value is 1.21e-9 in the PDF abstract.

