import pytest
from engine.data_loader import load_day, load_template, load_tariff
from engine.baseline import simulate, apply_overrides
from engine.optimizer import optimize
from engine.tariffs import bill

@pytest.mark.parametrize('template_id',['plastics_factory','commercial_bakery','cold_storage'])
@pytest.mark.parametrize('tariff_id',['kraftringen','oresundskraft','kalmar'])
def test_optimized_schedules_obey_asset_constraints(template_id, tariff_id):
    template=load_template(template_id); tariff=load_tariff(tariff_id); market=load_day('2026-12-01')
    out=optimize(template,tariff,market,'2026-12-01',{'subscribed_kw':template['default_subscribed_kw']})
    assert not out['violations']
    for a in template['assets']:
        curve=out['asset_curves'][a['id']]; assert len(curve)==96
        if a['flex_class']=='storable':
            c=a['storable']; states=out['states'][a['id']]
            assert all(c['state_min']-1e-6 <= x <= c['state_max']+1e-6 for x in states)
            assert sum(curve)*.25==pytest.approx(c['daily_energy_kwh'],abs=1e-5)
        if a['flex_class']=='interruptible':
            c=a['interruptible']; lo,hi=c['active_window']
            paused=[x < a['rated_kw']-1e-6 for x in curve[lo:hi]]
            assert all(sum(paused[i:i+c['max_pause_slots']+1])<=c['max_pause_slots'] for i in range(len(paused)-c['max_pause_slots']))
    base=simulate(template)
    def cost(s): return bill(tariff,[{'date':'2026-12-01','total':s['total'],'spot':market['spot']}],template['default_subscribed_kw'])['total_sek']
    assert cost(out)<=cost(base)+1e-5

def test_drag_warns_without_optimizing_others():
    template=load_template('plastics_factory'); original=simulate(template)
    moved=apply_overrides(template,original,{'imm1':18})
    assert moved['violations']
    assert moved['starts']['imm1']==18
    assert moved['asset_curves']['imm2']==original['asset_curves']['imm2']
    with pytest.raises(ValueError): apply_overrides(template,original,{'light':10})

def test_infeasible_pin_is_rejected():
    template=load_template('plastics_factory')
    with pytest.raises(ValueError):
        optimize(template,load_tariff('kraftringen'),load_day('2026-12-01'),'2026-12-01',{'subscribed_kw':220}, {'imm1':18,'comp1':23})
