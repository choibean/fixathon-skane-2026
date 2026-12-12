import numpy as np
import pytest

from engine.automation.measure import FEE_SHARE, measure
from engine.automation.pool import pool

MARKET = {"spot": [1.0] * 96, "stress": [False] * 96}
DATE = "2026-12-09"   # a winter weekday


def curves():
    base = np.full(96, 100.0)
    base[32:40] = 260.0                 # 08:00–10:00 peak
    smart = base.copy()
    smart[32:40] = 190.0                # cut 70 kW ...
    smart[48:56] += 70.0                # ... and run that energy at 12:00–14:00 instead
    return base, smart


def test_lower_peak_gives_positive_kr_and_kw():
    base, smart = curves()
    r = measure(base, smart, "kraftringen", DATE, MARKET)
    assert r["kw_cut"] == pytest.approx(70.0)
    assert r["kr_saved_yr"] > 0
    assert r["today_kr_saved"] == pytest.approx(0.0, abs=1e-6)   # flat price: same energy, same cost
    assert r["kw_cut_stress_hours"] == pytest.approx(35.0)        # mean of (260-190) in 06–09 and 0 in 16–20
    assert r["flex_value_sek_per_winter"] == pytest.approx(400 * 35.0)
    assert r["assumptions"] and r["annual_formula"]


def test_stress_hours_cut_counts_as_flex():
    base = np.full(96, 100.0)
    base[28:36] = 250.0                 # 07:00–09:00, inside the 06–09 stress window
    smart = base.copy()
    smart[28:36] = 150.0
    smart[48:56] = 200.0                # moved to midday, outside stress windows
    r = measure(base, smart, "kraftringen", DATE, MARKET)
    assert r["kw_cut_stress_hours"] == pytest.approx(50.0)   # mean of (250-150) and (100-100)
    assert r["flex_kw_offered"] == pytest.approx(50.0)


def test_fee_is_30_percent():
    base, smart = curves()
    r = measure(base, smart, "kraftringen", DATE, MARKET)
    assert FEE_SHARE == 0.30
    assert r["our_fee_sek"] == pytest.approx(0.30 * r["kr_saved_yr"])
    assert r["customer_keeps_sek"] == pytest.approx(0.70 * r["kr_saved_yr"])


def test_zero_saving_zero_fee():
    base, _ = curves()
    r = measure(base, base.copy(), "kraftringen", DATE, MARKET)
    assert r["kr_saved_yr"] == pytest.approx(0.0)
    assert r["kw_cut"] == 0
    assert r["our_fee_sek"] == 0
    assert r["flex_kw_offered"] == 0


def test_pool_sums_mw_across_sites():
    results = [
        {"site_id": "a", "grid_company": "kraftringen", "kw_cut": 100, "flex_kw": 40, "kr_saved_yr": 200_000, "fee_sek": 60_000},
        {"site_id": "b", "grid_company": "kraftringen", "kw_cut": 250, "flex_kw": 60, "kr_saved_yr": 300_000, "fee_sek": 90_000},
        {"site_id": "c", "grid_company": "eon", "kw_cut": 650, "flex_kw_offered": 100, "kr_saved_yr": 500_000, "our_fee_sek": 150_000},
    ]
    p = pool(results)
    k = p["by_grid_company"]["kraftringen"]
    assert k["sites"] == 2 and k["mw_cut"] == pytest.approx(0.35) and k["mw_flex"] == pytest.approx(0.10)
    assert p["by_grid_company"]["eon"]["mw_flex"] == pytest.approx(0.10)
    t = p["total"]
    assert t["sites"] == 3
    assert t["mw_cut"] == pytest.approx(1.0)
    assert t["mw_flex"] == pytest.approx(0.2)
    assert t["msek_saved"] == pytest.approx(1.0)
    assert t["msek_fees"] == pytest.approx(0.3)


def test_annual_splits_peak_and_energy():
    base, smart = curves()
    r = measure(base, smart, "kraftringen", DATE, MARKET)
    assert r["kr_saved_yr"] == pytest.approx(r["peak_kr_saved_yr"] + r["energy_kr_saved_yr"])
    assert r["peak_kr_saved_yr"] > 0
    assert 0 < r["energy_scale"] <= 0.5
    assert r["energy_kr_saved_yr_label"] == "estimate at average 2026 spreads"
    assert r["fee_share"] == 0.3
