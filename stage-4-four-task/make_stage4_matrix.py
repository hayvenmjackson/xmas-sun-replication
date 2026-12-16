#!/usr/bin/env python3
"""Create single-GPU Stage 4 joint four-task cells for the official SADL path.

12 cells: INTACT/LEWM x baseline/SADL x seeds 3072-3074.  Every cell keeps the
official four-task global batch (256 windows, 8 frames), official SIGReg 0.015,
official SADL 0.01 (baseline 0.0), one epoch and 22,782 optimizer steps.
World size 1 with micro_batch 256 reproduces the global batch on one A40.
"""
import json
from pathlib import Path

ROOT = Path("/workspace/stage4")
MATRIX = ROOT / "sadl" / "src" / "matrix.json"
OUT = ROOT / "sadl" / "src" / "matrix_stage4.json"
SEEDS = (3072, 3073, 3074)
TASKS = ["pusht", "cube", "reacher", "tworoom"]


def main():
    cells = json.loads(MATRIX.read_text())
    out = {}
    for model in ("INTACT", "LEWM"):
        for seed in SEEDS:
            official = cells[f"{model}_4T_S{seed}"]
            sadl = dict(
                official,
                id=f"{model}_4T_S{seed}_1G",
                world_size=1,
                micro_batch=256,
                global_batch=256,
                accumulation=1,
                workers=4,
                execution="sadl_fast",
                sadl_weight=0.01,
                sigreg_weight=0.015,
                epoch="largest_task_once_with_smaller_task_repeats",
                tasks=list(TASKS),
            )
            base = dict(sadl, id=f"{model}_4T_S{seed}_1G_BASE", sadl_weight=0.0)
            out[sadl["id"]] = sadl
            out[base["id"]] = base
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", OUT, len(out), "cells")
    for name in sorted(out):
        c = out[name]
        print(name, "world", c["world_size"], "micro", c["micro_batch"],
              "sadl", c["sadl_weight"], "sigreg", c["sigreg_weight"],
              "tasks", ",".join(c["tasks"]))


if __name__ == "__main__":
    main()
