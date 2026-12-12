# Bill 38 real company curves under 6 Swedish grid companies' 2026 peak rules (400 V), before/after 10% / 20% within-day shift.
import sys,importlib.util, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
spec=importlib.util.spec_from_file_location('b',sys.argv[1]); b=importlib.util.module_from_spec(spec)
sys.argv=[sys.argv[1],sys.argv[2],'/dev/null']; 
src=open(spec.origin).read().split('S=load_all()')[0]; exec(src,b.__dict__)
WIN=lambda h,m,a,z: h[(h.index.month==m)&(h.index.dayofweek<5)&(h.index.hour>=a)&(h.index.hour<z)]
WINTER=(11,12,1,2,3)
def topn(x,n): return x.groupby(x.index.date).max().sort_values(ascending=False).head(n).mean() if len(x) else 0
def kraftringen(h):
    mp=h.groupby(h.index.month).max(); return mp.sort_values(ascending=False).head(6).mean()*110*12+sum(topn(WIN(h,m,7,21),3)*60 for m in WINTER)
def oresundskraft(h):   # subscribed kW set right = highest hour; winter add-on on highest winter weekday 06-22 hour; power fee 202/yr over 5 winter months on monthly max
    sub=h.max(); wint=max(WIN(h,m,6,22).max() for m in WINTER)
    return sub*963+wint*270+sum(h[h.index.month==m].max()*202/5 for m in WINTER)
def kalmar(h): return sum(topn(WIN(h,m,6,20),3)*76.5 for m in range(1,13))
def karlshamn(h):       # subscription 190/kW/yr on highest hour; power fee 594/yr on avg of 2 highest winter weekday 06-22 values, spread over 5 months
    return h.max()*190+sum(topn(WIN(h,m,6,22),2)*594/5 for m in WINTER)
def vaxjo(h): return sum(topn(WIN(h,m,7,20),3)*100 for m in WINTER)
def eon(h): return sum(h[h.index.month==m].max()*120.8 for m in range(1,13))   # measurement rule UNCONFIRMED
T={'Kraftringen':kraftringen,'Öresundskraft':oresundskraft,'E.ON (unconfirmed)':eon,'Kalmar':kalmar,'Karlshamn':karlshamn,'Växjö':vaxjo}
S=b.load_all(); S={k:h for k,h in S.items() if 50<=h.max()<=2000}
sh={f:{k:b.shave(h,f) for k,h in S.items()} for f in (0.10,0.20)}
rows=[]
for tn,fn in T.items():
    fee=np.array([fn(h) for h in S.values()])
    s10=fee-np.array([fn(sh[0.10][k]) for k in S]); s20=fee-np.array([fn(sh[0.20][k]) for k in S])
    pk=np.array([h.max() for h in S.values()])
    rows.append(dict(grid_company=tn,median_peak_fees_kr=np.median(fee),fees_per_kw=np.median(fee/pk),median_saved_10pct=np.median(s10),median_saved_20pct=np.median(s20),
                     saved_300kw_plus_10pct=np.median(s10[pk>=300])))
r=pd.DataFrame(rows); pd.set_option('display.width',200); print(f'{len(S)} real companies'); print(r.round(0).to_string(index=False))
r.to_csv(sys.argv[3] if len(sys.argv)>3 else '/private/tmp/claude-501/s/505446389214/scratchpad/multi.csv',index=False)
