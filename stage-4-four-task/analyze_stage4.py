#!/usr/bin/env python3
"""Summarize Stage 4 four-task baseline/SADL evaluations.

Expects local copy of the volume's evals/ and runs/ under --root:
  <root>/evals/<cell>_<task>.json
  <root>/evals/<cell>_<task>_seed{0,1,42}/evaluation.txt.json
  <root>/runs/<cell>/metrics.jsonl
  <root>/runs/<cell>/contract.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

SEEDS = (3072, 3073, 3074)
MODELS = ("INTACT", "LEWM")
TASKS = ("pusht", "cube", "reacher", "tworoom")
EVAL_SEEDS = (0, 1, 42)


def cell_name(model, seed, arm):
    return f"{model}_4T_S{seed}_1G" + ("_BASE" if arm == "baseline" else "")


def load_eval(root, model, seed, arm, task):
    p = root / "evals" / f"{cell_name(model, seed, arm)}_{task}.json"
    return json.loads(p.read_text())


def load_episodes(root, model, seed, arm, task):
    out = {}
    for es in EVAL_SEEDS:
        p = (root / "evals" / f"{cell_name(model, seed, arm)}_{task}_seed{es}" /
             "evaluation.txt.json")
        d = json.loads(p.read_text())
        for e in d["episodes"]:
            out[(es, e["episode"], e["start_step"], e["env"])] = bool(e["success"])
    return out


def exact_mcnemar(a, b):
    keys = sorted(set(a) | set(b))
    a_only = sum(1 for k in keys if a[k] and not b[k])
    b_only = sum(1 for k in keys if (not a[k]) and b[k])
    n = a_only + b_only
    if n == 0:
        p = 1.0
    else:
        p = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(a_only, b_only) + 1)) / 2 ** n)
    return dict(a_success=sum(a.values()), b_success=sum(b.values()),
                a_only=a_only, b_only=b_only, n_discordant=n,
                exact_mcnemar_p=p)


def final_metrics(cell_dir):
    last = None
    for line in (cell_dir / "metrics.jsonl").read_text().splitlines():
        if line.strip():
            last = json.loads(line)
    return last or {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    root = args.root
    summary = {
        "experiment": "Stage 4 joint four-task PushT/Cube/Reacher/TwoRoom, from scratch, INTACT/LEWM baseline vs SADL",
        "seeds": list(SEEDS),
        "tasks": list(TASKS),
        "training": "official 4T cells, 22,782 steps, global batch 256, single A40, world_size=1",
        "evaluation": "seeds 0/1/42 x 10 episodes per task; INTACT direct; LEWM cem; macro = mean of four task success rates",
        "models": {},
    }
    for model in MODELS:
        m = {"tasks": {}}
        per_seed = {}
        for seed in SEEDS:
            per_seed[seed] = {"baseline": {}, "sadl": {}}
            for arm in ("baseline", "sadl"):
                for task in TASKS:
                    d = load_eval(root, model, seed, arm, task)
                    per_seed[seed][arm][task] = d["success_rate"]
                per_seed[seed][arm]["macro"] = sum(per_seed[seed][arm][t] for t in TASKS) / len(TASKS)
        m["per_seed"] = {str(s): v for s, v in per_seed.items()}
        for arm in ("baseline", "sadl"):
            m[arm] = {
                "macro_mean_over_seeds": sum(per_seed[s][arm]["macro"] for s in SEEDS) / len(SEEDS),
                "per_task_mean_over_seeds": {t: sum(per_seed[s][arm][t] for s in SEEDS) / len(SEEDS) for t in TASKS},
            }
        m["macro_difference_pp"] = m["sadl"]["macro_mean_over_seeds"] - m["baseline"]["macro_mean_over_seeds"]
        # per-task pooled rates and exact paired tests over all evaluated episodes
        for task in TASKS:
            a, b = {}, {}
            for seed in SEEDS:
                a.update({(seed,) + k: v for k, v in load_episodes(root, model, seed, "baseline", task).items()})
                b.update({(seed,) + k: v for k, v in load_episodes(root, model, seed, "sadl", task).items()})
            m["tasks"][task] = exact_mcnemar(a, b)
        all_a, all_b = {}, {}
        for task in TASKS:
            for seed in SEEDS:
                all_a.update({(task, seed) + k: v for k, v in load_episodes(root, model, seed, "baseline", task).items()})
                all_b.update({(task, seed) + k: v for k, v in load_episodes(root, model, seed, "sadl", task).items()})
        m["all_tasks_paired"] = exact_mcnemar(all_a, all_b)
        m["all_tasks_paired"]["baseline_rate"] = 100 * sum(all_a.values()) / len(all_a)
        m["all_tasks_paired"]["sadl_rate"] = 100 * sum(all_b.values()) / len(all_b)
        # training diagnostics
        diag = {}
        for arm in ("baseline", "sadl"):
            rows = []
            for seed in SEEDS:
                c = cell_name(model, seed, arm)
                d = final_metrics(root / "runs" / c)
                rows.append(d)
            keys = ["task_loss", "loss", "sigreg_loss", "joint_health", "output_health",
                    "capacity_gap", "canonical_capacity", "bridge_active", "peak_allocated_gib"]
            diag[arm] = {k: (sum(float(r.get(k, 0) or 0) for r in rows) / len(rows)) for k in keys}
        m["training_diagnostics"] = diag
        summary["models"][model] = m
    args.output.write_text(json.dumps(summary, indent=2) + "\n")
    # console summary
    for model in MODELS:
        m = summary["models"][model]
        print(model, "macro baseline=%.2f SADL=%.2f diff=%+.2f pp" %
              (m["baseline"]["macro_mean_over_seeds"], m["sadl"]["macro_mean_over_seeds"], m["macro_difference_pp"]))
        print("  per-task baseline:", {t: round(v, 2) for t, v in m["baseline"]["per_task_mean_over_seeds"].items()})
        print("  per-task SADL:    ", {t: round(v, 2) for t, v in m["sadl"]["per_task_mean_over_seeds"].items()})
        print("  paired all tasks:", m["all_tasks_paired"])


if __name__ == "__main__":
    main()
