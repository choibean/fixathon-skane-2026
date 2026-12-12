"""State-aware mixed-integer schedule optimizer using SciPy/HiGHS."""
from datetime import date as Date
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from .baseline import T, make_schedule, shift_curve

class Model:
    def __init__(self):
        self.lb=[]; self.ub=[]; self.c=[]; self.integer=[]; self.rows=[]; self.lower=[]; self.upper=[]
    def var(self, lo=0., hi=np.inf, cost=0., integer=False):
        i=len(self.lb); self.lb.append(lo); self.ub.append(hi); self.c.append(cost); self.integer.append(int(integer)); return i
    def row(self, terms, lo=-np.inf, hi=np.inf):
        self.rows.append(terms); self.lower.append(lo); self.upper.append(hi)
    def solve(self):
        rr=[]; cc=[]; vv=[]
        for r,terms in enumerate(self.rows):
            for i,v in terms.items():
                if v: rr.append(r); cc.append(i); vv.append(v)
        matrix=coo_matrix((vv,(rr,cc)),shape=(len(self.rows),len(self.lb))).tocsc()
        return milp(np.asarray(self.c),integrality=np.asarray(self.integer),bounds=Bounds(self.lb,self.ub),constraints=LinearConstraint(matrix,self.lower,self.upper), options={'time_limit':1,'mip_rel_gap':0.02})

def add(row,i,value): row[i]=row.get(i,0.)+value

