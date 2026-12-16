#!/usr/bin/env python3
"""Shared pieces for the Stage 2 TI-JEPA SADL pilot.

The model and data are TI-JEPA's own (OliverZ-dot/TI-JEPA).  The one-sided
bridge is imported directly from the official zju3dv/SADL checkout, as in
Stage 1.
"""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TIJEPA_ROOT = HERE / "ti-jepa"
SADL_MODEL_ROOT = ROOT / "sadl-official" / "src" / "model"
CHECKPOINT = HERE / "checkpoint" / "ti-jepa-vit-tiny-cartpole.pt"
CHECKPOINT_SHA256 = "62717a29698f588d7d10013f95b96a3f80ec5df68043d64d2a793eaeed377392"

sys.path.insert(0, str(TIJEPA_ROOT))
sys.path.insert(0, str(SADL_MODEL_ROOT))

from collapse_study import CanonicalCapacityMatching  # noqa: E402
from ti_jepa.data import WindowDataset, generate_episodes  # noqa: E402
from ti_jepa.envs.registry import get_env_spec, make_scaled_config  # noqa: E402
from ti_jepa.models import TIJEPAEncoder  # noqa: E402
from ti_jepa.official_predictor import OfficialTIJEPAPredictor  # noqa: E402
from ti_jepa.sigreg import SIGReg as NativeSIGReg  # noqa: E402

# Model/training settings from the released checkpoint args.
IMAGE_SIZE = 224
K = 3
Q_DIM = 96
V_DIM = 96
FEAT_DIM = 192
ACTION_DIM = 1
LAMBDA_REG = 5.0
LAMBDA_V = 1.0
LR = 5e-5
WEIGHT_DECAY = 1e-3
GRAD_CLIP = 1.0
NATIVE_SIGREG_DIRECTIONS = 64

# Official SADL defaults (bridge) with the native demand weight preserved.
SADL_BRIDGE_WEIGHT = 0.01
CCM_KW = dict(
    output_weight=LAMBDA_REG,
    bridge_weight=SADL_BRIDGE_WEIGHT,
    ridge=1e-3,
    snr=9.0,
    mode="reference_excitation_free_energy",
    demand_alpha=0.5,
)
OFFICIAL_COMMIT = "dc19e23622091251d84ce31cf69b6f8c9e5c493c"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_checkpoint() -> None:
    got = sha256_file(CHECKPOINT)
    if got != CHECKPOINT_SHA256:
        raise RuntimeError(f"checkpoint hash mismatch: {got} != {CHECKPOINT_SHA256}")


def load_checkpoint_state():
    verify_checkpoint()
    return torch.load(CHECKPOINT, map_location="cpu", weights_only=False)


def build_model():
    encoder = TIJEPAEncoder(
        image_size=IMAGE_SIZE,
        q_dim=Q_DIM,
        v_dim=V_DIM,
        k=K,
        feat_dim=FEAT_DIM,
        backbone="vit",
    )
    predictor = OfficialTIJEPAPredictor(q_dim=Q_DIM, v_dim=V_DIM, action_dim=ACTION_DIM)
    return encoder, predictor


def load_model(checkpoint_state=None):
    if checkpoint_state is None:
        checkpoint_state = load_checkpoint_state()
    encoder, predictor = build_model()
    encoder.load_state_dict(checkpoint_state["encoder"], strict=True)
    predictor.load_state_dict(checkpoint_state["predictor"], strict=True)
    return encoder, predictor, checkpoint_state["args"]


def make_episodes(seed: int, n_episodes: int, n_steps: int = 40):
    cfg = make_scaled_config("cartpole", IMAGE_SIZE, seed=seed)
    return generate_episodes(n_episodes, n_steps, cfg, seed=seed, env_name="cartpole")


def components(encoder, predictor, o_ctx, o_next, action=None):
    """Run the TI-JEPA path and return aligned H/q sites plus prediction terms.

    Shapes:
      o_ctx  [B, k, 3, H, W]
      o_next [B, 3, H, W]
      h_ctx  [B, k, 192], h_next [B, 192], h_all [B, k+1, 192]
      q_ctx  [B, k, 96],  q_next [B, 96],  q_all [B, k+1, 96]
      v_t    [B, 96],     v_next [B, 96]
    """
    b, k, _, height, width = o_ctx.shape
    flat = o_ctx.reshape(b * k, 3, height, width)
    h_ctx = encoder.backbone(flat)
    q_ctx = encoder.pose_head(h_ctx).reshape(b, k, Q_DIM)
    v_t = encoder.encode_motion_from_poses(q_ctx)

    h_next = encoder.backbone(o_next)
    q_next = encoder.pose_head(h_next)

    q_window_next = torch.cat([q_ctx[:, 1:], q_next.unsqueeze(1)], dim=1)
    v_next = encoder.encode_motion_from_poses(q_window_next)

    h_all = torch.cat([h_ctx.reshape(b, k, FEAT_DIM), h_next.unsqueeze(1)], dim=1)
    q_all = torch.cat([q_ctx, q_next.unsqueeze(1)], dim=1)

    q_hat, v_hat = predictor(q_ctx[:, -1, :], v_t, action)
    l_q = torch.mean((q_hat - q_next) ** 2)
    l_v = torch.mean((v_hat - v_next) ** 2)
    v_all = torch.cat([v_t, v_next], dim=0)
    l_var = torch.clamp(1.0 - v_all.std(dim=0).mean(), min=0.0)
    return dict(
        h_ctx=h_ctx,
        h_next=h_next,
        q_ctx=q_ctx,
        q_next=q_next,
        v_t=v_t,
        v_next=v_next,
        h_all=h_all,
        q_all=q_all,
        v_all=v_all,
        q_hat=q_hat,
        v_hat=v_hat,
        l_q=l_q,
        l_v=l_v,
        l_pred=l_q + l_v,
        l_var=l_var,
    )


