import sys, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
rows=[]; hours=[]
for f,yr in [(sys.argv[1],2016),(sys.argv[2],2017)]:
    d=pd.read_csv(f,sep=';',skiprows=1,decimal='.')
    t=pd.to_datetime(d.iloc[:,0].astype(str).str.slice(0,19),format='%d.%m.%Y %H:%M:%S')-pd.Timedelta(minutes=15)  # interval start
    d.index=t; d=d[~t.duplicated().values].iloc[:,1:].apply(pd.to_numeric,errors='coerce')
    for c in d.columns:
        h=d[c].resample('h').mean().dropna()
        if h.max()<=0: continue
        dm=h.resample('D').max()
        gaps=[];pkh=[]
        for p,s in dm.groupby(dm.index.month):
            top=s.sort_values(ascending=False)
            gaps.append(top.iloc[0]-top.iloc[4])
            hm=h[h.index.month==p]; pkh.append(hm.idxmax())
        hrs=[x.hour for x in pkh]; hours+= [(yr,c,x) for x in hrs]
        wk=[x.dayofweek<5 for x in pkh]
        rows.append(dict(id=f'{yr} {c}',avg=h.mean(),peak=h.max(),load_factor=h.mean()/h.max(),
            gap_kw=np.mean(gaps),gap_pct=100*np.mean(gaps)/h.max(),
            pk_06_09=sum(6<=x<9 for x in hrs),pk_09_15=sum(9<=x<15 for x in hrs),pk_15_21=sum(15<=x<21 for x in hrs),pk_other=sum(x>=21 or x<6 for x in hrs),weekday_pk=sum(wk)))
r=pd.DataFrame(rows)
sel=r[(r.peak>=50)&(r.peak<=2000)]
pd.set_option('display.width',200)
print(sel.round(1).sort_values('peak').to_string(index=False))
print(f'\n{len(sel)} of {len(r)} plants in 50 kW-2 MW')
print('median peak kW',round(sel.peak.median()),'| median shaveable kW (top day - 5th day)',round(sel.gap_kw.median(),1),'| median %',round(sel.gap_pct.median(),1))
tot=sel[['pk_06_09','pk_09_15','pk_15_21','pk_other']].sum(); print('monthly peak hours by window:',dict(tot), 'of',int(tot.sum()))
print('weekday share of monthly peaks', round(sel.weekday_pk.sum()/ (12*len(sel))*100),'%')
print('per-kW: 1620 kr/kW/yr -> median plant kr/yr', round(sel.gap_kw.median()*1620))
