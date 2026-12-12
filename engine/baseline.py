"""Synthetic baseline schedules and validation of operator start changes."""
import numpy as np

T = 96

def shift_curve(asset, start):
    cfg = asset['shiftable']
    out = np.zeros(T)
    for q in range(max(start,0), min(start + cfg['run_slots'], T)):
        out[q] = asset['startup_kw'] if q-start < asset['startup_slots'] else asset['rated_kw'] * asset.get('duty_cycle',1)
    return out

def validate(template, starts):
    violations = []
    assets = {a['id']: a for a in template['assets']}
    for aid, start in starts.items():
        a = assets.get(aid)
        if not a or a['flex_class'] != 'shiftable':
            violations.append(f'{aid}: not a shiftable asset')
            continue
        c = a['shiftable']
        if not c['earliest_start_slot'] <= start <= c['latest_start_slot'] or start+c['run_slots'] > c['must_finish_by_slot']:
            violations.append(f'{a["name"]}: start outside allowed window')
    for rule in template['precedence']:
        pred, succ = rule['predecessor_id'], rule['successor_id']
        if succ not in starts:
            continue
        a = assets[pred]
        if pred in starts:
            ps = starts[pred]
        elif a['flex_class'] in ('interruptible', 'fixed'):
            ps = a[a['flex_class']]['active_window'][0]
        else:
            continue
        lead = rule['min_lead_slots']
        invalid = abs(starts[succ]-ps) < lead if rule.get('kind') == 'non_overlap' else starts[succ] < ps+lead
        if invalid:
            violations.append(rule.get('description') or f'{succ} starts before {pred}')
    return violations

def simulate(template):
    curves = {}; starts = {}
    for asset in template['assets']:
        cls, aid = asset['flex_class'], asset['id']
        if cls == 'shiftable':
            c = asset['shiftable']; s = c.get('baseline_start_slot')
            s = c['latest_start_slot'] if s is None else s
            starts[aid] = s; curve = shift_curve(asset,s)
        elif cls == 'storable':
            c = asset['storable']; lo,hi = c['allowed_slots']; curve = np.zeros(T)
            n = hi-lo+1; energy = c.get('daily_energy_kwh') or 0
            if c['charge_direction'] == 'cooling':
                curve[lo:hi+1] = energy * 4 / n
            else:
                left = energy * 4
                order = list(range(max(lo,template.get('baseline_start_slot',0)),hi+1)) + list(range(lo,min(hi+1,template.get('baseline_start_slot',0))))
                for q in order:
                    curve[q] = min(asset['rated_kw'],left); left -= curve[q]
                    if left <= 1e-8: break
        elif cls == 'interruptible':
            lo,hi = asset[cls]['active_window']; curve = np.zeros(T); curve[lo:hi] = asset['rated_kw']
        else:
            lo,hi = asset[cls]['active_window']; curve = np.full(T,asset[cls]['idle_kw']); curve[lo:hi] = asset['rated_kw']
        curves[aid] = curve.tolist()
    return make_schedule(template, curves, starts)

def make_schedule(template, curves, starts, **extra):
    total = np.sum(np.array(list(curves.values())),axis=0).tolist()
    return {'asset_curves': curves, 'starts': starts, 'total': total, 'violations': validate(template,starts), **extra}

def apply_overrides(template, schedule, overrides):
    assets = {a['id']:a for a in template['assets']}
    curves = {k:list(v) for k,v in schedule['asset_curves'].items()}; starts = dict(schedule['starts'])
    for aid, slot in overrides.items():
        if aid not in assets or assets[aid]['flex_class'] != 'shiftable' or not isinstance(slot,int) or not 0 <= slot < 96:
            raise ValueError(f'Invalid shiftable override: {aid}')
        starts[aid] = slot; curves[aid] = shift_curve(assets[aid],slot).tolist()
    return make_schedule(template,curves,starts)
