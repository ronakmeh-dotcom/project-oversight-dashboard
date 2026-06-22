# Capital Program — Project Oversight Dashboard

A live construction program monitoring dashboard built for infrastructure advisory professionals.

**Live demo:** [Deploy link here after Streamlit Cloud setup]

---

## What it does

Tracks capital project performance across a program using Earned Value Management (EVM) — the same methodology used by KPMG's Infrastructure Project Advisory teams.

| Feature | Description |
|---------|-------------|
| RAG Status | Auto-calculated Red/Amber/Green from CPI and SPI thresholds |
| Earned Value KPIs | CPI, SPI, EAC, ETC — calculated live from project data |
| Budget vs Actuals | Side-by-side comparison with EAC forecast |
| % Complete Tracking | Planned vs actual physical completion |
| AI Narrative | One-click project status paragraph ready to paste into reports |

## Key metrics explained

- **CPI** (Cost Performance Index) = Earned Value ÷ Actuals. Below 1.0 = trending over budget.
- **SPI** (Schedule Performance Index) = % Complete ÷ Planned % Complete. Below 1.0 = behind schedule.
- **EAC** (Estimate at Completion) = Budget ÷ CPI. The forecasted final cost.
- **ETC** (Estimate to Complete) = EAC − Actuals. How much is left to spend.

## Run locally

```bash
git clone https://github.com/ronakmeh-dotcom/project-oversight-dashboard
cd project-oversight-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Tech stack

- Python 3.9+
- Streamlit (dashboard framework)
- Plotly (interactive charts)
- Pandas (data processing)

## About this project

Built as part of a portfolio targeting KPMG Senior Associate, Infrastructure Project Advisory roles.
Demonstrates: construction program monitoring, EVM analysis, and AI-augmented reporting workflows.

---

*github.com/ronakmeh-dotcom*
