# Real site (CoSSMic industrial3, metered per machine): pre-cool before the daily peak hour, let cooling coast through it.
import sys, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
P='DE_KN_industrial3_'; f=sys.argv[1]
cols=['utc_timestamp']+[P+c for c in ['grid_import','cooling_aggregate','cooling_pumps','refrigerator','ventilation']]
d=pd.read_csv(f,usecols=cols,parse_dates=['utc_timestamp']); d.index=d.utc_timestamp.dt.tz_convert('Europe/Berlin'); d=d[cols[1:]]
kw=(d.diff()*4).clip(lower=0); kw.columns=[c[len(P):] for c in kw.columns]
h=kw.resample('h').mean().dropna(subset=['grid_import']).fillna(0)
h=h[(h.index>='2016-06-01')&(h.index<'2017-06-01')]
cool=h.cooling_aggregate+h.cooling_pumps; g=h.grid_import.copy()
COAST=float(sys.argv[2]) if len(sys.argv)>2 else 0.8   # share of cooling that can pause for 1 hour (thermal mass)
new=g.copy()
for day,G in g.groupby(g.index.date):
    for _ in range(3):                     # up to 3 coast events per day
        x=new.loc[G.index]; t=x.idxmax(); i=G.index.get_loc(t)
        cut=COAST*cool.loc[t]
        if cut<1 or i<2: break
        pre=G.index[i-2:i]                 # pre-cool in the 2 hours before
        if (new.loc[pre]+cut/2).max()>=x.max()-cut: break   # would just move the peak
        new.loc[t]-=cut; new.loc[pre]+=cut/2
def kraft(h):
    WIN=lambda m: h[(h.index.month==m)&(h.index.dayofweek<5)&(h.index.hour>=7)&(h.index.hour<21)]
    mp=h.groupby(h.index.month).max(); sub=mp.sort_values(ascending=False).head(6).mean()
    pw=sum(WIN(m).groupby(WIN(m).index.date).max().sort_values(ascending=False).head(3).mean()*60 for m in (11,12,1,2,3))
    return sub*110*12+pw, sub
b0,s0=kraft(g); b1,s1=kraft(new)
pk=[g[g.index.month==m].idxmax() for m in sorted(set(g.index.month))]
print(f'Site 3, Jun 2016-May 2017. Peak hour {g.max():.0f} kW. Cooling at monthly peak hours: avg {np.mean([cool.loc[t] for t in pk]):.1f} kW (aggregate+pumps)')
print(f'Coast {int(COAST*100)}% of cooling for 1 h, pre-cool the 2 h before, only on the day\'s peak hour(s); energy unchanged ({g.sum():.0f} vs {new.sum():.0f} kWh)')
print(f'Billing kW (avg 6 top months): {s0:.1f} -> {s1:.1f} kW  (-{s0-s1:.1f})')
print(f'Kraftringen peak fees: {b0:,.0f} -> {b1:,.0f} kr/yr  = saved {b0-b1:,.0f} kr/yr')
print('monthly peak kW before -> after:',' '.join(f'{g[g.index.month==m].max():.0f}->{new[new.index.month==m].max():.0f}' for m in sorted(set(g.index.month))))
