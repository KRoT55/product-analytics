import numpy as np
import pandas as pd
import pytest

from product_analytics import abtest, report


def make_ab(n=20000, p_c=0.12, p_t=0.12, seed=0):
    rng = np.random.default_rng(seed)
    g = np.where(rng.random(n) < 0.5, "control", "treatment")
    page = np.where(g == "control", "old_page", "new_page")
    conv = np.where(g == "control", rng.random(n) < p_c, rng.random(n) < p_t).astype(int)
    df = pd.DataFrame({"user_id": np.arange(n), "timestamp": "2017-01-01", "group": g,
                       "landing_page": page, "converted": conv})
    bad = df.head(50).assign(landing_page=lambda d: np.where(d.group == "control", "new_page", "old_page"))
    return pd.concat([df, bad, df.head(5)], ignore_index=True)


def test_clean_removes_mismatch_and_duplicates():
    d, info = abtest.clean(make_ab())
    assert info["mismatched"] == 50 and info["duplicate_users"] == 5
    assert d.user_id.is_unique


def test_null_effect_not_launched():
    d, _ = abtest.clean(make_ab())
    t = abtest.ztest(d)
    assert t["p_value"] > 0.05
    assert "Do not launch" in abtest.decide(t, abtest.srm(d))


def test_real_effect_launched():
    d, _ = abtest.clean(make_ab(n=40000, p_t=0.15))
    t = abtest.ztest(d)
    assert t["p_value"] < 0.001 and abtest.decide(t, 0.5).startswith("Launch")


def test_srm_blocks_decision():
    assert abtest.decide({"p_value": 0.01, "lift_pp": 1}, srm_p=1e-6).startswith("Do not trust")


def test_llm_numbers_are_validated():
    f = {"revenue": 985492, "repeat_180_pct": 2.0, "ab_p": 0.19}
    assert report.unsupported_numbers("Revenue was R$985,492; repeat rate 2.0%.", f) == []
    assert report.unsupported_numbers("Revenue grew 12% to R$1,200,000.", f) == ["12", "1,200,000."]
