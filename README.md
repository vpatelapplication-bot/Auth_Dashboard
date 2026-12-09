# Card Authorization Performance Dashboard

An interactive dashboard analysing card authorization (approval) performance, built as a consulting-style case study on **synthetic data**.

**Live demo:** https://vpatelapplication-bot.github.io/Auth_Dashboard/

## What it shows
- Eleven pages: executive overview, decline deep dive, channel and transaction, merchant and geography, product and portfolio, opportunity prioritization, false declines and revenue, soft declines and retries, risk rules and routing, network and markets, impact tracker and scorecard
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
