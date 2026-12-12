"""Bill anatomy: what share of a small factory's electricity bill is driven by peaks?

Real input : SE4 + SE3 day-ahead prices, 15-min, Dec 2025 - Nov 2026 (ENTSO-E via Rebase Grid API).
             Grid tariffs of 6 grid companies in Skane/Smaland (notes/tariffs_and_factcheck.md).
Synthetic  : the load shape. One weekday profile of the simulated plastics factory
             (sim/out/timeseries.csv, 2026-12-02), BASELINE and SMART, scaled to 3 factory sizes.
             Same shape every weekday all year (no seasonal heating), weekends at base load.
Outputs    : sim/out/bill_anatomy.json, printed table.

All assumptions are labelled ASSUMPTION. Run: python3 sim/bill_anatomy.py
"""
import csv, json, os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "data", "raw", "prices")
OUT = os.path.join(HERE, "out")
TZ = ZoneInfo("Europe/Stockholm")

EUR_SEK = 11.0              # ASSUMPTION
ENERGY_TAX_SEK_KWH = 0.006  # ASSUMPTION: reduced energy tax for manufacturing (0.6 ore/kWh). Verify at Skatteverket.
SUPPLIER_MARGIN = 0.04      # ASSUMPTION: 4 ore/kWh spot-price contract markup
BASE_LOAD_SHARE = 0.08      # ASSUMPTION: always-on load (servers, frost guard, standby) as share of baseline peak
SIZES_KW = [100, 250, 800]  # ASSUMPTION: typical 15-min peak for 10-19 / 20-49 / 50-249 employees (pitch_outline.md)
YEAR = ("2025-12-01", "2026-11-30")
WINTER = {11, 12, 1, 2, 3}
REP_DAY = "2026-12-02"


def load_prices(zone):
    pts = json.load(open(os.path.join(RAW, f"SE-{zone}.json")))["points"]
    out = {}
    for p in pts:
        if p["value"] is None:
            continue
        t = datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")).astimezone(TZ).replace(tzinfo=None)
        if YEAR[0] <= t.strftime("%Y-%m-%d") <= YEAR[1]:
            out[t] = p["value"] * EUR_SEK / 1000.0
    return out


def day_profile(col):
    rows = [r for r in csv.DictReader(open(os.path.join(OUT, "timeseries.csv"))) if r["time_local"].startswith(REP_DAY)]
    return [float(r[col]) for r in rows]  # 96 quarter-hours


# ---------- tariffs (monthly cost functions) ----------
# Each returns dict(fixed, peak, energy) in SEK for one month, given month data m:
#   m.hourly: {datetime_hour: mean kW}, m.kwh, m.spot_kwh_sek (sum kWh*spot), m.year_max_hour_kw, m.year_winter_wd_max_kw
def top_n_distinct_days(hourly, n, hours, weekdays_only=True):
    best = {}
    for h, kw in hourly.items():
        if (not weekdays_only or h.weekday() < 5) and hours[0] <= h.hour < hours[1]:
            best[h.date()] = max(best.get(h.date(), 0), kw)
    top = sorted(best.values(), reverse=True)[:n]
    return sum(top) / len(top) if top else 0.0


def kraftringen(m):
    # 110 SEK/kW/mo on subscribed power (avg of 6 highest monthly hourly peaks, 12 months);
    # 60 SEK/kW/mo on avg of 3 highest hours on different weekdays 07-21, Nov-Mar; 7.0 ore + 5% spot; 320 SEK/mo.
    peak = 110 * m["subscribed_kr"]
    if m["month"] in WINTER:
        peak += 60 * top_n_distinct_days(m["hourly"], 3, (7, 21))
    return {"fixed": 320, "peak": peak, "energy": 0.07 * m["kwh"] + 0.05 * m["spot_sek"]}


def kalmar(m):
    # N4 2026: 16 361 SEK/yr; 76.5 SEK/kW/mo on avg 3 highest hours diff weekdays 06-20, every month.
    # Transfer: 2027 rate used (2.79 ore + 7.47% spot), 2026 rate not read. ASSUMPTION.
    return {"fixed": 16361 / 12, "peak": 76.5 * top_n_distinct_days(m["hourly"], 3, (6, 20)),
            "energy": 0.0279 * m["kwh"] + 0.0747 * m["spot_sek"]}


def oresundskraft(m):
    # N4 2026: 7 600 SEK/yr; 963 SEK/kW/yr on subscribed kW (>= year max hour); 270 SEK/kW/yr winter add-on
    # (>= winter weekday 06-22 max); 202 SEK/kW/yr power fee, 1/5 in each winter month on monthly max hour.
    # 4.2 ore + 5% spot. Subscription assumed set exactly at the need (no overuse penalty triggered).
    peak = 963 / 12 * m["year_max_kw"] + 270 / 12 * m["year_winter_wd_max_kw"]
    if m["month"] in WINTER:
        peak += 202 / 5 * max(m["hourly"].values())
    return {"fixed": 7600 / 12, "peak": peak, "energy": 0.042 * m["kwh"] + 0.05 * m["spot_sek"]}


