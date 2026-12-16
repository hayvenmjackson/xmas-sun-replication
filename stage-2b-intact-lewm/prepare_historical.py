#!/usr/bin/env python3
"""Prepare Stage 2b historical checkpoints and evaluation folders on the pod."""

from __future__ import annotations

import collections
import json
import shutil
from pathlib import Path

import torch
from hydra import compose, initialize_config_dir
from omegaconf import OmegaConf

ROOT = Path("/workspace/stage2b")
SADL = ROOT / "sadl"
CONFIG_DIR = SADL / "src" / "model" / "config" / "train"
HF = ROOT / "hf_pretrained"
WORK = ROOT / "work"
EVAL = ROOT / "eval_checkpoints"
WORK.mkdir(parents=True, exist_ok=True)
EVAL.mkdir(parents=True, exist_ok=True)

E1 = HF / "intact_e1_seed42" / "checkpoints" / "intact_goal_pusht_s42_p77_v1" / "weights_epoch_1.pt"
LEWM = HF / "lewm-pusht-weights.pt"


def convert_lewm(state: dict) -> dict:
    out = collections.OrderedDict()
    for k, v in state.items():
        if k.startswith("encoder.encoder.layer."):
            rest = k[len("encoder.encoder.layer."):]
            parts = rest.split(".")
            n = parts[0]
            if parts[1:3] == ["attention", "attention"]:
                sub = {"query": "q_proj", "key": "k_proj", "value": "v_proj"}[parts[3]]
                out[f"encoder.layers.{n}.attention.{sub}.{parts[4]}"] = v
            elif parts[1:4] == ["attention", "output", "dense"]:
                out[f"encoder.layers.{n}.attention.o_proj.{parts[4]}"] = v
            elif parts[1:3] == ["intermediate", "dense"]:
                out[f"encoder.layers.{n}.mlp.fc1.{parts[3]}"] = v
            elif parts[1:3] == ["output", "dense"]:
                out[f"encoder.layers.{n}.mlp.fc2.{parts[3]}"] = v
            elif parts[1] in ("layernorm_before", "layernorm_after"):
                out[f"encoder.layers.{n}.{parts[1]}.{parts[2]}"] = v
            else:
                raise ValueError("unmapped encoder key: " + k)
        elif k.startswith("predictor.") and ".adaLN_modulation." in k:
            out[k.replace(".adaLN_modulation.", ".modulation.")] = v
        else:
            out[k] = v
    return out


def compose_model(config_name: str) -> dict:
    with initialize_config_dir(version_base=None, config_dir=str(CONFIG_DIR)):
        cfg = compose(config_name=config_name)
    return OmegaConf.to_container(cfg.model, resolve=True)


def write_eval_folder(name: str, weights, model_cfg: dict):
    folder = EVAL / name
    folder.mkdir(parents=True, exist_ok=True)
    torch.save(weights, folder / "weights_epoch_1.pt")
    OmegaConf.save(OmegaConf.create(model_cfg), folder / "config.yaml")
    # Not required by the evaluator, but part of the official checkpoint layout.
    (folder / "action_stats.json").write_text(
        json.dumps(
            {
                "mean": [-0.007812560536, 0.006860686],
                "std": [0.20846749, 0.20674867],
                "ddof": 1,
            },
            indent=2,
        )
        + "\n"
    )
    return folder


def main():
    e1 = torch.load(E1, map_location="cpu", weights_only=False)
    lewm_raw = torch.load(LEWM, map_location="cpu", weights_only=False)
    lewm = convert_lewm(lewm_raw)
    torch.save(e1, WORK / "old_intact_e1_pusht.pt")
    torch.save(lewm, WORK / "old_lewm_pusht_converted.pt")
    print("E1 keys", len(e1), "LeWM keys", len(lewm))
    write_eval_folder("intact_e1_old", e1, compose_model("stage2b_intact"))
    write_eval_folder("lewm_old", lewm, compose_model("stage2b_lewm"))
    print("prepared eval folders", sorted(p.name for p in EVAL.iterdir()))


if __name__ == "__main__":
    main()
