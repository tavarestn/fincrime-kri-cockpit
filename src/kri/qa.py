"""Case QA: how many cases to sample per analyst, a weighted rubric, and reviewer calibration.

Sample size: smallest n so that, if the sample has no critical error, we can say with 95% confidence
the analyst's critical-error rate is below the tolerable rate (zero-failure attribute sampling).
Calibration: two QA reviewers score the same cases; Cohen's kappa says how much they agree beyond chance.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

RUBRIC = [  # (criterion, weight, critical?)
    ("Decisão correta (comunicar ou arquivar)", 30, True),
    ("Decisão fundamentada em fatos do dossiê", 20, True),
    ("Prazo de análise respeitado", 10, True),
    ("Contrapartes relevantes analisadas", 10, False),
    ("Origem e destino dos recursos explicados", 10, False),
    ("Perfil e renda do cliente considerados", 8, False),
    ("Evidências anexadas e rastreáveis", 7, False),
    ("Texto objetivo, sem especulação", 5, False),
]


def sample_size(tolerable: float = 0.05, confidence: float = 0.95) -> int:
    return math.ceil(math.log(1 - confidence) / math.log(1 - tolerable))


def score_case(passed: dict[str, bool]) -> dict:
    total = sum(w for _, w, _ in RUBRIC)
    got = sum(w for c, w, _ in RUBRIC if passed.get(c, True))
    critical = [c for c, _, crit in RUBRIC if crit and not passed.get(c, True)]
    return {"score": round(100 * got / total, 1), "critical": critical, "pass": not critical and got / total >= 0.8}


def kappa(a: list[bool], b: list[bool]) -> float:
    a, b = np.asarray(a), np.asarray(b)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def simulate_month(n_analysts: int = 12, seed: int = 9) -> pd.DataFrame:
    """Synthetic QA results per analyst; two analysts have a real quality problem."""
    rng = np.random.default_rng(seed)
    n = sample_size()
    rows = []
    for a in range(1, n_analysts + 1):
        p_err = 0.05 if a in (4, 9) else 0.002
        for i in range(n):
            passed = {c: rng.random() > (p_err if crit else 0.06) for c, _, crit in RUBRIC}
            r = score_case(passed)
            rows.append({"analyst": f"AN{a:02d}", "case": f"Q{a:02d}-{i:03d}", **r, "n_critical": len(r["critical"])})
    return pd.DataFrame(rows)


def by_analyst(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("analyst").agg(cases=("case", "count"), mean_score=("score", "mean"),
                                  critical_cases=("n_critical", lambda s: int((s > 0).sum())))
    g["critical_rate"] = 100 * g.critical_cases / g.cases
    g["conclusion"] = np.where(g.critical_cases == 0, "dentro da tolerância (95% de confiança)",
                               "plano de ação: erro crítico encontrado")
    return g.round(1).reset_index()
