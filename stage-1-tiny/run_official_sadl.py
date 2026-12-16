#!/usr/bin/env python3
"""Clean tiny-JEPA rerun using the official SADL implementation.

The old krummholz-sadl-2026-12-15 results are deliberately not imported or
consulted.  Only the ten untrained initialization files are reused (hashes
verified against their manifest).  The demand and supply terms come directly
from the official zju3dv/SADL checkout.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import struct
import sys
import time
from pathlib import Path

import torch
from torch import nn
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
OFFICIAL_SADL = WORKSPACE / "sadl-official"
OFFICIAL_MODEL = OFFICIAL_SADL / "src" / "model"
OFFICIAL_COMMIT = "dc19e23622091251d84ce31cf69b6f8c9e5c493c"
sys.path.insert(0, str(OFFICIAL_MODEL))

from collapse_study import CanonicalCapacityMatching  # noqa: E402
from module import SIGReg  # noqa: E402

SEEDS = (0, 42, 3072, 101, 223, 509, 719, 1009, 2027, 4093)
EPS = 1e-6
BATCH = 32
DEFAULT_STEPS = 64

# Exact settings used by the official LeWM/INTACT world-model path:
# src/engine.py constructs SIGReg(knots=17, num_proj=1024) and
# CanonicalCapacityMatching(..., output_weight=0.015, bridge_weight=0.01,
# ridge=1e-3, snr=9.0, mode='reference_excitation_free_energy',
# demand_alpha=0.5); src/protocol.py uses sigreg_weight=0.015, sadl_weight=0.01.
SIGREG_KW = dict(knots=17, num_proj=1024)
CCM_KW = dict(
    output_weight=0.015,
    ridge=1e-3,
    snr=9.0,
    mode="reference_excitation_free_energy",
    demand_alpha=0.5,
)
SADL_BRIDGE_WEIGHT = 0.01


class JEPA(nn.Module):
    """The same 31,688-parameter two-frame visual JEPA as the prior toy."""

    def __init__(self) -> None:
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(2, 16, 5, 2, 2),
            nn.GELU(),
            nn.Conv2d(16, 24, 3, 2, 1),
            nn.GELU(),
            nn.Conv2d(24, 32, 3, 2, 1),
            nn.GELU(),
            nn.Flatten(),
            nn.Linear(512, 32),
        )
        self.projector = nn.Sequential(
            nn.BatchNorm1d(32),
            nn.Linear(32, 48),
            nn.GELU(),
            nn.Linear(48, 16),
        )
        self.predictor = nn.Sequential(
            nn.Linear(16, 48),
            nn.GELU(),
            nn.Linear(48, 16),
        )

    def forward(self, x: torch.Tensor, y: torch.Tensor):
        # Concatenating on dim 0 gives 2B views: B context pairs and B target
        # pairs.  The official SADL sites expect h as [B, T, D] and z as
        # [T, B, D], so expose the two views as T=2.
        h_all = self.encoder(torch.cat((x, y), dim=0))
        z_all = self.projector(h_all)
        c, t = z_all.chunk(2, dim=0)
        task = F.mse_loss(self.predictor(c), t)
        h_x, h_y = h_all.chunk(2, dim=0)
        z_x, z_y = z_all.chunk(2, dim=0)
        h_bt = torch.stack((h_x, h_y), dim=1)   # [B, 2, 32]
        z_tb = torch.stack((z_x, z_y), dim=0)   # [2, B, 16]
        return h_bt, z_tb, task


def synthetic_data(seed: int, n: int):
    """Reproduce the prior toy's moving-shape visual data and regression target."""
    g = torch.Generator().manual_seed(seed)
    p = 9 + torch.rand((n, 2), generator=g) * 14
    v = (torch.rand((n, 2), generator=g) * 2 - 1) * 2
    typ = torch.randint(0, 2, (n, 1, 1), generator=g)
    r = 1.8 + torch.rand((n, 1, 1), generator=g) * 1.9
    axis = torch.arange(32.0)

    def image(t: int):
        pt = p + v * t
        x = (axis[None, None, :] - pt[:, 0, None, None]).abs()
        y = (axis[None, :, None] - pt[:, 1, None, None]).abs()
        mask = torch.where(typ == 0, (x * x + y * y).sqrt(), torch.maximum(x, y)) < r
        return mask.float() + torch.randn((n, 32, 32), generator=g) * 0.06

    a, b, c = image(0), image(1), image(2)
    target = torch.cat(((p + 2 * v - 16) / 7, v / 2), dim=1)
    return torch.stack((a, b), dim=1), torch.stack((b, c), dim=1), target


