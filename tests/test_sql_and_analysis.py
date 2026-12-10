import pandas as pd
import pytest

from product_analytics import analysis, data


@pytest.fixture
def con(raw_dir):
    return data.connect(raw_dir)


def test_monthly_kpis(con):
    k = data.query(con, "01_monthly_kpis.sql")
    assert len(k) == 20
    assert (k.revenue == k.orders * 110).all()                       # price + freight
    nov = k.set_index("month").loc[pd.Timestamp("2017-11-01")]
    assert nov.revenue_mom > 1                                        # spike month


def test_decomposition_adds_up(con):
    k = data.query(con, "01_monthly_kpis.sql")
    d = analysis.decompose(k, "2017-11-01", "2017-12-01")
    assert d["orders_share"] + d["aov_share"] == pytest.approx(1.0)
    assert d["revenue_change_pct"] < -50


def test_spike_found(con):
    daily = data.query(con, "04_daily_peak.sql", before="2017-11-01", after="2017-12-01")
    s = analysis.spike(daily, "2017-11-01")
    assert s["peak_day"] == "2017-11-24" and s["peak_multiple"] > 10


def test_trend_says_december_is_normal(con):
    k = data.query(con, "01_monthly_kpis.sql")
    t = analysis.baseline_gap(k, "2017-11-01", "2017-12-01")
    assert t["before_vs_trend_pct"] > 100 and abs(t["after_vs_trend_pct"]) < 15


def test_late_delivery_reviews(con):
    late = data.query(con, "06_late_vs_review.sql").set_index("delivery")
    assert late.loc["on time", "avg_review"] == 5
    assert late.loc["late ≤ 7 days", "avg_review"] == 2


def test_retention_and_funnel(con):
    ret = data.query(con, "07_retention.sql")
    assert ret["r180"].between(0, 1).all()
    f = data.query(con, "05_funnel.sql").iloc[0]
    assert f.placed >= f.delivered >= f.on_time
