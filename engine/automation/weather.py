"""Weather forecast for the peak engine: SMHI open point forecast + an offline cache.

Source: SMHI open data, point forecast API ``snow1g`` (the successor of ``pmp3g``, which now
returns 404). No key; SMHI open data licence (CC BY 4.0). We send no personal info, only a
generic User-Agent.

* ``fetch_smhi(lat, lon)``      live hourly temperature / wind / cloud for ~10 days.
* ``get_forecast(location)``    cached forecast (offline); ``live=True`` tries SMHI first.
* ``demo_forecast(date)``       the cached days mapped onto a demo date (2026-12-01..11), as
                                96 quarter-hour values for ``market['ambient']``.
* ``outlook(forecast, tariff)`` 7-day peak-risk outlook with one advice line per day.

SMHI gives hourly steps for the first ~2.5 days, then 3-12 hourly steps; we interpolate
linearly to hourly and flag those hours ``"interpolated": True``.
"""
from __future__ import annotations

import json
import urllib.request
from datetime import date as _date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from . import timing

TZ = ZoneInfo("Europe/Stockholm")
CACHE_DIR = Path(__file__).resolve().parent / "weather_cache"
SMHI_URL = ("https://opendata-download-metfcst.smhi.se/api/category/snow1g/version/1/"
            "geotype/point/lon/{lon:.4f}/lat/{lat:.4f}/data.json")
USER_AGENT = "fixathon-demo"
SOURCE = "SMHI open data, point forecast snow1g (CC BY 4.0)"
LOCATIONS = {"lund": (55.70, 13.19), "malmo": (55.60, 13.00)}

DEMO_START = _date(2026, 12, 1)
COLD_MORNING_HOURS = range(4, 10)      # 04:00-09:59 local
COLD_MORNING_DELTA_C = -10.0
COLD_C = 0.0          # billed-window minimum at or below this = cold (heating load up)
WINDY_MS = 8.0        # daily mean wind at or above this = likely cheap power in SE4
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# --------------------------------------------------------------------------- fetch + cache
def _parse_smhi(raw: dict, max_days: int = 10) -> list[dict]:
    pts = []
    for ts in raw.get("timeSeries", []):
        d = ts.get("data", {})
        if d.get("air_temperature") is None:
            continue
        t = datetime.fromisoformat(ts["time"].replace("Z", "+00:00"))
        pts.append((t.timestamp(), float(d["air_temperature"]), float(d.get("wind_speed") or 0.0),
                    float(d.get("wind_speed_of_gust") or 0.0), float(d.get("cloud_area_fraction") or 0.0)))
    if not pts:
        raise ValueError("SMHI response has no temperature series")
    a = np.array(pts)
    t0, t1 = a[0, 0], min(a[-1, 0], a[0, 0] + max_days * 86400)
    known = set(a[:, 0].astype(int))
    out = []
    for s in np.arange(t0, t1 + 1, 3600):
        vals = [float(np.interp(s, a[:, 0], a[:, i])) for i in range(1, 5)]
        out.append({"time": datetime.fromtimestamp(s, TZ).isoformat(timespec="minutes"),
                    "temp_c": round(vals[0], 1), "wind_ms": round(vals[1], 1),
                    "gust_ms": round(vals[2], 1), "cloud_octas": round(vals[3], 1),
                    "interpolated": int(s) not in known})
    return out


