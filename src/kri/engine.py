"""Compute KRIs, give each month a status and decide what to escalate.

Status rules (direction "up" means higher is worse):
  green if better than the green limit, red if at or beyond the red limit, amber in between.
Escalation: red for 2 months in a row, or amber for 3, goes to the committee; a sudden jump of more
than 50% versus the previous month is flagged even while still green ("trend alert").
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

LIB = Path(__file__).with_name("library.yaml")


def load_library(path: Path = LIB) -> list[dict]:
    lib = yaml.safe_load(path.read_text(encoding="utf-8"))
    for k in lib:
        if k["direction"] == "up":
            assert k["green"] < k["red"], k["id"]
        else:
            assert k["green"] > k["red"], k["id"]
    return lib


def status(value: float, k: dict) -> str:
    if k["direction"] == "up":
        return "verde" if value < k["green"] else "vermelho" if value >= k["red"] else "amarelo"
    return "verde" if value > k["green"] else "vermelho" if value <= k["red"] else "amarelo"


def compute(data: pd.DataFrame, lib: list[dict]) -> pd.DataFrame:
    rows = []
    for k in lib:
        val = 100 * data[k["numerator"]] / data[k["denominator"]].where(data[k["denominator"]] > 0)
        prev = val.shift(1)
        for m, v, p in zip(data.month, val, prev):
            rows.append({"kri": k["id"], "name": k["name"], "month": m, "value": round(float(v), 2),
                         "status": status(v, k),
                         "jump": bool(p and p > 0 and ((v - p) / p > 0.5 if k["direction"] == "up" else (p - v) / p > 0.5))})
    out = pd.DataFrame(rows)
    out["escalate"] = False
    for kid, g in out.groupby("kri"):
        reds = (g.status == "vermelho").astype(int)
        ambers = (g.status != "verde").astype(int)
        esc = (reds.rolling(2).sum() >= 2) | (ambers.rolling(3).sum() >= 3)
        out.loc[g.index, "escalate"] = esc.fillna(False).values
    return out


def latest(scores: pd.DataFrame) -> pd.DataFrame:
    m = scores.month.max()
    return scores[scores.month == m].reset_index(drop=True)
