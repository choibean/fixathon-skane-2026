import numpy as np
import pytest
from engine.disaggregator import disaggregate


def fixture():
    template = {"assets": [
        {"id": "motor", "name": "Motor", "rated_kw": 10, "startup_kw": 20, "startup_slots": 2,
         "flex_class": "shiftable", "shiftable": {"earliest_start_slot": 20, "latest_start_slot": 25, "run_slots": 10, "must_finish_by_slot": 40}},
        {"id": "lamp", "name": "Lamp", "rated_kw": 2, "flex_class": "fixed", "fixed": {"active_window": [0, 96], "idle_kw": 0}},
    ]}
    motor = np.zeros(96); motor[22:24] = 20; motor[24:32] = 10
    return template, motor, motor + 2


def test_infers_start_and_locks_exact_submeter():
    template, motor, meter = fixture()
    result = disaggregate(template, meter)
    assert result["mae_kw"] < 1e-6
    assert result["assets"][0]["inferred_start_slot"] == 22
    locked = disaggregate(template, meter, {"motor": motor})
    assert locked["mae_kw"] < 1e-6
    assert locked["assets"][0]["submetered"]
    assert np.allclose(locked["assets"][0]["power_kw"], motor)


def test_rejects_bad_meter_and_unknown_submeters():
    template, motor, meter = fixture()
    with pytest.raises(ValueError): disaggregate(template, [0])
    with pytest.raises(ValueError): disaggregate(template, meter, {"unknown": motor})
