"""Step 8: measure what the plan saved and what we get paid.

Counterfactual = the same day run with the site's old routine (the baseline curve).
Everything is SEK excluding VAT. Two entry points with the same output shape:

* ``measure()``             one day, 96 quarter-hour kW values before/after (asset level, templates)
* ``measure_site_annual()`` a real meter series billed for a year (``annual_billing.bill_site``)
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

import numpy as np
import pandas as pd

from .. import data_loader, savings, tariffs

FEE_SHARE = 0.30                        # our fee: 30% of the measured saving
FLEX_SEK_PER_KW_WINTER = 400            # local flex market value, our estimate
STRESS_WINDOWS = ((6, 9), (16, 20))     # SE4 stress hours 06–09 and 16–20 (end hour exclusive)

FEE_NOTE = f"our_fee_sek = {FEE_SHARE:.0%} of the measured annual saving; zero or negative saving means zero fee"
FLEX_NOTE = (f"flex_value_sek_per_winter = flex_kw_offered x {FLEX_SEK_PER_KW_WINTER} kr/kW per winter "
             "(estimate, not a market price)")


ENERGY_MAX_SCALE = 0.5                 # conservative cap: one winter day never stands for a whole year
ENERGY_FALLBACK_FACTOR = 0.5           # used if the price file cannot be read
ENERGY_LABEL = "estimate at average 2026 spreads"


@lru_cache(maxsize=1)
def average_daily_spread() -> float | None:
    """Mean over the price file (SE4, Dec 2025 to Dec 2026) of each day's max minus min spot, SEK/kWh."""
    try:
        series = data_loader._series("data/raw/prices/SE-SE4.json")
    except (OSError, ValueError, KeyError):
        return None
    days = defaultdict(list)
    for (d, _), v in series.items():
        days[d].append(v)
    spreads = [max(v) - min(v) for v in days.values() if len(v) >= 90]
    return float(np.mean(spreads)) if spreads else None


def energy_scale(day_spot) -> float:
    """Factor from one day's energy saving to an average day: average daily spread / this day's
    spread, capped at ENERGY_MAX_SCALE (0.5). The cap keeps a December day from standing for every
    weekday of the year (on 2026-12-09 the spread ratio alone is 1.3, i.e. no reduction)."""
    avg = average_daily_spread()
    spot = np.asarray(day_spot, dtype=float)
    day = float(spot.max() - spot.min()) if spot.size else 0.0
    if avg is None or day <= 0:
        return ENERGY_FALLBACK_FACTOR
    return min(ENERGY_MAX_SCALE, avg / day)


def _tariff(tariff) -> dict:
    return data_loader.load_tariff(tariff) if isinstance(tariff, str) else tariff


def stress_kw(hourly) -> float:
    """Mean of the hourly max in each SE4 stress window (06–09, 16–20)."""
    h = np.asarray(hourly, dtype=float)
    return float(np.mean([h[a:z].max() for a, z in STRESS_WINDOWS]))


def _pay(annual_kr: float, flex_kw: float) -> dict:
    fee = FEE_SHARE * annual_kr if annual_kr > 0 else 0.0
    flex = max(0.0, float(flex_kw))
    return {"our_fee_sek": fee, "customer_keeps_sek": annual_kr - fee, "fee_share": FEE_SHARE,
            "flex_kw_offered": flex, "flex_value_sek_per_winter": flex * FLEX_SEK_PER_KW_WINTER,
            "flex_value_label": "estimate"}


def measure(baseline_total, smart_total, tariff, date: str, market: dict, site_meta: dict | None = None) -> dict:
    """Measure one day: smart plan vs the old routine on the same day and prices.

    ``site_meta`` may carry ``subscribed_kw`` (default: the routine's highest hour, so no overuse
    before) and ``site_id`` / ``grid_company`` which are passed through.
    """
    tariff = _tariff(tariff)
    meta = site_meta or {}
    before = np.asarray(baseline_total, dtype=float)
    after = np.asarray(smart_total, dtype=float)
    hb, ha = tariffs.hourly_means(before), tariffs.hourly_means(after)
    subscribed = float(meta.get("subscribed_kw", hb.max()))

    day = lambda total: tariffs.bill(tariff, [{"date": date, "total": total.tolist(), "spot": market["spot"]}], subscribed)
    b, s = day(before), day(after)
    spot_saved = b["spot_cost_sek"] - s["spot_cost_sek"]
    grid_saved = b["grid_energy_fee_sek"] - s["grid_energy_fee_sek"]

    sav = savings.calculate_savings(meta, tariff, market, {"total": before}, {"total": after}, subscribed, None, date)
    annual = sav["annual"]
    peak_yr = float(annual["power_fee_saved_sek"] + annual["subscription_saved_sek"] + annual["overuttag_saved_sek"])
    scale = energy_scale(market["spot"])
    energy_yr = float(annual["energy_saved_sek"]) * scale
    total_yr = peak_yr + energy_yr
    stress_cut = stress_kw(hb) - stress_kw(ha)
    return {
        "site_id": meta.get("site_id"), "grid_company": meta.get("grid_company", tariff.get("id")),
        "tariff_id": tariff.get("id"), "date": str(date), "level": "day",
        "counterfactual": "same day, same prices, the site's old routine (baseline schedule)",
        "today_kr_saved": spot_saved + grid_saved, "today_spot_kr_saved": spot_saved,
        "today_grid_energy_kr_saved": grid_saved,
        "peak_kw_before": float(hb.max()), "peak_kw_after": float(ha.max()),
        "kw_cut": float(hb.max() - ha.max()),
        "stress_kw_before": stress_kw(hb), "stress_kw_after": stress_kw(ha), "kw_cut_stress_hours": stress_cut,
        "kr_saved_yr": total_yr, "peak_kr_saved_yr": peak_yr, "energy_kr_saved_yr": energy_yr,
        "energy_kr_saved_yr_label": ENERGY_LABEL, "energy_scale": scale,
        "annual_breakdown": {"power_fee_saved_sek": float(annual["power_fee_saved_sek"]),
                             "subscription_saved_sek": float(annual["subscription_saved_sek"]),
                             "overuttag_saved_sek": float(annual["overuttag_saved_sek"]),
                             "energy_saved_sek": energy_yr,
                             "energy_saved_sek_unscaled": float(annual["energy_saved_sek"])},
        "annual_formula": ("kr_saved_yr = peak_kr_saved_yr + energy_kr_saved_yr. peak part (engine/savings."
                           "calculate_savings on this one day): power-fee difference x billed months + subscription "
                           "(peak-following tariffs: hourly peak cut x kr/kW/yr) + overuse difference x 12. "
                           "energy part: this day's energy saving x 250 weekdays x energy_scale, where energy_scale = "
                           "average daily SE4 spread (Dec 2025 to Dec 2026) / this day's spread, capped at 0.5"),
        **_pay(total_yr, stress_cut),
        "assumptions": [
            "Counterfactual is the old routine on the same day; no real meter reading after the plan yet.",
            "kW cut = highest hourly mean before minus after (the hour that sets the billing peak).",
            "Stress-hour kW = mean of the highest hour in 06–09 and in 16–20 (SE4 stress windows).",
            "Annual peak kr assumes this day's peak cut repeats every billed month.",
            f"Annual energy kr is an {ENERGY_LABEL}: this day's saving x 250 weekdays x {scale:.2f} "
            "(average daily SE4 spread / this day's spread, capped at 0.5).",
            f"Subscribed kW for the day bill = {subscribed:.0f} kW.",
            "Today's kr counts spot energy and the grid energy fee only; peak fees are in the annual figure.",
            "Excludes VAT, energy tax, supplier margins and fixed fees.",
            FEE_NOTE, FLEX_NOTE,
        ],
    }


