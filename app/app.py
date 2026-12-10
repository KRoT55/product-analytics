"""KPI dashboard: `streamlit run app/app.py`."""
import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pstyle  # noqa: E402
from product_analytics import data  # noqa: E402

st.set_page_config(page_title="product-analytics · KRoT55", page_icon="📉", layout="wide")
st.markdown("### `krot55@portfolio:~$` product-analytics")
st.caption("Olist marketplace · delivered orders · CC BY-NC-SA 4.0")


@st.cache_resource
def con():
    return data.connect()


k = data.query(con(), "01_monthly_kpis.sql")
last, prev = k.iloc[-1], k.iloc[-2]
c = st.columns(4)
c[0].metric("Revenue", f"R${last.revenue / 1000:,.0f}k", f"{last.revenue_mom * 100:+.1f}% MoM")
c[1].metric("Orders", f"{int(last.orders):,}", f"{last.orders_mom * 100:+.1f}% MoM")
c[2].metric("AOV", f"R${last.aov:.0f}", f"{(last.aov / prev.aov - 1) * 100:+.1f}%")
c[3].metric("Customers", f"{int(last.customers):,}")

pstyle.use()
fig = go.Figure()
fig.add_scatter(x=k.month, y=k.revenue / 1000, name="Revenue", mode="lines+markers")
fig.add_scatter(x=k.month, y=k.revenue_3m_avg / 1000, name="3-month avg", line=dict(dash="dash"))
pstyle.glow_plotly(fig)
pstyle.brand(fig, "Monthly revenue", "R$ thousand, delivered orders", source="Olist",
             project="product-analytics", command="streamlit run app/app.py")
st.plotly_chart(fig, use_container_width=True)

month = st.selectbox("Compare category revenue: month", list(k.month.dt.strftime("%Y-%m-01"))[1:],
                     index=10)
before = (k.month[k.month.dt.strftime("%Y-%m-01") == month].iloc[0] - k.month.diff().iloc[-1]).strftime("%Y-%m-01")
cats = data.query(con(), "02_category_change.sql", before=before, after=month)
st.dataframe(cats.round(2), use_container_width=True)
st.caption("Built by [KRoT55](https://github.com/KRoT55) · charts: pstyle")
