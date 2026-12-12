"""Load-shifting simulation for a small 2-shift plastics factory in SE4.

Real input : SE4 day-ahead prices (ENTSO-E via Rebase Grid API), 15-min, Dec 1-11 2026.
Synthetic  : the factory and its machines (labelled assumptions below).
Compares   : BASELINE (everything starts at shift start) vs SMART (staggered starts,
             flexible loads moved to cheap quarter-hours). Same production output.
Outputs    : sim/out/timeseries.csv, sim/out/summary.json, sim/out/machines.json
"""
import csv, json, os
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = os.path.join(HERE, "..", "data", "raw", "prices", "SE-SE4.json")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# ---- Assumptions (all labelled, change freely) ----
EUR_SEK = 11.0                 # exchange rate assumption
PEAK_FEE_SEK_PER_KW = 80.0     # grid peak fee per kW of monthly max (assumption; varies by grid company)
SUBSCRIBED_KW = 220.0          # contracted power; quarter-hours above it cost a penalty
OVERUSE_MULT = 2.0             # "pay double" above subscribed power (teammate's case; verify per tariff)
START, END = "2026-12-01", "2026-12-11"   # weekdays in this window are production days
LOCAL_UTC_OFFSET = 1           # CET

# Machine catalogue: kW while running, start-up spike, and how flexible it is.
# kind: "fixed"   = must run during shift; start time can be staggered within stagger_window (minutes before shift)
#       "energy"  = needs energy_kwh per day, any time in allowed hours, at rated kW (dryer, hot water, precool)
MACHINES = [
    {"id": "imm1", "name": "Injection moulder 1", "kind": "fixed", "kw": 14, "startup_kw": 32, "startup_q": 2, "stagger_window": 60},
    {"id": "imm2", "name": "Injection moulder 2", "kind": "fixed", "kw": 14, "startup_kw": 32, "startup_q": 2, "stagger_window": 60},
    {"id": "imm3", "name": "Injection moulder 3", "kind": "fixed", "kw": 14, "startup_kw": 32, "startup_q": 2, "stagger_window": 60},
    {"id": "imm4", "name": "Injection moulder 4", "kind": "fixed", "kw": 14, "startup_kw": 32, "startup_q": 2, "stagger_window": 60},
    {"id": "imm5", "name": "Injection moulder 5", "kind": "fixed", "kw": 18, "startup_kw": 40, "startup_q": 2, "stagger_window": 60},
    {"id": "imm6", "name": "Injection moulder 6", "kind": "fixed", "kw": 18, "startup_kw": 40, "startup_q": 2, "stagger_window": 60},
    {"id": "comp1", "name": "Compressor 1", "kind": "fixed", "kw": 18, "startup_kw": 30, "startup_q": 1, "stagger_window": 90},
    {"id": "comp2", "name": "Compressor 2", "kind": "fixed", "kw": 18, "startup_kw": 30, "startup_q": 1, "stagger_window": 90},
    {"id": "chill", "name": "Process chiller", "kind": "fixed", "kw": 25, "startup_kw": 35, "startup_q": 1, "stagger_window": 45},
    {"id": "vent", "name": "Ventilation", "kind": "fixed", "kw": 16, "startup_kw": 16, "startup_q": 1, "stagger_window": 60},
    {"id": "light", "name": "Lighting + office", "kind": "fixed", "kw": 8, "startup_kw": 8, "startup_q": 1, "stagger_window": 0},
    {"id": "dryer", "name": "Granule dryer", "kind": "energy", "kw": 15, "energy_kwh": 150, "hours": "any"},
    {"id": "hotw", "name": "Hot water + space heat boost", "kind": "energy", "kw": 20, "energy_kwh": 80, "hours": "any"},
    {"id": "grind", "name": "Regrind / granulator", "kind": "energy", "kw": 12, "energy_kwh": 36, "hours": "shift"},
]
SHIFT_START_H, SHIFT_END_H = 6, 22   # two shifts, 06:00-22:00 local
Q = 15  # minutes

# ---- Load prices ----
pts = json.load(open(PRICES))["points"]
price = {}
for p in pts:
    t = datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")) + timedelta(hours=LOCAL_UTC_OFFSET)
    t = t.replace(tzinfo=None)
    if START <= t.strftime("%Y-%m-%d") <= END and p["value"] is not None:
        price[t] = p["value"] * EUR_SEK / 1000.0  # SEK/kWh
slots = sorted(price)


def qi(t):
    return (t.hour * 60 + t.minute) // Q