def _stress_cut_series(before: pd.Series, after: pd.Series) -> float:
    """Mean over winter weekdays of the stress-window kW cut (hourly series)."""
    idx = before.index
    keep = (idx.dayofweek < 5) & np.isin(idx.month, (11, 12, 1, 2, 3))
    df = pd.DataFrame({"b": before[keep], "a": after.reindex(before.index)[keep]})
    hour, day = df.index.hour, df.index.date
    per_window = [df[(hour >= x) & (hour < z)].groupby(day[(hour >= x) & (hour < z)]).max()
                  for x, z in STRESS_WINDOWS]
    both = sum(per_window) / len(per_window)          # mean of the window maxima, per day
    cut = (both["b"] - both["a"]).dropna()
    return float(cut.mean()) if len(cut) else 0.0


def measure_site_annual(site_result: dict, tariff_id: str, movable: float = 0.10,
                        hourly: pd.Series | None = None, site_id: str | None = None,
                        grid_company: str | None = None) -> dict:
    """Map one tariff row of ``annual_billing.bill_site`` to the ``measure()`` output shape.

    Pass the site's ``hourly`` kW series to measure the stress-hour cut (re-runs the same
    ``shave``); without it the stress-hour cut is not measured and flex is 0.
    """
    from . import annual_billing
    row = site_result["tariffs"][tariff_id]
    after = row["after"][str(movable)]
    stress_cut, stress_note = 0.0, "Stress-hour cut not measured (no hourly series given): flex = 0."
    if hourly is not None:
        h = annual_billing.last_full_year(hourly["kw"] if isinstance(hourly, pd.DataFrame) else hourly)
        stress_cut = _stress_cut_series(h, annual_billing.shave(h, movable))
        stress_note = ("Stress-hour kW cut = mean over winter weekdays of (mean of the highest hour in 06–09 "
                       "and 16–20) before minus after.")
    annual = float(after["saved_sek"])
    return {
        "site_id": site_id, "grid_company": grid_company or tariff_id, "tariff_id": tariff_id,
        "period": site_result["period"], "level": "year", "movable": movable,
        "counterfactual": "the site's own metered year (its old routine), billed under the same tariff",
        "today_kr_saved": None,
        "peak_kw_before": float(row["before"]["peak_kw"]), "peak_kw_after": float(after["peak_kw"]),
        "kw_cut": float(after["peak_cut_kw"]), "kw_cut_stress_hours": stress_cut,
        "kr_saved_yr": annual, "peak_kr_saved_yr": annual, "energy_kr_saved_yr": 0.0,
        "energy_kr_saved_yr_label": "not counted (peak-related fees only)", "energy_scale": 0.0,
        "annual_breakdown": {"power_fee_saved_sek": float(after["power_saved_sek"]),
                             "subscription_saved_sek": float(after["subscription_saved_sek"]),
                             "overuttag_saved_sek": 0.0, "energy_saved_sek": 0.0},
        "annual_formula": ("annual_billing: peak-related grid fees for the last 12 full months before minus after "
                           f"the shift ({movable:.0%} of each day's peak moved within the day); "
                           "subscription follows the peaks where the tariff says so"),
        **_pay(annual, stress_cut),
        "assumptions": [
            "Real metered year, billed with Swedish 2026 tariffs (400 V, excl. VAT).",
            f"Site-level shift: up to {movable:.0%} of each day's peak moves to other hours of the same day; energy unchanged.",
            "Only peak-related fees (subscription + power fee); energy and spot not counted.",
            row["before"]["rule"], stress_note, FEE_NOTE, FLEX_NOTE,
        ],
    }
