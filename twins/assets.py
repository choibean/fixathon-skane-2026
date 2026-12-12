"""Physics-lite models of every energy-using asset, simulated minute by minute.

Each model takes a schedule (when it is switched on / what production asks of it) and returns
power in kW per minute. Typical parameters from notes/machine_profiles.md; replace with real data.
Run directly to write twins/out/asset_library.json (one example day per asset type, 1-min and 15-min).
"""
import json, math, os, random

MIN = 1440  # minutes per day
rng = random.Random(42)


def compressor(on_min, off_min, rated_kw=37, unload_frac=0.3, tank_m3=3.0, fad_m3min=6.0,
               demand_m3min=None, p_lo=6.5, p_hi=7.5, inrush_kw_mult=2.0):
    """Screw compressor with load/unload control and an air tank.
    demand_m3min: function minute -> air demand (m3/min). Pressure in bar."""
    demand = demand_m3min or (lambda m: 3.5 + 1.5 * math.sin(m / 7) + rng.uniform(-0.5, 0.5))
    p, loaded, kw = p_hi, False, [0.0] * MIN
    for m in range(MIN):
        if not (on_min <= m < off_min):
            p = max(p - 0.01, 0)  # slow leak overnight
            continue
        if m == on_min:
            kw[m] = rated_kw * inrush_kw_mult  # start-up minute
            loaded = True
        if p <= p_lo:
            loaded = True
        if p >= p_hi:
            loaded = False
        supply = fad_m3min if loaded else 0
        p += (supply - demand(m)) / (tank_m3 * 10)  # simple tank balance
        kw[m] = max(kw[m], rated_kw if loaded else rated_kw * unload_frac)
    return kw


def oven(on_min, off_min, rated_kw=40, t_set=220, t_amb=20, heat_cap=6.0, loss_kw_per_k=0.08,
         door_open_every=25, door_loss_k=8, band=4):
    """Electric oven: full power to setpoint, then thermostat cycling; door openings cost heat."""
    t, heating, kw = t_amb, True, [0.0] * MIN
    for m in range(MIN):
        if on_min <= m < off_min:
            if t < t_set - band:
                heating = True
            elif t > t_set + band:
                heating = False
            if (m - on_min) > 60 and (m - on_min) % door_open_every == 0:
                t -= door_loss_k
            power = rated_kw if heating else 0
        else:
            power = 0
        t += (power - loss_kw_per_k * (t - t_amb)) / heat_cap
        kw[m] = power
    return kw


def cold_store(rated_kw=60, t_set=-20, t_amb=5, band=1.5, heat_cap=80.0, ua_kw_per_k=0.9, cop=1.8,
               defrost_at=(240, 600, 960, 1320), defrost_kw=20, defrost_min=25, coast=None):
    """Freezer/chill room: compressor on/off with hysteresis, electric defrost cycles.
    coast: (start_min, end_min) where the compressor is held off (pre-cooled before)."""
    t, on, kw = t_set, False, [0.0] * MIN
    pre = None
    if coast:
        pre = (coast[0] - 90, coast[0])
    for m in range(MIN):
        target = t_set - (2.0 if pre and pre[0] <= m < pre[1] else 0)
        if t > target + band:
            on = True
        elif t < target - band:
            on = False
        if coast and coast[0] <= m < coast[1] and t < t_set + 3:
            on = False
        defrost = any(d <= m < d + defrost_min for d in defrost_at)
        cool_kw = rated_kw * cop if on and not defrost else 0
        t += (ua_kw_per_k * (t_amb - t) + (defrost_kw if defrost else 0) - cool_kw) / heat_cap
        kw[m] = (rated_kw if on and not defrost else 0) + (defrost_kw if defrost else 0)
    return kw


def chiller(on_min, off_min, rated_kw=30, process_load=lambda m: 0.7):
    """Process chiller following production heat load (part-load modulation, min 30%)."""
    return [rated_kw * max(0.3, min(1.0, process_load(m) + rng.uniform(-0.05, 0.05))) if on_min <= m < off_min else 0
            for m in range(MIN)]


def cnc(on_min, off_min, spindle_kw=15, idle_frac=0.3, warmup_min=15, cut_share=0.6):
    """Machine tool: warm-up, then alternating cutting and idle/tool change."""
    kw = [0.0] * MIN
    for m in range(on_min, off_min):
        if m < on_min + warmup_min:
            kw[m] = spindle_kw * 0.6
        else:
            kw[m] = spindle_kw * (rng.uniform(0.7, 1.0) if rng.random() < cut_share else idle_frac)
    return kw


def injection_moulder(on_min, off_min, heater_kw=18, drive_kw=12, heatup_min=30, cycle_s=40):
    """Barrel heaters at full power to temperature, then cycling heaters + drive per shot."""
    kw = [0.0] * MIN
    for m in range(on_min, off_min):
        if m < on_min + heatup_min:
            kw[m] = heater_kw
        else:
            kw[m] = heater_kw * 0.35 + drive_kw * (0.5 + 0.5 * abs(math.sin(m * 60 / cycle_s)))
    return kw


def induction_furnace(melts, rated_kw=320, melt_min=55, hold_min=20, hold_frac=0.25):
    """Batch melts: full power melt, low-power hold, then tap (0)."""
    kw = [0.0] * MIN
    for s in melts:
        for m in range(s, min(MIN, s + melt_min)):
            kw[m] = rated_kw
        for m in range(s + melt_min, min(MIN, s + melt_min + hold_min)):
            kw[m] = rated_kw * hold_frac
    return kw


