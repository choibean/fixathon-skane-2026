import pytest
from engine.tariffs import bill, hourly_means
from engine.data_loader import load_tariff, load_day

def test_hourly_means_and_distinct_weekdays():
    tariff=load_tariff('kalmar')
    def day(date, power): return {'date':date,'total':[power]*96,'spot':[1]*96}
    result=bill(tariff,[day('2026-12-01',100),day('2026-12-02',200),day('2026-12-03',150),day('2026-12-05',900)],0)
    assert result['billed_power_kw']==150
    assert result['monthly_peak_kw']==900
    assert result['power_fee_sek_month']==pytest.approx(150*76.5)
    assert hourly_means([0,4,8,12]*24).tolist()==[6]*24

def test_overuse_and_transfer():
    tariff=load_tariff('oresundskraft')
    result=bill(tariff,[{'date':'2026-12-01','total':[120]*96,'spot':[1]*96}],100)
    assert result['overuttag_penalty_sek_month']==pytest.approx(20*1926/12)
    assert result['grid_energy_fee_sek']==pytest.approx(120*24*(.042+.05))

def test_real_data_is_aligned_and_complete():
    day=load_day('2026-12-01')
    assert all(len(day[k])==96 for k in ('spot','imbalance','stress'))
    assert all(isinstance(x,bool) for x in day['stress'])
    with pytest.raises(ValueError): load_day('1900-01-01')
