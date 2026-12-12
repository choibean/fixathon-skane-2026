"""Writes the three core-niche demo sites (injection moulding, heat treatment, industrial laundry).

Each site = a planning template (engine/config/templates/<id>.json) + an owner overlay
(engine/automation/sites/<id>.json). The machine split is MODELLED for the niche; the site's
total load is a REAL open-data meter day from a comparable factory (SINTEF/CINELDI, Norway,
CC BY 4.0). The part of the meter the machines do not explain is the asset "other" (critical,
never moved), filled from the meter at planning time (plan.todays_routine).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
H = 4  # slots per hour


def shiftable(id, name, kw, start_kw, run_h, earliest, latest_start, finish, why, cat="production", startup_slots=2):
    return {"id": id, "name": name, "category": cat, "flex_class": "shiftable", "rated_kw": kw, "startup_kw": start_kw,
            "startup_slots": startup_slots, "duty_cycle": 1.0, "has_submeter": False,
            "shiftable": {"earliest_start_slot": int(earliest * H), "latest_start_slot": int(latest_start * H),
                          "run_slots": int(run_h * H), "must_finish_by_slot": int(finish * H), "timer_capable": True}, "_why": why}


def store(id, name, kw, kwh, why, direction="energy", window=(0, 95), cat="utility"):
    return {"id": id, "name": name, "category": cat, "flex_class": "storable", "rated_kw": kw, "startup_kw": kw,
            "startup_slots": 1, "duty_cycle": 1.0, "has_submeter": False,
            "storable": {"unit": "kWh", "capacity_kwh": kwh, "state_min": 0.0, "state_max": kwh, "state_init": 0.0,
                         "state_target_end": kwh, "charge_rate_per_slot": kw / H, "loss_rate_per_slot": 0.0,
                         "ambient_sensitivity": 0.0, "allowed_slots": list(window), "charge_direction": direction,
                         "daily_energy_kwh": kwh}, "_why": why}


def pause(id, name, kw, low_kw, window_h, why, max_pause=2):
    return {"id": id, "name": name, "category": "utility", "flex_class": "interruptible", "rated_kw": kw, "startup_kw": kw,
            "startup_slots": 1, "duty_cycle": 1.0, "has_submeter": False,
            "interruptible": {"active_window": [int(window_h[0] * H), int(window_h[1] * H)], "curtailed_kw": low_kw,
                              "max_pause_slots": max_pause, "min_uptime_slots": 4, "max_curtailments_per_day": 3}, "_why": why}


def fixed(id, name, kw, window_h, idle=0.0, cat="utility"):
    return {"id": id, "name": name, "category": cat, "flex_class": "fixed", "rated_kw": kw, "startup_kw": kw,
            "startup_slots": 1, "duty_cycle": 1.0, "has_submeter": False,
            "fixed": {"active_window": [int(window_h[0] * H), int(window_h[1] * H)], "idle_kw": idle}}


def other(peak):
    return {"id": "other", "name": "Other loads (from the meter)", "category": "building", "flex_class": "interruptible",
            "rated_kw": peak, "startup_kw": peak, "startup_slots": 1, "duty_cycle": 1.0, "has_submeter": False,
            "interruptible": {"active_window": [0, 96], "curtailed_kw": peak, "max_pause_slots": 1, "min_uptime_slots": 4,
                              "max_curtailments_per_day": 0},
            "_why": "Everything on the real meter that the listed machines do not explain. Never moved."}


SITES = [
    {"id": "injection_moulding", "name": "Injection moulding (Helsingborg)", "sector": "plastics", "location": "helsingborg",
     "meter": {"source": "sintef", "site": "r1v0.23b3", "day": "2021-12-08",
               "label": "real meter day of a comparable factory (SINTEF/CINELDI, Norway, CC BY 4.0, Wed 8 Dec 2021)"},
     "shift": [6, 22], "subscribed": 220, "max_shift": 90, "contact": "Production manager (SMS)",
     "assets": [
         shiftable("imm1", "Injection moulder 1", 18, 30, 10, 4, 8, 22, "Barrel heaters on a timer: heat-ups need not overlap."),
         shiftable("imm2", "Injection moulder 2", 18, 30, 10, 4, 8.5, 22, "As moulder 1."),
         shiftable("imm3", "Injection moulder 3 (customer order)", 18, 30, 10, 4, 9, 22, "Never touch: running a customer order."),
         shiftable("imm4", "Injection moulder 4", 18, 30, 10, 4, 9.5, 22, "As moulder 1."),
         store("dryer", "Granule dryer", 15, 60, "Dried granulate keeps in the hopper: dry at night.", cat="production"),
         store("grind", "Regrind granulator", 12, 24, "Regrind can wait for a quiet hour.", window=(24, 87), cat="production"),
         pause("chill", "Process chiller", 15, 5, (6, 18), "Mould cooling water coasts 30 min."),
         fixed("comp", "Compressor", 12, (6, 18), idle=2.0),
         store("heat", "Space heating (heat pump)", 9, 54, "The building holds its heat: warm it before the shift.", direction="heating", cat="building"),
     ],
     "loads": {"heat": "bms", "imm1": "timer", "imm2": "timer", "imm3": "timer", "imm4": "timer", "dryer": "timer", "grind": "manual",
               "chill": "bms", "comp": "manual"},
     "critical": ["imm3"], "never_touch": ["imm3"],
     "routine": {"heat": "05:00", "imm1": "06:00", "imm2": "06:30", "imm3": "07:00", "imm4": "07:30", "dryer": "10:00", "grind": "13:00"},
     "rules": [{"kind": "max_pause_minutes", "asset_id": "chill", "minutes": 30, "text": "Process chiller pauses at most 30 min"}]},
    {"id": "heat_treatment", "name": "Heat treatment (Malmö)", "sector": "metal", "location": "malmo",
     "meter": {"source": "sintef", "site": "r1v0.415b7", "day": "2021-12-08",
               "label": "real meter day of a comparable factory (SINTEF/CINELDI, Norway, CC BY 4.0, Wed 8 Dec 2021)"},
     "shift": [6, 23], "subscribed": 900, "max_shift": 240, "contact": "Plant manager (SMS)",
     "assets": [
         shiftable("temper1", "Tempering furnace 1", 120, 160, 8, 0, 16, 24, "Tempering batches can run at night."),
         shiftable("temper2", "Tempering furnace 2", 120, 160, 8, 0, 16, 24, "As furnace 1."),
         shiftable("washer", "Parts washer", 60, 60, 3, 4, 20, 23, "Washing before hardening: any time in the shift.", startup_slots=1),
         store("quench", "Quench oil heater", 80, 240, "Oil holds its heat: warm it before the shift.", direction="heating"),
         pause("cooling", "Cooling tower fans", 50, 20, (7, 23), "Water circuit has inertia: fans slow 30 min."),
         fixed("endo", "Endothermic gas generator", 40, (0, 24)),
         fixed("comp", "Compressors", 30, (6, 23), idle=5.0),
     ],
     "loads": {"temper1": "timer", "temper2": "timer", "washer": "timer", "quench": "bms", "cooling": "bms", "endo": "manual", "comp": "manual"},
     "critical": ["endo"], "never_touch": [],
     "routine": {"temper1": "07:00", "temper2": "07:00", "washer": "07:00", "quench": "06:00"},
     "rules": [{"kind": "max_pause_minutes", "asset_id": "cooling", "minutes": 30, "text": "Cooling tower fans slow at most 30 min"}]},
    {"id": "industrial_laundry", "name": "Industrial laundry (Kristianstad)", "sector": "laundry", "location": "kristianstad",
     "meter": {"source": "sintef", "site": "r2v0.415b3", "day": "2021-12-08",
               "label": "real meter day of a comparable factory (SINTEF/CINELDI, Norway, CC BY 4.0, Wed 8 Dec 2021)"},
     "shift": [5, 17], "subscribed": 120, "max_shift": 120, "contact": "Laundry manager (SMS)",
     "assets": [
         store("hotwater", "Hot water tank (electric)", 15, 120, "Wash water is made ahead in the tank: heat at night.", direction="heating"),
         shiftable("tunnel", "Tunnel washer", 25, 32, 10, 4, 6, 17, "Starts when the first carts are sorted.", startup_slots=1),
         shiftable("dryer1", "Tumble dryer 1", 18, 18, 8, 5, 9, 17, "Dryers follow the washer by an hour or two."),
         shiftable("dryer2", "Tumble dryer 2", 18, 18, 6, 6, 11, 17, "As dryer 1."),
         shiftable("ironer", "Flatwork ironer", 15, 20, 7, 6, 10, 17, "Ironer line, heated rolls."),
         fixed("comp", "Compressor", 5, (5, 16), idle=1.0),
         fixed("lights", "Lighting + sorting area", 3, (5, 17), idle=0.5, cat="building"),
     ],
     "loads": {"hotwater": "bms", "tunnel": "timer", "dryer1": "timer", "dryer2": "timer", "ironer": "manual", "comp": "manual", "lights": "manual"},
     "critical": ["lights"], "never_touch": [],
     "routine": {"hotwater": "05:00", "tunnel": "05:00", "dryer1": "06:00", "dryer2": "09:00", "ironer": "08:00"},
     "rules": [{"kind": "ready_by", "asset_id": "hotwater", "time": "07:00", "min_state": 30,
                "text": "At least 30 kWh of hot water ready by 07:00"}]},
]


MATCHES = ROOT / "engine/automation/results/niche_matches.json"
SCALED = ("rated_kw", "startup_kw")


def typical_winter_weekday(kw):
    """A complete winter (Nov-Feb) weekday whose daily peak is the median of those days."""
    h = kw.resample("1h").mean()
    days = h.groupby(h.index.date).agg(["max", "count"])
    idx = pd.to_datetime(days.index)
    ok = days[(days["count"] == 24) & idx.month.isin((11, 12, 1, 2)) & (idx.dayofweek < 5) & (days["max"] > 0)]
    ok = ok.sort_values("max")
    return str(ok.index[len(ok) // 2])


def scale_assets(assets, rules, k):
    """Scale the modelled machines by k (kW, kWh): the niche's machine mix sized to this factory."""
    for a in assets:
        for f in SCALED:
            a[f] = a[f] * k
        for blk, fields in (("storable", ("capacity_kwh", "state_max", "state_target_end", "charge_rate_per_slot", "daily_energy_kwh")),
                            ("interruptible", ("curtailed_kw",)), ("fixed", ("idle_kw",))):
            if blk in a:
                for f in fields:
                    a[blk][f] = a[blk][f] * k
    for r in rules:
        if "min_state" in r:
            r["min_state"] = round(r["min_state"] * k, 1)