def fetch_smhi(lat: float, lon: float, timeout: float = 10.0, max_days: int = 10) -> dict:
    """Live SMHI point forecast, hourly (local time), ~10 days."""
    req = urllib.request.Request(SMHI_URL.format(lat=lat, lon=lon), headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = json.loads(r.read().decode())
    return {"source": SOURCE, "lat": lat, "lon": lon,
            "created": raw.get("createdTime"), "reference_time": raw.get("referenceTime"),
            "fetched": datetime.now(TZ).isoformat(timespec="seconds"),
            "hourly": _parse_smhi(raw, max_days)}


def save_cache(location: str) -> Path:
    lat, lon = LOCATIONS[location]
    fc = fetch_smhi(lat, lon)
    fc["location"] = location
    CACHE_DIR.mkdir(exist_ok=True)
    path = CACHE_DIR / f"{location}.json"
    path.write_text(json.dumps(fc, indent=1, ensure_ascii=False))
    return path


def get_forecast(location: str = "lund", live: bool = False) -> dict:
    """Forecast for a known location. ``live=True`` tries SMHI and falls back to the cache."""
    location = location.lower().replace("ö", "o")
    if location not in LOCATIONS:
        raise ValueError(f"Unknown location: {location} (known: {', '.join(LOCATIONS)})")
    if live:
        try:
            fc = fetch_smhi(*LOCATIONS[location])
            fc.update(location=location, cached=False)
            return fc
        except Exception as e:  # network down, API change: the demo must still run
            fc = json.loads((CACHE_DIR / f"{location}.json").read_text())
            fc.update(cached=True, live_error=f"{type(e).__name__}: {e}")
            return fc
    fc = json.loads((CACHE_DIR / f"{location}.json").read_text())
    fc["cached"] = True
    return fc


# --------------------------------------------------------------------------- daily views
def _by_day(forecast: dict) -> dict[str, list[dict]]:
    days: dict[str, list[dict]] = {}
    for h in forecast["hourly"]:
        days.setdefault(h["time"][:10], []).append(h)
    return days


def _full_days(forecast: dict) -> list[tuple[str, list[dict]]]:
    days = [(d, hs) for d, hs in _by_day(forecast).items() if len(hs) >= 23]
    if not days:
        raise ValueError("forecast has no full day")
    return days


def _hour(h: dict) -> int:
    return int(h["time"][11:13])


def _quarter_hours(temps24: list[float]) -> list[float]:
    """24 hourly values (at hh:00) -> 96 quarter-hour values by linear interpolation."""
    x = np.arange(24)
    return [round(float(v), 2) for v in np.interp(np.arange(96) / 4, x, temps24)]


def demo_forecast(date, cold_morning: bool = False, location: str = "lund",
                  forecast: dict | None = None) -> dict:
    """Weather for a demo date. A date in the cache is used as is; other dates (e.g. the demo
    window 2026-12-01..11) get cached full day number ``(date - 2026-12-01) mod n``.
    ``cold_morning`` applies -10 °C at 04-09 (hours 4..9). ``ambient`` (96 values) plugs into
    ``market['ambient']``."""
    d = _date.fromisoformat(str(date)[:10])
    fc = forecast or get_forecast(location)
    days = _full_days(fc)
    lookup = dict(days)
    src = d.isoformat() if d.isoformat() in lookup else days[(d - DEMO_START).days % len(days)][0]
    by_hour = {_hour(h): h for h in lookup[src]}
    hours = sorted(by_hour)
    temps = [by_hour.get(i, by_hour[min(hours, key=lambda k: abs(k - i))])["temp_c"] for i in range(24)]
    hourly = []
    for i in range(24):
        h = by_hour.get(i, by_hour[min(hours, key=lambda k: abs(k - i))])
        hourly.append({"hour": i, "temp_c": temps[i], "wind_ms": h["wind_ms"], "cloud_octas": h["cloud_octas"]})
    ambient = _quarter_hours(temps)
    if cold_morning:
        for h in hourly:
            if h["hour"] in COLD_MORNING_HOURS:
                h["temp_c"] = round(h["temp_c"] + COLD_MORNING_DELTA_C, 1)
        ambient = [round(v + COLD_MORNING_DELTA_C, 2) if q // 4 in COLD_MORNING_HOURS else v
                   for q, v in enumerate(ambient)]
    t = [h["temp_c"] for h in hourly]
    return {"date": d.isoformat(), "source_date": src, "location": fc.get("location", location),
            "source": fc.get("source", SOURCE), "cold_morning": cold_morning,
            "hourly": hourly, "hourly_temp_c": t, "ambient": ambient,
            "min_temp_c": min(t), "mean_temp_c": round(float(np.mean(t)), 1),
            "morning_temp_c": round(float(np.mean([t[i] for i in COLD_MORNING_HOURS])), 1),
            "note": "" if src == d.isoformat() else
                    f"real SMHI forecast for {src} mapped onto {d.isoformat()} (demo)"
                    + ("; cold morning: -10 °C at 04-09" if cold_morning else "")}


def demo_week_forecast(start, cold_dates=(), location: str = "lund") -> dict:
    """A forecast-shaped dict (``hourly`` with ``time``) of 7 demo days from ``start``, for
    ``outlook``. ``cold_dates`` get the cold-morning offset."""
    s = _date.fromisoformat(str(start)[:10])
    fc = get_forecast(location)
    cold = {str(c)[:10] for c in cold_dates}
    hourly = []
    for k in range(7):
        d = s + timedelta(days=k)
        df = demo_forecast(d, d.isoformat() in cold, location, fc)
        for h in df["hourly"]:
            hourly.append({"time": datetime(d.year, d.month, d.day, h["hour"], tzinfo=TZ).isoformat(timespec="minutes"),
                           "temp_c": h["temp_c"], "wind_ms": h["wind_ms"], "cloud_octas": h["cloud_octas"]})
    return {"source": fc.get("source", SOURCE) + " (mapped onto demo dates)", "location": location, "hourly": hourly}


# --------------------------------------------------------------------------- outlook
def _fmt_c(x: float) -> str:
    return f"{x:.0f} °C".replace("-", "−")


def outlook(forecast: dict, tariff_id: str, mtd_peak_kw: float | None = None, days: int = 7) -> list[dict]:
    """Per day: date, weekday, min/mean temp, wind, risk high/medium/low, reason, advice.

    high   = billed day (weekday, tariff month) and the billed window is cold (min <= 0 °C)
    medium = billed day, not cold
    low    = weekend / holiday / month without power fee: peaks are free
    Windy days (mean >= 8 m/s) are flagged as likely cheap power in SE4.
    """
    tariff = timing.tariff(tariff_id)
    a, z = tariff["window"]
    peak_txt = f" (month peak so far {mtd_peak_kw:.0f} kW)" if mtd_peak_kw else ""
    out = []
    for d, hs in list(_by_day(forecast).items())[:days]:
        day = _date.fromisoformat(d)
        temps = [h["temp_c"] for h in hs]
        winds = [h["wind_ms"] for h in hs]
        bh = timing.billed_hours(tariff_id, day)
        win = [h["temp_c"] for h in hs if _hour(h) in bh["billed_hours"]] or temps
        win_min = min(win)
        windy = float(np.mean(winds)) >= WINDY_MS
        wd = WEEKDAYS[day.weekday()]
        if bh["billed"] and win_min <= COLD_C:
            risk = "high"
            reason = f"cold weekday ({_fmt_c(win_min)}) inside the billed window {a:02d}-{z:02d}: heating load lifts the peak"
            advice = (f"Cold {wd} ({_fmt_c(min(temps))}): protect the peak{peak_txt}, "
                      f"pre-heat from {max(a - 3, 0):02d}:00")
        elif bh["billed"]:
            risk = "medium"
            reason = f"weekday inside the billed window {a:02d}-{z:02d}, mild ({_fmt_c(win_min)})"
            advice = f"{wd} counts {a:02d}-{z:02d}: run the normal plan, keep batch loads outside {a:02d}-{z:02d}{peak_txt}"
        else:
            risk = "low"
            reason = bh["reason"] + ": peaks are free"
            advice = f"{wd}: free peaks on {tariff['name']}: run batch loads and charge heat/cold stores"
        if windy:
            reason += "; windy: power likely cheap"
            advice += "; windy, power likely cheap: shift energy-heavy batches here"
        out.append({"date": d, "weekday": wd, "min_temp_c": round(min(temps), 1),
                    "mean_temp_c": round(float(np.mean(temps)), 1),
                    "wind_ms": round(float(np.mean(winds)), 1), "max_wind_ms": round(max(winds), 1),
                    "billed": bh["billed"], "risk": risk, "windy": windy, "reason": reason, "advice": advice,
                    "partial_day": len(hs) < 23})
    return out


if __name__ == "__main__":
    import sys
    if "--refresh" in sys.argv:
        for loc in LOCATIONS:
            print("saved", save_cache(loc))
    for row in outlook(get_forecast("lund"), "kraftringen"):
        print(f"{row['date']} {row['weekday'][:3]} {row['min_temp_c']:>5} {row['mean_temp_c']:>5} "
              f"{row['wind_ms']:>4} m/s {row['risk']:<6} {row['advice']}")
