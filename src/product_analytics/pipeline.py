"""python -m product_analytics  -> SQL analyses, A/B test, charts, KPI report, story, README results."""
from __future__ import annotations

import argparse
import json

from . import abtest, analysis, report, viz
from . import config as cfg
from . import data


def story(r, ab, f) -> str:
    """5-slide storyline (Markdown, one `---` per slide) — problem, finding, impact, recommendation."""
    return f"""# Revenue fell {abs(f['nov_dec_drop_pct'])}% in December. Should we panic?
Olist marketplace · delivered orders · Jan 2017 – Aug 2018

---
## 1 · The question
November → December 2017: revenue {f['nov_dec_drop_pct']}%, orders {r['decomp']['orders_change_pct']:.0f}%.
{f['drop_from_orders_pct']}% of the drop is fewer orders; basket size barely moved.

---
## 2 · The finding: November was the outlier
Black Friday's peak day sold **{f['black_friday_multiple']}×** a normal day. November ran {f['nov_vs_trend_pct']}% above trend;
December was **{f['dec_vs_trend_pct']:+}%** vs trend. The "drop" is a return to normal.

---
## 3 · What really costs money
- Only **{f['repeat_180_pct']}%** of customers buy again within 180 days.
- **{100 - f['on_time_pct']:.0f}%** of orders arrive late; > 7 days late → **{f['late_review']}★** (vs {f['on_time_review']}★).

---
## 4 · The landing-page test
{f['ab_lift_pp']:+} pp conversion, p = {f['ab_p']}. {ab['decision']}

---
## 5 · Recommendations
1. Judge months against a seasonal baseline, not the previous month — no December fire drill.
2. Launch a second-purchase programme (post-delivery coupon, reminders) — the biggest growth lever.
3. Fix late deliveries in the worst seller/region pairs — protects ratings and repeat purchase.
"""


def update_readme(f: dict, ab: dict) -> None:
    readme = cfg.ROOT / "README.md"
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    text = readme.read_text(encoding="utf-8")
    if start not in text:
        return
    rows = [
        "| Question | Answer |", "|---|---|",
        f"| Did revenue really collapse in Dec 2017? | **No.** −{abs(f['nov_dec_drop_pct'])}% vs November, but **{f['dec_vs_trend_pct']:+}% vs trend**. November was +{f['nov_vs_trend_pct']}% (Black Friday, peak day {f['black_friday_multiple']}× normal). |",
        f"| Orders or basket size? | {f['drop_from_orders_pct']}% of the change is order count. |",
        f"| Biggest real problem | Retention: **{f['repeat_180_pct']}%** buy again within 180 days. |",
        f"| Second problem | Late delivery: on time {f['on_time_pct']}%; > 7 days late → {f['late_review']}★ vs {f['on_time_review']}★. |",
        f"| Launch the new landing page? | {ab['decision']} |",
    ]
    block = "\n".join([start, *rows, "",
                       "![daily](reports/figures/daily.png)", "![categories](reports/figures/categories.png)",
                       "![funnel](reports/figures/funnel.png)", "![retention](reports/figures/retention.png)",
                       "![ab test](reports/figures/abtest.png)", "",
                       "Full write-ups: [KPI report](reports/kpi_report.md) · [5-slide story](reports/story.md)", end])
    a, b = text.index(start), text.index(end) + len(end)
    readme.write_text(text[:a] + block + text[b:], encoding="utf-8")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="product_analytics")
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--no-readme", action="store_true")
    a, _ = ap.parse_known_args(argv)
    if a.download:
        data.download()
    con = data.connect()
    r = analysis.run(con)
    ab = abtest.run(cfg.DATA_RAW / "ab_data.csv")
    text, meta = report.build(r, ab)

    f = cfg.FIGURES
    viz.cover_png(r, f / "cover.png")
    if not a.no_gif:
        viz.cover_gif(r, f / "cover.gif")
    viz.daily_png(r, f / "daily.png")
    viz.categories_png(r, f / "categories.png")
    viz.funnel_png(r, f / "funnel.png")
    viz.retention_png(r, f / "retention.png")
    viz.abtest_png(ab, f / "abtest.png")

    (cfg.REPORTS / "kpi_report.md").write_text(text, encoding="utf-8")
    (cfg.REPORTS / "story.md").write_text(story(r, ab, meta), encoding="utf-8")
    for k in ("kpis", "categories", "states", "late", "retention"):
        r[k].to_csv(cfg.REPORTS / f"{k}.csv", index=False)
    (cfg.REPORTS / "summary.json").write_text(
        json.dumps({"facts": meta, "abtest": ab, "decomposition": r["decomp"], "spike": r["spike"],
                    "trend": r["trend"]}, indent=2, default=float), encoding="utf-8")
    if not a.no_readme:
        update_readme(meta, ab)
    print(text)


if __name__ == "__main__":
    main()
