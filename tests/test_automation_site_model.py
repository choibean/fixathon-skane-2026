import json

import pytest

from engine import data_loader
from engine.automation.site_model import Site, SiteModel, list_sites, load_site, slot_of


def test_all_sites_load_and_cover_every_load():
    assert set(list_sites()) >= {"plastics_factory", "commercial_bakery", "cold_storage"}
    for sid in list_sites():
        m = load_site(sid)
        assert {r["id"] for r in m.describe()} == set(m.assets)
        assert m.untouchable() and not (m.untouchable() & m.controllable())


def test_never_touch_and_critical_are_untouchable():
    m = load_site("plastics_factory")
    assert {"imm3", "light"} <= m.untouchable()
    assert "grind" in m.advice_only()
    modes = {r["id"]: r["mode"] for r in m.describe()}
    assert modes["imm3"] == "never touched" and modes["grind"] == "advice" and modes["imm1"] == "automatic"


def test_planning_template_applies_band_and_pause():
    m = load_site("plastics_factory")
    t = {a["id"]: a for a in m.planning_template()["assets"]}
    assert t["vent"]["interruptible"]["max_pause_slots"] == 2
    raw = {"id": "x", "name": "x", "template_id": "cold_storage",
           "loads": {a["id"]: {"control": "bms"} for a in data_loader.load_template("cold_storage")["assets"]},
           "rules": [{"kind": "state_band", "asset_id": "chilled", "min": 2.5, "max": 3.5, "unit": "°C"}]}
    m2 = SiteModel(Site.model_validate(raw), data_loader.load_template("cold_storage"))
    st = {a["id"]: a for a in m2.planning_template()["assets"]}["chilled"]["storable"]
    assert (st["state_min"], st["state_max"]) == (2.5, 3.5)
    # the original template is not mutated
    assert m2.template["assets"][1]["storable"]["state_min"] == 2


def _raw(**over):
    tpl = data_loader.load_template("commercial_bakery")
    raw = {"id": "b", "name": "b", "template_id": "commercial_bakery",
           "loads": {a["id"]: {"control": "timer"} for a in tpl["assets"]}}
    raw.update(over)
    return raw, tpl


@pytest.mark.parametrize("bad", [
    {"rules": [{"kind": "never_touch", "asset_id": "nope"}]},
    {"rules": [{"kind": "state_band", "asset_id": "oven1", "min": 2, "max": 4, "unit": "°C"}]},
    {"rules": [{"kind": "state_band", "asset_id": "cold", "min": 2, "max": 4, "unit": "kWh"}]},
    {"rules": [{"kind": "max_pause_minutes", "asset_id": "cold", "minutes": 30}]},
    {"rules": [{"kind": "ready_by", "asset_id": "water", "time": "06:00", "min_state": 999}]},
])
def test_invalid_rules_rejected(bad):
    raw, tpl = _raw(**bad)
    with pytest.raises(ValueError):
        SiteModel(Site.model_validate(raw), tpl)


def test_every_load_must_be_classified():
    raw, tpl = _raw()
    raw["loads"].pop("oven1")
    with pytest.raises(ValueError, match="no load entry"):
        SiteModel(Site.model_validate(raw), tpl)


def test_bad_control_and_time():
    raw, tpl = _raw()
    raw["loads"]["oven1"]["control"] = "modbus_magic"
    with pytest.raises(ValueError):
        Site.model_validate(raw)
    assert slot_of("06:00") == 24 and slot_of("23:45") == 95
    with pytest.raises(ValueError):
        slot_of("06:10")
