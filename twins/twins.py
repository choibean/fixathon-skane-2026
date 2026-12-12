"""Digital twins of 5 energy-heavy industries + one shared peak-management engine.

Real inputs : SE4 day-ahead prices 15-min (ENTSO-E via Rebase), Dec 1-11 2026;
              grid tariffs (Kraftringen 2026, Öresundskraft 2026) from notes/tariffs_and_factcheck.md.
Simulated   : the sites and their assets (typical ranges, notes/machine_profiles.md).
Engine      : every asset = rated kW + start-up profile + flexibility class + constraints.
  classes   : fixed (runs in its window; start can be staggered within stagger_min)
              shiftable (needs energy_kwh/day in allowed hours, in blocks of block_q quarters)
              storable  (continuous load that can pre-charge in cheap/low hours and coast up to coast_q
                         quarters at reduced power)
Optimizer   : greedy peak-first scheduling (stagger starts, place shiftable blocks in the lowest-load,
              cheapest slots outside 07-21, pre-charge/coast storable loads around the peak hours).
Outputs     : twins/out/<site>/timeseries.csv, twins/out/<site>/summary.json, twins/out/summary_all.json
"""
import csv, json, os
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = os.path.join(HERE, "..", "data", "raw", "prices", "SE-SE4.json")
OUT = os.path.join(HERE, "out")
EUR_SEK, Q, START, END = 11.0, 15, "2026-12-01", "2026-12-11"

TARIFFS = {
    # Kraftringen Nät, LV effektabonnemang (>200 A), 2026
    "kraftringen": {"name": "Kraftringen 2026", "fixed_sek_kw_month": 110, "power_fee_sek_kw_month": 60,
                    "subscribed_kw": None, "overuse_mult": 1.0},
    # Öresundskraft, effektabonnemang 0.4 kV 2026: 963 SEK/kW/yr subscription, double fee on overuse.
    # Subscribed power assumed at 80% of the baseline peak (sites that under-subscribe, like the cosmetics case).
    "oresundskraft": {"name": "Öresundskraft 2026", "fixed_sek_kw_month": 963 / 12, "power_fee_sek_kw_month": 0,
                      "subscribed_kw": "80%", "overuse_mult": 2.0},
}

def A(id, name, cls, kw, **kw2):
    d = {"id": id, "name": name, "class": cls, "kw": kw}; d.update(kw2); return d

