"""Estimate queue workload, conditional value and a two-arm pilot size."""

import math
import sqlite3
from itertools import product
from pathlib import Path
from statistics import NormalDist

import pandas as pd
from render import render

ROOT = Path(__file__).resolve().parent


def required_per_arm(baseline, relative_reduction):
    if not 0 < baseline < 1 or not 0 < relative_reduction < 1:
        raise ValueError("Two distinct non-degenerate rates are required")
    treatment = baseline * (1 - relative_reduction)
    pooled = (baseline + treatment) / 2
    z = NormalDist().inv_cdf
    noise = z(0.975) * math.sqrt(2 * pooled * (1 - pooled))
    power = z(0.80) * math.sqrt(baseline * (1 - baseline) + treatment * (1 - treatment))
    return math.ceil(((noise + power) / (baseline - treatment)) ** 2)


def main():
    con = sqlite3.connect(":memory:")
    bands = pd.read_csv(ROOT / "data/risk_bands.csv")
    assert bands.top_pct.tolist() == list(range(5, 101, 5))
    assert bands.accounts.gt(0).all() and (bands.churned <= bands.accounts).all()
    bands.to_sql("risk_bands", con, index=False)
    assumptions = pd.DataFrame(
        product([0, 5, 10, 15, 20], [2, 4, 8], [60, 100, 150]),
        columns=["effect_pct", "contact_cost", "value_per_save"],
    )
    assumptions.to_sql("assumptions", con, index=False)
    for name in ["targeting", "calibration", "economics"]:
        table = pd.read_sql((ROOT / f"sql/{name}.sql").read_text(), con)
        table.to_sql(name, con, index=False)
        table.to_csv(ROOT / f"results/{name}.csv", index=False)
    trials = []
    for row in pd.read_sql("SELECT * FROM targeting", con).itertuples():
        p = row.events / row.contacts
        for effect in [5, 10, 15, 20]:
            n = required_per_arm(p, effect / 100)
            trials.append(
                {
                    "top_pct": row.top_pct,
                    "effect_pct": effect,
                    "control_pct": 100 * p,
                    "treatment_pct": p * (100 - effect),
                    "change_pp": p * effect,
                    "per_arm": n,
                    "required": 2 * n,
                    "eligible_pool": row.contacts,
                    "shortfall": max(0, 2 * n - row.contacts),
                }
            )
    pd.DataFrame(trials).to_csv(ROOT / "results/pilot.csv", index=False, float_format="%.4f")
    render()


if __name__ == "__main__":
    main()
