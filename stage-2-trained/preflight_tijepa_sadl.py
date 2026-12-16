#!/usr/bin/env python3
"""Preflight: native TI-JEPA loss/gradient parity and official SADL bridge diagnostics."""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import torch

from stage2_common import (
    CCM_KW,
    CHECKPOINT,
    GRAD_CLIP,
    IMAGE_SIZE,
    K,
    LAMBDA_REG,
    LAMBDA_V,
    LR,
    NATIVE_SIGREG_DIRECTIONS,
    OFFICIAL_COMMIT,
    SADL_BRIDGE_WEIGHT,
    WEIGHT_DECAY,
    build_model,
    checkpoint_args_summary,
    components,
    load_checkpoint_state,
    make_ccm,
    make_episodes,
    make_baseline_sigreg,
    sha256_file,
    verify_checkpoint,
)
from ti_jepa.data import WindowDataset

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OFFICIAL_MODEL = ROOT / "sadl-official" / "src" / "model"


def grad_vec(model):
    return torch.cat([p.grad.detach().reshape(-1) for p in model.parameters() if p.grad is not None])


def zero_grad(model):
    for p in model.parameters():
        p.grad = None


def main() -> int:
    torch.set_num_threads(int(os.environ.get("SADL_THREADS", "8")))
    torch.use_deterministic_algorithms(True)
    verify_checkpoint()
    state = load_checkpoint_state()
    args = state["args"]
    encoder, predictor = build_model()
    encoder.load_state_dict(state["encoder"], strict=True)
    predictor.load_state_dict(state["predictor"], strict=True)
    encoder.eval()
    predictor.eval()

    ep = make_episodes(501003, 2)
    ds = WindowDataset(ep, k=K)
    items = [ds[i] for i in range(8)]
    o_ctx = torch.stack([it["o_ctx"] for it in items])
    o_next = torch.stack([it["o_next"] for it in items])
    action = torch.stack([it["action"] for it in items])

    # Exact native path from ti_jepa.train.train_tijepa.
    q_window, v_t_orig, z_t = encoder.forward_window(o_ctx)
    next_window = torch.cat([o_ctx[:, 1:], o_next.unsqueeze(1)], dim=1)
    q_window_next, v_next_orig, z_next = encoder.forward_window(next_window)
    q_next_orig = q_window_next[:, -1, :]
    q_hat_orig, v_hat_orig = predictor(q_window[:, -1, :], v_t_orig, action)
    l_q_orig = torch.mean((q_hat_orig - q_next_orig) ** 2)
    l_v_orig = torch.mean((v_hat_orig - v_next_orig) ** 2)
    q_all_orig = torch.cat([q_window.reshape(-1, 96), q_next_orig], dim=0)
    v_all_orig = torch.cat([v_t_orig, v_next_orig], dim=0)
    l_var_orig = torch.clamp(1.0 - v_all_orig.std(dim=0).mean(), min=0.0)

    # Compact path used by Stage 2.
    c = components(encoder, predictor, o_ctx, o_next, action)

    seed = 1234
    torch.manual_seed(seed)
    sig_orig = make_baseline_sigreg()
    l_reg_orig = sig_orig(q_all_orig)
    loss_orig = l_q_orig + l_v_orig + LAMBDA_REG * l_reg_orig + LAMBDA_V * l_var_orig

    torch.manual_seed(seed)
    sig_compact = make_baseline_sigreg()
    l_reg_compact = sig_compact(c["q_all"])
    loss_compact = c["l_q"] + c["l_v"] + LAMBDA_REG * l_reg_compact + LAMBDA_V * c["l_var"]

    # Gradient parity of the native path vs compact path.
    len_enc = sum(p.numel() for p in encoder.parameters())
    zero_grad(encoder); zero_grad(predictor)
    torch.manual_seed(seed)
    loss_orig.backward()
    g_orig = grad_vec(encoder)
    g_orig_pred = grad_vec(predictor)
    zero_grad(encoder); zero_grad(predictor)
    torch.manual_seed(seed)
    loss_compact.backward()
    g_compact = grad_vec(encoder)
    g_compact_pred = grad_vec(predictor)
    g_orig_full = torch.cat([g_orig, g_orig_pred])
    g_compact_full = torch.cat([g_compact, g_compact_pred])

    # CCM with bridge_weight=0 must reproduce the same demand-only loss/gradient.
    zero_grad(encoder); zero_grad(predictor)
    c0 = components(encoder, predictor, o_ctx, o_next, action)
    ccm0 = make_ccm()
    ccm0.bridge_weight = 0.0
    torch.manual_seed(seed)
    out0 = ccm0(c0["h_all"], c0["q_all"].transpose(0, 1))
    loss_ccm0 = c0["l_q"] + c0["l_v"] + out0["loss"] + LAMBDA_V * c0["l_var"]
    loss_ccm0.backward()
    g_ccm0 = torch.cat([grad_vec(encoder), grad_vec(predictor)])

    # SADL bridge diagnostic.
    zero_grad(encoder); zero_grad(predictor)
    c1 = components(encoder, predictor, o_ctx, o_next, action)
    ccm_sadl = make_ccm()
    torch.manual_seed(seed)
    out_s = ccm_sadl(c1["h_all"], c1["q_all"].transpose(0, 1))
    loss_sadl = c1["l_q"] + c1["l_v"] + out_s["loss"] + LAMBDA_V * c1["l_var"]
    loss_sadl.backward()
    g_sadl = torch.cat([grad_vec(encoder), grad_vec(predictor)])

    report = {
        "preflight_only": True,
        "checkpoint": str(CHECKPOINT),
        "checkpoint_sha256": sha256_file(CHECKPOINT),
        "checkpoint_args": checkpoint_args_summary(args),
        "official_sadl_commit": OFFICIAL_COMMIT,
        "native_sigreg_directions": NATIVE_SIGREG_DIRECTIONS,
        "sadl_settings": dict(CCM_KW, sadl_bridge_weight=SADL_BRIDGE_WEIGHT),
        "batch": 8,
        "k": K,
        "image_size": IMAGE_SIZE,
        "native_vs_compact": {
            "l_q_orig": float(l_q_orig),
            "l_q_compact": float(c["l_q"]),
            "l_v_orig": float(l_v_orig),
            "l_v_compact": float(c["l_v"]),
            "l_reg_orig": float(l_reg_orig),
            "l_reg_compact": float(l_reg_compact),
            "l_var_orig": float(l_var_orig),
            "l_var_compact": float(c["l_var"]),
            "loss_orig": float(loss_orig),
            "loss_compact": float(loss_compact),
            "loss_abs_diff": float((loss_orig - loss_compact).abs()),
            "grad_abs_max_diff": float((g_orig_full - g_compact_full).abs().max()),
            "grad_norm_orig": float(g_orig_full.norm()),
            "grad_norm_compact": float(g_compact_full.norm()),
        },
        "ccm_zero_bridge": {
            "loss": float(loss_ccm0),
            "loss_abs_diff_vs_native": float((loss_ccm0 - loss_compact).abs()),
            "grad_abs_max_diff_vs_native": float((g_ccm0 - g_compact_full).abs().max()),
            "sigreg_loss": float(out0["sigreg_loss"]),
            "rvp_loss": float(out0["rvp_loss"]),
            "spectral_penalty": float(out0["spectral_penalty"]),
            "bridge_active": float(out0["bridge_active"]),
            "capacity_gap": float(out0["capacity_gap"]),
            "canonical_capacity": float(out0["canonical_capacity"]),
            "input_capacity": float(out0["input_capacity"]),
            "mincut_capacity": float(out0["mincut_capacity"]),
            "external_demand": float(out0["external_demand"]),
            "attainable_demand": float(out0["attainable_demand"]),
            "target_capacity": float(out0["target_capacity"]),
            "output_free_energy": float(out0["output_free_energy"]),
            "output_collapse_reference": float(out0["output_collapse_reference"]),
        },
        "sadl_bridge": {
            "loss": float(loss_sadl),
            "loss_abs_diff_vs_bridge_zero": float((loss_sadl - loss_ccm0).abs()),
            "grad_abs_max_diff_vs_bridge_zero": float((g_sadl - g_ccm0).abs().max()),
            "grad_norm": float(g_sadl.norm()),
            "sigreg_loss": float(out_s["sigreg_loss"]),
            "bridge_loss_unweighted": float(out_s["spectral_penalty"]),
            "rvp_loss": float(out_s["rvp_loss"]),
            "bridge_active": float(out_s["bridge_active"]),
            "capacity_gap": float(out_s["capacity_gap"]),
            "canonical_capacity": float(out_s["canonical_capacity"]),
            "input_capacity": float(out_s["input_capacity"]),
            "mincut_capacity": float(out_s["mincut_capacity"]),
            "external_demand": float(out_s["external_demand"]),
            "attainable_demand": float(out_s["attainable_demand"]),
            "target_capacity": float(out_s["target_capacity"]),
            "output_free_energy": float(out_s["output_free_energy"]),
        },
    }
    out_path = HERE / "preflight_results.json"
    out_path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("WROTE", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
