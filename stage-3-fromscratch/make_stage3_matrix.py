#!/usr/bin/env python3
"""Create single-GPU Stage 3 cells for the official SADL single-task training path.

Every cell keeps the official global batch (256 windows, 8 frames) and the exact
official SIGReg/SADL weights (0.015 / 0.01).  Baseline cells differ only in
sadl_weight=0.0.  World size 1 with micro_batch 256 keeps the same global batch
on one A40; the official 4-GPU cells remain untouched.
"""

import json
from pathlib import Path

ROOT = Path("/workspace/stage3")
MATRIX = ROOT / "sadl" / "src" / "matrix.json"
OUT = ROOT / "sadl" / "src" / "matrix_stage3.json"

SEEDS = (3072, 3073, 3074, 3075, 3076)
WANTED = {
    f"{model}_PUSHT_S{seed}"
    for model in ("INTACT", "LEWM")
    for seed in SEEDS
}


def main():
    cells = json.loads(MATRIX.read_text())
    out = {}
    for name in sorted(WANTED):
        c = dict(cells[name])
        sadl = dict(
            c,
            id=f"{name}_1G",
            world_size=1,
            micro_batch=256,
            global_batch=256,
            accumulation=1,
            workers=4,
            execution="sadl_fast",
            sadl_weight=0.01,
            epoch="largest_task_once_with_smaller_task_repeats",
            tasks=["pusht"],
        )
        base = dict(sadl, id=f"{name}_1G_BASE", sadl_weight=0.0)
        out[sadl["id"]] = sadl
        out[base["id"]] = base
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    (ROOT / "datasets.json").write_text(
        json.dumps(
            {
                "pusht": {
                    "train": str(ROOT / "data" / "pusht_expert_train.h5"),
                    "evaluation": str(ROOT / "data" / "pusht_expert_train.h5"),
                }
            },
            indent=2,
        )
        + "\n"
    )
    print("wrote", OUT, len(out), "cells")
    for name in sorted(out):
        c = out[name]
        print(name, c["world_size"], c["micro_batch"], c["sadl_weight"], c["sigreg_weight"])


if __name__ == "__main__":
    main()
