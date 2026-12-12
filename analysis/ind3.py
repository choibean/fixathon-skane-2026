import sys, pandas as pd, warnings; warnings.filterwarnings('ignore')
f=sys.argv[1]; P='DE_KN_industrial3_'
hdr=pd.read_csv(f,nrows=0).columns
cols=[c for c in hdr if c.startswith(P)]
d=pd.read_csv(f,usecols=['utc_timestamp']+cols,parse_dates=['utc_timestamp'])
d.index=d.utc_timestamp.dt.tz_convert('Europe/Berlin'); d=d[cols]
kw=(d.diff()*4).clip(lower=0); kw.columns=[c[len(P):] for c in cols]
h=kw.resample('h').mean().dropna(subset=['grid_import'])
g=h.grid_import
# per month: max hour, and max of the day with the 5th-highest daily peak (room to shave)
dm=g.resample('D').max().dropna()
rows=[]
for p,s in dm.groupby(dm.index.to_period('M')):
    if len(s)<25: continue
    top=s.sort_values(ascending=False)
    rows.append((str(p),top.iloc[0],top.iloc[4],top.iloc[0]-top.iloc[4]))
r=pd.DataFrame(rows,columns=['month','peak','5th_day','gap'])
print(r.round(0).to_string(index=False)); print('mean gap kW',round(r.gap.mean(),1))
# machine mix at each monthly peak hour vs weekday mean at that hour
pk=[g[g.index.to_period('M')==pd.Period(m)].idxmax() for m in r.month]
mach=[c for c in h.columns if c not in('grid_import','pv_facade','pv_roof')]
wd=h[h.index.dayofweek<5]; base=wd.groupby(wd.index.hour)[mach].mean()
diff=pd.DataFrame([h.loc[t,mach]-base.loc[t.hour] for t in pk]).mean().sort_values(ascending=False)
print('\nextra kW vs normal weekday at the monthly peak hours (avg):'); print(diff.round(1).head(8).to_string())
print('\npeak hours:',', '.join(t.strftime('%Y-%m-%d %a %H:00') for t in pk))
