import sys,os, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
base=sys.argv[1]
al=pd.read_csv(os.path.join(base,'metadata','AssetList.csv'),encoding='utf-8-sig')
d=pd.read_parquet(os.path.join(base,'data_parquet'),columns=['AssetId','Phase','window_start_utc','AvgPower_kW_15m','Demand_kW'])
d['asset_id']=d['asset_id'].astype(str) if 'asset_id' in d else d['AssetId']
d=d[d.Phase=='ALL'] if (d.Phase=='ALL').any() else d.groupby(['AssetId','window_start_utc'],as_index=False)[['Demand_kW']].sum()
p=d.pivot_table(index='window_start_utc',columns='AssetId',values='Demand_kW',aggfunc='sum')
p.index=pd.to_datetime(p.index,utc=True).tz_convert('Europe/Dublin')
p=p[(p.index>='2025-06-01')]
g=p['mi_a']; h=p.resample('h').mean(); gh=h['mi_a'].dropna()
print(f'site grid import Jun-Dec 2025: avg {gh.mean():.0f} kW, max hourly {gh.max():.0f} kW')
types=al.set_index('asset_id').asset_type
cat=h.drop(columns=['mi_a','mi_b']+[c for c in h.columns if types.get(c)=='Electrical_Distribution'],errors='ignore').T.groupby(types).sum().T
pk=[gh[gh.index.month==m].idxmax() for m in range(6,13)]
print('monthly peak hours:',', '.join(t.strftime('%b %a %H:00') for t in pk))
share=pd.DataFrame([cat.loc[t]/gh.loc[t]*100 for t in pk]).mean().sort_values(ascending=False)
kw=pd.DataFrame([cat.loc[t] for t in pk]).mean()
print('\nshare of site load at monthly peak hours (avg %), kW:'); 
for k in share.index: print(f'  {k:32s} {share[k]:5.1f}%  {kw[k]:6.1f} kW')
print(f'  metered total {share.sum():.0f}%')
wd=gh[gh.index.dayofweek<5]; print('\nweekday profile:',' '.join(f'{x:.0f}' for x in wd.groupby(wd.index.hour).mean()))
