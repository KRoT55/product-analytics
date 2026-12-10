"""Why did revenue drop? Decomposition, spike detection, drivers."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as cfg
from . import data


def decompose(k: pd.DataFrame, before: str, after: str) -> dict:
    """Revenue = orders × AOV, so the log change splits exactly into the two parts."""
    b = k.set_index("month").loc[pd.Timestamp(before)]
    a = k.set_index("month").loc[pd.Timestamp(after)]
    total = np.log(a.revenue / b.revenue)
    return {"revenue_change_pct": (a.revenue / b.revenue - 1) * 100,
            "orders_share": np.log(a.orders / b.orders) / total,
            "aov_share": np.log(a.aov / b.aov) / total,
            "orders_change_pct": (a.orders / b.orders - 1) * 100,
            "aov_change_pct": (a.aov / b.aov - 1) * 100}


def spike(daily: pd.DataFrame, month: str) -> dict:
    """Days in `month` above 2× the month's median daily revenue, and the revenue they add
    on top of a normal day."""
    d = daily[pd.to_datetime(daily.day).dt.to_period("M") == pd.Period(month[:7])].copy()
    med = d.revenue.median()
    hot = d[d.revenue > 2 * med]
    return {"median_day": float(med), "spike_days": [str(x)[:10] for x in hot.day],
            "excess_revenue": float((hot.revenue - med).sum()),
            "peak_day": str(d.loc[d.revenue.idxmax(), "day"])[:10],
            "peak_multiple": float(d.revenue.max() / med)}


def baseline_gap(k: pd.DataFrame, before: str, after: str) -> dict:
    """Compare `after` with the trend (linear fit on the 6 months before `before`)."""
    s = k.set_index("month").revenue
    hist = s.loc[:pd.Timestamp(before)].iloc[-7:-1]
    x = np.arange(len(hist))
    slope, icpt = np.polyfit(x, hist.values, 1)
    exp_before, exp_after = icpt + slope * len(hist), icpt + slope * (len(hist) + 1)
    return {"expected_before": exp_before, "expected_after": exp_after,
            "before_vs_trend_pct": (s[pd.Timestamp(before)] / exp_before - 1) * 100,
            "after_vs_trend_pct": (s[pd.Timestamp(after)] / exp_after - 1) * 100}


def run(con) -> dict:
    b, a = cfg.BEFORE, cfg.AFTER
    k = data.query(con, "01_monthly_kpis.sql")
    daily = data.query(con, "04_daily_peak.sql", before=b, after=a)
    out = {"kpis": k, "daily": daily,
           "categories": data.query(con, "02_category_change.sql", before=b, after=a),
           "states": data.query(con, "03_state_change.sql", before=b, after=a),
           "funnel": data.query(con, "05_funnel.sql").iloc[0],
           "late": data.query(con, "06_late_vs_review.sql"),
           "retention": data.query(con, "07_retention.sql")}
    out["decomp"] = decompose(k, b, a)
    out["spike"] = spike(daily, b)
    out["trend"] = baseline_gap(k, b, a)
    return out
