"""A/B test analysis: clean, check sample ratio, test, size the effect, decide."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Drop rows where group and page disagree, then users who appear more than once."""
    ok = ((raw.group == "control") & (raw.landing_page == "old_page")) | \
         ((raw.group == "treatment") & (raw.landing_page == "new_page"))
    d = raw[ok]
    dups = d.user_id.duplicated(keep="first")
    info = {"rows_raw": len(raw), "mismatched": int((~ok).sum()), "duplicate_users": int(dups.sum())}
    d = d[~dups]
    info["rows_clean"] = len(d)
    return d, info


def srm(d: pd.DataFrame) -> float:
    """Sample-ratio-mismatch p-value vs a 50/50 split (small p = broken randomisation)."""
    n = d.group.value_counts()
    return float(stats.chisquare([n.get("control", 0), n.get("treatment", 0)]).pvalue)


def ztest(d: pd.DataFrame) -> dict:
    g = d.groupby("group")["converted"].agg(["sum", "count"])
    x1, n1 = g.loc["control"]
    x2, n2 = g.loc["treatment"]
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se0 = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se0
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    # minimum detectable effect at 80% power, alpha 0.05 (two-sided)
    mde = (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) * se0
    return {"control_rate": p1, "treatment_rate": p2, "lift_pp": (p2 - p1) * 100,
            "rel_lift_pct": (p2 / p1 - 1) * 100, "z": z,
            "p_value": float(2 * stats.norm.sf(abs(z))),
            "ci_low_pp": (p2 - p1 - 1.96 * se) * 100, "ci_high_pp": (p2 - p1 + 1.96 * se) * 100,
            "mde_pp": mde * 100, "n_control": int(n1), "n_treatment": int(n2)}


def decide(t: dict, srm_p: float, alpha: float = 0.05) -> str:
    if srm_p < 0.001:
        return "Do not trust: sample ratio mismatch — fix assignment and rerun."
    if t["p_value"] < alpha and t["lift_pp"] > 0:
        return "Launch: significant positive lift."
    if t["p_value"] < alpha:
        return "Do not launch: the new page converts significantly worse."
    return (f"Do not launch: no significant difference (CI {t['ci_low_pp']:+.2f} to "
            f"{t['ci_high_pp']:+.2f} pp); the test could only detect ≥ {t['mde_pp']:.2f} pp.")


def run(path) -> dict:
    d, info = clean(pd.read_csv(path))
    t = ztest(d)
    s = srm(d)
    return {**info, **t, "srm_p": s, "decision": decide(t, s)}
