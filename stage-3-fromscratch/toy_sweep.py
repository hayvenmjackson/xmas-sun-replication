#!/usr/bin/env python3
"""Stage 3b: tune SIGReg / SADL weights on the Stage 1 tiny visual JEPA.

Reuses the exact Stage 1 data, inits, model, probe and paired seed layout.  The
only change is that the SIGReg output weight and SADL bridge weight are swept.
All arms remain from-scratch (64 CPU updates); the frozen ridge probe is the
outcome.  The official setting is output_weight=0.015, bridge_weight=0.01.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import platform
import sys
import time
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
STAGE1 = HERE.parent / "stage-1-tiny"
sys.path.insert(0, str(STAGE1))
import run_official_sadl as s1  # noqa: E402
from collapse_study import CanonicalCapacityMatching  # noqa: E402
from module import SIGReg  # noqa: E402


def make_regularizer(output_weight: float, bridge_weight: float):
    return CanonicalCapacityMatching(
        SIGReg(**s1.SIGREG_KW),
        output_weight=output_weight,
        bridge_weight=bridge_weight,
        ridge=1e-3,
        snr=9.0,
        mode="reference_excitation_free_energy",
        demand_alpha=0.5,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output-weight", type=float, required=True)
    ap.add_argument("--bridge-weight", type=float, required=True)
    ap.add_argument("--seeds", default=",".join(map(str, s1.SEEDS)))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    seeds = tuple(int(v) for v in args.seeds.split(",") if v.strip())
    if len(set(seeds)) != len(seeds) or any(s not in s1.SEEDS for s in seeds):
        raise SystemExit("seeds must be a subset of the pre-specified seeds")
    if args.output.exists():
        raise SystemExit(f"output already exists: {args.output}")

    torch.set_num_threads(int(os.environ.get("SADL_THREADS", "1")))
    torch.use_deterministic_algorithms(True)
    init_dir = STAGE1 / "init"
    manifest = json.loads((init_dir / "manifest.json").read_text(encoding="utf-8"))
    probe = s1.synthetic_data(910731, 512)
    test = s1.synthetic_data(812017, 512)
    rows = []
    for seed in seeds:
        train = s1.synthetic_data(501003, 2048)
        indices = torch.randperm(
            len(train[0]), generator=torch.Generator().manual_seed(seed + 50)
        )
        seed_rows = []
        for arm, bridge in (("baseline", 0.0), ("sadl", args.bridge_weight)):
            started = time.perf_counter()
            model = s1.JEPA()
            s1.load_init(model, init_dir, manifest, seed)
            reg = make_regularizer(args.output_weight, bridge)
            opt = torch.optim.AdamW(model.parameters(), lr=5e-4, weight_decay=1e-3)
            before = s1.evaluate(model, probe, test)
            torch.manual_seed(seed * 100_003 + 17)
            model.train()
            bridge_active = 0
            for batch in indices.split(s1.BATCH):
                x, y, _ = train
                h, z, task = model(x[batch], y[batch])
                out = reg(h, z)
                loss = task + out["loss"]
                if not torch.isfinite(loss):
                    raise RuntimeError(f"non-finite objective seed {seed} {arm}")
                opt.zero_grad()
                loss.backward()
                if not all(g is None or torch.isfinite(g).all() for g in (p.grad for p in model.parameters())):
                    raise RuntimeError(f"non-finite gradient seed {seed} {arm}")
                opt.step()
                bridge_active += int(float(out["bridge_active"].detach()) > 0)
            after = s1.evaluate(model, probe, test)
            seed_rows.append(dict(seed=seed, arm=arm, before=before, after=after,
                                  bridge_active_steps=bridge_active, updates=64,
                                  seconds=time.perf_counter() - started))
            print(f"seed={seed:4d} arm={arm:8s} probe={after['probe_mse']:.9f} "
                  f"rank={after['rank']:.3f} energy={after['energy']:.3f}", flush=True)
        rows.extend(seed_rows)
    pairs = [(rows[i], rows[i + 1]) for i in range(0, len(rows), 2)]
    diffs = [b["after"]["probe_mse"] - s["after"]["probe_mse"] for b, s in pairs]
    observed = sum(diffs)
    null = [sum(a * b for a, b in zip(diffs, signs))
            for signs in itertools.product((-1, 1), repeat=len(diffs))]
    p_value = sum(abs(x) >= abs(observed) - 1e-12 for x in null) / len(null)
    base_mean = sum(b["after"]["probe_mse"] for b, _ in pairs) / len(pairs)
    sadl_mean = sum(s["after"]["probe_mse"] for _, s in pairs) / len(pairs)
    summary = dict(
        experiment="Stage 3b toy regularization-weight sweep",
        official_sadl_commit=s1.OFFICIAL_COMMIT,
        output_weight=args.output_weight,
        bridge_weight=args.bridge_weight,
        seeds=list(seeds),
        n_seeds=len(pairs),
        mean_baseline_probe_mse=base_mean,
        mean_sadl_probe_mse=sadl_mean,
        mean_paired_gain=observed / len(diffs),
        relative_reduction=(base_mean - sadl_mean) / base_mean,
        n_seeds_improved=sum(d > 0 for d in diffs),
        paired_signflip_p=p_value,
        per_seed_gains=diffs,
        rows=rows,
        platform=platform.platform(),
        torch=torch.__version__,
        python=sys.version,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["output_weight", "bridge_weight", "mean_baseline_probe_mse",
                                             "mean_sadl_probe_mse", "relative_reduction", "n_seeds_improved",
                                             "paired_signflip_p"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