def centered(x: torch.Tensor) -> torch.Tensor:
    return (x - x.mean(0)) / math.sqrt(len(x))


@torch.no_grad()
def evaluate(model: nn.Module, probe, test):
    """The prior frozen ridge probe, plus component and representation diagnostics."""
    model.eval()
    px, _, ps = probe
    tx, ty, ts = test

    a = model.encoder(px).double()
    b = model.encoder(tx).double()
    mean = a.mean(0)
    sd = a.std(0).clamp_min(1e-6)
    a, b = (a - mean) / sd, (b - mean) / sd
    a, b = [torch.cat((v, torch.ones_like(v[:, :1])), 1) for v in (a, b)]
    ridge = torch.diag(
        torch.tensor([1.0] * 32 + [0.0], dtype=a.dtype, device=a.device)
    )
    w = torch.linalg.solve(a.T @ a + ridge, a.T @ ps.double())
    pred = b @ w
    component_mse = (pred - ts.double()).square().mean(0)
    mse = component_mse.mean().item()

    h = model.encoder(tx)
    cov = centered(h).T @ centered(h)
    eig = torch.linalg.eigvalsh(cov).clamp_min(0)
    p = eig / eig.sum().clamp_min(EPS)
    rank = (
        (-torch.special.xlogy(p, p).sum()).exp().item() if eig.sum() > 0 else 0.0
    )
    energy = cov.trace().item() / max(h.square().sum(1).mean().item(), EPS)
    latent = model(tx, ty)[-1].item()
    return dict(
        probe_mse=mse,
        probe_mse_pos=component_mse[:2].mean().item(),
        probe_mse_vel=component_mse[2:].mean().item(),
        rank=rank,
        energy=energy,
        latent_mse=latent,
    )


def make_regularizer(bridge_weight: float):
    return CanonicalCapacityMatching(
        SIGReg(**SIGREG_KW),
        bridge_weight=bridge_weight,
        **CCM_KW,
    )


