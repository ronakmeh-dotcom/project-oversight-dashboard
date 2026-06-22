import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Capital Program Dashboard", layout="wide", page_icon="🏗️")

# ── Styling ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8fafc; }
    .kpi-card { background: white; border-radius: 10px; padding: 16px 20px;
                border-left: 4px solid #00338d; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
    .kpi-label { font-size: 11px; color: #6b7280; font-weight: 600;
                 text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .kpi-value { font-size: 26px; font-weight: 800; color: #111827; }
    .kpi-sub { font-size: 12px; color: #6b7280; margin-top: 2px; }
    .rag-R { background:#fee2e2; color:#991b1b; padding:3px 10px;
             border-radius:4px; font-weight:700; font-size:12px; }
    .rag-A { background:#fef3c7; color:#92400e; padding:3px 10px;
             border-radius:4px; font-weight:700; font-size:12px; }
    .rag-G { background:#d1fae5; color:#065f46; padding:3px 10px;
             border-radius:4px; font-weight:700; font-size:12px; }
    .section-title { font-size:16px; font-weight:700; color:#111827;
                     margin: 20px 0 10px; border-bottom: 2px solid #e5e7eb; padding-bottom:6px; }
    .narrative-box { background:white; border-radius:10px; padding:18px 20px;
                     border:1px solid #e5e7eb; font-size:13px; line-height:1.8; color:#374151; }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data/projects.csv", parse_dates=["start_date", "planned_end", "forecast_end"])
    df["planned_value_m"] = df["budget_m"] * (df["planned_pct_complete"] / 100)
    df["earned_value_m"]  = df["budget_m"] * (df["pct_complete"] / 100)
    df["CPI"] = (df["earned_value_m"] / df["actuals_m"]).round(2)
    df["SPI"] = (df["pct_complete"]   / df["planned_pct_complete"]).round(2)
    df["variance_cost_m"]  = (df["earned_value_m"] - df["actuals_m"]).round(2)
    df["variance_sched_pct"] = (df["pct_complete"] - df["planned_pct_complete"]).round(1)
    df["EAC_m"] = (df["budget_m"] / df["CPI"]).round(2)
    df["ETC_m"] = (df["EAC_m"] - df["actuals_m"]).round(2)

    def rag(row):
        if row["CPI"] < 0.9 or row["SPI"] < 0.85:  return "R"
        if row["CPI"] < 0.97 or row["SPI"] < 0.95: return "A"
        return "G"

    df["RAG"] = df.apply(rag, axis=1)
    return df

df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/9/9d/KPMG_logo.svg/320px-KPMG_logo.svg.png", width=120)
    st.markdown("### Filters")
    sectors = ["All"] + sorted(df["sector"].unique().tolist())
    sel_sector = st.selectbox("Sector", sectors)
    sel_rag    = st.multiselect("RAG Status", ["R", "A", "G"], default=["R", "A", "G"])
    st.markdown("---")
    st.markdown("**Report Period:** December 2024")
    st.markdown("**Prepared by:** Infrastructure Project Advisory")

filtered = df[df["RAG"].isin(sel_rag)]
if sel_sector != "All":
    filtered = filtered[filtered["sector"] == sel_sector]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🏗️ Capital Program — Project Oversight Dashboard")
st.markdown(f"*Report period: December 2024 &nbsp;|&nbsp; {len(filtered)} projects displayed*")

# ── KPI Row ───────────────────────────────────────────────────────────────────
total_budget  = filtered["budget_m"].sum()
total_actuals = filtered["actuals_m"].sum()
total_ev      = filtered["earned_value_m"].sum()
avg_cpi       = (total_ev / total_actuals).round(2) if total_actuals else 0
avg_spi       = filtered["SPI"].mean().round(2)
total_eac     = filtered["EAC_m"].sum()
cost_var      = total_ev - total_actuals
red_count     = (filtered["RAG"] == "R").sum()

cols = st.columns(6)
kpis = [
    ("Total Budget",     f"${total_budget:.0f}M",   "Approved program budget"),
    ("Actuals to Date",  f"${total_actuals:.0f}M",  f"Earned value: ${total_ev:.0f}M"),
    ("Avg CPI",          f"{avg_cpi:.2f}",          "< 1.0 = over budget trend"),
    ("Avg SPI",          f"{avg_spi:.2f}",          "< 1.0 = behind schedule"),
    ("EAC (Forecast)",   f"${total_eac:.0f}M",      f"Variance: ${cost_var:+.0f}M EV"),
    ("🔴 Red Projects",  str(int(red_count)),        "Require immediate action"),
]
for col, (label, value, sub) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

# ── RAG Table ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Project Status Summary</div>', unsafe_allow_html=True)

display = filtered[[
    "project_name","sector","contract_type","budget_m","actuals_m",
    "pct_complete","planned_pct_complete","CPI","SPI","EAC_m","RAG"
]].copy()
display.columns = [
    "Project","Sector","Contract","Budget $M","Actuals $M",
    "% Complete","Planned %","CPI","SPI","EAC $M","RAG"
]

def color_rag(val):
    colors = {"R": "background-color:#fee2e2;color:#991b1b;font-weight:700",
              "A": "background-color:#fef3c7;color:#92400e;font-weight:700",
              "G": "background-color:#d1fae5;color:#065f46;font-weight:700"}
    return colors.get(val, "")

def color_cpi(val):
    if val < 0.9:  return "color:#dc2626;font-weight:700"
    if val < 0.97: return "color:#d97706;font-weight:700"
    return "color:#059669;font-weight:700"

styled = (display.style
    .applymap(color_rag, subset=["RAG"])
    .applymap(color_cpi, subset=["CPI","SPI"])
    .format({"Budget $M": "${:.1f}", "Actuals $M": "${:.1f}", "EAC $M": "${:.1f}",
             "% Complete": "{:.0f}%", "Planned %": "{:.0f}%",
             "CPI": "{:.2f}", "SPI": "{:.2f}"})
)
st.dataframe(styled, use_container_width=True, hide_index=True)

# ── Charts Row ────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Program Analytics</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)

with c1:
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Budget", x=filtered["project_name"],
                         y=filtered["budget_m"], marker_color="#93c5fd"))
    fig.add_trace(go.Bar(name="Actuals", x=filtered["project_name"],
                         y=filtered["actuals_m"], marker_color="#1d4ed8"))
    fig.add_trace(go.Bar(name="EAC", x=filtered["project_name"],
                         y=filtered["EAC_m"], marker_color="#dc2626", opacity=0.6))
    fig.update_layout(title="Budget vs Actuals vs EAC ($M)",
                      barmode="group", height=320, plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=filtered["project_name"], y=filtered["planned_pct_complete"],
                              mode="lines+markers", name="Planned %",
                              line=dict(color="#93c5fd", dash="dash"), marker=dict(size=8)))
    fig2.add_trace(go.Scatter(x=filtered["project_name"], y=filtered["pct_complete"],
                              mode="lines+markers", name="Actual %",
                              line=dict(color="#1d4ed8"), marker=dict(size=8)))
    fig2.update_layout(title="Planned vs Actual % Complete",
                       height=320, plot_bgcolor="white", yaxis_title="% Complete",
                       legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig2, use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    fig3 = px.scatter(filtered, x="CPI", y="SPI", color="RAG", size="budget_m",
                      hover_name="project_name", text="project_name",
                      color_discrete_map={"R":"#dc2626","A":"#d97706","G":"#059669"},
                      title="CPI vs SPI (bubble size = budget)")
    fig3.add_hline(y=1.0, line_dash="dot", line_color="gray")
    fig3.add_vline(x=1.0, line_dash="dot", line_color="gray")
    fig3.update_traces(textposition="top center", textfont_size=9)
    fig3.update_layout(height=320, plot_bgcolor="white")
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    rag_counts = filtered["RAG"].value_counts().reset_index()
    rag_counts.columns = ["RAG","Count"]
    fig4 = px.pie(rag_counts, names="RAG", values="Count",
                  color="RAG", color_discrete_map={"R":"#dc2626","A":"#f59e0b","G":"#10b981"},
                  title="RAG Distribution")
    fig4.update_layout(height=320)
    st.plotly_chart(fig4, use_container_width=True)

# ── AI Narrative ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">AI-Generated Status Narrative</div>', unsafe_allow_html=True)

sel_proj = st.selectbox("Select project to generate narrative", filtered["project_name"].tolist())
row = filtered[filtered["project_name"] == sel_proj].iloc[0]

if st.button("Generate Status Narrative", type="primary"):
    rag_text = {"R": "RED — requires immediate management attention",
                "A": "AMBER — monitor closely, action may be required",
                "G": "GREEN — performing within acceptable thresholds"}[row["RAG"]]
    sched_dir = "behind" if row["SPI"] < 1 else "ahead of"
    cost_dir  = "over"   if row["CPI"] < 1 else "under"

    narrative = f"""
**{row['project_name']} — Project Status Narrative | December 2024**

**Overall Status: {rag_text}**

The {row['project_name']} is currently reporting a CPI of **{row['CPI']:.2f}** and SPI of **{row['SPI']:.2f}**,
indicating the project is trending {cost_dir} budget and {sched_dir} schedule.
As of the reporting period, the project has achieved **{row['pct_complete']:.0f}% physical completion**
against a planned completion of **{row['planned_pct_complete']:.0f}%**,
representing a schedule variance of **{row['variance_sched_pct']:+.1f} percentage points**.

Actuals to date total **${row['actuals_m']:.1f}M** against an approved budget of **${row['budget_m']:.1f}M**.
Applying the current CPI to remaining scope, the Estimate at Completion (EAC) is projected at
**${row['EAC_m']:.1f}M**, with an Estimate to Complete (ETC) of **${row['ETC_m']:.1f}M**.
{"This indicates a potential cost overrun and the project team should provide a recovery plan at the next reporting cycle." if row["CPI"] < 0.97 else "Cost performance remains within acceptable variance thresholds."}

{"Recommended actions: (1) Request updated schedule recovery plan from contractor, (2) Review outstanding change orders for schedule impact, (3) Escalate to Program Director for review." if row["RAG"] == "R" else "Monitoring: Continue standard reporting cadence. Review contractor's updated schedule at next site visit."}
    """
    st.markdown(f'<div class="narrative-box">{narrative}</div>', unsafe_allow_html=True)
    st.caption("✏️ Edit this narrative before including in your client report. AI provides the first draft — you provide the judgment.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;font-size:11px;color:#9ca3af'>"
    "Capital Program Oversight Dashboard · Infrastructure Project Advisory · "
    "Built with Streamlit + Python · github.com/ronakmeh-dotcom"
    "</div>", unsafe_allow_html=True
)
