<p align="center"><img src="reports/figures/cover.gif" width="100%" alt="product-analytics cover: monthly revenue with Black Friday spike"></p>

# product-analytics

> *"Revenue dropped 27% last month — what happened?"*
> One business question, the full analyst toolkit: SQL, revenue decomposition, funnel, retention cohorts,
> an A/B test, a KPI dashboard, an AI-written report that can't invent numbers, and a 5-slide story.

![python](https://img.shields.io/badge/python-3.10+-0aac23?style=flat-square&labelColor=07110a) ![sql](https://img.shields.io/badge/SQL-DuckDB-0aac23?style=flat-square&labelColor=07110a&logo=duckdb&logoColor=39ff88) ![tests](https://img.shields.io/badge/tests-11_passing-0aac23?style=flat-square&labelColor=07110a) ![portfolio](https://img.shields.io/badge/%3EK55-portfolio-39ff88?style=flat-square&labelColor=07110a)

**Part of:** [KRoT55 portfolio](https://github.com/KRoT55) · **Known issues:** [ISSUES.md](ISSUES.md)

---

## 🎯 Goal
In December 2017 the Olist marketplace's revenue fell 27% month over month. A dashboard shows the red
number; an analyst has to say **why**, whether it matters, and **what to do**. This project answers that
end to end and turns the answer into recommendations backed by numbers.

## 🧩 Task
- **Input:** ~100k real orders (Olist, Brazil, 2016–2018) and a 290k-user A/B test log.
- **Output:** SQL analyses, decomposition of the drop, funnel, retention cohorts, A/B decision,
  KPI dashboard, [KPI report](reports/kpi_report.md), [5-slide story](reports/story.md).
- **Success metric:** every recommendation traces to a query and a chart; logic verified on synthetic
  data with known answers (11 tests).

## 📦 Data
| Source | Rows | License |
|---|---|---|
| [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (orders, items, customers, products, reviews) | 99 441 orders | CC BY-NC-SA 4.0 |
| Udacity A/B test (`ab_data.csv`) — landing page experiment | 294 478 rows | course dataset |

Revenue = item price + freight of **delivered** orders; months with partial data (before Jan 2017,
after Aug 2018) excluded. A/B data: 3 893 rows where group and page disagree and 1 duplicated user removed.

## 🛠 Implementation
```
CSVs ─► DuckDB views (sql/00_views.sql)
          ├─ 01 monthly KPIs + MoM via LAG, 3-month window ─► decomposition: orders × AOV
          ├─ 02/03 change by category / state                ─► drivers
          ├─ 04 daily revenue around the peak                ─► spike detection
          ├─ 05 lifecycle funnel · 06 late delivery vs review ─► operations
          └─ 07 first-purchase cohorts, repeat within 30/90/180 d ─► retention
ab_data ─► clean · sample-ratio check · two-proportion z-test · CI · MDE ─► decision
facts ─► KPI report (template, or Claude prose with every number verified) ─► story.md
```

| SQL skill | Where |
|---|---|
| JOINs across 5 tables | `00_views.sql` |
| CTEs | `01`, `02`, `07` |
| Window functions (`LAG`, moving average, `SUM() OVER ()`) | `01`, `02` |
| `FILTER` aggregates | `03`, `05` |
| Cohorts with date arithmetic | `07` |

## 🤔 Why this way
| Decision | Alternatives | Why |
|---|---|---|
| DuckDB on CSV files | Postgres, pandas only | real SQL with zero setup; queries are files reviewers can read |
| Log decomposition revenue = orders × AOV | eyeballing | the two shares add up to exactly 100% |
| Compare with trend, not only last month | MoM only | MoM after a holiday spike always looks like a crash |
| Funnel on order lifecycle | web sessions | Olist has no clickstream; lifecycle + reviews still shows where value leaks |
| SRM check + MDE in the A/B test | p-value only | "not significant" means little unless you say what the test could have detected |
| AI report with number validation | let the LLM write freely | an LLM may invent or mis-copy numbers; any number not in the SQL facts rejects the draft |

Full log: [docs/DECISIONS.md](docs/DECISIONS.md).

## 📊 Results
<!-- results:start -->
| Question | Answer |
|---|---|
| Did revenue really collapse in Dec 2017? | **No.** −26.9% vs November, but **+1.5% vs trend**. November was +47.2% (Black Friday, peak day 6.1× normal). |
| Orders or basket size? | 89% of the change is order count. |
| Biggest real problem | Retention: **2.0%** buy again within 180 days. |
| Second problem | Late delivery: on time 91.9%; > 7 days late → 1.73★ vs 4.3★. |
| Launch the new landing page? | Do not launch: no significant difference (CI -0.39 to +0.08 pp); the test could only detect ≥ 0.34 pp. |

![daily](reports/figures/daily.png)
![categories](reports/figures/categories.png)
![funnel](reports/figures/funnel.png)
![retention](reports/figures/retention.png)
![ab test](reports/figures/abtest.png)

Full write-ups: [KPI report](reports/kpi_report.md) · [5-slide story](reports/story.md)
<!-- results:end -->

## 🚀 Run it
```bash
git clone https://github.com/KRoT55/product-analytics && cd product-analytics
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .
python -m product_analytics --download     # ~80 MB from GitHub copies of the datasets
streamlit run app/app.py
pytest -q
```
Optional: `set ANTHROPIC_API_KEY=...` → the KPI report prose is written by Claude and checked number by number.

## 🔭 Next steps
- Seller-level analysis of late deliveries (which sellers/regions to fix first).
- Seasonal baseline model (Prophet / STL) instead of a 6-month linear trend.
- Turn `story.md` into a designed slide deck.

## 💡 What I learned
- "Revenue fell 27%" was true and meaningless: the month before was the outlier.
- The biggest lever wasn't in the question at all — 98% of customers never come back.
- A/B results need the clean-up and the power statement, or the decision is a coin flip with a chart.

---
<sub>Charts styled with [pstyle](https://github.com/KRoT55/pstyle) · data: Olist (CC BY-NC-SA 4.0), Udacity · built by <a href="https://github.com/KRoT55">KRoT55</a></sub>