SITES = [
    {"id": "plastics", "name": "Plastics, injection moulding (2 shifts)", "shift": (6, 22), "days": "weekdays", "assets": [
        *[A(f"imm{i}", f"Injection moulder {i}", "fixed", 14 + (4 if i > 4 else 0), startup_kw=32 + (8 if i > 4 else 0), startup_q=2, stagger_min=60) for i in range(1, 7)],
        A("comp1", "Compressor 1", "fixed", 18, startup_kw=30, startup_q=1, stagger_min=90),
        A("comp2", "Compressor 2", "fixed", 18, startup_kw=30, startup_q=1, stagger_min=90),
        A("chill", "Process chiller", "storable", 25, coast_q=4, coast_frac=0.3, in_shift=True),
        A("vent", "Ventilation", "fixed", 16, startup_kw=16, startup_q=1, stagger_min=60),
        A("light", "Lighting + office", "fixed", 8, startup_kw=8, startup_q=1, stagger_min=0),
        A("dryer", "Granule dryer", "shiftable", 15, energy_kwh=150, block_q=4),
        A("hotw", "Hot water", "shiftable", 20, energy_kwh=80, block_q=2),
        A("grind", "Regrind granulator", "shiftable", 12, energy_kwh=36, block_q=2, in_shift=True),
    ]},
    {"id": "metal", "name": "Metalworking + induction foundry (2 shifts)", "shift": (6, 22), "days": "weekdays", "assets": [
        A("furnace", "Induction furnace (melts)", "shiftable", 320, energy_kwh=1280, block_q=4, earliest_h=5, latest_h=22),
        *[A(f"cnc{i}", f"CNC machine {i}", "fixed", 12, startup_kw=18, startup_q=1, stagger_min=45) for i in range(1, 9)],
        A("comp1", "Compressor 1", "fixed", 37, startup_kw=55, startup_q=1, stagger_min=90),
        A("comp2", "Compressor 2", "fixed", 37, startup_kw=55, startup_q=1, stagger_min=90),
        A("paint", "Paint curing oven (batches)", "shiftable", 80, energy_kwh=320, block_q=8, in_shift=True),
        A("weld", "Welding stations", "fixed", 35, startup_kw=35, startup_q=1, stagger_min=0),
        A("vent", "Ventilation + fume extraction", "fixed", 30, startup_kw=30, startup_q=1, stagger_min=60),
        A("light", "Lighting + office", "fixed", 12, startup_kw=12, startup_q=1, stagger_min=0),
    ]},
    {"id": "food", "name": "Food processing + cold storage (1 shift, cold 24/7)", "shift": (6, 15), "days": "weekdays", "assets": [
        A("freezer", "Freezer store compressors", "storable", 120, coast_q=8, coast_frac=0.2, always=True),
        A("chiller", "Chill room", "storable", 45, coast_q=6, coast_frac=0.3, always=True),
        A("defrost", "Defrost heaters (4 cycles)", "shiftable", 30, energy_kwh=60, block_q=2),
        A("cook", "Cookers / kettles", "fixed", 80, startup_kw=120, startup_q=2, stagger_min=60),
        A("blast", "Blast chiller", "fixed", 60, startup_kw=80, startup_q=2, stagger_min=45),
        A("pack", "Packing line", "fixed", 25, startup_kw=25, startup_q=1, stagger_min=0),
        A("comp", "Compressor", "fixed", 22, startup_kw=35, startup_q=1, stagger_min=60),
        A("cip", "Cleaning (CIP) hot water", "shiftable", 40, energy_kwh=120, block_q=4),
        A("light", "Lighting + office", "fixed", 10, startup_kw=10, startup_q=1, stagger_min=0),
    ]},
    {"id": "bakery", "name": "Industrial bakery (early shift 02-10)", "shift": (2, 10), "days": "all", "assets": [
        *[A(f"deck{i}", f"Deck oven {i}", "fixed", 15, startup_kw=30, startup_q=3, stagger_min=60) for i in range(1, 5)],
        A("rack1", "Rack oven 1", "fixed", 20, startup_kw=40, startup_q=3, stagger_min=60),
        A("rack2", "Rack oven 2", "fixed", 20, startup_kw=40, startup_q=3, stagger_min=60),
        A("proof", "Proofers", "fixed", 10, startup_kw=12, startup_q=1, stagger_min=30),
        A("mix", "Mixers", "fixed", 22, startup_kw=30, startup_q=1, stagger_min=0),
        A("cold", "Cold + freezer rooms", "storable", 18, coast_q=6, coast_frac=0.3, always=True),
        A("wash", "Tray wash + hot water", "shiftable", 18, energy_kwh=54, block_q=2),
        A("charge", "Delivery van charging", "shiftable", 22, energy_kwh=88, block_q=4, earliest_h=10, latest_h=24),
    ]},
    {"id": "glass", "name": "Glassworks (furnace 24/7, studio 06-22)", "shift": (6, 22), "days": "all", "assets": [
        A("furnace", "Electric melting furnace", "fixed", 350, startup_kw=350, startup_q=1, stagger_min=0, always=True),
        A("lehr", "Annealing lehrs", "fixed", 60, startup_kw=80, startup_q=2, stagger_min=60),
        A("glory", "Glory holes / reheating", "fixed", 70, startup_kw=90, startup_q=2, stagger_min=60),
        A("comp", "Compressor", "fixed", 30, startup_kw=45, startup_q=1, stagger_min=60),
        A("grind", "Cutting + grinding", "fixed", 40, startup_kw=50, startup_q=1, stagger_min=30),
        A("vent", "Ventilation", "storable", 40, coast_q=4, coast_frac=0.5, in_shift=True),
        A("hotw", "Hot water", "shiftable", 15, energy_kwh=45, block_q=2),
    ]},
]