def simulate(smart):
    load = {t: {} for t in slots}
    days = sorted({t.date() for t in slots})
    for d in days:
        if datetime.combine(d, datetime.min.time()).weekday() >= 5:
            continue  # weekend: closed
        day_slots = [t for t in slots if t.date() == d]
        shift_q0, shift_q1 = SHIFT_START_H * 60 // Q, SHIFT_END_H * 60 // Q
        fixed = [m for m in MACHINES if m["kind"] == "fixed"]
        # start offsets (in quarter-hours before shift start)
        offsets = {m["id"]: 0 for m in fixed}
        if smart:
            # stagger: biggest start-up spikes first, spread across their windows, cheapest early slots
            order = sorted([m for m in fixed if m["stagger_window"] > 0], key=lambda m: -m["startup_kw"])
            for i, m in enumerate(order):
                maxq = m["stagger_window"] // Q
                offsets[m["id"]] = min(maxq, 1 + i % (maxq if maxq else 1))
        for t in day_slots:
            q = qi(t)
            for m in fixed:
                s = shift_q0 - offsets[m["id"]]
                if s <= q < shift_q1:
                    kw = m["startup_kw"] if q < s + m["startup_q"] else m["kw"]
                    load[t][m["id"]] = kw
        # flexible energy loads
        for m in [m for m in MACHINES if m["kind"] == "energy"]:
            need_q = int(round(m["energy_kwh"] / (m["kw"] * Q / 60)))
            allowed = [t for t in day_slots if (m["hours"] == "any" or shift_q0 <= qi(t) < shift_q1)]
            if smart:
                # cheapest quarter-hours, avoiding the morning start-up window
                base_peak_window = set(range(shift_q0 - 6, shift_q0 + 4))
                cand = sorted(allowed, key=lambda t: (qi(t) in base_peak_window, price[t]))
            else:
                # baseline: runs from shift start until done
                cand = [t for t in allowed if qi(t) >= shift_q0] + [t for t in allowed if qi(t) < shift_q0]
            for t in cand[:need_q]:
                load[t][m["id"]] = m["kw"]
    return load


def costs(load):
    tot = {t: sum(v.values()) for t, v in load.items()}
    energy_kwh = sum(kw * Q / 60 for kw in tot.values())
    energy_sek = sum(tot[t] * Q / 60 * price[t] for t in slots)
    peak = max(tot.values())
    peak_t = max(tot, key=tot.get)
    over_q = sum(1 for kw in tot.values() if kw > SUBSCRIBED_KW)
    peak_fee = PEAK_FEE_SEK_PER_KW * min(peak, SUBSCRIBED_KW) + PEAK_FEE_SEK_PER_KW * OVERUSE_MULT * max(0, peak - SUBSCRIBED_KW)
    return {"energy_kwh": round(energy_kwh), "energy_cost_sek": round(energy_sek), "peak_kw": round(peak, 1),
            "peak_time": peak_t.strftime("%Y-%m-%d %H:%M"), "quarters_over_subscribed": over_q,
            "peak_fee_sek": round(peak_fee), "total_sek": round(energy_sek + peak_fee)}, tot


base_load, smart_load = simulate(False), simulate(True)
b, btot = costs(base_load)
s, stot = costs(smart_load)

with open(os.path.join(OUT, "timeseries.csv"), "w", newline="") as f:
    w = csv.writer(f)
    ids = [m["id"] for m in MACHINES]
    w.writerow(["time_local", "price_sek_kwh", "baseline_kw", "smart_kw"] + [f"base_{i}" for i in ids] + [f"smart_{i}" for i in ids])
    for t in slots:
        w.writerow([t.strftime("%Y-%m-%d %H:%M"), round(price[t], 3), btot[t], stot[t]]
                   + [base_load[t].get(i, 0) for i in ids] + [smart_load[t].get(i, 0) for i in ids])

days = (datetime.fromisoformat(END) - datetime.fromisoformat(START)).days + 1
summary = {
    "window": f"{START} to {END} (SE4, real day-ahead prices)",
    "assumptions": {"eur_sek": EUR_SEK, "peak_fee_sek_per_kw_month": PEAK_FEE_SEK_PER_KW, "subscribed_kw": SUBSCRIBED_KW,
                    "overuse_multiplier": OVERUSE_MULT, "shift": f"{SHIFT_START_H}:00-{SHIFT_END_H}:00 weekdays",
                    "excludes": "energy tax, VAT, fixed fees, supplier margin"},
    "baseline": b, "smart": s,
    "savings": {"peak_kw_cut": round(b["peak_kw"] - s["peak_kw"], 1),
                "energy_cost_sek": b["energy_cost_sek"] - s["energy_cost_sek"],
                "peak_fee_sek": b["peak_fee_sek"] - s["peak_fee_sek"],
                "total_sek_window": b["total_sek"] - s["total_sek"],
                "same_energy_kwh": b["energy_kwh"] == s["energy_kwh"]},
    "price_stats_sek_kwh": {"min": round(min(price.values()), 2), "max": round(max(price.values()), 2),
                            "mean": round(sum(price.values()) / len(price), 2)},
}
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=2)
json.dump(MACHINES, open(os.path.join(OUT, "machines.json"), "w"), indent=2)
print(json.dumps(summary, indent=2))
