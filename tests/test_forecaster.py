import numpy as np
import pytest
from engine.forecaster import forecast


def test_seeded_forecast_and_hourly_bands():
    template = {"assets": [{"id": "x", "name": "Motor", "flex_class": "shiftable"}]}
    schedule = {"asset_curves": {"x": [0.] * 24 + [20.] * 40 + [0.] * 32}}
    state = {"mtd_max_hour": 15, "subscribed_kw": 25}
    a = forecast(template, schedule, state); b = forecast(template, schedule, state)
    assert a == b
    assert len(a["p50"]) == 24
    assert all(x <= y <= z for x, y, z in zip(a["p10"], a["p50"], a["p90"]))
    assert all(0 <= p <= 1 for p in a["p_new_monthly_peak"])
    assert a["p_new_monthly_peak"][10] > .8
    assert a["top_contributors"][0]["id"] == "x"
    with pytest.raises(ValueError):
        forecast(template, schedule, state, n=0)
