import pytest

from engine.automation.approve import plan_and_approve
from engine.automation.dispatch import ModbusAdapter, SimulatedAdapter, dispatch
from engine.automation.site_model import load_site


@pytest.fixture(scope="module")
def plastics():
    sm = load_site("plastics_factory")
    return sm, plan_and_approve(sm, "2026-12-09")


def test_dispatch_writes_nothing_to_critical_loads(plastics):
    sm, r = plastics
    d = dispatch(sm, r)
    touched = {a["asset_id"] for a in d["written"] + d["advice"]}
    assert d["n_writes"] > 0 and not touched & sm.untouchable()
    assert all(a["status"] == "logged (simulated)" for a in d["written"])


def test_manual_loads_get_advice_not_writes(plastics):
    sm, r = plastics
    d = dispatch(sm, r)
    assert all(a["control"] != "manual" for a in d["written"])
    assert d["advice"] and all(a["asset_id"] == "grind" and a["text"].startswith("Advice") for a in d["advice"])


def test_unapproved_plan_is_not_written():
    sm = load_site("cold_storage")
    r = plan_and_approve(sm, "2026-12-09")          # owner not asked yet
    assert r["approval"]["status"] == "needs_owner"
    d = dispatch(sm, r)
    assert d["written"] == [] and "not approved" in d["skipped"]


def test_roadmap_adapters_do_not_pretend(plastics):
    sm, r = plastics
    with pytest.raises(NotImplementedError):
        dispatch(sm, r, adapter=ModbusAdapter())
    log = SimulatedAdapter()
    dispatch(sm, r, adapter=log)
    assert log.log
