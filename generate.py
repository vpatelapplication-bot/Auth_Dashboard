import numpy as np, pandas as pd, json
rng = np.random.default_rng(42)
N = 60000
start = pd.Timestamp('2026-09-01')
day = rng.integers(0, 90, N)
hp = np.array([1,1,1,1,1,2,3,4,5,6,6,7,7,7,6,6,6,7,8,8,7,5,3,2], float); hp /= hp.sum()
hour = rng.choice(24, N, p=hp)
ts = start + pd.to_timedelta(day, 'D') + pd.to_timedelta(hour, 'h') + pd.to_timedelta(rng.integers(0, 3600, N), 's')
cnp = rng.random(N) < 0.55
xb = rng.random(N) < np.where(cnp, 0.18, 0.04)
brand = np.where(rng.random(N) < 0.6, 'Visa', 'Mastercard')
ctype = np.where(rng.random(N) < 0.55, 'Credit', 'Debit')
cats = ['Grocery', 'E-commerce', 'Dining', 'Fuel', 'Travel', 'Electronics', 'Digital services']
cat = rng.choice(len(cats), N, p=[.22, .24, .16, .1, .08, .08, .12])
iss = rng.choice(5, N, p=[.3, .25, .2, .15, .1])
issn = ['Issuer A', 'Issuer B', 'Issuer C', 'Issuer D', 'Issuer E']
mult = np.array([1, 1.3, 0.9, 0.8, 8, 6, 0.5])[cat]
amt = np.round(rng.lognormal(3.4, 0.9, N) * mult, 2)
wk = ts.dayofweek >= 5
inc = (iss == 2) & (day >= 41) & (day <= 47)  # Issuer C outage, 12-18 Oct
p = (0.945 - 0.035*cnp - 0.09*xb - 0.04*(cnp & xb) - 0.02*wk - 0.03*(hour < 5)
     - 0.04*(amt > 300) - 0.07*(iss == 3) - 0.02*(cat == 6) - 0.30*inc)
p = np.clip(p, 0.3, 0.99)
appr = rng.random(N) < p
codes = ['Insufficient funds', 'Suspected fraud', 'Do not honor', 'Issuer unavailable', 'Expired/invalid card', 'Over limit', 'Other']
W = np.tile(np.array([30, 14, 20, 8, 10, 10, 8], float), (N, 1))
W[:, 1] += 18 * (xb & cnp)
W[:, 3] += 80 * inc
W[:, 0] += 8 * (ctype == 'Debit')
W /= W.sum(1, keepdims=True)
ci = (rng.random(N)[:, None] > W.cumsum(1)).sum(1).clip(0, 6)
ms = np.round(rng.lognormal(5.3, 0.35, N) + 2500 * ((ci == 3) & ~appr)).astype(int)
df = pd.DataFrame({
    'txn_id': [f'T{i:06d}' for i in range(N)], 'timestamp': ts, 'amount': amt,
    'card_brand': brand, 'card_type': ctype, 'channel': np.where(cnp, 'CNP', 'POS'),
    'region': np.where(xb, 'Cross-border', 'Domestic'), 'merchant_category': [cats[i] for i in cat],
    'issuer': [issn[i] for i in iss], 'auth_status': np.where(appr, 'Approved', 'Declined'),
    'decline_code': [codes[i] if not a else '' for i, a in zip(ci, appr)], 'response_ms': ms})
df.sort_values('timestamp').to_csv('data/auth_transactions.csv', index=False)

g = pd.DataFrame({'d': day, 'ch': cnp.astype(int), 'rg': xb.astype(int), 'iss': iss, 'cat': cat, 'ci': ci,
                  'dow': ts.dayofweek, 'hr': hour, 'a': appr.astype(int), 'v': amt, 'ms': ms})
g['va'] = g.v * g.a
A = g.groupby(['d', 'ch', 'rg', 'iss']).agg(att=('a', 'size'), app=('a', 'sum'), v=('v', 'sum'), va=('va', 'sum'), ms=('ms', 'sum')).reset_index()
dec = g[g.a == 0]
B = dec.groupby(['ch', 'rg', 'iss', 'ci']).agg(n=('a', 'size'), v=('v', 'sum')).reset_index()
C = g.groupby(['dow', 'hr', 'ch', 'rg']).agg(att=('a', 'size'), app=('a', 'sum')).reset_index()
E = g.groupby(['cat', 'ch', 'rg']).agg(att=('a', 'size'), app=('a', 'sum')).reset_index()
r = lambda d: d.round(0).astype(int).values.tolist()
data = dict(A=r(A), B=r(B), C=r(C), E=r(E), iss=issn, codes=codes, cats=cats, start='2026-09-01')

# insights
ar = lambda m: appr[m].mean() * 100
all_r = appr.mean() * 100
dom_pos = ar(~xb & ~cnp); xb_cnp = ar(xb & cnp)
d_r = ar(iss == 3); oth = ar(iss != 3)
c_inc = ar(inc); c_oth = ar((iss == 2) & ~inc)
lost = inc.sum() * (c_oth - c_inc) / 100
soft = np.isin(ci, [2, 3, 1]) & ~appr
rec = amt[soft].sum() * 0.30
ins = f'''
<div class="ins"><h3>Cross-border card-not-present is the biggest leak</h3>
<p>Approval is {xb_cnp:.1f}% vs {dom_pos:.1f}% for domestic in-store, a {dom_pos-xb_cnp:.1f} pt gap, driven by suspected-fraud declines.</p>
<p class="act">Action: tune fraud rules by BIN and country, and push 3-D Secure with issuer data sharing on this segment.</p></div>
<div class="ins"><h3>Issuer D lags the market</h3>
<p>Issuer D approves {d_r:.1f}% vs {oth:.1f}% for all other issuers, a {oth-d_r:.1f} pt gap that persists across all 90 days.</p>
<p class="act">Action: open an issuer escalation with decline-code evidence and test alternate routing.</p></div>
<div class="ins"><h3>One outage cost an estimated {lost:,.0f} approvals</h3>
<p>Issuer C dropped to {c_inc:.1f}% from {c_oth:.1f}% during 12–18 Oct, with “issuer unavailable” declines spiking.</p>
<p class="act">Action: add real-time approval-rate alerting and automatic failover routing.</p></div>
<div class="ins"><h3>About ${rec/1000:,.0f}K is recoverable in 90 days</h3>
<p>Assuming 30% of “do not honor”, “issuer unavailable” and “suspected fraud” declines can be saved with smart retries and step-up authentication.</p>
<p class="act">Action: pilot cascading retry logic on soft declines.</p></div>'''

html = open('src/template.html').read()
html = html.replace('__DATA__', json.dumps(data, separators=(',', ':'))).replace('__INS__', ins).replace('__ALL__', f'{all_r:.1f}')
open('index.html', 'w').write(html)
print(all_r, dom_pos, xb_cnp, d_r, oth, c_inc, c_oth, lost, rec, len(html))
