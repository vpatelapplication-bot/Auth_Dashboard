import numpy as np, pandas as pd, json
rng = np.random.default_rng(7); N = 60000
start = pd.Timestamp('2025-12-01'); day = rng.integers(0, 365, N)
hp = np.array([1,1,1,1,1,2,3,4,5,6,6,7,7,7,6,6,6,7,8,8,7,5,3,2], float); hp /= hp.sum()
hour = rng.choice(24, N, p=hp)
ts = start + pd.to_timedelta(day, 'D') + pd.to_timedelta(hour, 'h') + pd.to_timedelta(rng.integers(0, 3600, N), 's')
chn = ['Card present', 'E-commerce', 'Recurring', 'Contactless', 'Digital wallet', 'ATM']
ch = rng.choice(6, N, p=[.24, .28, .1, .2, .12, .06]); cnp = np.array([0,1,1,0,1,0])[ch] == 1
xb = rng.random(N) < np.where(cnp, .16, .04)
mcc = ['Grocery','Dining','Fuel','Travel','Retail e-commerce','Electronics','Digital services','Utilities','Healthcare','Subscriptions']
m = rng.choice(10, N, p=[.2,.13,.08,.1,.16,.07,.09,.06,.05,.06]); merch = m*2 + rng.integers(0, 2, N)
merchn = [f'{mcc[i//2]} merchant {i%2+1}' for i in range(20)]
acq = rng.choice(5, N, p=[.3,.25,.2,.15,.1]); acqn = [f'Acquirer {i+1}' for i in range(5)]
ctn = ['Domestic','United Kingdom','Germany','UAE','Singapore','United States','Thailand','Turkey']
ctry = np.where(xb, rng.integers(1, 8, N), 0)
ct = (rng.random(N) < .45).astype(int); sg = (rng.random(N) < .15).astype(int); tier = rng.choice(4, N, p=[.4,.3,.2,.1])
tok = ((ch == 4) | ((rng.random(N) < .15) & (ch != 5))).astype(int)
amt = np.round(rng.lognormal(3.4, 0.9, N) * np.array([1,1,1,9,1.4,7,.5,1,2,.4])[m]).clip(1, 5000).astype(int)
# new dimensions
sch = rng.choice(4, N, p=[.5,.35,.1,.05]); cur = np.where(xb, rng.choice([1,2,3,4], N, p=[.4,.25,.15,.2]), 0)
cs = np.where(xb, rng.choice(4, N, p=[.3,.35,.25,.1]), rng.choice(4, N, p=[.86,.02,.06,.06]))
hv = (rng.random(N) < np.where(cs == 0, .17, .08)).astype(int); newm = (rng.random(N) < np.where(cs == 3, .7, .22)).astype(int); newc = (rng.random(N) < .07).astype(int)
lat = rng.normal(0, 1, N) + .8*(cnp & xb) + .6*newc + .3*newm + .3*(amt > 250)
band = np.searchsorted(np.quantile(lat, [.55, .75, .87, .96]), lat)
inc = (day >= 250) & (day <= 256)
pm = (.955 + np.array([0,-.06,-.04,.005,-.01,-.02])[ch] - .08*xb - .05*(cnp & xb) - .015*ct + .01*sg + .015*tok - .03*(amt > 250) - .02*(hour < 5)
      + np.array([0,0,0,-.03,0,-.03,-.02,0,0,-.02])[m] + np.array([0,0,-.01,-.04,-.1])[band] - .02*(sch == 3) - .01*(cur > 0) + rng.normal(0, .004, N))
pen = (np.where(day >= 196, .07, .11)*(cnp & xb) + .03*(xb & ~cnp) + .025*(acq == 3)*(day < 304) + .025*np.isin(m, [3, 5]) + .02*(amt > 500)
       + .035*((ct == 1) & (ch == 2)) + .12*inc + np.array([0,0,.005,.02,.06])[band] + .02*(sch == 2))