def hot_water_tank(heat_windows, rated_kw=18, liters=1000, t_set=65, draw_l_per_min=lambda m: 0):
    """Immersion-heated tank; heats only inside allowed windows, draw cools it."""
    t, kw = t_set, [0.0] * MIN
    allowed = lambda m: any(a <= m < b for a, b in heat_windows)
    for i in range(3 * MIN):  # run 3 days, keep the last (steady state)
        m = i % MIN
        p = rated_kw if (allowed(m) and t < t_set) else 0
        t += (p * 60 / 4.186 / liters) - draw_l_per_min(m) * (t - 10) / liters - 0.002
        kw[m] = p
    return kw


def fans(on_min, off_min, rated_kw=16, ramp_min=10, speed=1.0):
    """Ventilation: soft ramp, then steady (fan power ~ speed^3)."""
    return [rated_kw * (min(1, (m - on_min + 1) / ramp_min) if m < on_min + ramp_min else speed ** 3)
            if on_min <= m < off_min else 0 for m in range(MIN)]


def charger(plug_min, energy_kwh=40, rated_kw=11, taper_from=0.8):
    """EV/forklift charging: constant power, then taper near full."""
    kw, e = [0.0] * MIN, 0.0
    for i in range(MIN):
        m = (plug_min + i) % MIN  # wraps past midnight
        if e >= energy_kwh:
            break
        p = rated_kw if e < taper_from * energy_kwh else rated_kw * max(0.2, (energy_kwh - e) / ((1 - taper_from) * energy_kwh))
        kw[m] = p
        e += p / 60
    return kw


def flat(on_min, off_min, kw_val):
    return [kw_val if on_min <= m < off_min else 0 for m in range(MIN)]


def to_15(kw):
    return [round(sum(kw[i:i + 15]) / 15, 2) for i in range(0, MIN, 15)]


h = lambda hh, mm=0: hh * 60 + mm

LIBRARY = {
    "compressor": ("Screw compressor 37 kW, load/unload + 3 m³ tank", lambda: compressor(h(6), h(22))),
    "compressor_prefill": ("Same compressor, tank pre-filled from 05:15", lambda: compressor(h(5, 15), h(22))),
    "oven": ("Electric oven 40 kW, heat-up then thermostat + door openings", lambda: oven(h(6), h(14))),
    "oven_preheat": ("Same oven, pre-heated from 05:00", lambda: oven(h(5), h(14))),
    "cold_store": ("Freezer room 60 kW + 4 defrost cycles", lambda: cold_store()),
    "cold_store_coast": ("Same freezer, pre-cooled, coasting 07-09, defrost moved", lambda: cold_store(coast=(h(7), h(9)), defrost_at=(h(1), h(4), h(22), h(23, 30)))),
    "chiller": ("Process chiller 30 kW following production", lambda: chiller(h(6), h(22))),
    "cnc": ("CNC machine 15 kW spindle, warm-up + cut/idle", lambda: cnc(h(6), h(22))),
    "injection_moulder": ("Injection moulder: barrel heat-up 30 min, then shots", lambda: injection_moulder(h(6), h(22))),
    "induction_furnace": ("Induction furnace 320 kW, 4 melts from 06:00", lambda: induction_furnace([h(6), h(9), h(12), h(15)])),
    "induction_furnace_shifted": ("Same furnace, melts at 05, 21, 22:30 + 03:30", lambda: induction_furnace([h(3, 30), h(5), h(21), h(22, 30)])),
    "hot_water": ("Hot water tank 18 kW heating whenever needed", lambda: hot_water_tank([(h(6), h(22))], draw_l_per_min=lambda m: 4 if h(6) <= m < h(22) else 0)),
    "hot_water_night": ("Same tank, heating only 00-06", lambda: hot_water_tank([(0, h(6))], draw_l_per_min=lambda m: 4 if h(6) <= m < h(22) else 0)),
    "ventilation": ("Ventilation 16 kW, soft ramp", lambda: fans(h(5, 30), h(22))),
    "charger": ("Forklift/van charging 11 kW plugged in at 07:00", lambda: charger(h(7))),
    "charger_night": ("Same charger plugged in at 22:00", lambda: charger(h(22))),
}

if __name__ == "__main__":
    out = {}
    for k, (desc, fn) in LIBRARY.items():
        kw1 = fn()
        q = to_15(kw1)
        hourly = [round(sum(kw1[i:i + 60]) / 60, 1) for i in range(0, MIN, 60)]
        out[k] = {"description": desc, "kwh_day": round(sum(kw1) / 60, 1), "max_1min_kw": round(max(kw1), 1),
                  "max_15min_kw": max(q), "max_hourly_kw": max(hourly),
                  "max_hourly_07_21_kw": max(hourly[7:21]), "kw_15min": q, "kw_1min": [round(x, 1) for x in kw1]}
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "asset_library.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(out, open(p, "w"))
    print(f"{'asset':28}{'kWh/day':>9}{'max 1min':>10}{'max 15min':>11}{'max hour':>10}{'hour 07-21':>12}")
    for k, v in out.items():
        print(f"{k:28}{v['kwh_day']:>9}{v['max_1min_kw']:>10}{v['max_15min_kw']:>11}{v['max_hourly_kw']:>10}{v['max_hourly_07_21_kw']:>12}")
