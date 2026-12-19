"""Evaluate the lab models and a service-only ranking. Export aggregate counts only."""

import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
EXCLUDED = ["gender", "SeniorCitizen", "Partner", "Dependents"]


def train(csv):
    frame = pd.read_csv(csv)
    assert frame.customerID.is_unique and set(frame.Churn) == {"Yes", "No"}
    frame.TotalCharges = pd.to_numeric(frame.TotalCharges, errors="coerce")
    assert frame.tenure[frame.TotalCharges.isna()].eq(0).all()
    frame.TotalCharges = frame.TotalCharges.fillna(0)
    y = frame.Churn.eq("Yes").astype(int).to_numpy()
    idx, held = train_test_split(np.arange(len(y)), test_size=0.2, stratify=y, random_state=42)
    features = frame.drop(columns=["Churn", "customerID"])
    results = []
    for name in ["Lab logistic", "Lab neural net", "Service logistic"]:
        x = features.drop(columns=EXCLUDED) if name == "Service logistic" else features
        a = pd.get_dummies(x.iloc[idx], drop_first=True)
        b = pd.get_dummies(x.iloc[held], drop_first=True).reindex(columns=a.columns, fill_value=0)
        scaler = StandardScaler().fit(a.to_numpy(dtype=float))
        fit_x = scaler.transform(a.to_numpy(dtype=float))
        eval_x = scaler.transform(b.to_numpy(dtype=float))
        model = (
            MLPClassifier(hidden_layer_sizes=(20,), max_iter=200, random_state=42)
            if name == "Lab neural net"
            else LogisticRegression(max_iter=1000, random_state=42)
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            model.fit(fit_x, y[idx])
        p = model.predict_proba(eval_x)[:, 1]
        target = y[held]
        results.append(
            {
                "model": name,
                "train_n": len(idx),
                "test_n": len(held),
                "features": a.shape[1],
                "auc": roc_auc_score(target, p),
                "accuracy": accuracy_score(target, p >= 0.5),
                "avg_precision": average_precision_score(target, p),
                "brier": brier_score_loss(target, p),
                "convergence_warning": int(
                    any(issubclass(w.category, ConvergenceWarning) for w in caught)
                ),
            }
        )
        if name == "Service logistic":
            # Split the ranking into contiguous groups. No contact list or identifier is exported.
            order = np.argsort(-p, kind="stable")
            bands = []
            start = 0
            for top in range(5, 101, 5):
                stop = round(len(held) * top / 100)
                group = order[start:stop]
                bands.append(
                    {
                        "top_pct": top,
                        "accounts": len(group),
                        "churned": target[group].sum(),
                        "expected": p[group].sum(),
                        "low": p[group].min(),
                        "high": p[group].max(),
                    }
                )
                start = stop
            pd.DataFrame(bands).to_csv(
                ROOT / "data/risk_bands.csv", index=False, float_format="%.9f"
            )
    pd.DataFrame(results).to_csv(ROOT / "data/models.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    train(parser.parse_args().csv)