# ---------- prices ----------
price = {}
for p in json.load(open(PRICES))["points"]:
    t = (datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")) + timedelta(hours=1)).replace(tzinfo=None)
    if START <= t.strftime("%Y-%m-%d") <= END and p["value"] is not None:
        price[t] = p["value"] * EUR_SEK / 1000
slots = sorted(price)
qi = lambda t: (t.hour * 60 + t.minute) // Q
peak_window = lambda t: t.weekday() < 5 and 7 <= t.hour < 21


def schedule(site, smart):
    load = {t: {} for t in slots}
    s0, s1 = site["shift"][0] * 60 // Q, site["shift"][1] * 60 // Q
    for d in sorted({t.date() for t in slots}):
        wd = datetime.combine(d, datetime.min.time()).weekday()
        prod = site["days"] == "all" or wd < 5
        day = [t for t in slots if t.date() == d]
        tot = lambda t: sum(load[t].values())

        def hourly_peak(ts):
            hrs = {}
            for t in ts:
                hrs.setdefault(t.hour, []).append(tot(t))
            return max(sum(v) / len(v) for v in hrs.values())

        # 1) always-on fixed (furnace)
        for a in site["assets"]:
            if a["class"] == "fixed" and a.get("always"):
                for t in day:
                    load[t][a["id"]] = a["kw"]
        # 2) storable baseline load (runs at kw; coasting decided later)
        for a in site["assets"]:
            if a["class"] == "storable":
                for t in day:
                    if a.get("always") or (prod and s0 <= qi(t) < s1):
                        load[t][a["id"]] = a["kw"]
        # 3) fixed production assets with start-up profile; smart = greedy stagger minimizing peak
        if prod:
            fixed = sorted([a for a in site["assets"] if a["class"] == "fixed" and not a.get("always")],
                           key=lambda a: -(a["startup_kw"] * a["startup_q"]))
            for a in fixed:
                best = None
                options = range(0, a["stagger_min"] // Q + 1) if smart else [0]
                for off in options:
                    st = s0 - off
                    trial = {t: (a["startup_kw"] if st <= qi(t) < st + a["startup_q"] else a["kw"]) for t in day if st <= qi(t) < s1}
                    for t, kw in trial.items():
                        load[t][a["id"]] = kw
                    window = [t for t in day if s0 - 8 <= qi(t) < s0 + 8]
                    score = (max(tot(t) for t in window), off)
                    for t in trial:
                        load[t].pop(a["id"], None)
                    if best is None or score < best[0]:
                        best = (score, trial)
                for t, kw in best[1].items():
                    load[t][a["id"]] = kw
        # 4) shiftable energy blocks
        for a in [a for a in site["assets"] if a["class"] == "shiftable"]:
            if a.get("in_shift") and not prod:
                continue
            n_blocks = max(1, round(a["energy_kwh"] / (a["kw"] * Q / 60) / a["block_q"]))
            lo = a.get("earliest_h", 0) * 4 if not a.get("in_shift") else s0
            hi = a.get("latest_h", 24) * 4 if not a.get("in_shift") else s1
            starts = [t for t in day if lo <= qi(t) <= hi - a["block_q"]]
            used = set()
            if not smart:  # baseline: back-to-back from shift start (or earliest hour)
                cursor = max(lo, s0 if prod else lo)
                for b in range(n_blocks):
                    for k in range(a["block_q"]):
                        tq = cursor + b * a["block_q"] + k
                        t = next((x for x in day if qi(x) == tq % 96), None)
                        if t:
                            load[t][a["id"]] = a["kw"]
                continue
            for b in range(n_blocks):
                def cost(t0):
                    blk = [x for x in day if qi(t0) <= qi(x) < qi(t0) + a["block_q"]]
                    if len(blk) < a["block_q"] or any(x in used for x in blk):
                        return None
                    return (max(tot(x) for x in blk) + a["kw"] + (400 if any(peak_window(x) for x in blk) else 0),
                            sum(price[x] for x in blk))
                cands = [(cost(t0), t0) for t0 in starts]
                cands = [c for c in cands if c[0] is not None]
                if not cands:
                    break
                _, t0 = min(cands)
                for x in [x for x in day if qi(t0) <= qi(x) < qi(t0) + a["block_q"]]:
                    load[x][a["id"]] = a["kw"]; used.add(x)
        # 5) storable: smart = pre-charge before the day's top hours, coast through them
        if smart:
            for a in [a for a in site["assets"] if a["class"] == "storable"]:
                hrs = {}
                for t in day:
                    hrs.setdefault(t.hour, 0)
                    hrs[t.hour] += tot(t)
                top = sorted(hrs, key=hrs.get, reverse=True)[:max(1, a["coast_q"] // 4)]
                coast = [t for t in day if t.hour in top and a["id"] in load[t]][:a["coast_q"]]
                saved = 0
                for t in coast:
                    saved += load[t][a["id"]] * (1 - a["coast_frac"])
                    load[t][a["id"]] = a["kw"] * a["coast_frac"]
                # pre-charge the same energy (x1.1 losses) in the cheapest low-load quarters before
                pre = sorted([t for t in day if t < (coast[0] if coast else day[-1]) and a["id"] in load[t] and not peak_window(t)],
                             key=lambda t: (tot(t), price[t]))[:len(coast)]
                for t in pre:
                    load[t][a["id"]] = load[t][a["id"]] + saved * 1.1 / max(1, len(pre))
    return load


def bill(load, tariff, base_peak=None):
    tot = {t: sum(v.values()) for t, v in load.items()}
    hourly = {}
    for t, kw in tot.items():
        hourly.setdefault(t.replace(minute=0), []).append(kw)
    hourly = {h: sum(v) / len(v) for h, v in hourly.items()}
    month_peak = max(hourly.values())
    best_day = {}
    for h, kw in hourly.items():
        if h.weekday() < 5 and 7 <= h.hour < 21:
            best_day[h.date()] = max(best_day.get(h.date(), 0), kw)
    top3 = sorted(best_day.values(), reverse=True)[:3]
    winter = sum(top3) / len(top3) if top3 else 0
    sub = tariff["subscribed_kw"]
    sub_kw = (0.8 * (base_peak or month_peak) if sub == "80%" else month_peak) if sub else month_peak
    fixed = tariff["fixed_sek_kw_month"] * (min(month_peak, sub_kw) if sub else month_peak)
    over = tariff["fixed_sek_kw_month"] * tariff["overuse_mult"] * max(0, month_peak - sub_kw) if sub else 0
    power = tariff["power_fee_sek_kw_month"] * winter
    energy = sum(tot[t] * Q / 60 * price[t] for t in slots)
    return {"kwh": round(sum(kw * Q / 60 for kw in tot.values())), "month_peak_kw": round(month_peak, 1),
            "winter_peak_kw": round(winter, 1), "peak_fees_sek_month": round(fixed + over + power),
            "energy_sek_window": round(energy)}, tot, month_peak


def at_peak(load, tot):
    hourly = {}
    for t in slots:
        hourly.setdefault(t.replace(minute=0), []).append(t)
    h = max(hourly, key=lambda h: sum(tot[t] for t in hourly[h]))
    agg = {}
    for t in hourly[h]:
        for k, v in load[t].items():
            agg[k] = agg.get(k, 0) + v / len(hourly[h])
    return h.strftime("%Y-%m-%d %H:00"), {k: round(v, 1) for k, v in sorted(agg.items(), key=lambda x: -x[1])}


os.makedirs(OUT, exist_ok=True)
allsum = []
for site in SITES:
    base, smart = schedule(site, False), schedule(site, True)
    res = {"site": site["id"], "name": site["name"], "assets": site["assets"], "tariffs": {}}
    for tk, tf in TARIFFS.items():
        b, btot, bpk = bill(base, tf)
        s, stot, _ = bill(smart, tf, base_peak=bpk)
        b, _, _ = bill(base, tf, base_peak=bpk)
        res["tariffs"][tk] = {"baseline": b, "smart": s,
                              "saved_peak_kw": round(b["month_peak_kw"] - s["month_peak_kw"], 1),
                              "saved_sek_month": b["peak_fees_sek_month"] - s["peak_fees_sek_month"],
                              "saved_energy_sek_window": b["energy_sek_window"] - s["energy_sek_window"]}
    res["peak_hour_baseline"], res["peak_assets_baseline_kw"] = at_peak(base, btot)
    res["peak_hour_smart"], res["peak_assets_smart_kw"] = at_peak(smart, stot)
    d = os.path.join(OUT, site["id"]); os.makedirs(d, exist_ok=True)
    ids = [a["id"] for a in site["assets"]]
    with open(os.path.join(d, "timeseries.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_local", "price_sek_kwh", "baseline_kw", "smart_kw"] + [f"base_{i}" for i in ids] + [f"smart_{i}" for i in ids])
        for t in slots:
            w.writerow([t.strftime("%Y-%m-%d %H:%M"), round(price[t], 3), round(btot[t], 1), round(stot[t], 1)]
                       + [round(base[t].get(i, 0), 1) for i in ids] + [round(smart[t].get(i, 0), 1) for i in ids])
    json.dump(res, open(os.path.join(d, "summary.json"), "w"), indent=2, ensure_ascii=False)
    k = res["tariffs"]["kraftringen"]; o = res["tariffs"]["oresundskraft"]
    allsum.append({"site": site["id"], "name": site["name"], "baseline_peak_kw": k["baseline"]["month_peak_kw"],
                   "smart_peak_kw": k["smart"]["month_peak_kw"], "peak_cut_kw": k["saved_peak_kw"],
                   "saved_sek_month_kraftringen": k["saved_sek_month"], "saved_sek_month_oresundskraft": o["saved_sek_month"],
                   "energy_saved_sek_window": k["saved_energy_sek_window"],
                   "kwh_base": k["baseline"]["kwh"], "kwh_smart": k["smart"]["kwh"]})
json.dump(allsum, open(os.path.join(OUT, "summary_all.json"), "w"), indent=2, ensure_ascii=False)
print(f"{'site':10}{'peak kW':>9}{'->':>4}{'smart':>7}{'cut':>7}{'SEK/mo KR':>11}{'SEK/mo ÖK':>11}{'energy SEK':>11}{'kWh b/s':>16}")
for r in allsum:
    print(f"{r['site']:10}{r['baseline_peak_kw']:>9}{'':>4}{r['smart_peak_kw']:>7}{r['peak_cut_kw']:>7}{r['saved_sek_month_kraftringen']:>11}{r['saved_sek_month_oresundskraft']:>11}{r['energy_saved_sek_window']:>11}{r['kwh_base']:>8}/{r['kwh_smart']}")
