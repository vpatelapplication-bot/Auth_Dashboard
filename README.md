# Card Authorization Performance Dashboard

An interactive dashboard analysing card authorization (approval) performance, built as a consulting-style case study on **synthetic data**.

**Live demo:** https://vpatelapplication-bot.github.io/Auth_Dashboard/

## What it shows
- KPIs: approval rate, volume, approved value, response time (last 30 days vs prior 30)
- Daily approval trend with 7-day average
- Decline reason mix, approval by issuer and merchant category, hour-by-weekday heatmap
- Filters for channel (POS / CNP) and region (domestic / cross-border)
- Insights and recommendations (cross-border CNP gap, Issuer D underperformance, Issuer C outage, recoverable revenue)

## Repo layout
- `index.html` – the dashboard (self-contained; Chart.js loaded from cdnjs)
- `data/auth_transactions.csv` – 60,000 synthetic transactions
- `scripts/generate.py` – regenerates the data and rebuilds `index.html` from `src/template.html`

## Run locally
Open `index.html` in a browser. To regenerate the data: `pip install numpy pandas && python scripts/generate.py`

## Notes
All data is synthetic. Patterns (outage, issuer gap, cross-border decline) were deliberately injected for demonstration. The 30% recovery rate is an assumption.