def karlshamn(m):
    # LV 2026: 14 800 SEK/yr; 190 SEK/kW/yr subscription (>= year max hour); 594 SEK/kW/yr power fee on
    # avg of 2 highest monthly winter-weekday 06-22 values (spread evenly over 12 months here).
    # Transfer 10.8 ore winter weekday 06-22, else 6.2, + 8.9% spot.
    peak = 190 / 12 * m["year_max_kw"] + 594 / 12 * m["karlshamn_avg2"]
    return {"fixed": 14800 / 12, "peak": peak, "energy": m["karlshamn_transfer"] + 0.089 * m["spot_sek"]}


def vaxjo(m):
    # From 2026-08-01: fixed fee by fuse; 100 SEK/kW/mo (LV) or 61 (MV, 800 kW case) in Nov-Mar on avg of
    # 3 highest weekday 07-20 peaks; 18.48 ore/kWh LV, 13.7 MV. Fuse mapping by size is an ASSUMPTION.
    mv = m["size"] >= 800
    fixed = {100: 4600, 250: 10462}.get(m["size"], 29011)
    rate = 61 if mv else 100
    peak = rate * top_n_distinct_days(m["hourly"], 3, (7, 20)) if m["month"] in WINTER else 0
    return {"fixed": fixed, "peak": peak, "energy": (0.137 if mv else 0.1848) * m["kwh"]}


def eon(m):
    # 0.4 kV "block B" (likely 2026, UNCONFIRMED): 721 SEK/mo; 120.80 SEK/kW on monthly max hour
    # (measurement rule UNCONFIRMED); 13.48 ore + 5.1% spot.
    return {"fixed": 721, "peak": 120.80 * max(m["hourly"].values()), "energy": 0.1348 * m["kwh"] + 0.051 * m["spot_sek"]}


TARIFFS = {"Kraftringen": kraftringen, "Kalmar Energi": kalmar, "Oresundskraft": oresundskraft,
           "Karlshamn Energi": karlshamn, "Vaxjo Energi": vaxjo, "E.ON (UNCONFIRMED)": eon}


def build_year(profile, scale, prices):
    base = BASE_LOAD_SHARE * max(profile) * scale
    load = {}
    for t in prices:
        q = (t.hour * 60 + t.minute) // 15
        kw = base + (profile[q] * scale if t.weekday() < 5 else 0)
        load[t] = kw
    return load


def months_data(load, prices, size):
    by_month = defaultdict(dict)
    for t, kw in load.items():
        by_month[(t.year, t.month)][t] = kw
    hourly_all = {}
    for t, kw in load.items():
        hourly_all.setdefault(t.replace(minute=0), []).append(kw)
    hourly_all = {h: sum(v) / len(v) for h, v in hourly_all.items()}
    year_max = max(hourly_all.values())
    winter_wd = [kw for h, kw in hourly_all.items() if h.month in WINTER and h.weekday() < 5 and 6 <= h.hour < 22]
    year_winter_wd_max = max(winter_wd)
    monthly_peaks = {}
    out = []
    for key in sorted(by_month):
        sl = by_month[key]
        hourly = {h: kw for h, kw in hourly_all.items() if (h.year, h.month) == key}
        monthly_peaks[key] = max(hourly.values())
        out.append({"key": key, "month": key[1], "size": size, "hourly": hourly,
                    "kwh": sum(kw / 4 for kw in sl.values()),
                    "spot_sek": sum(kw / 4 * prices[t] for t, kw in sl.items()),
                    "karlshamn_transfer": sum(kw / 4 * (0.108 if (t.month in WINTER and t.weekday() < 5 and 6 <= t.hour < 22) else 0.062)
                                              for t, kw in sl.items()),
                    "year_max_kw": year_max, "year_winter_wd_max_kw": year_winter_wd_max})
    # Kraftringen subscribed power: avg of 6 highest monthly peaks (12 months)
    sub = sorted(monthly_peaks.values(), reverse=True)[:6]
    winter_month_peaks = sorted([top_n_distinct_days(m["hourly"], 1, (6, 22)) for m in out if m["month"] in WINTER], reverse=True)[:2]
    for m in out:
        m["subscribed_kr"] = sum(sub) / len(sub)
        m["karlshamn_avg2"] = sum(winter_month_peaks) / len(winter_month_peaks)
    return out


