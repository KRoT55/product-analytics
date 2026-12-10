"""Charts through pstyle (KRoT55 Terminal style)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

import pstyle
from pstyle import palette as P

PROJECT = "product-analytics"
SRC = "Olist Brazilian e-commerce, delivered orders (CC BY-NC-SA 4.0)"


def _months(ax, k):
    idx = list(range(len(k)))
    ax.set_xticks(idx[::2], [m.strftime("%b %y") for m in k.month][::2])


def cover_gif(r, path: Path) -> Path:
    k = r["kpis"]
    t = r["trend"]
    x = np.arange(len(k))
    nov = int(np.where(k.month == pd.Timestamp("2017-11-01"))[0][0])

    def setup(ax):
        _months(ax, k)
        ax.set_ylabel("revenue, R$ thousand")
        ax.annotate("Black Friday", (nov, k.revenue.iloc[nov] / 1000), xytext=(-110, 6),
                    textcoords="offset points", color=P.NEON, fontsize=9, family=P.FONT,
                    arrowprops=dict(arrowstyle="-", color=P.NEON, lw=0.8))
    pstyle.animate_lines(
        x, {"Revenue": k.revenue.to_numpy() / 1000, "3-month avg": k.revenue_3m_avg.to_numpy() / 1000},
        "Revenue fell 27% — or did it?", "monthly revenue, delivered orders · R$ thousand",
        source=SRC, project=PROJECT,
        kpis=[(f"{r['decomp']['revenue_change_pct']:.0f}%", "Nov→Dec"),
              (f"{t['after_vs_trend_pct']:+.1f}%", "Dec vs trend")],
        path=path, fmt="{:.0f}k", styles={"3-month avg": {"ls": (0, (3, 2)), "lw": 1.6}},
        setup=setup, command="python -m product_analytics --question revenue-drop")
    return path


def cover_png(r, path: Path) -> Path:
    k = r["kpis"]
    t = r["trend"]
    fig, ax = pstyle.figure("Revenue fell 27% — or did it?", "monthly revenue, delivered orders · R$ thousand",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{r['decomp']['revenue_change_pct']:.0f}%", "Nov→Dec"),
                                  (f"{t['after_vs_trend_pct']:+.1f}%", "Dec vs trend")],
                            command="python -m product_analytics --question revenue-drop")
    x = np.arange(len(k))
    ax.plot(x, k.revenue / 1000, label="Revenue")
    ax.plot(x, k.revenue_3m_avg / 1000, label="3-month avg", ls=(0, (3, 2)), lw=1.6)
    ax.set_xlim(0, len(x) + 2.5)
    pstyle.glow(ax, ax.get_lines()[:1])
    pstyle.label_ends(ax, fmt="{:.0f}k")
    _months(ax, k)
    ax.set_ylabel("revenue, R$ thousand")
    pstyle.save(fig, path)
    return path


def daily_png(r, path: Path) -> Path:
    d = r["daily"].copy()
    d["day"] = pd.to_datetime(d.day)
    s = r["spike"]
    fig, ax = pstyle.figure("One day explains the spike", "daily revenue, Nov–Dec 2017 · R$ thousand",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{s['peak_multiple']:.1f}×", "normal day"),
                                  (f"R${s['excess_revenue'] / 1000:.0f}k", "excess")],
                            command="python -m product_analytics --daily")
    x = np.arange(len(d))
    for i, (v, day) in enumerate(zip(d.revenue / 1000, d.day)):
        c = P.SERIES[1] if str(day.date()) in s["spike_days"] else P.SERIES[0]
        ax.add_patch(Rectangle((i - 0.35, 0), 0.7, v, color=c, alpha=0.9, zorder=3))
    ax.axhline(s["median_day"] / 1000, color=P.INK2, lw=1, ls=(0, (3, 2)))
    ax.text(len(d) - 1, s["median_day"] / 1000, " Nov median day", color=P.INK2, fontsize=8.5,
            va="bottom", ha="right", family=P.FONT)
    ax.set_xlim(-1, len(d))
    ax.set_ylim(0, d.revenue.max() / 1000 * 1.1)
    ticks = [i for i, day in enumerate(d.day) if day.day in (1, 15)]
    ax.set_xticks(ticks, [d.day.iloc[i].strftime("%d %b") for i in ticks])
    ax.set_ylabel("R$ thousand")
    ax.grid(axis="x", visible=False)
    pstyle.save(fig, path)
    return path


def categories_png(r, path: Path) -> Path:
    c = r["categories"].head(8).iloc[::-1]
    fig, ax = pstyle.figure("Where November's extra revenue came from",
                            "revenue change Nov → Dec 2017 by category, R$ thousand",
                            source=SRC, project=PROJECT, command="python -m product_analytics --by category",
                            rect=pstyle.plot_rect(left=0.12, right=0.04, bottom=0.03))
    v = c.delta / 1000
    ax.barh(range(len(c)), v, color=P.DIVERGING[1], height=0.6, zorder=3)
    for i, (val, sh) in enumerate(zip(v, c.share_of_change)):
        ax.text(val - 0.8, i, f"{val:.0f}k ({sh * 100:.0f}%)", va="center", ha="right", fontsize=9.5,
                color=P.INK, family=P.FONT, fontweight="bold")
    ax.set_yticks(range(len(c)), [s.replace("_", " ") for s in c.category])
    ax.set_xlim(v.min() * 1.45, 0)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("R$ thousand")
    pstyle.save(fig, path)
    return path


def funnel_png(r, path: Path) -> Path:
    f = r["funnel"]
    stages = ["placed", "approved", "shipped", "delivered", "on_time", "happy"]
    labels = ["placed", "approved", "shipped", "delivered", "on time", "review 4-5/5"]
    vals = [int(f[s]) for s in stages]
    late = r["late"].set_index("delivery")
    fig, ax = pstyle.figure("Where orders leak", "order lifecycle, Jan 2017 – Aug 2018",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{late.loc['on time', 'avg_review']:.1f}/5", "on time"),
                                  (f"{late.loc['late > 7 days', 'avg_review']:.1f}/5", "late >7d")],
                            command="python -m product_analytics --funnel",
                            rect=pstyle.plot_rect(left=0.08, right=0.04, bottom=0.03))
    for i, (lab, v) in enumerate(zip(labels[::-1], vals[::-1])):
        ax.barh(i, v / 1000, color=P.SERIES[0], alpha=0.55 + 0.45 * (i / 5), height=0.62, zorder=3)
        ax.text(v / 1000 + 1, i, f"{v / 1000:.1f}k  ({v / vals[0] * 100:.0f}%)", va="center",
                fontsize=10, color=P.INK, family=P.FONT, fontweight="bold")
    ax.set_yticks(range(6), labels[::-1])
    ax.set_xlim(0, vals[0] / 1000 * 1.3)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("orders, thousand")
    pstyle.save(fig, path)
    return path


def retention_png(r, path: Path) -> Path:
    ret = r["retention"].copy()
    fig, ax = pstyle.figure("Almost nobody comes back", "share of customers buying again after their first order, by cohort",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{ret.r180.mean() * 100:.1f}%", "repeat in 180d")],
                            command="python -m product_analytics --retention")
    x = np.arange(len(ret))
    for col, lab in [("r180", "within 180 days"), ("r90", "within 90 days"), ("r30", "within 30 days")]:
        ax.plot(x, ret[col] * 100, label=lab, marker="o", ms=4)
    ax.set_xlim(0, len(x) + 3)
    pstyle.glow(ax)
    pstyle.label_ends(ax, fmt="{:.1f}%")
    ax.set_xticks(x[::2], [m.strftime("%b %y") for m in ret.cohort][::2])
    ax.set_ylim(0, ret.r180.max() * 100 * 1.25)
    ax.set_ylabel("% of cohort")
    pstyle.save(fig, path)
    return path


def abtest_png(ab: dict, path: Path) -> Path:
    fig, ax = pstyle.figure("New landing page: launch?", f"conversion difference, treatment − control · n={ab['rows_clean']:,}",
                            source="Udacity A/B test dataset", project=PROJECT,
                            kpis=[(f"{ab['lift_pp']:+.2f}pp", "lift"), (f"p={ab['p_value']:.2f}", "two-sided")],
                            command="python -m product_analytics --abtest")
    ax.axvline(0, color=P.INK2, lw=1)
    ax.axvspan(-ab["mde_pp"], ab["mde_pp"], color=P.INK2, alpha=0.08)
    ax.hlines(0, ab["ci_low_pp"], ab["ci_high_pp"], color=P.SERIES[1], lw=4, zorder=3)
    ax.scatter([ab["lift_pp"]], [0], s=120, color=P.SERIES[1], edgecolor=P.SURFACE, linewidth=2, zorder=4)
    ax.text(ab["lift_pp"], 0.25, f"{ab['lift_pp']:+.2f} pp  [95% CI {ab['ci_low_pp']:+.2f} … {ab['ci_high_pp']:+.2f}]",
            ha="center", fontsize=10.5, color=P.INK, family=P.FONT, fontweight="bold")
    ax.text(0, -0.35, f"shaded: smallest effect the test could detect (±{ab['mde_pp']:.2f} pp)",
            ha="center", fontsize=9, color=P.INK2, family=P.FONT)
    ax.text(0, -0.6, ab["decision"].split(":")[0], ha="center", fontsize=12, color=P.NEON,
            family=P.FONT, fontweight="bold")
    ax.set_ylim(-0.8, 0.6)
    ax.set_xlim(-0.6, 0.6)
    ax.set_yticks([])
    ax.set_xlabel("percentage points")
    pstyle.save(fig, path)
    return path
