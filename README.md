# Card Authorization Performance Dashboard

An interactive dashboard analysing card authorization (approval) performance, built as a consulting-style case study on **synthetic data**.

**Live demo:** https://vpatelapplication-bot.github.io/Auth_Dashboard/

## What it shows
- Six tabs: Start here guide (how to use, tab map, live worked example), executive summary with auto-generated top-3 recommendations (dollar impact, owner, timing), declines and actions, where it happens, opportunity risk and rules, false declines and customers. Executive/analyst toggle, filter bar (period, channel, region, product, customer, tier, scheme, amount), saved views, top-5-plus-others tables, period-over-period KPIs, what-if recovery, spike alerts and metric definitions
- Daily approval trend with 7-day average
- Decline reason mix, approval by issuer and merchant category, hour-by-weekday heatmap
- Filters for channel (POS / CNP) and region (domestic / cross-border)
- Insights and recommendations (cross-border CNP gap, Issuer D underperformance, Issuer C outage, recoverable revenue)

## Repo layout
- `index.html` – the dashboard (self-contained; Chart.js loaded from cdnjs)
- `data/auth_transactions.csv` – 60,000 synthetic issuer-side authorizations (Dec 2025 to Nov 2026)
- `scripts/generate.py` – regenerates the data and rebuilds `index.html` from `src/template.html`

## Run locally
Open `index.html` in a browser. To regenerate the data: `pip install numpy pandas && python scripts/generate.py`

## Notes
All data is synthetic. Patterns (outage, issuer gap, cross-border decline) were deliberately injected for demonstration. The 30% recovery rate is an assumption.
