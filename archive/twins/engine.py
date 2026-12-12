"""Data-driven digital-twin engine. All numbers live in twins/config/*.json; this file is the wireframe.

  python3 twins/engine.py            # all sites in twins/config/sites/
  python3 twins/engine.py bakery     # one site

Pipeline per site: config -> per-asset minute models (twins/assets.py) for baseline + smart schedule
-> 15-min site load -> real spot prices -> tariff billing rules -> outputs:
  twins/out/engine/<site>/timeseries_15min.csv   every asset, baseline + smart
  twins/out/engine/<site>/summary.json           peak, fees, savings per tariff, assets at the peak hour
  twins/out/engine/demo.json (+ demo.js)         compact data for the UI / wireframe
"""
import csv, json, os, sys
from datetime import datetime, timedelta, date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import assets as M  # noqa: E402

CFG = os.path.join(HERE, "config")
OUT = os.path.join(HERE, "out", "engine")
load = lambda p: json.load(open(p))


def tmin(s):
    hh, mm = s.split(":")
    return int(hh) * 60 + int(mm)


def schedule_args(model, sched, asset):
    """Turn a JSON schedule into keyword args for the asset model."""
    a = dict(asset.get("params", {}))
    s = sched
    if model in ("compressor", "oven", "chiller", "cnc", "injection_moulder", "fans", "flat"):
        a["on_min"], a["off_min"] = tmin(s["on"]), tmin(s["off"])
        if "speed" in s:
            a["speed"] = s["speed"]
    elif model == "induction_furnace":
        a["melts"] = [tmin(x) for x in s["melts"]]
    elif model == "charger":
        a["plug_min"] = tmin(s["plug"])
    elif model == "cold_store":
        if "defrost_at" in s:
            a["defrost_at"] = tuple(tmin(x) for x in s["defrost_at"])
        if "coast" in s:
            a["coast"] = (tmin(s["coast"][0]), tmin(s["coast"][1]))
    elif model == "hot_water_tank":
        a["heat_windows"] = [(tmin(x), tmin(y)) for x, y in s["heat_windows"]]
        d = asset.get("draw", {})
        lo, hi, lpm = tmin(d.get("from", "00:00")), tmin(d.get("to", "00:00")), d.get("l_per_min", 0)
        a["draw_l_per_min"] = lambda m: lpm if lo <= m < hi else 0
    else:
        raise ValueError(f"unknown model {model}")
    return a


def asset_day(asset, mode, seed):
    M.rng.seed(seed)
    sched = asset[mode] if asset.get(mode) is not None else asset["baseline"]
    kw = getattr(M, asset["model"])(**schedule_args(asset["model"], sched, asset))
    if "also" in sched and asset["model"] == "flat":  # second window for flat loads
        lo, hi = tmin(sched["also"][0]), tmin(sched["also"][1])
        kw = [k + (asset["params"]["kw_val"] if lo <= m < hi else 0) for m, k in enumerate(kw)]
    return kw


