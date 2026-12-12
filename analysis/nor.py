import sys,glob,os, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
rows=[];hrs_all=[]
for f in sorted(glob.glob(os.path.join(sys.argv[1],'*.txt'))):
    d=pd.read_csv(f,sep=';'); d['t']=pd.to_datetime(d.Timestamp,format='%d/%m/%Y %H:%M:%S')
    h=d.drop_duplicates('t').set_index('t').Load_kWh.astype(float)
    if h.max()<=0: continue
    dm=h.resample('D').max().dropna(); gaps=[];hrs=[]
    for p,s in dm.groupby(dm.index.to_period('M')):
        if len(s)<25: continue
        top=s.sort_values(ascending=False); gaps.append(top.iloc[0]-top.iloc[4])
        hm=h[h.index.to_period('M')==p]; hrs.append(hm.idxmax())
    hh=[x.hour for x in hrs]; hrs_all+=hh
    wd=h[h.index.dayofweek<5]; nightday=wd.groupby(wd.index.hour).mean()
    rows.append(dict(id=os.path.basename(f)[:-4],avg=h.mean(),peak=h.max(),gap_kw=np.median(gaps),gap_pct=100*np.median(gaps)/h.max(),
      months=len(hrs),pk_06_09=sum(6<=x<9 for x in hh),pk_09_15=sum(9<=x<15 for x in hh),pk_15_21=sum(15<=x<21 for x in hh),pk_night=sum(x>=21 or x<6 for x in hh),
      weekday=sum(x.dayofweek<5 for x in hrs),winter=sum(x.month in(11,12,1,2,3) for x in hrs),day_night=nightday.loc[9:15].mean()/max(nightday.loc[0:4].mean(),0.1)))
r=pd.DataFrame(rows); sel=r[(r.peak>=50)&(r.peak<=2000)]
pd.set_option('display.width',220); print(sel.round(1).sort_values('peak').to_string(index=False))
print(f'\n{len(sel)} of {len(r)} customers 50 kW-2 MW; median peak {sel.peak.median():.0f} kW; median shave {sel.gap_kw.median():.1f} kW ({sel.gap_pct.median():.1f}%)')
t=sel[['pk_06_09','pk_09_15','pk_15_21','pk_night']].sum(); print('monthly peak hour windows',dict(t),'of',int(t.sum()),'| weekday',int(sel.weekday.sum()),'| winter months',int(sel.winter.sum()))
fac=sel[sel.day_night>1.5]; print(f'factory-like (daytime load >1.5x night): {len(fac)}; their peak windows',dict(fac[["pk_06_09","pk_09_15","pk_15_21","pk_night"]].sum()))
