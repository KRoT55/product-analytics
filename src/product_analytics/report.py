"""Automated KPI report. The numbers always come from SQL; an LLM (optional) only writes
the prose, and every number it writes is checked against the facts before saving."""
from __future__ import annotations

import os
import re

import pandas as pd


def facts(r: dict, ab: dict) -> dict:
    k = r["kpis"].set_index("month")
    last = k.iloc[-1]
    f = r["funnel"]
    late = r["late"].set_index("delivery")
    ret = r["retention"]
    return {
        "month": k.index[-1].strftime("%B %Y"),
        "revenue": round(float(last.revenue)), "revenue_mom_pct": round(float(last.revenue_mom) * 100, 1),
        "orders": int(last.orders), "aov": round(float(last.aov), 2),
        "nov_dec_drop_pct": round(r["decomp"]["revenue_change_pct"], 1),
        "drop_from_orders_pct": round(r["decomp"]["orders_share"] * 100),
        "dec_vs_trend_pct": round(r["trend"]["after_vs_trend_pct"], 1),
        "nov_vs_trend_pct": round(r["trend"]["before_vs_trend_pct"], 1),
        "black_friday_multiple": round(r["spike"]["peak_multiple"], 1),
        "on_time_pct": round(f.on_time / f.delivered * 100, 1),
        "late_review": round(float(late.loc["late > 7 days", "avg_review"]), 2),
        "on_time_review": round(float(late.loc["on time", "avg_review"]), 2),
        "repeat_180_pct": round(float(ret.r180.mean() * 100), 1),
        "ab_lift_pp": round(ab["lift_pp"], 2), "ab_p": round(ab["p_value"], 2),
    }


def template(f: dict, ab: dict) -> str:
    return f"""# KPI report — {f['month']}

**Revenue** R${f['revenue']:,} ({f['revenue_mom_pct']:+}% MoM) · **orders** {f['orders']:,} · **AOV** R${f['aov']}

## The December "drop"
Revenue fell {abs(f['nov_dec_drop_pct'])}% from November to December 2017; {f['drop_from_orders_pct']}% of
that is fewer orders, the rest lower basket size. But November was {f['nov_vs_trend_pct']}% above trend
(Black Friday: the peak day sold {f['black_friday_multiple']}× a normal day), while December was
{f['dec_vs_trend_pct']:+}% vs trend. **December was normal; November was the outlier.**

## What actually needs attention
1. **Retention** — only {f['repeat_180_pct']}% of customers buy again within 180 days.
2. **Late deliveries** — {f['on_time_pct']}% arrive on time; orders > 7 days late average
   {f['late_review']}★ vs {f['on_time_review']}★ on time.
3. **New landing page** — {f['ab_lift_pp']:+} pp conversion, p = {f['ab_p']}. {ab['decision']}
"""


NUM = re.compile(r"(?<![\w.])[-+]?\d[\d,]*\.?\d*")


def unsupported_numbers(text: str, f: dict) -> list[str]:
    """Numbers in `text` that don't match any fact (after normalising commas and signs)."""
    allowed = set()
    for v in f.values():
        if isinstance(v, (int, float)):
            for s in (f"{v}", f"{v:,}", f"{abs(v)}", f"{abs(v):,}", f"{round(v)}", f"{abs(round(v))}"):
                allowed.add(s.replace(",", ""))
    allowed |= {str(i) for i in range(0, 11)} | {"180", "2017", "2018", "30", "90"}
    bad = []
    for m in NUM.findall(text):
        n = m.replace(",", "").lstrip("+-")
        if n and n.rstrip(".") not in allowed:
            bad.append(m)
    return bad


def llm_prose(f: dict, model: str = "claude-haiku-5-5") -> str | None:
    """Optional: Claude rewrites the report for executives. Needs ANTHROPIC_API_KEY."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    import anthropic
    msg = anthropic.Anthropic().messages.create(
        model=model, max_tokens=700,
        system="Write a short executive KPI summary in Markdown. Use ONLY the numbers given; "
               "never compute or invent new numbers.",
        messages=[{"role": "user", "content": str(f)}])
    return "".join(b.text for b in msg.content if b.type == "text")


def build(r: dict, ab: dict) -> tuple[str, dict]:
    f = facts(r, ab)
    text, source = template(f, ab), "template"
    ai = llm_prose(f)
    if ai:
        bad = unsupported_numbers(ai, f)
        if not bad:
            text, source = ai, "claude"
        else:
            text += f"\n> AI draft rejected: unsupported numbers {bad[:5]}\n"
    return text, {"source": source, **f}
