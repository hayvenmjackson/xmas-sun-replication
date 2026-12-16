#!/usr/bin/env python3
"""Run the Stage 3b toy regularization-weight grid locally on CPU."""
from __future__ import annotations

import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toy_sweep"
OUT.mkdir(parents=True, exist_ok=True)
SIGREG_WEIGHTS = (0.0025, 0.005, 0.01, 0.015, 0.03, 0.05, 0.075)
BRIDGE_WEIGHTS = (0.0025, 0.005, 0.01, 0.02, 0.05, 0.1)
SEEDS = "0,42,3072,101,223,509,719,1009,2027,4093"


def run_one(pair):
    sig, bridge = pair
    name = f"sig{sig:g}_bridge{bridge:g}"
    out = OUT / f"{name}.json"
    log = OUT / f"{name}.log"
    if out.exists():
        return name, "skip"
    started = time.time()
    env = dict(os.environ, SADL_THREADS="1")
    with log.open("w") as stream:
        code = subprocess.call(
            [sys.executable, str(HERE / "toy_sweep.py"),
             "--output-weight", str(sig), "--bridge-weight", str(bridge),
             "--seeds", SEEDS, "--output", str(out)],
            env=env, stdout=stream, stderr=subprocess.STDOUT,
        )
    return name, f"rc={code} {time.time()-started:.1f}s"


def main():
    pairs = [(s, b) for s in SIGREG_WEIGHTS for b in BRIDGE_WEIGHTS]
    print("configs", len(pairs), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for name, result in pool.map(run_one, pairs):
            print(name, result, flush=True)
    # Combine completed outputs.
    rows = []
    for path in sorted(OUT.glob("sig*_bridge*.json")):
        d = json.loads(path.read_text())
        rows.append({k: d[k] for k in (
            "output_weight", "bridge_weight", "mean_baseline_probe_mse",
            "mean_sadl_probe_mse", "mean_paired_gain", "relative_reduction",
            "n_seeds_improved", "paired_signflip_p")})
    (OUT / "grid_summary.json").write_text(json.dumps(rows, indent=2) + "\n")
    print("wrote", OUT / "grid_summary.json", len(rows), flush=True)


if __name__ == "__main__":
    main()
