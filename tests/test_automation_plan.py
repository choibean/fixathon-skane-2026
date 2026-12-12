import numpy as np
import pytest

from engine.automation.plan import plan_site, summary, pin, todays_routine
from engine.automation.site_model import load_site


@pytest.fixture(scope="module")
def plastics():
    return plan_site(load_site("plastics_factory"), "2026-12-09")


def test_routine_peak_is_mid_morning_overlap(plastics):
    s = summary(plastics)
    assert 8 <= s["routine_peak_hour"] <= 11


def test_plan_cuts_peak_and_never_raises_it(plastics):
    assert summary(plastics)["peak_cut_kw"] > 30
    for sid in ("commercial_bakery", "cold_storage"):
        assert summary(plan_site(load_site(sid), "2026-12-09"))["peak_cut_kw"] >= -0.5


def test_critical_and_never_touch_held_at_routine(plastics):
    for aid in ("imm3", "light"):
        assert np.allclose(plastics["routine"]["asset_curves"][aid], plastics["plan"]["asset_curves"][aid])
    assert "imm3" not in {l["id"] for l in plastics["levers"]}


def test_extra_pin_holds_a_storable_via_fixed_blocks():
    sm = load_site("plastics_factory")
    r = plan_site(sm, "2026-12-09", extra_pins={"hotw"})
    assert np.allclose(r["routine"]["asset_curves"]["hotw"], r["plan"]["asset_curves"]["hotw"])


def test_pin_blocks_redraw_curve():
    sm = load_site("cold_storage")
    routine = todays_routine(sm)
    t, overrides, split = pin(sm.template, routine, {"freezer"})
    blocks = [a for a in t["assets"] if a["id"].startswith("freezer#pin")]
    curve = np.zeros(96)
    for b in blocks:
        lo, hi = b["fixed"]["active_window"]
        curve[lo:hi] += b["rated_kw"]
    assert np.allclose(curve, routine["asset_curves"]["freezer"]) and split["freezer"]


def test_storable_energy_kept(plastics):
    for aid in ("dryer", "hotw", "grind"):
        assert sum(plastics["plan"]["asset_curves"][aid]) == pytest.approx(sum(plastics["routine"]["asset_curves"][aid]), rel=1e-3)
