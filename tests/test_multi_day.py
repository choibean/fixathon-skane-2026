from engine import multi_day


def test_rolling_state_and_separate_billing_histories(monkeypatch):
    tariff = {"transfer_base": 0., "transfer_spot": 0., "window": [7,21], "top_k": 3,
              "winter_months": [12], "power_fee": 1., "subscription_per_kw_month": 0.}
    monkeypatch.setattr(multi_day.data_loader, "load_day", lambda date: {"spot": [1.] * 96})
    monkeypatch.setattr(multi_day.baseline, "simulate", lambda template: {"total": [10.] * 96})
    states = []
    def optimize(template, tariff, market, date, state):
        states.append(state)
        return {"total": [8.] * 96}
    monkeypatch.setattr(multi_day.optimizer, "optimize", optimize)
    result = multi_day.simulate_month({}, tariff, 20, "2026-12-04", "2026-12-07")
    assert [day["date"] for day in result["days"]] == ["2026-12-04", "2026-12-07"]
    assert states[0]["mtd_top_peaks"] == []
    assert states[1]["mtd_top_peaks"] == [8.]
    assert states[1]["mtd_max_hour"] == 8.
    assert result["baseline"]["monthly_peak_kw"] == 10
    assert result["smart"]["monthly_peak_kw"] == 8
    assert len(result["histories"]["smart"]) == 2