def make_ccm():
    return CanonicalCapacityMatching(NativeSIGReg(num_directions=NATIVE_SIGREG_DIRECTIONS), **CCM_KW)


def make_baseline_sigreg():
    return NativeSIGReg(num_directions=NATIVE_SIGREG_DIRECTIONS)


@torch.no_grad()
def probe_features(encoder, predictor, batch, k: int = K, batch_size: int = 32):
    """Extract current-window H/q/v features and physical velocity targets."""
    encoder.eval()
    predictor.eval()
    ds = WindowDataset(batch, k=k)
    n = len(ds)
    out = {
        "h_t": [],
        "q_t": [],
        "v_t": [],
        "v_true": [],
        "latent": [],
    }
    for start in range(0, n, batch_size):
        items = [ds[i] for i in range(start, min(start + batch_size, n))]
        o_ctx = torch.stack([it["o_ctx"] for it in items])
        o_next = torch.stack([it["o_next"] for it in items])
        action = torch.stack([it["action"] for it in items])
        v_true = torch.stack([it["v_ctx"][-1] for it in items])
        c = components(encoder, predictor, o_ctx, o_next, action)
        b = o_ctx.shape[0]
        out["h_t"].append(c["h_ctx"].reshape(b, k, FEAT_DIM)[:, -1].numpy())
        out["q_t"].append(c["q_ctx"][:, -1].numpy())
        out["v_t"].append(c["v_t"].numpy())
        out["v_true"].append(v_true.numpy())
        out["latent"].append(float((c["l_q"] + c["l_v"]).detach()))
    return {
        k: (np.concatenate(v, axis=0) if k != "latent" else float(np.mean(v)))
        for k, v in out.items()
    }


def ridge_probe(x_train, y_train, x_test, y_test, alpha: float = 1.0):
    x_train = np.asarray(x_train, dtype=np.float64)
    y_train = np.asarray(y_train, dtype=np.float64)
    x_test = np.asarray(x_test, dtype=np.float64)
    y_test = np.asarray(y_test, dtype=np.float64)
    mean = x_train.mean(0)
    sd = x_train.std(0)
    sd[sd < 1e-8] = 1.0
    a = (x_train - mean) / sd
    b = (x_test - mean) / sd
    a = np.c_[a, np.ones(len(a))]
    b = np.c_[b, np.ones(len(b))]
    ridge = np.eye(a.shape[1]) * alpha
    ridge[-1, -1] = 0.0
    w = np.linalg.solve(a.T @ a + ridge, a.T @ y_train)
    pred = b @ w
    mse = float(np.mean((pred - y_test) ** 2))
    rs = []
    for d in range(y_test.shape[1]):
        if np.std(pred[:, d]) < 1e-9 or np.std(y_test[:, d]) < 1e-9:
            rs.append(0.0)
        else:
            rs.append(float(np.corrcoef(pred[:, d], y_test[:, d])[0, 1]))
    return {"mse": mse, "mean_r": float(np.mean(rs))}


def rank_energy(x: np.ndarray):
    x = np.asarray(x, dtype=np.float64)
    centered = x - x.mean(0)
    cov = centered.T @ centered / len(x)
    eig = np.linalg.eigvalsh(cov).clip(min=0.0)
    total = eig.sum()
    if total > 0:
        p = eig / total
        rank = float(np.exp(-(p * np.log(p + 1e-30)).sum()))
    else:
        rank = 0.0
    energy = float(np.trace(cov) / max((x * x).sum(1).mean(), 1e-12))
    return {"rank": rank, "energy": energy}


def evaluate_probe(encoder, predictor, fit_batch, test_batch, k: int = K):
    fit = probe_features(encoder, predictor, fit_batch, k=k)
    test = probe_features(encoder, predictor, test_batch, k=k)
    y_fit, y_test = fit["v_true"], test["v_true"]
    return {
        "velocity_probe_v_t": ridge_probe(fit["v_t"], y_fit, test["v_t"], y_test),
        "velocity_probe_q_t": ridge_probe(fit["q_t"], y_fit, test["q_t"], y_test),
        "velocity_probe_h_t": ridge_probe(fit["h_t"], y_fit, test["h_t"], y_test),
        "latent_mse_fit": fit["latent"],
        "latent_mse_test": test["latent"],
        "rank": {
            "h_t": rank_energy(test["h_t"])["rank"],
            "q_t": rank_energy(test["q_t"])["rank"],
            "v_t": rank_energy(test["v_t"])["rank"],
        },
        "energy": {
            "h_t": rank_energy(test["h_t"])["energy"],
            "q_t": rank_energy(test["q_t"])["energy"],
            "v_t": rank_energy(test["v_t"])["energy"],
        },
    }


def checkpoint_args_summary(args: dict) -> dict:
    keys = [
        "env", "model", "steps", "k", "batch_size", "lr", "weight_decay",
        "grad_clip", "q_dim", "v_dim", "feat_dim", "backbone", "predictor",
        "image_size", "lambda_reg", "lambda_v", "seed",
    ]
    return {k: args.get(k) for k in keys}