def annual_bill(profile, scale, prices, tariff_fn, size):
    load = build_year(profile, scale, prices)
    months = months_data(load, prices, size)
    tot = defaultdict(float)
    dec = {}
    for m in months:
        g = tariff_fn(m)
        supply = m["spot_sek"] + (SUPPLIER_MARGIN + ENERGY_TAX_SEK_KWH) * m["kwh"]
        row = {"spot_and_supply": supply, "grid_fixed": g["fixed"], "grid_peak": g["peak"], "grid_energy": g["energy"]}
        for k, v in row.items():
            tot[k] += v
        if m["month"] == 12:
            dec = row
    tot = dict(tot)
    tot["total"] = sum(tot.values())
    tot["peak_share"] = tot["grid_peak"] / tot["total"]
    tot["kwh"] = sum(m["kwh"] for m in months)
    return tot, dec


def price_stats(se4, se3):
    days = defaultdict(list)
    for t, p in se4.items():
        days[t.date()].append(p)
    spreads = sorted(max(v) - min(v) for v in days.values())
    morning = [p for t, p in se4.items() if t.weekday() < 5 and 6 <= t.hour < 9]
    night = [p for t, p in se4.items() if 0 <= t.hour < 5]
    common = [t for t in se4 if t in se3]
    diff = [se4[t] - se3[t] for t in common]
    winter = [p for t, p in se4.items() if t.month in WINTER]
    summer = [p for t, p in se4.items() if t.month not in WINTER]
    mean = lambda v: sum(v) / len(v)
    return {"se4_mean_sek_kwh": round(mean(list(se4.values())), 3),
            "se4_winter_mean": round(mean(winter), 3), "se4_summer_mean": round(mean(summer), 3),
            "se4_minus_se3_mean": round(mean(diff), 3),
            "share_quarters_se4_gt_se3": round(sum(d > 0.001 for d in diff) / len(diff), 3),
            "daily_spread_median": round(spreads[len(spreads) // 2], 3),
            "daily_spread_p90": round(spreads[int(len(spreads) * 0.9)], 3),
            "weekday_06_09_mean": round(mean(morning), 3), "night_00_05_mean": round(mean(night), 3),
            "share_quarters_above_2_sek": round(sum(p > 2 for p in se4.values()) / len(se4), 3),
            "max": round(max(se4.values()), 2), "min": round(min(se4.values()), 2)}


def main():
    se4, se3 = load_prices("SE4"), load_prices("SE3")
    prof = {"baseline": day_profile("baseline_kw"), "smart": day_profile("smart_kw")}
    base_peak = max(prof["baseline"])
    results = {"assumptions": {"eur_sek": EUR_SEK, "energy_tax_sek_kwh": ENERGY_TAX_SEK_KWH, "supplier_margin_sek_kwh": SUPPLIER_MARGIN,
                               "base_load_share": BASE_LOAD_SHARE, "load_shape": f"sim/out/timeseries.csv {REP_DAY}, weekdays only, no seasonality",
                               "year": YEAR, "excludes": "VAT, reactive power, overuse penalties"},
               "price_stats_sek_kwh": price_stats(se4, se3), "by_size": {}}
    print(f"{'size':>5} {'grid company':<20} {'kWh/yr':>9} {'total kSEK':>10} {'peak kSEK':>9} {'peak %':>6} {'saved kSEK':>10} {'Dec peak kSEK':>13}")
    for size in SIZES_KW:
        scale = size / base_peak
        results["by_size"][size] = {}
        for name, fn in TARIFFS.items():
            b, bdec = annual_bill(prof["baseline"], scale, se4, fn, size)
            s, _ = annual_bill(prof["smart"], scale, se4, fn, size)
            r = {"baseline": {k: round(v, 3 if k == "peak_share" else 0) for k, v in b.items()},
                 "smart": {k: round(v, 3 if k == "peak_share" else 0) for k, v in s.items()},
                 "saved_sek_year": round(b["total"] - s["total"]),
                 "saved_peak_fees_sek_year": round(b["grid_peak"] - s["grid_peak"]),
                 "december_baseline": {k: round(v) for k, v in bdec.items()}}
            results["by_size"][size][name] = r
            print(f"{size:>5} {name:<20} {b['kwh']:>9.0f} {b['total']/1e3:>10.0f} {b['grid_peak']/1e3:>9.0f} {b['peak_share']*100:>5.1f}% "
                  f"{r['saved_sek_year']/1e3:>10.0f} {bdec['grid_peak']/1e3:>13.1f}")
    print(json.dumps(results["price_stats_sek_kwh"], indent=2))
    json.dump(results, open(os.path.join(OUT, "bill_anatomy.json"), "w"), indent=2, default=str)


if __name__ == "__main__":
    main()
