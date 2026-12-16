#!/usr/bin/env python3
"""Stage 2 pilot: paired native-vs-SADL continuation of the TI-JEPA checkpoint.

One paired replicate, 32 updates per arm, 8 continuation episodes.  This is a
pilot, not the multi-seed replication.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from stage2_common import (
    CCM_KW,
    CHECKPOINT,
    CHECKPOINT_SHA256,
    GRAD_CLIP,
    HERE,
    IMAGE_SIZE,
    K,
    LAMBDA_REG,
    LAMBDA_V,
    LR,
    NATIVE_SIGREG_DIRECTIONS,
    OFFICIAL_COMMIT,
    SADL_BRIDGE_WEIGHT,
    WEIGHT_DECAY,
    checkpoint_args_summary,
    components,
    evaluate_probe,
    load_checkpoint_state,
    make_baseline_sigreg,
    make_ccm,
    make_episodes,
    load_model,
    rank_energy,
    sha256_file,
)
from ti_jepa.data import WindowDataset

ROOT = HERE.parent
FIT_SEED = 910731
TEST_SEED = 812017
CONT_SEED = 501003
FIT_EPISODES = 4
TEST_EPISODES = 4
CONT_EPISODES = 8
UPDATES = 32
BATCH = 8


def make_batch(ds, indices):
    items = [ds[int(i)] for i in indices]
    return (
        torch.stack([it["o_ctx"] for it in items]),
        torch.stack([it["o_next"] for it in items]),
        torch.stack([it["action"] for it in items]),
    )


def run_arm(arm: str, seed: int, fit_batch, test_batch, cont_batch, updates: int, save_path: Path | None):
    state = load_checkpoint_state()
    args = state["args"]
    encoder, predictor, _ = load_model(state)
    params = list(encoder.parameters()) + list(predictor.parameters())
    opt = torch.optim.AdamW(params, lr=LR, weight_decay=WEIGHT_DECAY)
    encoder.train()
    predictor.train()
    if arm == "baseline":
        sig = make_baseline_sigreg()
        ccm = None
    else:
        sig = None
        ccm = make_ccm()

    ds = WindowDataset(cont_batch, k=K)
    order = torch.randperm(len(ds), generator=torch.Generator().manual_seed(seed + 50))
    needed = updates * BATCH
    if needed > len(order):
        # Keep the exact same order for both arms and reuse only if a future
        # protocol asks for more updates than windows.
        order = torch.cat([order, order[: needed - len(order)]])
    order = order[:needed]

    torch.manual_seed(seed * 100_003 + 17)
    started = time.perf_counter()
    steps = []
    for step in range(updates):
        idx = order[step * BATCH : (step + 1) * BATCH]
        o_ctx, o_next, action = make_batch(ds, idx)
        c = components(encoder, predictor, o_ctx, o_next, action)
        if arm == "baseline":
            l_reg = sig(c["q_all"])
            total = c["l_q"] + c["l_v"] + LAMBDA_REG * l_reg + LAMBDA_V * c["l_var"]
            bridge_active = 0.0
            bridge_loss = 0.0
            capacity_gap = 0.0
            canonical_capacity = 0.0
            input_capacity = 0.0
            mincut_capacity = 0.0
        else:
            out = ccm(c["h_all"], c["q_all"].transpose(0, 1))
            total = c["l_q"] + c["l_v"] + out["loss"] + LAMBDA_V * c["l_var"]
            bridge_active = float(out["bridge_active"].detach())
            bridge_loss = float(out["spectral_penalty"].detach())
            capacity_gap = float(out["capacity_gap"].detach())
            canonical_capacity = float(out["canonical_capacity"].detach())
            input_capacity = float(out["input_capacity"].detach())
            mincut_capacity = float(out["mincut_capacity"].detach())
        if not torch.isfinite(total):
            raise RuntimeError(f"non-finite loss in {arm} step {step}")
        opt.zero_grad()
        total.backward()
        if not all(g is None or torch.isfinite(g).all() for g in (p.grad for p in params)):
            raise RuntimeError(f"non-finite gradient in {arm} step {step}")
        grad_norm = torch.nn.utils.clip_grad_norm_(params, GRAD_CLIP)
        opt.step()
        steps.append(
            dict(
                step=step,
                loss=float(total.detach()),
                l_q=float(c["l_q"].detach()),
                l_v=float(c["l_v"].detach()),
                l_var=float(c["l_var"].detach()),
                bridge_active=bridge_active,
                bridge_loss=bridge_loss,
                capacity_gap=capacity_gap,
                canonical_capacity=canonical_capacity,
                input_capacity=input_capacity,
                mincut_capacity=mincut_capacity,
                grad_norm_preclip=float(grad_norm.detach()),
            )
        )
    train_seconds = time.perf_counter() - started
    after = evaluate_probe(encoder, predictor, fit_batch, test_batch)
    ckpt = None
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {"encoder": encoder.state_dict(), "predictor": predictor.state_dict()},
            save_path,
        )
        ckpt = str(save_path)
    return dict(
        arm=arm,
        after=after,
        steps=steps,
        num_steps=len(steps),
        updates=updates,
        train_seconds=train_seconds,
        checkpoint=ckpt,
        bridge_active_steps=sum(s["bridge_active"] > 0 for s in steps),
        mean_bridge_loss=sum(s["bridge_loss"] for s in steps) / len(steps),
        mean_capacity_gap=sum(s["capacity_gap"] for s in steps) / len(steps),
        mean_grad_norm_preclip=sum(s["grad_norm_preclip"] for s in steps) / len(steps),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--updates", type=int, default=UPDATES)
    ap.add_argument("--save-models", action="store_true")
    args = ap.parse_args()
    if args.output.exists():
        raise SystemExit(f"output already exists: {args.output}")
    torch.set_num_threads(int(os.environ.get("SADL_THREADS", "8")))
    torch.use_deterministic_algorithms(True)

    state = load_checkpoint_state()
    ckpt_args = state["args"]
    fit_batch = make_episodes(FIT_SEED, FIT_EPISODES)
    test_batch = make_episodes(TEST_SEED, TEST_EPISODES)
    cont_batch = make_episodes(CONT_SEED, CONT_EPISODES)

    encoder, predictor, _ = load_model(state)
    print("evaluating before probe...", flush=True)
    before = evaluate_probe(encoder, predictor, fit_batch, test_batch)
    print("before v_t probe MSE:", before["velocity_probe_v_t"]["mse"], flush=True)

    rows = []
    for arm in ("baseline", "sadl"):
        print("training arm", arm, flush=True)
        save_path = None
        if args.save_models:
            save_path = HERE / "models" / f"pilot_{arm}.pt"
        row = run_arm(arm, CONT_SEED, fit_batch, test_batch, cont_batch, args.updates, save_path)
        rows.append(row)
        print(
            f"arm={arm} v_t_probe={row['after']['velocity_probe_v_t']['mse']:.6f} "
            f"rank_h={row['after']['rank']['h_t']:.3f} energy_h={row['after']['energy']['h_t']:.6f} "
            f"bridge_active={row['bridge_active_steps']}/{row['num_steps']} "
            f"seconds={row['train_seconds']:.1f}",
            flush=True,
        )

    base, sadl = rows
    gain = base["after"]["velocity_probe_v_t"]["mse"] - sadl["after"]["velocity_probe_v_t"]["mse"]
    summary = {
        "experiment": "Stage 2 pilot: SADL continuation from TI-JEPA CartPole checkpoint",
        "pilot": True,
        "n_pairs": 1,
        "protocol": "PROTOCOL.md",
        "checkpoint": str(CHECKPOINT),
        "checkpoint_sha256": CHECKPOINT_SHA256,
        "checkpoint_args": checkpoint_args_summary(ckpt_args),
        "official_sadl_commit": OFFICIAL_COMMIT,
        "official_sadl_files": {
            "module.py_sha256": sha256_file(ROOT / "sadl-official" / "src" / "model" / "module.py"),
            "regularizers.py_sha256": sha256_file(ROOT / "sadl-official" / "src" / "model" / "collapse_study" / "regularizers.py"),
        },
        "sadl_settings": dict(CCM_KW, sadl_bridge_weight=SADL_BRIDGE_WEIGHT),
        "native_sigreg_directions": NATIVE_SIGREG_DIRECTIONS,
        "data": {
            "fit_seed": FIT_SEED,
            "fit_episodes": FIT_EPISODES,
            "test_seed": TEST_SEED,
            "test_episodes": TEST_EPISODES,
            "continuation_seed": CONT_SEED,
            "continuation_episodes": CONT_EPISODES,
            "k": K,
            "image_size": IMAGE_SIZE,
            "episode_steps": 40,
        },
        "training": {
            "updates": args.updates,
            "batch_size": BATCH,
            "optimizer": "AdamW",
            "lr": LR,
            "weight_decay": WEIGHT_DECAY,
            "grad_clip": GRAD_CLIP,
            "lambda_reg": LAMBDA_REG,
            "lambda_v": LAMBDA_V,
        },
        "before": before,
        "rows": rows,
        "primary": {
            "metric": "velocity_probe_v_t_mse",
            "baseline_after": base["after"]["velocity_probe_v_t"]["mse"],
            "sadl_after": sadl["after"]["velocity_probe_v_t"]["mse"],
            "gain_baseline_minus_sadl": gain,
            "relative_gain": gain / base["after"]["velocity_probe_v_t"]["mse"],
        },
        "python": sys.version,
        "torch": torch.__version__,
        "platform": platform.platform(),
    }
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")

    lines = [
        "# Stage 2 pilot: TI-JEPA CartPole checkpoint + official SADL bridge",
        "",
        "**Pilot only, n = 1 paired replicate; no p-value or population claim.**",
        "",
        f"Checkpoint: `{CHECKPOINT.name}`, SHA-256 `{CHECKPOINT_SHA256}` (matches the Hugging Face LFS hash).",
        f"Official SADL commit: `{OFFICIAL_COMMIT}`; native demand SIGReg, bridge weight 0.01.",
        "",
        "| metric (lower is better) | before | baseline after | SADL after |",
        "|---|---:|---:|---:|",
        f"| velocity probe from v_t | {before['velocity_probe_v_t']['mse']:.6f} | {base['after']['velocity_probe_v_t']['mse']:.6f} | {sadl['after']['velocity_probe_v_t']['mse']:.6f} |",
        f"| velocity probe from q_t | {before['velocity_probe_q_t']['mse']:.6f} | {base['after']['velocity_probe_q_t']['mse']:.6f} | {sadl['after']['velocity_probe_q_t']['mse']:.6f} |",
        f"| velocity probe from h_t | {before['velocity_probe_h_t']['mse']:.6f} | {base['after']['velocity_probe_h_t']['mse']:.6f} | {sadl['after']['velocity_probe_h_t']['mse']:.6f} |",
        f"| held-out latent prediction MSE | {before['latent_mse_test']:.6f} | {base['after']['latent_mse_test']:.6f} | {sadl['after']['latent_mse_test']:.6f} |",
        f"| encoder h_t effective rank | {before['rank']['h_t']:.3f} | {base['after']['rank']['h_t']:.3f} | {sadl['after']['rank']['h_t']:.3f} |",
        f"| encoder h_t energy | {before['energy']['h_t']:.6f} | {base['after']['energy']['h_t']:.6f} | {sadl['after']['energy']['h_t']:.6f} |",
        "",
        f"Primary gain (baseline - SADL) on v_t probe: `{gain:.6f}` ({100 * gain / base['after']['velocity_probe_v_t']['mse']:.2f}% relative).",
        f"SADL bridge active on {sadl['bridge_active_steps']}/{sadl['num_steps']} steps; mean unweighted bridge loss {sadl['mean_bridge_loss']:.3f}; mean capacity gap {sadl['mean_capacity_gap']:.3f}.",
        "",
        "Preflight native-vs-compact parity and bridge diagnostics are in `preflight_results.json`.",
    ]
    args.output.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("WROTE", args.output, "and", args.output.with_suffix(".md"))
    print("primary gain", gain)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
