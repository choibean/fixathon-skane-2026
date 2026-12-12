"""Onboarding: read anything (meter / bill / machines), map machines to a plan, analyse."""
import subprocess
from pathlib import Path

import pytest

from engine.automation import onboard
from engine.automation.reader import map_headers, read_bill_text, read_file, sv_number

SAMPLES = Path(__file__).resolve().parents[1] / "web" / "public" / "samples"


def test_samples_are_classified_and_read():
    meter = read_file("SAMPLE_matardata_kraftringen.csv", (SAMPLES / "SAMPLE_matardata_kraftringen.csv").read_bytes())
    assert meter["kind"] == "meter" and meter["summary"]["days"] > 100
    bill = read_file("SAMPLE_faktura_kraftringen.pdf", (SAMPLES / "SAMPLE_faktura_kraftringen.pdf").read_bytes())
    assert bill["kind"] == "bill" and bill["bill"]["tariff_id"] == "kraftringen"
    assert bill["bill"]["subscribed_kw"] == 220 and bill["bill"]["peak_kw"] == pytest.approx(217.4)
    ms = read_file("SAMPLE_maskinlista.xlsx", (SAMPLES / "SAMPLE_maskinlista.xlsx").read_bytes())
    assert ms["kind"] == "machines" and len(ms["machines"]) == 7 and "Avdelning" in ms["unknown_columns"]
    line3 = next(m for m in ms["machines"] if m["name"].startswith("Linje 3"))
    assert line3["critical"] and line3["priority"] == 1


def test_fuzzy_header_mapping_and_units():
    mapping, unknown, scale = map_headers(["Maskin", "Effekt (W)", "Prioritet", "Kritisk", "Drifttid", "Färg"])
    assert set(mapping.values()) == {"name", "rated_kw", "priority", "critical", "run_hours"}
    assert unknown == ["Färg"] and scale[1] == 0.001
    mapping, _, scale = map_headers(["Machine name", "Rated power kVA", "Type"])
    assert mapping == {0: "name", 1: "rated_kw", 2: "type"} and scale[1] == 0.9


def test_bill_regex_swedish_numbers():
    assert sv_number("1 234,50 kr") == 1234.5 and sv_number("61.250") == 61250 and sv_number("217,4") == 217.4
    b = read_bill_text("Öresundskraft Elnät\nAbonnerad effekt: 1 250 kW\nMax effekt 1 198,6 kW\nAtt betala 312 400,00 kr")
    assert b["bill"]["tariff_id"] == "oresundskraft"
    assert b["bill"]["subscribed_kw"] == 1250 and b["bill"]["peak_kw"] == 1198.6 and b["bill"]["total_sek"] == 312400


def test_machine_list_is_a_valid_plan_and_critical_gets_no_tasks():
    sm, tmpl = onboard.machines_to_site(onboard.EXAMPLE_MACHINES, "Test AB")
    assert {a["flex_class"] for a in tmpl["assets"]} >= {"shiftable", "storable", "interruptible", "fixed"}
    out = onboard.plan_tasks(onboard.EXAMPLE_MACHINES, "Test AB", "kraftringen")
    assert out["status"] == "auto_approved" and out["summary"]["plan_peak_kw"] <= out["summary"]["routine_peak_kw"]
    crit = {a["id"] for a in tmpl["assets"] if a["name"].startswith("Line 3")}
    assert crit and not any(a["asset_id"] in crit for a in out["actions"])
    assert out["moved_first"][0]["priority"] == max(m["priority"] for m in out["moved_first"])


def test_upload_swedish_csv_gives_results(tmp_path, monkeypatch):
    monkeypatch.setattr(onboard, "ROOT", tmp_path)
    csv = (SAMPLES / "SAMPLE_matardata_kraftringen.csv").read_text()
    onboard.save_inputs("Prov AB", meter_csv=csv, bill={"tariff_id": "kraftringen", "contract": "spot"},
                        machines=onboard.EXAMPLE_MACHINES)
    r = onboard.analyse("prov_ab", backtest_months=3)
    assert not r["errors"], r["errors"]
    assert r["annual_bill"]["tariffs"]["kraftringen"]["after"]["0.1"]["saved_sek"] > 0
    assert r["backtest"]["gbm"]["months"] and r["plan"]["actions"] and r["priorities"]
    assert (tmp_path / "prov_ab" / "results.json").is_file()


def test_customer_folder_is_never_tracked():
    root = Path(__file__).resolve().parents[1]
    tracked = subprocess.run(["git", "ls-files", "data/customer"], cwd=root, capture_output=True, text=True).stdout
    assert tracked.strip() == ""
    ignored = subprocess.run(["git", "check-ignore", "data/customer/any_company/meter/meter.csv"], cwd=root, capture_output=True, text=True)
    assert ignored.returncode == 0