def apply_match(s):
    """Point a niche at its best-matching real meter (scripts/match_niches.py), if matched."""
    if not MATCHES.is_file():
        return
    m = json.loads(MATCHES.read_text()).get(s["id"])
    if not m:
        return
    from engine.automation.meter_data import get_source
    b = m["best"]
    kw = get_source(b["source"]).load(b["site"])["kw"]
    src = {"sintef": "SINTEF/CINELDI, Norway, CC BY 4.0", "kit": "KIT 50 industrial plants, Germany, CC BY 4.0",
           "cossmic": "CoSSMic/OPSD, Germany", "mtu": "MTU, Ireland"}.get(b["source"], b["source"])
    day = typical_winter_weekday(kw)
    s["meter"] = {"source": b["source"], "site": b["site"], "day": day, "r": b["r"], "dk36": m["dk36"],
                  "industry": m["industry"], "year_peak_kw": b["peak_kw"],
                  "basis": m.get("basis"),
                  "label": (f"real meter of an anonymous German SME (KIT 50 plants, {b['site'].split('_')[-1]}), chosen because its "
                            + (f"curve best matches Danish {m['industry'].split(' (')[0]} (Energinet, r = {b['r']:.2f})"
                               if m.get("basis") == "energinet" else
                               f"size and curve best match a typical {s['sector']} weekday (our reference shape, r = {b['r']:.2f}; "
                               "Danish industry check pending)") + "; machine split modelled")}
    s["subscribed"] = int(-(-b["peak_kw"] // 10) * 10)
    bt = json.loads((ROOT / "engine/automation/results/backtest_kit.json").read_text())["sites"].get(b["site"])
    if bt:   # full-year backtest of this plant (forecast at 17:00 the day before)
        s["meter"]["backtest"] = {"gbm_caught": bt["gbm"]["caught"], "naive_caught": bt["naive"]["caught"],
                                  "months": bt["gbm"]["months"]}


def main():
    from engine.automation.meter_data import get_source
    from engine.automation.plan import _hourly, todays_routine
    from engine.automation.site_model import load_site
    for s in SITES:
        apply_match(s)
        grown = False
        for _ in range(8):
            write(s)
            sm = load_site(s["id"])
            routine = todays_routine(sm)
            # Check every quarter-hour (start-up spikes live inside the hour).
            machines = np.sum([np.asarray(c) for k, c in routine["asset_curves"].items() if k != "other"], axis=0)
            real = __import__("engine.automation.plan", fromlist=["x"]).real_meter_day(
                s["meter"]["source"], s["meter"]["site"], s["meter"]["day"])
            over = machines - real
            if over.max() <= 0.5 and not grown and machines.max() < 0.7 * real.max():
                # A bigger plant than our model: grow the machine mix towards ~75 % of the day's peak.
                scale_assets(s["assets"], s["rules"], 0.75 * real.max() / machines.max()); grown = True
                continue
            if over.max() <= 0.5:
                break
            k = 0.95 * float(np.min(np.where(machines > 0, real / np.maximum(machines, 1e-9), np.inf)))
            scale_assets(s["assets"], s["rules"], min(k, 0.98))
        print(s["id"], s["meter"]["source"], s["meter"]["site"], s["meter"]["day"], "day peak", round(float(real.max())),
              "machines max", round(float(machines.max())), "over", round(float(over.max()), 1))


def write(s):
    from engine.automation.meter_data import get_source
    if True:
        df = get_source(s["meter"]["source"]).load(s["meter"]["site"])
        day = df["kw"].loc[s["meter"]["day"]].resample("1h").mean()
        peak = float(day.max())
        # Owner limit: a batch may move at most max_shift minutes from its usual start.
        for a in s["assets"]:
            if a["flex_class"] == "shiftable" and a["id"] in s["routine"]:
                h, m = map(int, s["routine"][a["id"]].split(":"))
                usual, room, c = h * H + m // 15, s["max_shift"] // 15, a["shiftable"]
                c["earliest_start_slot"] = max(c["earliest_start_slot"], usual - room)
                c["latest_start_slot"] = min(usual + room, c["must_finish_by_slot"] - c["run_slots"])
        tmpl = {"id": s["id"], "name": s["name"], "_concept": "Core niche demo site: machine split MODELLED, total load = REAL "
                "open meter day (see the site file). Written by scripts/make_niche_sites.py.", "sector": s["sector"],
                "price_zone": "SE4", "shift": {"start_slot": s["shift"][0] * H, "end_slot": s["shift"][1] * H,
                                               "label": f"{s['shift'][0]:02d}:00-{s['shift'][1]:02d}:00"},
                "production_days": "weekdays", "default_tariff": "kraftringen", "default_subscribed_kw": s["subscribed"],
                "default_submeters": [], "slot_minutes": 15, "precedence": [], "assets": s["assets"] + [other(round(peak, 1))]}
        (ROOT / "engine/config/templates" / f"{s['id']}.json").write_text(json.dumps(tmpl, indent=2, ensure_ascii=False) + "\n")
        loads = {aid: {"control": c, "group": "process", **({"critical": True} if aid in s["critical"] else {})} for aid, c in s["loads"].items()}
        loads["other"] = {"critical": True, "control": "manual", "group": "other", "note": "The rest of the real meter: never moved"}
        rules = [{"kind": "never_touch", "asset_id": a, "text": f"{next(x['name'] for x in s['assets'] if x['id'] == a)} is never touched"} for a in s["never_touch"]]
        site = {"id": s["id"], "name": s["name"], "template_id": s["id"], "tariff_id": "kraftringen", "location": s["location"],
                "meter": s["meter"], "loads": loads, "rules": rules + s["rules"], "routine": s["routine"],
                "approval": {"max_shift_minutes": s["max_shift"], "contact": s["contact"]}}
        (ROOT / "engine/automation/sites" / f"{s['id']}.json").write_text(json.dumps(site, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