def optimize(template, tariff, market, date, billing_state, overrides=None):
    overrides = overrides or {}; state = billing_state if isinstance(billing_state,dict) else billing_state.model_dump()
    model=Model(); slots=[{} for _ in range(T)]; fixed=np.zeros(T); starts={}; stores={}; pauses={}; statevars={}; assets={a['id']:a for a in template['assets']}
    for aid,s in overrides.items():
        if aid not in assets or assets[aid]['flex_class']!='shiftable' or not isinstance(s,int): raise ValueError(f'Invalid shiftable override: {aid}')
    for a in template['assets']:
        aid=a['id']; cls=a['flex_class']; kw=a['rated_kw']
        if cls=='shiftable':
            c=a[cls]; candidates=range(c['earliest_start_slot'],min(c['latest_start_slot'],c['must_finish_by_slot']-c['run_slots'],T-c['run_slots'])+1)
            ys={s:model.var(0,1,integer=True) for s in candidates}
            if not ys: raise ValueError(f'No feasible starts for {aid}')
            model.row({i:1 for i in ys.values()},1,1); starts[aid]=ys
            if aid in overrides:
                if overrides[aid] not in ys: raise ValueError(f'Override for {aid} is outside its allowed window')
                model.row({ys[overrides[aid]]:1},1,1)
            for s,i in ys.items():
                for q,v in enumerate(shift_curve(a,s)):
                    if v: add(slots[q],i,v)
        elif cls=='storable':
            c=a[cls]; lo,hi=c['allowed_slots']; p=[model.var(0,kw if lo<=q<=hi else 0) for q in range(T)]; stores[aid]=p
            x=[model.var(c['state_min'],c['state_max']) for _ in range(T+1)]; statevars[aid]=x
            model.row({x[0]:1},c['state_init'],c['state_init'])
            for q in range(T):
                add(slots[q],p[q],1)
                terms={x[q+1]:1,x[q]:-1,p[q]:-c['charge_rate_per_slot']/kw}
                ambient=market.get('ambient', [20.]*T)[q]; drift=c['loss_rate_per_slot']+c.get('ambient_sensitivity',0)*(ambient-c.get('ambient_reference',20.))
                model.row(terms,drift,drift)
            if c['charge_direction']=='cooling': model.row({x[-1]:1},hi=c['state_target_end'])
            else: model.row({x[-1]:1},lo=c['state_target_end'])
            if c.get('daily_energy_kwh') is not None: model.row({i:.25 for i in p},c['daily_energy_kwh'],c['daily_energy_kwh'])
        elif cls=='interruptible':
            c=a[cls]; lo,hi=c['active_window']; cs={q:model.var(0,1,integer=True) for q in range(lo,hi)}; es={q:model.var(0,1) for q in range(lo,hi)}; pauses[aid]=cs
            for q in range(lo,hi):
                fixed[q]+=kw; add(slots[q],cs[q],-(kw-c['curtailed_kw']))
                terms={es[q]:1,cs[q]:-1}
                if q>lo: add(terms,cs[q-1],1)
                model.row(terms,lo=0)
                for prev in range(max(lo,q-c['min_uptime_slots']),q): model.row({es[q]:1,cs[prev]:1},hi=1)
            model.row({i:1 for i in es.values()},hi=c['max_curtailments_per_day'])
            n=c['max_pause_slots']
            for q in range(lo,hi-n): model.row({cs[j]:1 for j in range(q,q+n+1)},hi=n)
        else:
            lo,hi=a[cls]['active_window']; fixed+=np.array([kw if lo<=q<hi else a[cls]['idle_kw'] for q in range(T)])
    for r in template['precedence']:
        pred,succ=r['predecessor_id'],r['successor_id']; lead=r['min_lead_slots']
        if pred in starts and succ in starts:
            if r.get('kind')=='non_overlap':
                for sa,ia in starts[pred].items():
                    for sb,ib in starts[succ].items():
                        if abs(sa-sb)<lead: model.row({ia:1,ib:1},hi=1)
            else:
                terms={i:float(s) for s,i in starts[succ].items()}
                for s,i in starts[pred].items(): add(terms,i,-s)
                model.row(terms,lo=lead)
        elif succ in starts and pred in assets and assets[pred]['flex_class'] in ('fixed','interruptible'):
            minimum=assets[pred][assets[pred]['flex_class']]['active_window'][0]+lead
            model.row({i:float(s) for s,i in starts[succ].items()},lo=minimum)
        elif succ in starts and pred in statevars and r.get('required_state') is not None:
            # Big-M implication for each possible successor start.
            st=assets[pred]['storable']; big=st['state_max']-st['state_min']; target=r['required_state']
            for s,i in starts[succ].items(): model.row({statevars[pred][s]:1,i:-big},lo=target-big)
    # Interchangeable assets have identical electrical/precedence behaviour. Ordering
    # their starts removes symmetric MILP branches without excluding any site curve.
    groups = {}
    for aid, ys in starts.items():
        a=assets[aid]; c=a['shiftable']
        incoming=tuple(sorted((r['predecessor_id'],r['min_lead_slots'],r.get('kind')) for r in template['precedence'] if r['successor_id']==aid))
        outgoing=tuple(sorted((r['successor_id'],r['min_lead_slots'],r.get('kind')) for r in template['precedence'] if r['predecessor_id']==aid))
        key=(a['rated_kw'],a['startup_kw'],a['startup_slots'],a['duty_cycle'],tuple(ys),c['run_slots'],incoming,outgoing)
        groups.setdefault(key,[]).append(aid)
    for ids in groups.values():
        if any(aid in overrides for aid in ids): continue
        for first,second in zip(ids,ids[1:]):
            terms={i:float(s) for s,i in starts[second].items()}
            for s,i in starts[first].items(): add(terms,i,-s)
            model.row(terms,lo=0)
    spot=market['spot']; stress=market['stress']
    for q in range(T):
        rate=.25*(spot[q]+tariff['transfer_base']+tariff['transfer_spot']*spot[q]+.05*int(stress[q]))
        for i,v in slots[q].items(): model.c[i]+=rate*v
    any_peak=model.var(cost=.5); win_peak=model.var(cost=.5)
    dt=Date.fromisoformat(str(date)); eligible=dt.weekday()<5 and dt.month in tariff['winter_months']; wh0,wh1=tariff['window']
    for h in range(24):
        terms={any_peak:1}; const=float(np.mean(fixed[4*h:4*h+4]))
        for q in range(4*h,4*h+4):
            for i,v in slots[q].items(): add(terms,i,-.25*v)
        model.row(terms,lo=const)
        if eligible and wh0<=h<wh1:
            terms[any_peak]=0; terms[win_peak]=1; model.row(terms,lo=const)
    tops=sorted(state.get('mtd_top_peaks',[]),reverse=True); k=tariff['top_k']; floor=tops[k-1] if len(tops)>=k else 0
    delta=model.var(cost=tariff['power_fee']/min(k,len(tops)+1) if eligible else 0); model.row({delta:1,win_peak:-1},lo=-floor)
    # Ratchet proxy values a new monthly maximum at one sixth of a subscribed kW.
    any_rate=tariff['subscription_per_kw_month']/6 if tariff['subscription_model']=='six_month_ratchet' else 0
    da=model.var(cost=any_rate); model.row({da:1,any_peak:-1},lo=-state.get('mtd_max_hour',0))
    over=model.var(cost=tariff.get('overuse_per_kw_year',0)/12); model.row({over:1,any_peak:-1},lo=-state.get('subscribed_kw',0))
    result=model.solve()
    if result.x is None: raise ValueError('No feasible schedule for these constraints and overrides: '+result.message)
    x=result.x; chosen={aid:max(ys,key=lambda s:x[ys[s]]) for aid,ys in starts.items()}; curves={}; states={}
    for a in template['assets']:
        aid=a['id']; cls=a['flex_class']; kw=a['rated_kw']
        if cls=='shiftable': curves[aid]=shift_curve(a,chosen[aid]).tolist()
        elif cls=='storable': curves[aid]=[max(0.,float(x[i])) for i in stores[aid]]; states[aid]=[float(x[i]) for i in statevars[aid]]
        elif cls=='interruptible':
            c=a[cls]; lo,hi=c['active_window']; curves[aid]=[float(kw-(kw-c['curtailed_kw'])*round(x[pauses[aid][q]])) if lo<=q<hi else 0. for q in range(T)]
        else:
            lo,hi=a[cls]['active_window']; curves[aid]=[float(kw if lo<=q<hi else a[cls]['idle_kw']) for q in range(T)]
    return make_schedule(template,curves,chosen,states=states,solver={'status':int(result.status),'message':result.message,'optimal':result.status==0 and float(getattr(result,'mip_gap',0) or 0) < 1e-8,'within_tolerance':result.status==0,'objective':float(result.fun),'mip_gap':float(getattr(result,'mip_gap',0) or 0)})