def prices(sc):
    out = {}
    for p in load(os.path.join(ROOT, sc["prices_file"]))["points"]:
        t = (datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")) + timedelta(hours=sc["utc_offset_h"])).replace(tzinfo=None)
        if sc["start"] <= t.strftime("%Y-%m-%d") <= sc["end"] and p["value"] is not None:
            out[t] = p["value"] * sc["eur_sek"] / 1000  # SEK/kWh
    return out


def simulate(site, sc, price):
    days = sorted({t.date() for t in price})
    ids = [a["id"] for a in site["assets"]]
    series = {"baseline": {i: {} for i in ids}, "smart": {i: {} for i in ids}}
    for d in days:
        prod = site.get("production_days", "weekdays") == "all" or d.weekday() < 5
        for k, a in enumerate(site["assets"]):
            for mode in ("baseline", "smart"):
                if prod or a.get("always_on"):
                    q = M.to_15(asset_day(a, mode, sc["seed"] + d.toordinal() * 100 + k))
                else:
                    q = [0.0] * 96
                for i, kw in enumerate(q):
                    t = datetime.combine(d, datetime.min.time()) + timedelta(minutes=15 * i)
                    series[mode][a["id"]][t] = kw
    return series


def bill(total, price, tf, base_peak=None):
    step = tf.get("averaging_min", 60)
    buckets = {}
    for t, kw in total.items():
        key = t.replace(minute=(t.minute // step) * step if step < 60 else 0)
        buckets.setdefault(key, []).append(kw)
    avg = {k: sum(v) / len(v) for k, v in buckets.items()}
    month_peak = max(avg.values())
    w0, w1 = tmin(tf["power_fee_window"][0]), tmin(tf["power_fee_window"][1])
    daymax = {}
    for k, kw in avg.items():
        if (not tf["power_fee_weekdays_only"] or k.weekday() < 5) and w0 <= k.hour * 60 + k.minute < w1:
            daymax[k.date()] = max(daymax.get(k.date(), 0), kw)
    top = sorted(daymax.values(), reverse=True)[:tf["power_fee_top_n_days"]]
    window_peak = sum(top) / len(top) if top else 0
    sub = tf.get("subscribed_kw")
    if sub:
        sub_kw = 0.8 * (base_peak or month_peak) if str(sub).startswith("80%") else float(sub)
        fixed = tf["fixed_sek_kw_month"] * min(month_peak, sub_kw)
        over = tf["fixed_sek_kw_month"] * tf["overuse_mult"] * max(0, month_peak - sub_kw)
    else:
        sub_kw, fixed, over = None, tf["fixed_sek_kw_month"] * month_peak, 0
    power = tf["power_fee_sek_kw_month"] * window_peak
    kwh = {t: kw / 4 for t, kw in total.items()}
    spot = sum(kwh[t] * price[t] for t in kwh)
    grid_energy = sum(kwh[t] * (tf["energy_fee_sek_kwh"] + tf["energy_fee_spot_share"] * price[t]) for t in kwh)
    return {"kwh": round(sum(kwh.values())), "month_peak_kw": round(month_peak, 1), "window_peak_kw": round(window_peak, 1),
            "subscribed_kw": round(sub_kw, 1) if sub_kw else None,
            "peak_fees_sek_month": round(fixed + over + power), "overuse_sek": round(over),
            "spot_sek_period": round(spot), "grid_energy_sek_period": round(grid_energy)}


def peak_hour(series_mode, total):
    hours = {}
    for t, kw in total.items():
        hours.setdefault(t.replace(minute=0), []).append(kw)
    h = max(hours, key=lambda k: sum(hours[k]))
    ts = [h + timedelta(minutes=15 * i) for i in range(4)]
    by_asset = {a: round(sum(s.get(t, 0) for t in ts) / 4, 1) for a, s in series_mode.items()}
    return h.strftime("%Y-%m-%d %H:00"), dict(sorted(by_asset.items(), key=lambda x: -x[1]))


def run_site(site, sc, tariffs, price):
    series = simulate(site, sc, price)
    slots = sorted(price)
    tot = {m: {t: sum(series[m][a][t] for a in series[m]) for t in slots} for m in series}
    res = {"site": site["id"], "name": site["name"], "zone": sc["price_zone"], "period": [sc["start"], sc["end"]],
           "assets": [{k: a[k] for k in ("id", "name", "model", "class")} for a in site["assets"]], "tariffs": {}}
    for tk in sc["tariffs"]:
        tf = tariffs[tk]
        b = bill(tot["baseline"], price, tf)
        b = bill(tot["baseline"], price, tf, base_peak=b["month_peak_kw"])
        s = bill(tot["smart"], price, tf, base_peak=b["month_peak_kw"])
        res["tariffs"][tk] = {"name": tf["name"], "baseline": b, "smart": s,
                              "peak_cut_kw": round(b["month_peak_kw"] - s["month_peak_kw"], 1),
                              "saved_peak_fees_sek_month": b["peak_fees_sek_month"] - s["peak_fees_sek_month"],
                              "saved_spot_sek_period": b["spot_sek_period"] - s["spot_sek_period"]}
    res["peak_hour"] = {m: dict(zip(("hour", "kw_by_asset"), peak_hour(series[m], tot[m]))) for m in series}
    d = os.path.join(OUT, site["id"]); os.makedirs(d, exist_ok=True)
    ids = [a["id"] for a in site["assets"]]
    with open(os.path.join(d, "timeseries_15min.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_local", "price_sek_kwh", "baseline_kw", "smart_kw"] + [f"base_{i}" for i in ids] + [f"smart_{i}" for i in ids])
        for t in slots:
            w.writerow([t.strftime("%Y-%m-%d %H:%M"), round(price[t], 3), round(tot["baseline"][t], 1), round(tot["smart"][t], 1)]
                       + [series["baseline"][i][t] for i in ids] + [series["smart"][i][t] for i in ids])
    json.dump(res, open(os.path.join(d, "summary.json"), "w"), indent=2, ensure_ascii=False)
    # demo day = the day holding the baseline's worst hour
    day = datetime.strptime(res["peak_hour"]["baseline"]["hour"][:10], "%Y-%m-%d").date()
    ts = [t for t in slots if t.date() == day]
    demo = {k: res[k] for k in ("site", "name", "zone", "assets", "tariffs", "peak_hour")}
    demo["day"] = day.isoformat()
    demo["times"] = [t.strftime("%H:%M") for t in ts]
    demo["price_sek_kwh"] = [round(price[t], 3) for t in ts]
    demo["baseline"] = {i: [series["baseline"][i][t] for t in ts] for i in ids}
    demo["smart"] = {i: [series["smart"][i][t] for t in ts] for i in ids}
    return res, demo


def main(only=None):
    sc, tariffs = load(os.path.join(CFG, "scenario.json")), load(os.path.join(CFG, "tariffs.json"))
    price = prices(sc)
    files = sorted(f for f in os.listdir(os.path.join(CFG, "sites")) if f.endswith(".json"))
    demos, rows = [], []
    for f in files:
        site = load(os.path.join(CFG, "sites", f))
        if only and site["id"] not in only:
            continue
        res, demo = run_site(site, sc, tariffs, price)
        demos.append(demo)
        k = res["tariffs"][sc["tariffs"][0]]
        rows.append((site["id"], k["baseline"]["month_peak_kw"], k["smart"]["month_peak_kw"], k["peak_cut_kw"],
                     *[res["tariffs"][t]["saved_peak_fees_sek_month"] for t in sc["tariffs"]],
                     k["saved_spot_sek_period"], k["baseline"]["kwh"], k["smart"]["kwh"],
                     res["peak_hour"]["baseline"]["hour"]))
    os.makedirs(OUT, exist_ok=True)
    if not only:
        json.dump(demos, open(os.path.join(OUT, "demo.json"), "w"), ensure_ascii=False)
        open(os.path.join(OUT, "demo.js"), "w").write("window.DEMO = " + json.dumps(demos, ensure_ascii=False) + ";\n")
    hdr = ["site", "peak kW", "smart", "cut"] + [f"SEK/mo {t[:5]}" for t in sc["tariffs"]] + ["spot SEK", "kWh base", "kWh smart", "worst hour (base)"]
    print("".join(f"{h:>14}" for h in hdr))
    for r in rows:
        print("".join(f"{str(x):>14}" for x in r))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
