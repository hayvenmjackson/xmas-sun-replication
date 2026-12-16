#!/usr/bin/env python3
"""Secondary (post-hoc) continuation rerun with the official SADL implementation.

This mirrors the old 'continued from our own untreated checkpoint' extra.  It is
not part of the pre-specified primary outcome in PROTOCOL.md; it is run only to
replace the void continuation row.  The untreated checkpoints are produced
fresh by 64 updates of the official SIGReg baseline on train seed 501003; the
two branches then get 64 matched updates on train seed 601003.
"""

from __future__ import annotations

import argparse
import copy
import itertools
import json
import os
import platform
import sys
import time
from pathlib import Path

import torch

from run_official_sadl import (
    BATCH,
    CCM_KW,
    HERE,
    JEPA,
    OFFICIAL_COMMIT,
    OFFICIAL_MODEL,
    SADL_BRIDGE_WEIGHT,
    SEEDS,
    SIGREG_KW,
    evaluate,
    file_sha256,
    load_init,
    make_regularizer,
    synthetic_data,
)


def run_updates(model, reg, opt, x, y, indices, seed: int, label: str):
    torch.manual_seed(seed * 100_003 + 17)
    model.train()
    steps = []
    for step, batch in enumerate(indices.split(BATCH)):
        h, z, task = model(x[batch], y[batch])
        out = reg(h, z)
        loss = task + out["loss"]
        if not torch.isfinite(loss):
            raise RuntimeError(f"non-finite objective: {label} step {step}")
        opt.zero_grad()
        loss.backward()
        if not all(g is None or torch.isfinite(g).all() for g in (p.grad for p in model.parameters())):
            raise RuntimeError(f"non-finite gradient: {label} step {step}")
        opt.step()
        steps.append(
            dict(
                step=step,
                loss=float(loss.detach()),
                task=float(task.detach()),
                output_loss=float(out["sigreg_loss"].detach()),
                bridge_loss=float(out["spectral_penalty"].detach()),
                bridge_active=float(out["bridge_active"].detach()),
                capacity_gap=float(out["capacity_gap"].detach()),
                canonical_capacity=float(out["canonical_capacity"].detach()),
                input_capacity=float(out["input_capacity"].detach()),
                mincut_capacity=float(out["mincut_capacity"].detach()),
            )
        )
    return steps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default=",".join(map(str, SEEDS)))
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--save-models", action="store_true")
    args = ap.parse_args()
    seeds = tuple(int(v) for v in args.seeds.split(",") if v.strip())
    if len(set(seeds)) != len(seeds) or any(s not in SEEDS for s in seeds):
        raise SystemExit("seeds must be a subset of the pre-specified seeds")
    if args.output.exists():
        raise SystemExit(f"output already exists: {args.output}")

    torch.set_num_threads(int(os.environ.get("SADL_THREADS", "2")))
    torch.use_deterministic_algorithms(True)
    init_dir = HERE / "init"
    manifest = json.loads((init_dir / "manifest.json").read_text(encoding="utf-8"))

    probe = synthetic_data(910731, 512)
    test = synthetic_data(812017, 512)
    pretrain_data = synthetic_data(501003, 2048)
    continue_data = synthetic_data(601003, 2048)

    rows = []
    pretrain_rows = []
    for seed in seeds:
        indices = torch.randperm(
            len(pretrain_data[0]), generator=torch.Generator().manual_seed(seed + 50)
        )
        # Untreated baseline checkpoint, identical for both branches.
        pre_model = JEPA()
        load_init(pre_model, init_dir, manifest, seed)
        pre_reg = make_regularizer(0.0)
        pre_opt = torch.optim.AdamW(pre_model.parameters(), lr=5e-4, weight_decay=1e-3)
        pre_before = evaluate(pre_model, probe, test)
        pre_steps = run_updates(
            pre_model, pre_reg, pre_opt, pretrain_data[0], pretrain_data[1], indices, seed, "pretrain"
        )
        pre_after = evaluate(pre_model, probe, test)
        state = copy.deepcopy(pre_model.state_dict())
        opt_state = copy.deepcopy(pre_opt.state_dict())
        pretrain_rows.append(
            dict(
                seed=seed,
                before=pre_before,
                after=pre_after,
                pretrain_steps=len(pre_steps),
                checkpoint=dict(
                    rank=pre_after["rank"], energy=pre_after["energy"], probe_mse=pre_after["probe_mse"]
                ),
            )
        )

        seed_rows = []
        for arm, bridge_weight in (("baseline", 0.0), ("sadl", SADL_BRIDGE_WEIGHT)):
            started = time.perf_counter()
            model = JEPA()
            model.load_state_dict(state)
            reg = make_regularizer(bridge_weight)
            opt = torch.optim.AdamW(model.parameters(), lr=5e-4, weight_decay=1e-3)
            opt.load_state_dict(copy.deepcopy(opt_state))
            before = evaluate(model, probe, test)
            steps = run_updates(
                model, reg, opt, continue_data[0], continue_data[1], indices, seed, f"{arm}-continue"
            )
            after = evaluate(model, probe, test)
            ckpt = None
            if args.save_models:
                model_dir = args.output.parent / "models"
                model_dir.mkdir(parents=True, exist_ok=True)
                ckpt_path = model_dir / f"continuation_seed_{seed}_{arm}.pt"
                torch.save(model.state_dict(), ckpt_path)
                ckpt = str(ckpt_path)
            row = dict(
                seed=seed,
                arm=arm,
                before=before,
                after=after,
                steps=len(steps),
                bridge_active_steps=sum(s["bridge_active"] > 0 for s in steps),
                mean_bridge_loss=sum(s["bridge_loss"] for s in steps) / len(steps),
                mean_capacity_gap=sum(s["capacity_gap"] for s in steps) / len(steps),
                seconds=time.perf_counter() - started,
                checkpoint=ckpt,
                step_metrics=steps,
            )
            rows.append(row)
            seed_rows.append(row)
            print(
                f"seed={seed:4d} arm={arm:8s} probe={after['probe_mse']:.9f} "
                f"rank={after['rank']:.3f} energy={after['energy']:.3f} "
                f"bridge_active={row['bridge_active_steps']}/{row['steps']} "
                f"seconds={row['seconds']:.2f}",
                flush=True,
            )
        base, sadl = seed_rows
        if abs(base["before"]["probe_mse"] - sadl["before"]["probe_mse"]) > 1e-12:
            raise RuntimeError("branches did not start from the same untreated checkpoint")

    pairs = [(rows[i], rows[i + 1]) for i in range(0, len(rows), 2)]
    diffs = [b["after"]["probe_mse"] - s["after"]["probe_mse"] for b, s in pairs]
    observed = sum(diffs)
    null = [
        sum(a * b for a, b in zip(diffs, signs))
        for signs in itertools.product((-1, 1), repeat=len(diffs))
    ]
    p_value = sum(abs(x) >= abs(observed) - 1e-12 for x in null) / len(null)
    base_mean = sum(b["after"]["probe_mse"] for b, _ in pairs) / len(pairs)
    sadl_mean = sum(s["after"]["probe_mse"] for _, s in pairs) / len(pairs)
    summary = dict(
        experiment="post-hoc secondary continuation, clean official-SADL rerun",
        primary_protocol="PROTOCOL.md (this continuation was not pre-specified)",
        official_sadl_commit=OFFICIAL_COMMIT,
        official_files={
            "module.py": file_sha256(OFFICIAL_MODEL / "module.py"),
            "regularizers.py": file_sha256(
                OFFICIAL_MODEL / "collapse_study" / "regularizers.py"
            ),
        },
        sigreg=SIGREG_KW,
        ccm=CCM_KW,
        sadl_bridge_weight=SADL_BRIDGE_WEIGHT,
        init_manifest_sha256=file_sha256(init_dir / "manifest.json"),
        data_seeds=dict(pretrain=501003, continuation=601003, probe=910731, test=812017),
        training=dict(batch_size=BATCH, updates=len(pairs[0][0]["step_metrics"]), optimizer="AdamW", lr=5e-4, weight_decay=1e-3),
        seeds=list(seeds),
        mean_baseline_probe_mse=base_mean,
        mean_sadl_probe_mse=sadl_mean,
        mean_paired_gain=observed / len(diffs),
        relative_reduction=(base_mean - sadl_mean) / base_mean,
        n_seeds_improved=sum(d > 0 for d in diffs),
        n_seeds=len(diffs),
        paired_signflip_p=p_value,
        per_seed_gains=diffs,
        pretrain_rows=pretrain_rows,
        rows=rows,
        runner=platform.platform(),
        torch=torch.__version__,
        python=sys.version,
    )
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")

    lines = [
        "# Secondary continuation: official-SADL tiny-JEPA rerun",
        "",
        "Post-hoc secondary; not part of the pre-specified primary outcome.",
        f"Official SADL commit: `{OFFICIAL_COMMIT}`. Model: {manifest['parameters']:,} parameters.",
        "",
        "Untreated checkpoint: 64 official-SIGReg baseline updates on train seed 501003. "
        "Branches: 64 matched updates on train seed 601003.",
        "",
        f"Baseline frozen-probe MSE: `{base_mean:.6f}`  ",
        f"SADL frozen-probe MSE: `{sadl_mean:.6f}`  ",
        f"Paired mean gain (baseline - SADL): `{observed / len(diffs):.6f}`  ",
        f"Relative reduction: `{100 * (base_mean - sadl_mean) / base_mean:.2f}%`  ",
        f"Seeds improved: `{sum(d > 0 for d in diffs)}/{len(diffs)}`  ",
        f"Exact paired sign-flip p: `{p_value:.6f}`",
        "",
        "| seed | pretrain probe | baseline probe | SADL probe | gain | baseline rank | SADL rank |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for pre, (b, s) in zip(pretrain_rows, pairs):
        lines.append(
            f"| {pre['seed']} | {pre['after']['probe_mse']:.6f} | "
            f"{b['after']['probe_mse']:.6f} | {s['after']['probe_mse']:.6f} | "
            f"{b['after']['probe_mse'] - s['after']['probe_mse']:.6f} | "
            f"{b['after']['rank']:.3f} | {s['after']['rank']:.3f} |"
        )
    lines += [
        "",
        "Same official settings as the primary run: SIGReg `knots=17, num_proj=1024`; "
        "CCM `output_weight=0.015`, `bridge_weight=0.01` (SADL) or `0.0` (baseline), "
        "`ridge=1e-3`, `snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`.",
    ]
    args.output.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {args.output} and {args.output.with_suffix('.md')}")
    print(f"baseline={base_mean:.9f} sadl={sadl_mean:.9f} gain={observed / len(diffs):.9f} p={p_value:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
