"""When do peaks cost money? Billed hours per tariff, the month's top-k strategy, and where to
move shiftable loads.

Rules come from ``engine/config/tariffs.json`` (window, winter_months, top_k, power_fee). Tariffs
only in ``annual_billing`` (E.ON, Karlshamn, Växjö) use the same rules as written there.
Power fee counts on weekdays only (Mon-Fri) except E.ON (every hour, every day). Swedish
public holidays are treated as free (our assumption; ``annual_billing`` counts them as weekdays).
"""
from __future__ import annotations

import json
from datetime import date as _date, timedelta
from functools import lru_cache
from pathlib import Path

from .predict import holidays

TARIFFS_JSON = Path(__file__).resolve().parents[1] / "config" / "tariffs.json"
WINTER = [11, 12, 1, 2, 3]
ALL_MONTHS = list(range(1, 13))
# Tariffs not in tariffs.json, from annual_billing.py (power fee in kr/kW/month).
EXTRA = {
    "eon": {"id": "eon", "name": "E.ON (rule unconfirmed)", "power_fee": 120.8, "window": [0, 24],
            "top_k": 1, "winter_months": ALL_MONTHS, "weekdays_only": False},
    "karlshamn": {"id": "karlshamn", "name": "Karlshamn", "power_fee": 594 / 5, "window": [6, 22],
                  "top_k": 2, "winter_months": WINTER},
    "vaxjo": {"id": "vaxjo", "name": "Växjö", "power_fee": 100.0, "window": [7, 20],
              "top_k": 3, "winter_months": WINTER},
}
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@lru_cache(maxsize=1)
def _tariffs() -> dict:
    t = {r["id"]: dict(r) for r in json.loads(TARIFFS_JSON.read_text())}
    for k, v in EXTRA.items():
        t.setdefault(k, v)
    for v in t.values():
        v.setdefault("weekdays_only", True)
        v.setdefault("winter_months", ALL_MONTHS)
        v.setdefault("top_k", 1)
    return t


def tariff(tariff_id: str) -> dict:
    try:
        return dict(_tariffs()[tariff_id])
    except KeyError:
        raise ValueError(f"Unknown tariff: {tariff_id}") from None


def _d(x) -> _date:
    return x if isinstance(x, _date) else _date.fromisoformat(str(x)[:10])


def billed_hours(tariff_id: str, date) -> dict:
    """Hours of ``date`` that count for the power fee, and the free hours."""
    t, d = tariff(tariff_id), _d(date)
    a, z = t["window"]
    if d.month not in t["winter_months"]:
        reason = f"no power fee in {d.strftime('%B')} on {t['name']}"
    elif t["weekdays_only"] and d.weekday() >= 5:
        reason = f"{WEEKDAYS[d.weekday()]} (weekend)"
    elif t["weekdays_only"] and d in holidays(d.year, "SE"):
        reason = f"{WEEKDAYS[d.weekday()]} (public holiday, assumed free)"
    else:
        hrs = list(range(a, z))
        return {"date": d.isoformat(), "weekday": WEEKDAYS[d.weekday()], "billed": True,
                "billed_hours": hrs, "free_hours": [h for h in range(24) if h not in hrs],
                "window": [a, z], "reason": f"weekday {a:02d}-{z:02d} counts for the power fee"}
    return {"date": d.isoformat(), "weekday": WEEKDAYS[d.weekday()], "billed": False,
            "billed_hours": [], "free_hours": list(range(24)), "window": [a, z], "reason": reason}


