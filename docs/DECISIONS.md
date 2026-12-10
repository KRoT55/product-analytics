# Decision log

## 001 — Pick a real drop, not an invented one
Nov → Dec 2017 revenue −26.9% in the actual data. The investigation shows November was +47% above trend (Black Friday, 24 Nov sold 6.1× a median day) and December +1.5% vs trend.

## 002 — DuckDB + SQL files
Each analysis is a `.sql` file run by `data.query`; Python only post-processes. Easy to review, easy to port to a warehouse.

## 003 — Trend baseline = linear fit over the 6 months before
Simple and explainable; a seasonal model is listed as a next step.

## 004 — Funnel on order lifecycle
No sessions in Olist, so: placed → approved → shipped → delivered → on time → 4–5★. Late > 7 days averages 1.7★ vs 4.3★ on time.

## 005 — A/B test hygiene
Remove group/page mismatches (3 893 rows) and duplicate users; check sample ratio (p = 0.95, fine); two-proportion z-test; report CI and minimum detectable effect (0.34 pp). Result: −0.16 pp, p = 0.19 → don't launch.

## 006 — AI KPI report that cannot invent numbers
Numbers come from SQL (`report.facts`). Claude (optional) writes prose; `unsupported_numbers` rejects any draft containing a number not in the facts, and the template is used instead.
