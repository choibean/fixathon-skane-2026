"""Writes a machine list (.xlsx) per core niche, from the site's own template + owner overlay.

Same columns as the onboarding machine-list format, so the files can be uploaded in "Get started".
Usage: .venv/bin/python scripts/make_machine_lists.py [out_dir]
"""
import json
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
NICHES = ["injection_moulding", "heat_treatment", "industrial_laundry"]
COLS = ["name", "rated_kw", "type", "priority", "critical", "earliest_start", "usual_start",
        "latest_finish", "run_hours", "max_shift_minutes"]
TYPE = {"shiftable": "start-time batch", "storable": "storage (heat/cold)",
        "interruptible": "can pause", "fixed": "fixed"}


def hhmm(slot):
    if slot is None:
        return ""
    m = int(slot) * 15
    return "24:00" if m >= 1440 else f"{m // 60:02d}:{m % 60:02d}"


def rows(niche):
    t = json.loads((ROOT / "engine/config/templates" / f"{niche}.json").read_text())
    o = json.loads((ROOT / "engine/automation/sites" / f"{niche}.json").read_text())
    over = o.get("loads", {})
    routine = o.get("routine") or {}
    pauses = {r["asset_id"]: r["minutes"] for r in (o.get("rules") or []) if isinstance(r, dict) and r.get("kind") == "max_pause_minutes"}
    max_shift = (o.get("approval") or {}).get("max_shift_minutes") or next(
        (r.get("minutes") for r in (o.get("rules") or []) if isinstance(r, dict) and r.get("kind") == "max_shift_minutes"), None)
    for a in t["assets"]:
        if a["id"] == "other":  # the rest of the real meter: listed as one must-run line
            yield ["Other loads (rest of the site, must run)", round(a["rated_kw"]), "fixed", 1, "yes",
                   "", "", "", "", 0]
            continue
        ov = over.get(a["id"], {})
        crit = bool(ov.get("critical") or ov.get("never_touch"))
        fc = a["flex_class"]
        s = a.get("shiftable") or {}
        st = a.get("storable") or {}
        it = a.get("interruptible") or {}
        if fc == "shiftable":
            early, usual = hhmm(s.get("earliest_start_slot")), routine.get(a["id"], "")
            finish, run_h = hhmm(s.get("must_finish_by_slot")), round(s.get("run_slots", 0) / 4, 2)
        elif fc == "storable":
            w = st.get("allowed_slots") or [0, 95]
            early, usual, finish = hhmm(w[0]), routine.get(a["id"], ""), hhmm(min(w[-1] + 1, 96))
            run_h = round(st.get("daily_energy_kwh", 0) / max(a["rated_kw"], 1e-9), 2)
        elif fc == "interruptible":
            w = it.get("active_window") or [0, 96]
            early, usual, finish, run_h = hhmm(w[0]), hhmm(w[0]), hhmm(w[1]), round((w[1] - w[0]) / 4, 2)
        else:
            early = usual = finish = ""
            run_h = ""
        shift = 0 if crit else (pauses.get(a["id"]) or ov.get("max_shift_minutes") or max_shift or (90 if fc in ("shiftable", "storable") else ""))
        typ = TYPE.get(fc, fc)
        if fc == "storable":   # a heater is a heat store, a chiller a cold store
            typ = {"heating": "store: heat", "cooling": "store: cold"}.get(st.get("charge_direction"), "store: air")
        # Priority follows how far the owner lets the machine move (the site's own limit).
        prio = 1 if crit else 5 if fc == "storable" else 4 if (isinstance(shift, int) and shift >= 180) else 3
        yield [a["name"], round(a["rated_kw"], 1), typ, prio,
               "yes" if crit else "no", early, usual, finish, run_h, shift]


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/samples/machine_lists"
    out.mkdir(parents=True, exist_ok=True)
    for n in NICHES:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "machines"
        ws.append(COLS)
        for r in rows(n):
            ws.append(r)
        p = out / f"machine_list_{n}.xlsx"
        wb.save(p)
        print(p, ws.max_row - 1, "machines")


if __name__ == "__main__":
    main()
