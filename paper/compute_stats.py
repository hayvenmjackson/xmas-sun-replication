"""Extra Stage 4 statistics for the paper: Wilson intervals, per-seed macros,
exact per-task McNemar, and a seed-level cluster bootstrap sensitivity check.
Reads the committed summary plus eval sidecars; writes paper/stats_extra.json.
"""
import json, math, random, statistics
from pathlib import Path

ROOT = Path(r"C:\Users\hayve\OneDrive\Documents\deepseek-harness\default-workspace\Xmas 2026 SADL Replication Experiment")
SUMMARY = ROOT / "stage-4-four-task" / "stage4_summary.json"
OUT = ROOT / "paper" / "stats_extra.json"

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (100 * (centre - half), 100 * (centre + half))

def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)

def main():
    d = json.loads(SUMMARY.read_text(encoding="utf-8"))
    out = {"note": "Wilson intervals treat episodes as independent (descriptive; episodes are clustered in 3 training seeds). Seed bootstrap and sign-flip are sensitivity checks with n=3 seeds.", "models": {}}
    for model in ("INTACT", "LEWM"):
        m = d["models"][model]
        per_seed = m["per_seed"]
        seeds = sorted(per_seed)
        block = {"per_seed": {}, "per_seed_macro_diffs": {}, "per_task": {}, "macro": {}, "seed_checks": {}}
        for s in seeds:
            block["per_seed"][s] = {
                "baseline": per_seed[s]["baseline"],
                "sadl": per_seed[s]["sadl"],
                "macro_diff_pp": per_seed[s]["sadl"]["macro"] - per_seed[s]["baseline"]["macro"],
            }
            block["per_seed_macro_diffs"][s] = round(block["per_seed"][s]["macro_diff_pp"], 3)
        diffs = [block["per_seed"][s]["macro_diff_pp"] for s in seeds]
        block["macro"] = {
            "baseline": m["baseline"]["macro_mean_over_seeds"],
            "sadl": m["sadl"]["macro_mean_over_seeds"],
            "diff_pp": m["macro_difference_pp"],
            "baseline_wilson_episode": wilson(m["all_tasks_paired"]["a_success"], 360),
            "sadl_wilson_episode": wilson(m["all_tasks_paired"]["b_success"], 360),
            "mean_per_seed_diff_pp": statistics.mean(diffs),
            "sd_per_seed_diff_pp": statistics.stdev(diffs) if len(diffs) > 1 else 0.0,
            "min_seed_diff_pp": min(diffs),
            "max_seed_diff_pp": max(diffs),
            "all_seeds_positive": all(x > 0 for x in diffs),
        }
        for task, t in m["tasks"].items():
            block["per_task"][task] = {
                "baseline": round(100 * t["a_success"] / 90, 3),
                "sadl": round(100 * t["b_success"] / 90, 3),
                "diff_pp": round(100 * (t["b_success"] - t["a_success"]) / 90, 3),
                "baseline_success": t["a_success"],
                "sadl_success": t["b_success"],
                "episodes": 90,
                "a_only": t["a_only"],
                "b_only": t["b_only"],
                "exact_mcnemar_p": t["exact_mcnemar_p"],
            }
        # Seed-level sign-flip: all 2^3 sign assignments, two-sided.
        observed = statistics.mean(diffs)
        extreme = 0
        total = 0
        for mask in range(8):
            signed = [diffs[i] * (1 if (mask >> i) & 1 else -1) for i in range(len(diffs))]
            total += 1
            if abs(statistics.mean(signed)) >= abs(observed) - 1e-12:
                extreme += 1
        block["seed_checks"]["sign_flip_two_sided_p"] = extreme / total
        block["seed_checks"]["min_possible_two_sided_p_n3"] = 0.25
        # Cluster bootstrap: resample the 3 training seeds with replacement.
        rng = random.Random(20261217)
        boots = []
        for _ in range(20000):
            pick = [rng.choice(seeds) for _ in seeds]
            boots.append(statistics.mean([per_seed[s]["sadl"]["macro"] - per_seed[s]["baseline"]["macro"] for s in pick]))
        boots.sort()
        block["seed_checks"]["seed_bootstrap_95_ci_pp"] = [boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]]
        block["seed_checks"]["note"] = "With only 3 seeds, the smallest attainable two-sided sign-flip p is 0.25; the bootstrap CI is a sensitivity check, not a definitive interval."
        out["models"][model] = block
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
