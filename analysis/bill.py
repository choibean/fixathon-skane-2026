# Bill real company load curves with Kraftringen 2026 peak rules, before/after a realistic within-day shift.
import sys,glob,os, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
FIX,PWR=110,60   # SEK/kW/month: subscribed (avg of 6 highest monthly peaks, 12 mo) ; power fee Nov-Mar, top-3 weekday 07-21 hours, different days
def bill(h):
    mpk=h.groupby(h.index.month).max(); sub=mpk.sort_values(ascending=False).head(6).mean()
    fee_sub=sub*FIX*12; fee_pwr=0
    for m in (11,12,1,2,3):
        x=h[(h.index.month==m)&(h.index.dayofweek<5)&(h.index.hour>=7)&(h.index.hour<21)]
        if len(x)==0: continue
        top3=x.groupby(x.index.date).max().sort_values(ascending=False).head(3).mean(); fee_pwr+=top3*PWR
    return fee_sub+fee_pwr, sub
def shave(h,f):
    out=h.copy()
    for d,L in h.groupby(h.index.date):
        v=L.values; lo=(1-f)*v.max(); hi=v.max()
        if hi<=0: continue
        for _ in range(40):
            C=(lo+hi)/2; ex=np.clip(v-C,0,None).sum(); room=np.clip(C-v,0,None).sum()
            if ex<=room: hi=C
            else: lo=C
        C=hi; ex=np.clip(v-C,0,None).sum(); room=np.clip(C-v,0,None); nv=np.minimum(v,C)
        if room.sum()>0: nv=nv+room/room.sum()*ex
        out.loc[L.index]=nv
    return out
def load_all():
    S={}
    for f,yr in [('LoadProfile_20IPs_2016.csv',2016),('LoadProfile_30IPs_2017.csv',2017)]:
        d=pd.read_csv(os.path.join(sys.argv[1],'kit_50plants',f),sep=';',skiprows=1)
        t=pd.to_datetime(d.iloc[:,0].astype(str).str.slice(0,19),format='%d.%m.%Y %H:%M:%S')-pd.Timedelta(minutes=15)
        d.index=t; d=d[~t.duplicated().values].iloc[:,1:].apply(pd.to_numeric,errors='coerce')
        for c in d.columns:
            if f'{yr} LG 28'==f'{yr} {c}': continue
            S[f'DE-KIT {yr} {c}']=d[c].resample('h').mean().dropna()
    for f in glob.glob(os.path.join(sys.argv[1],'sintef_norway','*.txt')):
        d=pd.read_csv(f,sep=';'); d.index=pd.to_datetime(d.Timestamp,format='%d/%m/%Y %H:%M:%S')
        h=d[~d.index.duplicated()].Load_kWh.astype(float); h=h[(h.index>='2021-01-01')&(h.index<'2022-01-01')]
        if len(h)>8000: S['NO-SINTEF '+os.path.basename(f)[:-4]]=h
    return S
S=load_all(); rows=[]
for k,h in S.items():
    if not (50<=h.max()<=2000): continue
    b0,s0=bill(h); r=dict(site=k,peak_kw=h.max(),bill_peak_sek=b0)
    for f in (0.10,0.20):
        b1,s1=bill(shave(h,f)); r[f'save_sek_f{int(f*100)}']=b0-b1; r[f'sub_cut_kw_f{int(f*100)}']=s0-s1
    rows.append(r)
r=pd.DataFrame(rows).sort_values('peak_kw'); pd.set_option('display.width',220)
print(r.round(0).to_string(index=False))
print(f'\n{len(r)} real companies. Median peak {r.peak_kw.median():.0f} kW, median Kraftringen peak-related fees {r.bill_peak_sek.median():,.0f} kr/yr')
for f in (10,20):
    print(f'flex {f}%: median saved {r[f"save_sek_f{f}"].median():,.0f} kr/yr (p25 {r[f"save_sek_f{f}"].quantile(.25):,.0f}, p75 {r[f"save_sek_f{f}"].quantile(.75):,.0f}); median subscribed-kW cut {r[f"sub_cut_kw_f{f}"].median():.1f} kW = {100*(r[f"sub_cut_kw_f{f}"]/r.peak_kw).median():.1f}% of peak')
r.to_csv(sys.argv[2],index=False)
