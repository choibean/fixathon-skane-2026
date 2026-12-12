import copy

import numpy as np

from engine.automation.approve import check_plan, decide, plan_and_approve
from engine.automation.plan import plan_site
from engine.automation.site_model import load_site


def test_plan_inside_rules_is_auto_approved():
    r = plan_and_approve(load_site("plastics_factory"), "2026-12-09")
    assert r["approval"]["status"] == "auto_approved"
    kinds = {c["kind"] for c in r["approval"]["checks"]}
    assert {"untouched", "ready_by", "max_pause", "peak"} <= kinds


def test_approval_rejects_never_touch_change():
    sm = load_site("plastics_factory")
    r = plan_site(sm, "2026-12-09")
    bad = copy.deepcopy(r)
    bad["plan"]["asset_curves"]["imm3"] = list(np.roll(bad["plan"]["asset_curves"]["imm3"], -4))
    d = decide(sm, bad)
    assert d["status"] == "blocked"
    assert any(c["asset_id"] == "imm3" and c["kind"] == "untouched" for c in d["failed"])


def test_ready_by_violation_is_hard():
    sm = load_site("plastics_factory")
    r = plan_site(sm, "2026-12-09")
    r["plan"]["states"]["hotw"][24] = 50.0
    assert decide(sm, r)["status"] == "blocked"


def test_beyond_policy_asks_owner_and_no_replans_with_loads_held():
    sm = load_site("cold_storage")
    asked = plan_and_approve(sm, "2026-12-09")
    assert asked["approval"]["status"] == "needs_owner" and "YES" in asked["approval"]["question"]
    no = plan_and_approve(sm, "2026-12-09", owner_answer="no")
    assert no["approval"]["status"] == "auto_approved"
    assert {"defrost_a", "defrost_b"} <= set(no["approval"]["held_by_override"])
    yes = plan_and_approve(sm, "2026-12-09", owner_answer="yes")
    assert yes["approval"]["status"] == "approved_by_owner"


def test_operator_override_holds_load_and_replans():
    sm = load_site("plastics_factory")
    r = plan_and_approve(sm, "2026-12-09", overrides={"vent": "hold"})
    assert np.allclose(r["plan"]["asset_curves"]["vent"], r["routine"]["asset_curves"]["vent"])
    assert r["approval"]["status"] == "auto_approved"
