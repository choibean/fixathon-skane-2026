from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_automate_end_to_end():
    r = client.post("/api/automate", json={"site_id": "plastics_factory", "date": "2026-12-09"})
    assert r.status_code == 200
    j = r.json()
    assert j["approval"]["status"] == "auto_approved"
    assert j["summary"]["peak_cut_kw"] > 30 and len(j["plan_kw"]) == 24
    assert j["actions"] and not {a["asset_id"] for a in j["actions"]} & {"imm3", "light"}
    money = j["money"]
    assert money["kr_saved_yr"] > 0 and money["our_fee_sek"] > 0 and money["kw_cut"] > 30
    assert {"customer_keeps_sek", "flex_kw_offered", "kw_cut_stress_hours", "today_kr_saved"} <= set(money)
    for key in ("forecast", "levers", "advice", "guard_events", "site"):
        assert key in j


def test_automate_owner_question_and_override():
    asked = client.post("/api/automate", json={"site_id": "cold_storage", "date": "2026-12-09"}).json()
    assert asked["approval"]["status"] == "needs_owner" and asked["actions"] == []
    no = client.post("/api/automate", json={"site_id": "cold_storage", "date": "2026-12-09", "owner_answer": "no"}).json()
    assert no["approval"]["status"] == "auto_approved" and no["actions"]
    held = client.post("/api/automate", json={"site_id": "plastics_factory", "date": "2026-12-09",
                                              "overrides": {"vent": "hold"}}).json()
    assert all(a["asset_id"] != "vent" for a in held["actions"])


def test_automate_rejects_bad_input():
    assert client.post("/api/automate", json={"site_id": "nope"}).status_code == 422
    assert client.post("/api/automate", json={"date": "2030-01-01"}).status_code == 422
    assert client.post("/api/real-sites/bad/bill").status_code == 422
