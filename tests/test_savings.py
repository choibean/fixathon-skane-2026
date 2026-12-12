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