def load_init(model: nn.Module, init_dir: Path, manifest: dict, seed: int) -> None:
    path = init_dir / f"seed_{seed}.f32"
    raw = path.read_bytes()
    assert len(raw) == 4 * manifest["parameters"], "wrong init size"
    assert hashlib.sha256(raw).hexdigest() == manifest["hashes"][str(seed)], "init hash mismatch"
    vals = struct.unpack(f"<{manifest['parameters']}f", raw)
    pos = 0
    with torch.no_grad():
        layout = manifest["layout"]
        params = list(model.named_parameters())
        assert [row[0] for row in layout] == [name for name, _ in params], "layout mismatch"
        for (name, param), row in zip(params, layout):
            assert param.numel() == row[1], name
            param.copy_(torch.tensor(vals[pos : pos + param.numel()], dtype=param.dtype).view_as(param))
            pos += param.numel()
    assert pos == len(vals)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    if manifest.get("format") != "f32le-v1":
        raise SystemExit("not the expected portable init manifest")
    if manifest.get("parameters") != 31688:
        raise SystemExit(f"unexpected parameter count: {manifest.get('parameters')}")

    # Build data once; all arms and seeds see the exact same probe/test data.
    probe = synthetic_data(910731, 512)
    test = synthetic_data(812017, 512)

    rows = []
    for seed in seeds:
        train = synthetic_data(501003, 2048)
        indices = torch.randperm(
            len(train[0]), generator=torch.Generator().manual_seed(seed + 50)
        )
        seed_rows = []
        for arm, bridge_weight in (("baseline", 0.0), ("sadl", SADL_BRIDGE_WEIGHT)):
            started = time.perf_counter()
            # Construct, then overwrite with the verified untrained init.
            model = JEPA()
            load_init(model, init_dir, manifest, seed)
            reg = make_regularizer(bridge_weight)
            opt = torch.optim.AdamW(model.parameters(), lr=5e-4, weight_decay=1e-3)
            before = evaluate(model, probe, test)
            # Identical RNG state for both arms: paired SIGReg projection directions.
            torch.manual_seed(seed * 100_003 + 17)
            model.train()
            steps = []
            for step, batch in enumerate(indices.split(BATCH)):
                x, y, _ = train
                h, z, task = model(x[batch], y[batch])
                out = reg(h, z)
                loss = task + out["loss"]
                if not torch.isfinite(loss):
                    raise RuntimeError(f"non-finite objective at seed {seed} {arm} step {step}")
                opt.zero_grad()
                loss.backward()
                if not all(g is None or torch.isfinite(g).all() for g in (p.grad for p in model.parameters())):
                    raise RuntimeError(f"non-finite gradient at seed {seed} {arm} step {step}")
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
            after = evaluate(model, probe, test)
            ckpt = None
            if args.save_models:
                model_dir = args.output.parent / "models"
                model_dir.mkdir(parents=True, exist_ok=True)
                ckpt_path = model_dir / f"seed_{seed}_{arm}.pt"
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
            raise RuntimeError("paired arms did not start from the same untrained evaluation")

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
    mean_gain = observed / len(diffs)
    summary = dict(
        experiment="clean tiny visual-JEPA SADL rerun with official Sun et al. loss",
        protocol="PROTOCOL.md",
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
        model_parameters=manifest["parameters"],
        init_manifest_sha256=file_sha256(init_dir / "manifest.json"),
        data_seeds=dict(train=501003, probe=910731, test=812017),
        training=dict(batch_size=BATCH, updates=len(pairs[0][0]["step_metrics"]), optimizer="AdamW", lr=5e-4, weight_decay=1e-3),
        seeds=list(seeds),
        mean_baseline_probe_mse=base_mean,
        mean_sadl_probe_mse=sadl_mean,
        mean_paired_gain=mean_gain,
        relative_reduction=(base_mean - sadl_mean) / base_mean,
        n_seeds_improved=sum(d > 0 for d in diffs),
        n_seeds=len(diffs),
        paired_signflip_p=p_value,
        per_seed_gains=diffs,
        rows=rows,
        runner=platform.platform(),
        torch=torch.__version__,
        python=sys.version,
    )
    args.output.write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")

    lines = [
        "# Clean tiny-JEPA SADL rerun (official Sun et al. implementation)",
        "",
        f"Official SADL commit: `{OFFICIAL_COMMIT}`",
        f"Model: {manifest['parameters']:,} parameters; {len(pairs)} paired seeds; "
        f"{len(pairs[0][0]['step_metrics'])} CPU updates per arm.",
        "",
        f"Baseline frozen-probe MSE: `{base_mean:.6f}`  ",
        f"SADL frozen-probe MSE: `{sadl_mean:.6f}`  ",
        f"Paired mean gain (baseline - SADL): `{mean_gain:.6f}`  ",
        f"Relative reduction: `{100 * (base_mean - sadl_mean) / base_mean:.2f}%`  ",
        f"Seeds improved: `{sum(d > 0 for d in diffs)}/{len(diffs)}`  ",
        f"Exact paired sign-flip p: `{p_value:.6f}`",
        "",
        "| seed | arm | probe MSE | rank | energy | latent MSE | bridge active |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        a = row["after"]
        lines.append(
            f"| {row['seed']} | {row['arm']} | {a['probe_mse']:.6f} | "
            f"{a['rank']:.3f} | {a['energy']:.3f} | {a['latent_mse']:.6f} | "
            f"{row['bridge_active_steps']}/{row['steps']} |"
        )
    lines += [
        "",
        "Settings: SIGReg `knots=17, num_proj=1024`; CCM `output_weight=0.015`, "
        "`bridge_weight=0.01` (SADL) or `0.0` (baseline), `ridge=1e-3`, "
        "`snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`.",
        "",
        "The prior `krummholz-sadl-2026-12-15` SADL results are void and were not used.",
    ]
    args.output.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {args.output} and {args.output.with_suffix('.md')}")
    print(f"baseline={base_mean:.9f} sadl={sadl_mean:.9f} gain={mean_gain:.9f} p={p_value:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
