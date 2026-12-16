#!/usr/bin/env python3
"""Exploratory Stage 3c: from-scratch TI-JEPA with Sun et al.'s official SIGReg/CCM.

The TI-JEPA architecture and CartPole probe are Stage 2's; the demand term is
replaced by the official SADL SIGReg (output weight 0.015) and, in the treatment
arm, the official CCM bridge (0.01).  Both arms start from the same random init.
This is exploratory and is not part of the official INTACT/LeWM primary test.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
STAGE2 = HERE.parent / "stage-2-trained"
sys.path.insert(0, str(STAGE2))
import stage2_common as s2  # noqa: E402
from collapse_study import CanonicalCapacityMatching  # noqa: E402
from module import SIGReg as OfficialSIGReg  # noqa: E402
from ti_jepa.data import WindowDataset  # noqa: E402

OUTPUT_WEIGHT = 0.015
BRIDGE_WEIGHT = 0.01
LAMBDA_V = s2.LAMBDA_V
LR = 5e-4
WEIGHT_DECAY = 1e-3
GRAD_CLIP = 1.0
BATCH = 8
UPDATES = 512
TRAIN_EPISODES = 32
K = s2.K
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def make_batch(ds, indices):
    items = [ds[int(i)] for i in indices]
    return (
        torch.stack([it["o_ctx"] for it in items]),
        torch.stack([it["o_next"] for it in items]),
        torch.stack([it["action"] for it in items]),
    )


def run_arm(arm, seed, init_state, train_ds, fit_batch, test_batch, updates):
    encoder, predictor = s2.build_model()
    encoder.load_state_dict(init_state[0], strict=True)
    predictor.load_state_dict(init_state[1], strict=True)
    encoder.to(DEVICE); predictor.to(DEVICE)
    params = list(encoder.parameters()) + list(predictor.parameters())
    opt = torch.optim.AdamW(params, lr=LR, weight_decay=WEIGHT_DECAY)
    encoder.train(); predictor.train()
    if arm == "baseline":
        reg = OfficialSIGReg(knots=17, num_proj=1024).to(DEVICE)
    else:
        ccm = CanonicalCapacityMatching(
            OfficialSIGReg(knots=17, num_proj=1024),
            output_weight=OUTPUT_WEIGHT, bridge_weight=BRIDGE_WEIGHT,
            ridge=1e-3, snr=9.0, mode="reference_excitation_free_energy",
            demand_alpha=0.5,
        ).to(DEVICE)
    order = torch.randperm(len(train_ds), generator=torch.Generator().manual_seed(seed + 50))
    needed = updates * BATCH
    if needed > len(order):
        order = order.repeat((needed + len(order) - 1) // len(order))
    order = order[:needed]
    torch.manual_seed(seed * 100_003 + 17)
    metrics = []
    for step in range(updates):
        idx = order[step * BATCH:(step + 1) * BATCH]
        o_ctx, o_next, action = make_batch(train_ds, idx)
        o_ctx, o_next, action = o_ctx.to(DEVICE), o_next.to(DEVICE), action.to(DEVICE)
        c = s2.components(encoder, predictor, o_ctx, o_next, action)
        if arm == "baseline":
            l_reg = reg(c["q_all"])
            total = c["l_q"] + c["l_v"] + OUTPUT_WEIGHT * l_reg + LAMBDA_V * c["l_var"]
            bridge_active = 0.0
        else:
            out = ccm(c["h_all"], c["q_all"].transpose(0, 1))
            total = c["l_q"] + c["l_v"] + out["loss"] + LAMBDA_V * c["l_var"]
            bridge_active = float(out["bridge_active"].detach())
        if not torch.isfinite(total):
            raise RuntimeError(f"non-finite loss {arm} seed {seed} step {step}")
        opt.zero_grad()
        total.backward()
        if not all(g is None or torch.isfinite(g).all() for g in (p.grad for p in params)):
            raise RuntimeError(f"non-finite grad {arm} seed {seed} step {step}")
        torch.nn.utils.clip_grad_norm_(params, GRAD_CLIP)
        opt.step()
        if step % 100 == 0 or step == updates - 1:
            metrics.append(dict(step=step, loss=float(total.detach()),
                                l_q=float(c["l_q"].detach()), l_v=float(c["l_v"].detach()),
                                l_var=float(c["l_var"].detach()), bridge_active=bridge_active))
    encoder.to("cpu"); predictor.to("cpu")
    after = s2.evaluate_probe(encoder, predictor, fit_batch, test_batch)
    return after, metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--updates", type=int, default=UPDATES)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    torch.set_num_threads(int(__import__("os").environ.get("TIJEPA_THREADS", "4")))
    train_eps = s2.make_episodes(501003, TRAIN_EPISODES)
    fit_eps = s2.make_episodes(910731, 4)
    test_eps = s2.make_episodes(812017, 4)
    train_ds = WindowDataset(train_eps, k=K)
    fit_batch = fit_eps
    test_batch = test_eps
    torch.manual_seed(args.seed)
    encoder, predictor = s2.build_model()
    init_state = ({k: v.detach().clone() for k, v in encoder.state_dict().items()},
                  {k: v.detach().clone() for k, v in predictor.state_dict().items()})
    rows = {}
    for arm in ("baseline", "sadl"):
        started = time.time()
        after, metrics = run_arm(arm, args.seed, init_state, train_ds, fit_batch, test_batch, args.updates)
        rows[arm] = dict(after=after, metrics=metrics, seconds=time.time() - started)
        print(f"seed={args.seed} arm={arm} v_t_mse={after['velocity_probe_v_t']['mse']:.6f} "
              f"q_t_mse={after['velocity_probe_q_t']['mse']:.6f} "
              f"h_t_mse={after['velocity_probe_h_t']['mse']:.6f} "
              f"seconds={rows[arm]['seconds']:.1f}", flush=True)
    out = dict(experiment="Stage 3c exploratory from-scratch TI-JEPA with official SIGReg/CCM",
               seed=args.seed, updates=args.updates, batch=BATCH, train_episodes=TRAIN_EPISODES,
               output_weight=OUTPUT_WEIGHT, bridge_weight=BRIDGE_WEIGHT,
               lr=LR, weight_decay=WEIGHT_DECAY, lambda_v=LAMBDA_V,
               rows=rows,
               primary=dict(metric="velocity_probe_v_t.mse",
                            baseline=rows["baseline"]["after"]["velocity_probe_v_t"]["mse"],
                            sadl=rows["sadl"]["after"]["velocity_probe_v_t"]["mse"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out["primary"], indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
