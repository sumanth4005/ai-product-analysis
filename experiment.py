"""Measurement plan for Concise Answer Mode.

1. KPI gaps from product-metrics.xlsx (current vs target).
2. Offline quality check of the prototype on sample_answers.json against a naive
   truncation baseline: length reduction, key-point retention, safety retention.
3. A/B test design: sample size needed to detect the target drop in regeneration rate,
   and the two-proportion z-test used to read out the experiment. The readout is shown on
   SIMULATED data (seeded) to demonstrate the analysis, not as a real result.

Run: python experiment.py -> results/summary.md
"""
from __future__ import annotations

import json
import math
import os

import numpy as np
import pandas as pd
from scipy.stats import norm

from concise_mode import concise, truncate


def kpi_gaps(path: str = "product-metrics.xlsx") -> pd.DataFrame:
    raw = pd.read_excel(path, header=None)
    df = raw.iloc[3:, :4].dropna()
    df.columns = ["metric", "current", "target", "status"]
    df["current"] = df["current"].astype(float)
    df["target"] = df["target"].astype(float)
    lower_is_better = df["metric"].str.contains("Regeneration|Length")
    df["direction"] = np.where(lower_is_better, "lower is better", "higher is better")
    df["gap"] = (df["target"] - df["current"]).abs().round(3)
    return df


def offline_eval(path: str = "sample_answers.json", max_words: int = 60) -> pd.DataFrame:
    items = json.load(open(path, encoding="utf-8"))["items"]
    rows = []
    for it in items:
        for name, fn in [("concise_mode", lambda a: concise(it["question"], a, max_words)),
                         ("truncate", lambda a: truncate(a, max_words))]:
            out = fn(it["answer"])
            low = out.lower()
            rows.append({
                "method": name,
                "question": it["question"],
                "length_reduction": 1 - len(out.split()) / len(it["answer"].split()),
                "key_points_kept": np.mean([k.lower() in low for k in it["key_points"]]),
                "safety_kept": np.mean([s.lower() in low for s in it["safety"]]),
            })
    return pd.DataFrame(rows)


def sample_size_two_proportions(p1: float, p2: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Users per arm for a two-sided two-proportion z-test."""
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    pbar = (p1 + p2) / 2
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2
    return math.ceil(n)


def two_proportion_ztest(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float]:
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    return z, 2 * (1 - norm.cdf(abs(z)))


def main(out: str = "results") -> dict:
    os.makedirs(out, exist_ok=True)
    kpi = kpi_gaps()
    off = offline_eval()
    summ = off.groupby("method")[["length_reduction", "key_points_kept", "safety_kept"]].mean().round(3)
    sweep = pd.concat([offline_eval(max_words=b).assign(budget=b) for b in [50, 60, 80, 100]])
    sweep = sweep.groupby(["budget", "method"])[["length_reduction", "key_points_kept", "safety_kept"]].mean().round(3)

    n = sample_size_two_proportions(0.18, 0.15)
    rng = np.random.default_rng(42)
    ctrl = rng.binomial(1, 0.18, n).sum()
    treat = rng.binomial(1, 0.15, n).sum()
    z, p = two_proportion_ztest(int(ctrl), n, int(treat), n)

    lines = ["# Results", "", "## KPI gaps (product-metrics.xlsx)", "",
             kpi[["metric", "current", "target", "direction", "status", "gap"]].to_markdown(index=False), "",
             "## Offline check: Concise Answer Mode vs naive truncation (60-word budget, 6 long answers)", "",
             summ.to_markdown(), "",
             off[off.method == "concise_mode"][["question", "length_reduction", "key_points_kept", "safety_kept"]].round(2).to_markdown(index=False), "",
             "## Word-budget sweep", "", sweep.to_markdown(), "",
             "## A/B test design", "",
             "- Primary metric: response regeneration rate (current 18%, long-term target 10%).",
             "- The test is powered for a smaller, realistic first improvement of 3 points (18% -> 15%).",
             f"- Users needed per arm to detect 18% -> 15% (alpha 0.05, power 0.8): **{n:,}**",
             "- Guardrails: task completion rate and user satisfaction must not drop.", "",
             "Readout on **simulated** data (seeded), to show the analysis:", "",
             f"- Control regeneration: {ctrl / n:.1%}, Concise mode: {treat / n:.1%}, z = {z:.2f}, p = {p:.4f}", ""]
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return {"n_per_arm": n, **{f"{m}_{k}": v for m, r in summ.iterrows() for k, v in r.items()}}


if __name__ == "__main__":
    for k, v in main().items():
        print(k, v)
