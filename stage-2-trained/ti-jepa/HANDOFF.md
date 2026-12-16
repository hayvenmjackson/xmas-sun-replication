# TI-JEPA 交接

GitHub 上的这份是代码的正本。2026-10-09 导出时已经把 `/root/ti-jepa` 换成了相对路径。旧服务器上的目录还是绝对路径，文件时间也更早。不要把旧目录覆盖回这个仓库。

这次补进仓库、而旧的公开版本里没有的记录：

- `real_pusht/RESULTS.md`：PushT / Reacher / Cube / TwoRoom 的数字记录。论文和 `PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md` 引用的就是它
- `real_pusht/results/`：对应的 json 和少量图
- `paper/draft.md`、`notes/`、`PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md`、`iclr2027_ti_jepa/`

## 不在 git 里的东西

`.gitignore` 排除了 `checkpoints/`、`checkpoints_*/`、`cache/`、`*.npz`、`logs/`。

- 训练好的权重在 https://huggingface.co/TingheOliver/TI-JEPA-checkpoints 。README 里的训练命令会把新权重写到 `checkpoints/`，那个目录可以重建
- `data/*.npz` 第一次跑 `python -m ti_jepa.train` 会自己生成
- `real_pusht/cache` 约 14GB、`real_reacher/cache` 约 23GB，是从 HDF5 抽出来的缓存，不在仓库里。脚本默认可以重建

## 真实 benchmark

`real_pusht/` 和 `real_reacher/` 要官方 LeWM 权重和 HDF5。布局与 `OliverZ-dot/lewm-resolution-collapse` 的 `HANDOFF.md` 相同：

- 权重：`~/.stable_worldmodel/hf_{tworooms,pusht,reacher,cube}/`，来自 `quentinll/lewm-*`
- 数据：`~/.stable_worldmodel/datasets/` 下的 `pusht_expert_train.h5`、`tworoom.h5`、`dmc/reacher_random.h5`、`ogbench/cube_single_expert.h5`

`LEWM_REPO` 只在还需要官方 le-wm 源码里的 `pretrained.py` 时才用。本仓库自己的加载逻辑优先。缺这个变量时先看报错再补，不要假设它必须是 `/root/le-wm-main (1)/le-wm-main`。

## 环境

Python 3.11，`torch==2.6.0+cu124`。本仓库 `requirements.txt` 是直接依赖。和 complete-wm、resolution-collapse 一起装时，用 `OliverZ-dot/wm-lab` 里钉死的那份，避免 transformers 版本和 LeWM 权重对不上。

## 最小复现

```bash
python -m ti_jepa.train --model tijepa --steps 8000 --out checkpoints/tijepa.pt --seed 1
python -m ti_jepa.eval.probe_ladder --out results/probe_ladder.json
python -m ti_jepa.eval.kill_experiment --n_pairs 200 --horizon 15
```

InertiaBall 不需要 HDF5。PushT / Reacher 的官方规模实验才需要上面的权重和数据。
