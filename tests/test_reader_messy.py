"""Real-world machine lists: maintenance-system exports with title rows, Swedish headers, kW as text."""
import io

import openpyxl

from engine.automation.reader import RuleReader


def _xlsx(rows):
    wb = openpyxl.Workbook()
    for r in rows:
        wb.active.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_maintenance_export_with_title_rows():
    data = _xlsx([["Underhållssystem export"], ["Utskrivet 2026-12-01"], [],
                  ["Objekt-ID", "Benämning", "Placering", "Märkeffekt", "Anmärkning"],
                  ["U-101", "Härdugn 1", "Hall A", "120 kW", ""], ["U-130", "Kompressor", "", "37 kW", ""]])
    r = RuleReader().read("register.xlsx", data)
    assert r["kind"] == "machines"
    assert [m["name"] for m in r["machines"]] == ["Härdugn 1", "Kompressor"]
    assert [m["rated_kw"] for m in r["machines"]] == [120.0, 37.0]


def test_minimal_english_list():
    r = RuleReader().read("m.xlsx", _xlsx([["Machine", "Power"], ["Dryer", "12 kW"], ["Chiller", "25,5 kW"]]))
    assert r["kind"] == "machines" and [m["rated_kw"] for m in r["machines"]] == [12.0, 25.5]
