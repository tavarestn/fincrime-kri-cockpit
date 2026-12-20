"""Synthetic 18 months of an AML operation, with a backlog crisis built in so the cockpit has a story."""
from __future__ import annotations

import numpy as np
import pandas as pd


def generate(seed: int = 3, months: int = 18, start: str = "2025-07-01") -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    backlog_shock = {9: 1.6, 10: 1.9, 11: 1.5, 12: 1.2}   # a new rule floods the queue in months 9–12
    for m in range(months):
        shock = backlog_shock.get(m, 1.0)
        alerts_closed = int(rng.normal(4200, 250))
        alerts_open = int(rng.normal(1800, 120) * shock)
        over30 = int(alerts_open * rng.uniform(0.04, 0.09) * shock ** 2.2)
        late = int(alerts_closed * rng.uniform(0.0, 0.004) * shock ** 3)
        conv = rng.uniform(0.032, 0.05) / shock
        reports = int(alerts_closed * conv)
        on_time = reports - int(rng.binomial(reports, 0.004 * shock ** 2))
        qa_reviewed = int(rng.normal(300, 15))
        qa_crit = int(rng.binomial(qa_reviewed, 0.012 * shock ** 1.8))
        hr = int(rng.normal(5200, 80))
        edd = int(hr * rng.uniform(0.01, 0.035) * (1.6 if m in (13, 14) else 1))
        hits = int(rng.normal(9000, 600))
        rows.append({
            "month": pd.Timestamp(start) + pd.DateOffset(months=m),
            "alerts_open": alerts_open, "alerts_open_over_30d": over30,
            "alerts_closed": alerts_closed, "alerts_closed_late": late,
            "coaf_reports": reports, "coaf_on_time": on_time,
            "qa_reviewed": qa_reviewed, "qa_critical_errors": qa_crit,
            "high_risk_customers": hr, "edd_overdue": edd,
            "sanctions_hits": hits, "sanctions_over_24h": int(hits * rng.uniform(0.001, 0.008)),
            "sanctions_false_positive": int(hits * rng.uniform(0.975, 0.992)),
        })
    return pd.DataFrame(rows)