pb = np.clip(pm, .3, .995); p = np.clip(pm - pen, .2, .99)
u = rng.random(N); appr = u < p; rec = (~appr) & (u < pb)
rsn = ['Insufficient funds','Exceeds credit limit','Do not honor','Suspected fraud','Restricted card','Invalid/expired card','Incorrect PIN','CVV/CVC failure','Authentication failure','Technical/system','Other']
W = np.tile([28,6,18,10,4,8,5,4,6,5,6], (N, 1)).astype(float)
W[:,3] += 20*(cnp & xb); W[:,8] += 8*(cnp & xb) + 3*cnp; W[:,7] += 6*cnp; W[:,6] += 10*(ch == 5) + 5*(ch == 0)
W[:,0] += 14*(ct == 1); W[:,1] *= (ct == 0); W[:,5] += 10*(ch == 2); W[:,9] += 300*inc; W[:,2] += 8*(m == 3); W[:,1] += 5*(amt > 250)*(ct == 0)
W[:,[0,1,4,5,6]] *= np.where(rec, .15, 1)[:, None]   # excess declines vs benchmark come mostly from judgement-based reasons
ri = (rng.random(N)[:, None] > (W / W.sum(1, keepdims=True)).cumsum(1)).sum(1).clip(0, 10)
rs = np.where(appr, -1, ri)
fraud = appr & (rng.random(N) < np.where(cnp & xb, .022, np.where(cnp, .0055, .0015))*np.array([.5,.8,1.2,2.5,4])[band])
# rules, false declines, retries, customer return
Wr = np.zeros((N, 7)); r3 = rs == 3; Wr[r3] = [0,3,1,1,2,3,0]
Wr[:,2] += 6*(r3 & cnp & xb); Wr[:,3] += 3*(r3 & (amt > 250)); Wr[:,4] += 3*(r3 & (newc == 1))
Wr[rs == 2] = [0,0,0,1,1,6,0]; Wr[rs == 7] = [0,0,0,0,0,0,1]; Wr[rs == 8] = [0,0,0,0,0,0,1]
tot = Wr.sum(1); rule = np.where(tot > 0, (rng.random(N)[:, None] > (Wr/np.where(tot > 0, tot, 1)[:, None]).cumsum(1)).sum(1).clip(0, 6), 0)
fd = np.where(rs == 9, 1, ((rule > 0) & (rng.random(N) < np.array([0,.28,.4,.45,.25,.32,.4])[rule])).astype(int))
soft = (rs >= 0) & ~np.isin(rs, [3,4,5]); cls = np.where(rs == 9, 0, np.where(rs == 0, 1, 2))
retried = soft & (day >= 243) & (rng.random(N) < np.where(rs == 9, .85, .55))
dly = (rng.random(N)[:, None] > np.array([[.6,.25,.1,.05],[.1,.15,.35,.4],[.2,.35,.3,.15]])[cls].cumsum(1)).sum(1).clip(0, 3)
sp = np.clip(np.array([.25,.1,.3,0,0,0,.5,.4,.35,.8,.3])[rs.clip(0)] * np.array([[1,.8,.5,.3],[.3,.6,1,1.2],[.7,1,.9,.6]])[cls, dly], 0, .95)
retry = np.where(retried, np.where(rng.random(N) < sp, 1, 2), 0); dcol = np.where(retried, dly, -1)
rp = np.array([[.08,.35,.35,.22],[.25,.2,.3,.25],[.2,.25,.3,.25],[.38,.1,.25,.27]])[cs]
ret = np.where(fd == 1, (rng.random(N)[:, None] > rp.cumsum(1)).sum(1).clip(0, 3), -1)
dd = start + pd.to_timedelta(np.arange(365), 'D'); mo = (dd.year*12 + dd.month); mo = (mo - mo.min()).tolist()
lab = [dd[mo.index(i)].strftime('%b %y') for i in range(12)]
rows = np.column_stack([day, ch, xb, m, merch, acq, ctry, ct, sg, tier, tok, amt, rs, np.round(pb*1000), fraud, rec, sch, cur, cs, hv, newm, newc, band, rule, retry, dcol, ret, fd]).astype(int)
data = dict(rows=rows.tolist(), ch=chn, rs=rsn, mcc=mcc, merch=merchn, acq=acqn, ctry=ctn, mo=mo, lab=lab, start='2025-12-01')
L = dict(sch=['Visa','Mastercard','Local scheme','Other international'], cur=['Local currency','USD','EUR','GBP','Other'], cs=['Established customer','Traveller','Expat','First-time shopper'],
         band=['Very low','Low','Medium','High','Very high'], rule=['Not rule-driven','Velocity rule','Cross-border CNP rule','High-ticket rule','New-card rule','ML risk score','Authentication rule'])
pd.DataFrame({'txn_id': [f'T{i:06d}' for i in range(N)], 'timestamp': ts, 'channel': [chn[i] for i in ch], 'region': np.where(xb, 'Cross-border', 'Domestic'),
  'mcc': [mcc[i] for i in m], 'merchant': [merchn[i] for i in merch], 'acquirer': [acqn[i] for i in acq], 'merchant_country': [ctn[i] for i in ctry],
  'card_type': np.where(ct, 'Debit', 'Credit'), 'customer_type': np.where(sg, 'Commercial', 'Consumer'), 'card_tier': [['Standard','Gold','Platinum','World Elite'][i] for i in tier],
  'token_status': np.where(tok, 'Tokenized', 'Physical'), 'amount': amt, 'auth_status': np.where(appr, 'Approved', 'Declined'), 'decline_reason': [rsn[i] if i >= 0 else '' for i in rs],
  'fraud_flag': fraud.astype(int), 'card_scheme': [L['sch'][i] for i in sch], 'currency': [L['cur'][i] for i in cur], 'customer_segment': [L['cs'][i] for i in cs],
  'high_value_customer': hv, 'new_to_merchant': newm, 'new_card_90d': newc, 'risk_band': [L['band'][i] for i in band], 'rule_triggered': [L['rule'][i] if r else '' for i, r in zip(rule, rs >= 0)],
  'false_decline': fd, 'retry_outcome': np.array(['none','approved','declined'])[retry], 'retry_delay': np.array(['<1 min','<=1h','<=24h','>24h','none'])[np.where(dcol < 0, 4, dcol)],
  'days_to_return': np.array(['churned','<=1d','2-7d','8-30d','n/a'])[np.where(ret < 0, 4, ret)]}).sort_values('timestamp').to_csv('data/auth_transactions.csv', index=False)
open('index.html', 'w').write(open('src/template.html').read().replace('__DATA__', json.dumps(data, separators=(',', ':'))))
print(appr.mean(), fd.mean(), fd[rs >= 0].sum(), len(open('index.html').read()))
