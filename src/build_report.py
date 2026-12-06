"""Run the SQL files, draw charts, and assemble a self-contained HTML report."""
import base64
import html
import io
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB, SQL_DIR, OUT = ROOT / "data" / "retail.db", ROOT / "sql", ROOT / "reports"
(OUT / "charts").mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
BLUE, ORANGE = "#2563eb", "#f97316"

con = sqlite3.connect(DB)
def q(name):
    sql = (SQL_DIR / name).read_text()
    return pd.read_sql_query(sql, con), sql

def save(fig, name):
    path = OUT / "charts" / f"{name}.png"
    fig.savefig(path, dpi=130, bbox_inches="tight")
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()

sections, insights = [], []

# KPIs
kpi, _ = q("00_kpis.sql"); k = kpi.iloc[0]
kpi_html = "".join(f'<div class="kpi"><span>{l}</span><b>{v}</b></div>' for l, v in [
    ("Revenue", f"${k.revenue:,.0f}"), ("Profit", f"${k.profit:,.0f}"),
    ("Margin", f"{100*k.profit/k.revenue:.1f}%"), ("Orders", f"{int(k.orders):,}"),
    ("Customers", f"{int(k.customers):,}")])

# Q1 trend
df, sql = q("01_monthly_revenue_growth.sql")
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(df.month, df.revenue, color=BLUE, marker="o", ms=3)
ax.set_xticks(df.month[::3]); ax.tick_params(axis="x", rotation=45)
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:.0f}k"); ax.set_title("Monthly revenue")
peak = df.loc[df.revenue.idxmax()]; low = df.loc[df.revenue.idxmin()]
insights.append(f"Revenue peaked in <b>{peak.month}</b> (${peak.revenue:,.0f}) and bottomed in <b>{low.month}</b> (${low.revenue:,.0f}).")
sections.append(("1. Revenue trend and month-over-month growth", save(fig, "revenue_trend"), df.tail(6), sql,
                 "Track seasonality: plan inventory and promotions around the peak and soft months."))

# Q2 products
df, sql = q("02_top_products_profit.sql")
fig, ax = plt.subplots(figsize=(9, 3.8))
d = df.sort_values("profit")
ax.barh(d.product_name, d.profit, color=BLUE)
ax.xaxis.set_major_formatter(lambda v, _: f"${v/1000:.0f}k"); ax.set_title("Top 10 products by profit")
t = df.iloc[0]
insights.append(f"<b>{t.product_name}</b> is the most profitable product (${t.profit:,.0f}); the top 3 generate {100*df.profit[:3].sum()/df.profit.sum():.0f}% of top-10 profit.")
sections.append(("2. Most profitable products", save(fig, "top_products"), df, sql,
                 "Protect stock and visibility of the top earners; review low-margin high-volume items."))

# Q3 region x category heatmap
df, sql = q("03_region_category_revenue.sql")
pv = df.pivot(index="region", columns="category", values="revenue")
fig, ax = plt.subplots(figsize=(7, 3.4))
im = ax.imshow(pv.values, cmap="Blues")
ax.set_xticks(range(len(pv.columns)), pv.columns); ax.set_yticks(range(len(pv.index)), pv.index)
for i in range(pv.shape[0]):
    for j in range(pv.shape[1]):
        ax.text(j, i, f"{pv.values[i, j]/1000:.0f}k", ha="center", va="center", fontsize=9)
ax.set_title("Revenue by region and category"); ax.spines[:].set_visible(False)
best = df.loc[df.revenue.idxmax()]
insights.append(f"Strongest region-category pair: <b>{best.region} / {best.category}</b> (${best.revenue:,.0f}).")
sections.append(("3. Region × category performance", save(fig, "region_category"), pv.reset_index().round(0), sql,
                 "Allocate marketing budget toward strong pairs; investigate weak cells for distribution gaps."))

# Q4 segments
df, sql = q("04_customer_segments.sql")
fig, ax = plt.subplots(figsize=(6, 3.4))
ax.bar(df.segment, df.avg_spend, color=[BLUE, ORANGE, "#10b981"][:len(df)])
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:.0f}k"); ax.set_title("Average spend per customer by segment")
s = df.iloc[0]
insights.append(f"<b>{s.segment}</b> customers spend the most on average (${s.avg_spend:,.0f}).")
sections.append(("4. Customer segments", save(fig, "segments"), df, sql,
                 "Build loyalty offers for top-quartile customers; nurture below-average ones."))

# Q5 discounts
df, sql = q("05_discount_vs_profit.sql")
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.plot(df.discount_pct, df.margin_pct, color=ORANGE, marker="o")
ax.set_xlabel("Discount (%)"); ax.set_ylabel("Profit margin (%)"); ax.set_title("Profit margin by discount level")
m0, m30 = df.margin_pct.iloc[0], df.margin_pct.iloc[-1]
insights.append(f"Margin falls from <b>{m0:.1f}%</b> (no discount) to <b>{m30:.1f}%</b> at {int(df.discount_pct.iloc[-1])}% discount.")
sections.append(("5. Do discounts hurt profit?", save(fig, "discount_margin"), df, sql,
                 "Cap deep discounts unless they clearly lift volume enough to offset the margin loss."))

# HTML
body = "".join(
    f"<section><h2>{t}</h2><img src='data:image/png;base64,{img}'>"
    f"<p class='rec'><b>Recommendation:</b> {rec}</p>"
    f"{tbl.to_html(index=False, border=0, classes='t')}"
    f"<details><summary>View SQL</summary><pre>{html.escape(sql)}</pre></details></section>"
    for t, img, tbl, sql, rec in sections)

page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sales Analytics Report</title><style>
body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;color:#1f2937}}
.kpis{{display:flex;gap:12px;flex-wrap:wrap}}.kpi{{flex:1;min-width:130px;background:#f3f4f6;border-radius:10px;padding:14px}}
.kpi span{{display:block;font-size:12px;color:#6b7280}}.kpi b{{font-size:22px}}
section{{margin:2.5rem 0}}img{{max-width:100%}}.rec{{background:#eff6ff;padding:10px 14px;border-radius:8px}}
.t{{border-collapse:collapse;font-size:13px;width:100%;overflow-x:auto;display:block}}.t th,.t td{{padding:5px 10px;text-align:left;border-bottom:1px solid #e5e7eb}}
pre{{background:#111827;color:#e5e7eb;padding:12px;border-radius:8px;overflow-x:auto;font-size:12px}}
</style><h1>Sales Analytics Report</h1><p>SQL-driven analysis of 2023-2024 retail orders (SQLite, synthetic data).</p>
<div class="kpis">{kpi_html}</div><h2>Key insights</h2><ul>{''.join(f'<li>{i}</li>' for i in insights)}</ul>{body}</html>"""
(OUT / "report.html").write_text(page, encoding="utf-8")
print("Wrote", OUT / "report.html")
