"""Core-niche demo sites: real meter day as the routine, modelled machines inside it, weather per town."""
import numpy as np
import pytest

from engine.automation import service
from engine.automation.approve import plan_and_approve
from engine.automation.plan import _hourly, real_meter_day, summary, todays_routine
from engine.automation.site_model import load_site

NICHES = {"injection_moulding": "helsingborg", "heat_treatment": "malmo", "industrial_laundry": "kristianstad"}


def _real(sm):
    m = sm.site.meter
    try:
        return real_meter_day(m["source"], m["site"], m["day"])
    except Exception as e:  # raw open data not downloaded on this machine
        pytest.skip(f"real meter data not available: {e}")


@pytest.mark.parametrize("sid", NICHES)
def test_routine_is_the_real_meter_day(sid):
    sm = load_site(sid)
    real = _hourly(_real(sm))
    routine = _hourly(todays_routine(sm)["total"])
    assert np.abs(routine - real).max() < 1.0      # modelled machines fit inside the real meter


@pytest.mark.parametrize("sid", NICHES)
def test_plan_cuts_peak_within_owner_limits(sid):
    sm = load_site(sid)
    _real(sm)
    r = plan_and_approve(sm, "2026-12-09")
    s = summary(r)
    assert r["approval"]["status"] == "auto_approved"
    assert "dropped" not in (r["approval"].get("note") or "")
    assert s["plan_peak_kw"] < 0.95 * s["routine_peak_kw"]      # at least a 5 % cut


@pytest.mark.parametrize("sid,town", NICHES.items())
def test_weather_follows_site_town(sid, town):
    assert service.site_location(sid) == town
    sm = load_site(sid)
    _real(sm)
    mild = summary(plan_and_approve(sm, "2026-12-09"))["energy_kwh_routine"]
    cold = summary(plan_and_approve(sm, "2026-12-09", temp_c=-6.0))["energy_kwh_routine"]
    assert cold > mild                              # a cold morning raises today's heating energy


@pytest.mark.parametrize("sid", NICHES)
def test_niche_meter_is_kit(sid):
    assert load_site(sid).site.meter["source"] == "kit"     # one dataset: KIT 50 German plants
