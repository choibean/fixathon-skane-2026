import pytest
from engine.savings import calculate_savings
from engine.operator_plan import generate_operator_plan


def test_savings_separates_energy_and_power_and_scales_winter_only():
    tariff = {"id": "example", "transfer_base": 0, "transfer_spot": 0, "window": [7,21],
              "top_k": 3, "winter_months": [11,12,1,2,3], "power_fee": 60,
              "subscription_per_kw_month": 0, "overuse_per_kw_year": 0}
    market = {"spot": [1.] * 96, "stress": [True] * 96}
    baseline = {"total": [10.] * 96, "starts": {"m": 24}}
    smart = {"total": [8.] * 96, "starts": {"m": 22}}
    template = {"assets": [{"id": "m", "name": "Motor", "shiftable": {"timer_capable": True}}]}
    result = calculate_savings(template, tariff, market, baseline, smart, 20)
    assert result["today"]["peak_cut_kw"] == 2
    assert result["month"]["peak_fee_saved_sek"] == 120
    assert result["month"]["spot_energy_saved_sek"] == 48
    assert result["annual"]["power_fee_saved_sek"] == 600
    assert result["annual"]["energy_saved_sek"] == 12000
    assert "One-day" in result["month"]["period_description"]
    messages = generate_operator_plan(template, baseline, smart, result)
    assert "05:30" in messages["en"] and "05:30" in messages["sv"]
    assert "Starta" in messages["sv"]


def test_subscription_follows_peak_for_ratchet_tariff():
    tariff = {"id": "kr", "transfer_base": 0, "transfer_spot": 0, "window": [7, 21], "top_k": 3,
              "winter_months": [11, 12, 1, 2, 3], "power_fee": 60, "subscription_per_kw_month": 110,
              "overuse_per_kw_year": 0, "subscription_model": "six_month_ratchet"}
    market = {"spot": [1.] * 96, "stress": [False] * 96}
    template = {"assets": []}
    before = {"total": [100.] * 96, "starts": {}}
    after = {"total": [90.] * 96, "starts": {}}
    r = calculate_savings(template, tariff, market, before, after, subscribed_kw=220)
    assert r["annual"]["subscription_saved_sek"] == pytest.approx(10 * 110 * 12)
    # A fixed-subscription tariff keeps the old behaviour (no subscription saving).
    r2 = calculate_savings(template, {**tariff, "subscription_model": "none"}, market, before, after, 220)
    assert r2["annual"]["subscription_saved_sek"] == 0


def test_real_site_annual_billing_subscription_falls_with_peak():
    import numpy as np, pandas as pd
    from engine.automation.annual_billing import bill_site
    idx = pd.date_range("2025-01-01", "2025-12-31 23:00", freq="h")
    kw = pd.Series(np.where((idx.hour >= 8) & (idx.hour < 12) & (idx.dayofweek < 5), 150., 60.), index=idx)
    r = bill_site(kw)
    k = r["tariffs"]["kraftringen"]
    assert k["before"]["subscribed_kw"] == pytest.approx(150)
    assert k["after"]["0.1"]["subscribed_kw_cut"] == pytest.approx(15)
    assert k["after"]["0.1"]["subscription_saved_sek"] == pytest.approx(15 * 110 * 12)
    assert set(r["tariffs"]) == {"kraftringen", "oresundskraft", "eon", "kalmar", "karlshamn", "vaxjo"}