def month_strategy(tariff_id: str, month_days_peaks, today, margin: float = 0.05) -> dict:
    """Top-k view of the month. ``month_days_peaks`` = [(date, peak_kw)], the daily peak inside the
    billed window; days before ``today`` are measured, days from ``today`` on are forecasts.

    Current billed level = mean of the top-k measured billed days. The bar to beat is the k-th
    highest (a new day only raises the bill if it beats it). Remaining billed days:
    ``protect`` if the forecast is within ``margin`` of the bar or above it (or there is no
    forecast, or fewer than k days so far), else ``relax``. Weekend/holiday = ``free``."""
    t, today = tariff(tariff_id), _d(today)
    k = int(t["top_k"])
    peaks = {_d(d): float(p) for d, p in month_days_peaks}
    measured = sorted((p for d, p in peaks.items() if d < today and billed_hours(tariff_id, d)["billed"]),
                      reverse=True)
    top = measured[:k]
    level = sum(top) / len(top) if top else 0.0
    bar = top[-1] if len(top) == k else 0.0
    # every remaining day of the month
    first_next = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
    days = []
    d = today
    while d < first_next:
        bh = billed_hours(tariff_id, d)
        fc = peaks.get(d)
        if not bh["billed"]:
            action, why = "free", bh["reason"]
        elif len(top) < k:
            action, why = "protect", f"only {len(top)} of the top-{k} days set so far: every weekday counts"
        elif fc is None:
            action, why = "protect", f"no forecast; the bar to beat is {bar:.0f} kW"
        elif fc >= bar * (1 - margin):
            action, why = "protect", f"forecast {fc:.0f} kW could beat the top-{k} bar {bar:.0f} kW"
        else:
            action, why = "relax", f"forecast {fc:.0f} kW stays below the top-{k} bar {bar:.0f} kW"
        days.append({"date": d.isoformat(), "weekday": WEEKDAYS[d.weekday()], "forecast_kw": fc,
                     "action": action, "reason": why})
        d += timedelta(days=1)
    n_protect = sum(x["action"] == "protect" for x in days)
    return {"tariff_id": tariff_id, "top_k": k, "billed_kw": round(level, 1), "bar_kw": round(bar, 1),
            "top_days": [round(p, 1) for p in top], "power_fee_per_kw_month": t["power_fee"],
            "days": days, "protect_days": [x["date"] for x in days if x["action"] == "protect"],
            "relax_days": [x["date"] for x in days if x["action"] == "relax"],
            "summary": (f"Billed level {level:.0f} kW (top-{k} mean); {n_protect} day(s) left to protect, "
                        f"{sum(x['action'] == 'relax' for x in days)} to relax, "
                        f"{sum(x['action'] == 'free' for x in days)} free")}


def move_to_free_hours(loads, tariff_id: str = "kraftringen", date=None) -> list[dict]:
    """For shiftable / batch loads, the nearest free window and an estimated saving
    (kW x power fee per kW and month; an upper bound: it assumes the load sits on the billed peak).

    ``loads``: [{"id"/"name", "kw", "duration_h" (default 1), "start_hour" (default window start),
    "batch": bool (may wait for the weekend)}]."""
    t = tariff(tariff_id)
    d = _d(date) if date else None
    a, z = t["window"]
    fee = float(t["power_fee"])
    out = []
    for ld in loads:
        name = ld.get("name") or ld.get("id") or "load"
        kw = float(ld.get("kw", 0))
        dur = max(1, int(round(float(ld.get("duration_h", 1)))))
        start = int(ld.get("start_hour", a))
        if d is not None and not billed_hours(tariff_id, d)["billed"]:
            out.append({"load": name, "kw": kw, "from_hour": start, "to_hour": start, "kr_saved_month": 0.0,
                        "text": f"{name}: {billed_hours(tariff_id, d)['reason']}, no need to move"})
            continue
        if a == 0 and z == 24:
            out.append({"load": name, "kw": kw, "from_hour": start, "to_hour": None, "kr_saved_month": 0.0,
                        "text": f"{name}: every hour counts on {t['name']}; spread it out or run it at a low-load hour"})
            continue
        cands = [(z, f"{z:02d}:00 (free after {z:02d}:00)")]
        if a - dur >= 0:
            cands.append((a - dur, f"{a - dur:02d}:00 (done before {a:02d}:00)"))
        to, when = min(cands, key=lambda c: abs(c[0] - start))
        if ld.get("batch") and t["weekdays_only"]:
            when += " or Saturday"
        kr = kw * fee
        out.append({"load": name, "kw": kw, "duration_h": dur, "from_hour": start, "to_hour": to,
                    "kr_saved_month": round(kr), "estimate": True,
                    "text": (f"{name} ({kw:.0f} kW, {dur} h): move from {start:02d}:00 to {when}; saves up to "
                             f"{kr:,.0f} kr/month ({kw:.0f} kW x {fee:.0f} kr/kW, estimate)").replace(",", " ")})
    return out
