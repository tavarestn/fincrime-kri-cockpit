import pandas as pd
import pytest

from kri import dashboard, data, engine, qa

LIB = engine.load_library()


def test_library_is_consistent():
    ids = [k["id"] for k in LIB]
    assert len(ids) == len(set(ids)) == 8
    for k in LIB:
        assert k["owner"] and k["why"] and k["direction"] in {"up", "down"}


@pytest.mark.parametrize("value,expected", [(5, "verde"), (15, "amarelo"), (25, "vermelho"), (40, "vermelho")])
def test_status_up(value, expected):
    assert engine.status(value, {"direction": "up", "green": 10, "red": 25}) == expected


@pytest.mark.parametrize("value,expected", [(99.5, "verde"), (97, "amarelo"), (95, "vermelho")])
def test_status_down(value, expected):
    assert engine.status(value, {"direction": "down", "green": 99, "red": 95}) == expected


def test_escalation_two_reds_or_three_ambers():
    d = pd.DataFrame({"month": pd.date_range("2026-01-01", periods=5, freq="MS"),
                      "n": [5, 30, 30, 15, 15], "t": [100] * 5})
    k = [{"id": "K", "name": "k", "numerator": "n", "denominator": "t", "direction": "up", "green": 10, "red": 25}]
    s = engine.compute(d, k)
    assert list(s.escalate) == [False, False, True, True, True]


def test_the_backlog_crisis_is_caught():
    s = engine.compute(data.generate(), LIB)
    assert s[s.kri == "KRI-01"].escalate.any()
    assert not s[s.kri == "KRI-07"].escalate.any()


def test_qa_sample_size_and_rubric():
    assert qa.sample_size(0.05, 0.95) == 59
    ok = qa.score_case({})
    assert ok["pass"] and ok["score"] == 100
    bad = qa.score_case({"Decisão correta (comunicar ou arquivar)": False})
    assert not bad["pass"] and bad["critical"]


def test_qa_finds_the_two_weak_analysts():
    t = qa.by_analyst(qa.simulate_month())
    flagged = set(t[t.critical_cases > 0].analyst)
    assert {"AN04", "AN09"} <= flagged and len(flagged) <= 4


def test_kappa():
    assert qa.kappa([True, False, True, False], [True, False, True, False]) == 1
    assert qa.kappa([True, True, False, False], [True, False, True, False]) == 0


def test_dashboard_renders():
    h = dashboard.build()
    assert h.count('class="card"') == 8 and "escalar" in h.lower()
