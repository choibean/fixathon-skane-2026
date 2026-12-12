"""Plan the whole site for tomorrow with Rasmus's optimizer, inside the owner's rules.

* Today's routine (the counterfactual) = the template baseline with the site file's
  ``routine`` start times applied (what the staff do today without us).
* Critical and never-touch loads are held exactly at today's routine. Shiftables are
  pinned through the optimizer's ``overrides``; any other load is replaced by fixed
  blocks that redraw its routine curve, so ``engine/optimizer.py`` stays unchanged.
* The forecast's risk raises the weight on peaks: a likely new peak makes the
  optimizer trade more energy cost for a lower peak.
"""
from __future__ import annotations

import copy
from functools import lru_cache
from datetime import date as Date

import numpy as np

from engine import baseline, data_loader, forecaster, optimizer
from engine.baseline import T, shift_curve

from .site_model import SiteModel, slot_of



def _hourly(curve) -> np.ndarray:
    return np.asarray(curve, float).reshape(24, 4).mean(axis=1)


# --------------------------------------------------------------------------- today's routine
def todays_routine(sm: SiteModel, template: dict | None = None) -> dict:
    """The site's current routine (counterfactual), from the template plus ``routine`` start times."""
    template = template or sm.template
    base = baseline.simulate(template)
    routine = getattr(sm.site, "routine", None) or {}
    meter = getattr(sm.site, "meter", None)
    if not routine and not meter:
        return base
    curves = {k: list(v) for k, v in base["asset_curves"].items()}
    starts = dict(base["starts"])
    assets = {a["id"]: a for a in template["assets"]}
    for aid, hhmm in routine.items():
        a, s = assets[aid], slot_of(hhmm)
        if a["flex_class"] == "shiftable":
            starts[aid] = s
            curves[aid] = shift_curve(a, s).tolist()
        elif a["flex_class"] == "storable":
            st = a["storable"]
            left = (st.get("daily_energy_kwh") or 0) * 4          # in kW-slots
            c = np.zeros(T)
            for q in list(range(s, T)) + list(range(0, s)):
                c[q] = min(a["rated_kw"], left)
                left -= c[q]
                if left <= 1e-9:
                    break
            curves[aid] = c.tolist()
    if meter and "other" in curves:
        # The real meter day minus what the listed machines explain on a normal day = "other loads"
        # (never moved). Weather extras (a cold morning's heating) then come on top of the real day.
        real = real_meter_day(meter["source"], meter["site"], meter["day"])
        normal = curves if template is sm.template else todays_routine(sm, sm.template)["asset_curves"]
        machines = np.sum([np.asarray(c) for k, c in normal.items() if k != "other"], axis=0)
        curves["other"] = np.clip(real - machines, 0.0, None).round(2).tolist()
    return baseline.make_schedule(template, curves, starts)


@lru_cache(maxsize=16)
def _real_day(source: str, site: str, day: str) -> tuple:
    from .meter_data import get_source
    kw = get_source(source).load(site)["kw"].loc[day].resample("1h").mean()   # 15-min meters → hourly
    hourly = np.asarray(kw.values, float)[:24]
    if len(hourly) < 24 or np.isnan(hourly).any():
        raise ValueError(f"Meter day {day} of {source}:{site} is incomplete")
    return tuple(np.repeat(hourly, 4))


def real_meter_day(source: str, site: str, day: str) -> np.ndarray:
    """96 quarter-hour kW values of a real meter day (hourly data repeated)."""
    if source == "onboard":   # an uploaded company: never cached (it can be re-uploaded)
        from .onboard import meter_frame
        hourly = np.asarray(meter_frame(site)["kw"].loc[day].resample("1h").mean().values, float)[:24]
        if len(hourly) < 24 or np.isnan(hourly).any():
            raise ValueError(f"Meter day {day} of the upload is incomplete")
        return np.repeat(hourly, 4)
    return np.asarray(_real_day(source, site, day))


# --------------------------------------------------------------------------- pinning
def _blocks(curve) -> list[tuple[int, int, float]]:
    """Split a curve into runs of constant kW: (start, end, kW)."""
    out, q, c = [], 0, np.round(np.asarray(curve, float), 6)
    while q < T:
        e = q
        while e < T and c[e] == c[q]:
            e += 1
        if c[q] > 0:
            out.append((q, e, float(c[q])))
        q = e
    return out


def pin(template: dict, routine: dict, pins: set[str]) -> tuple[dict, dict[str, int], dict[str, list[str]]]:
    """Return (optimizer template, start overrides, split map) holding ``pins`` at the routine."""
    t = copy.deepcopy(template)
    overrides, split, assets = {}, {}, []
    for a in t["assets"]:
        aid = a["id"]
        if aid not in pins or a["flex_class"] == "fixed":
            assets.append(a)
            continue
        if a["flex_class"] == "shiftable":
            s = routine["starts"][aid]
            c = a["shiftable"]
            if c["earliest_start_slot"] <= s <= c["latest_start_slot"] and s + c["run_slots"] <= c["must_finish_by_slot"]:
                overrides[aid] = int(s)
                assets.append(a)
                continue
        parts = []
        for k, (lo, hi, kw) in enumerate(_blocks(routine["asset_curves"][aid])):
            pid = f"{aid}#pin{k}"
            parts.append(pid)
            assets.append({"id": pid, "name": f"{a['name']} (held)", "category": a.get("category", ""),
                           "flex_class": "fixed", "rated_kw": kw, "startup_kw": kw, "startup_slots": 0,
                           "duty_cycle": 1, "fixed": {"active_window": [lo, hi], "idle_kw": 0.0}})
        split[aid] = parts
    t["assets"] = assets
    kept = {a["id"] for a in assets}
    t["precedence"] = [r for r in t.get("precedence", []) if r["predecessor_id"] in kept and r["successor_id"] in kept]
    return t, overrides, split


# --------------------------------------------------------------------------- plan
def risk_weight(p_day: float) -> float:
    """1 (no risk) … 3 (a new monthly peak is at least as likely as not: full peak priority)."""
    return 1.0 + 2.0 * float(min(max(p_day, 0.0) / 0.5, 1.0))


REFERENCE_TEMP_C = 5.0


def weather_adjust(template: dict, temp_c: float | None) -> dict:
    """Tomorrow's outdoor temperature changes what the heat and cold stores draw.

    Heat pumps lose efficiency (COP) in the cold: the same heat needs more electric power and
    energy. Heating loads draw +3 % per °C below 5 °C; cooling loads -1 % per °C (our assumption).
    The temperature gain per kWh of heat is unchanged, so the store physics stay balanced.
    """
    if temp_c is None:
        return template
    t = copy.deepcopy(template)
    colder = REFERENCE_TEMP_C - float(temp_c)
    for a in t["assets"]:
        st = a.get("storable")
        if not st or st.get("daily_energy_kwh") is None:
            continue
        k = {"heating": 1 + 0.03 * colder, "cooling": 1 - 0.01 * colder}.get(st["charge_direction"], 1.0)
        k = min(max(k, 0.5), 1.8)
        a["rated_kw"] *= k
        a["startup_kw"] = a.get("startup_kw", 0) * k
        st["daily_energy_kwh"] *= k
    return t


def plan_site(sm: SiteModel, date: str, tariff_id: str | None = None, billing_state: dict | None = None,
              extra_pins: set[str] | None = None, forecast: dict | None = None, temp_c: float | None = None,
              ambient: list[float] | None = None) -> dict:
    Date.fromisoformat(date)
    tariff = data_loader.load_tariff(tariff_id or sm.site.tariff_id)
    market = data_loader.load_day(date)
    if ambient is not None and len(ambient) == 96:
        market = {**market, "ambient": [float(a) for a in ambient]}
    mild = sm.planning_template()
    template = weather_adjust(mild, temp_c)
    routine = todays_routine(sm, template)
    # Optimizer billing state: the month is run with us from day 1, so nothing above our own
    # plan is "free" (Rasmus's month-start state).
    state = billing_state or {"subscribed_kw": template["default_subscribed_kw"], "mtd_top_peaks": [], "mtd_max_hour": 0}
    # Forecast risk reference: a normal (5 °C) day of the old routine.
    mild_peak = float(_hourly(todays_routine(sm, mild)["total"]).max())
    risk_state = {**state, "mtd_max_hour": round(mild_peak * 0.98, 1)}
    if forecast is None:
        fc = forecaster.forecast(template, routine, risk_state, n=200)
        forecast = {"p_new_peak": fc["p_new_monthly_peak"], "p_day": float(max(fc["p_new_monthly_peak"])),
                    "p50": fc["p50"], "p10": fc["p10"], "p90": fc["p90"], "peak_hour": fc["highest_risk_hour"],
                    "source": "scenario forecast on today's routine (" + ("real meter day of a comparable factory, machine split modelled" if getattr(sm.site, "meter", None) else "template site, synthetic") + ")"}
    w = risk_weight(forecast["p_day"])
    # Never plan a higher peak than today's routine: the optimizer's overuse term becomes a
    # steep soft cap at the routine's hourly peak (planning only; bills use the real tariff).
    cap_kw = float(_hourly(routine["total"]).max())
    weighted = {**tariff, "power_fee": tariff["power_fee"] * w,
                "subscription_per_kw_month": tariff["subscription_per_kw_month"] * w,
                "overuse_per_kw_year": max(tariff.get("overuse_per_kw_year", 0), 200_000)}
    opt_state = {**state, "subscribed_kw": min(float(state.get("subscribed_kw", cap_kw)), cap_kw)}
    pins = sm.untouchable() | set(extra_pins or ())
    opt_template, overrides, split = pin(template, routine, pins)
    sched = optimizer.optimize(opt_template, weighted, market, date, opt_state, overrides)
    curves = {aid: c for aid, c in sched["asset_curves"].items() if "#pin" not in aid}
    for aid, parts in split.items():
        curves[aid] = np.sum([sched["asset_curves"][p] for p in parts], axis=0).tolist() if parts else [0.0] * T
    curves = {a["id"]: curves[a["id"]] for a in template["assets"]}
    starts = {aid: s for aid, s in sched["starts"].items() if aid in curves}
    plan = baseline.make_schedule(template, curves, starts, states=sched.get("states", {}), solver=sched.get("solver"))
    return {"site_id": sm.site.id, "date": date, "tariff": {"id": tariff["id"], "name": tariff["name"]},
            "template": template, "routine": routine, "plan": plan, "market": market, "billing_state": state,
            "forecast": forecast, "risk_weight": w, "pinned": sorted(pins), "temp_c": temp_c, "levers": levers(sm, template, routine, plan)}


def levers(sm: SiteModel, template: dict, routine: dict, plan: dict) -> list[dict]:
    """What the plan does, per load, in words the owner understands."""
    peak_h = int(np.argmax(_hourly(routine["total"])))
    out = []
    for a in template["assets"]:
        aid = a["id"]
        r, p = np.asarray(routine["asset_curves"][aid]), np.asarray(plan["asset_curves"][aid])
        if np.abs(r - p).max() < 0.1:
            continue
        cls = a["flex_class"]
        if cls == "shiftable":
            kind = "start earlier" if plan["starts"][aid] < routine["starts"][aid] else "start later"
        elif cls == "storable":
            earlier = (np.arange(T) * p).sum() / max(p.sum(), 1e-9) < (np.arange(T) * r).sum() / max(r.sum(), 1e-9)
            kind = {"heating": "pre-heat", "cooling": "pre-cool"}.get(a["storable"]["charge_direction"]) if earlier else None
            kind = kind or ("fill / charge earlier" if earlier else "run later, outside the peak")
        elif cls == "interruptible":
            kind = "short pause"
        else:
            kind = "change"
        out.append({"id": aid, "name": a["name"], "lever": kind, "group": sm.site.loads[aid].group,
                    "control": sm.site.loads[aid].control,
                    "kw_at_routine_peak_hour": round(float(_hourly(r)[peak_h] - _hourly(p)[peak_h]), 1),
                    "energy_kwh_routine": round(float(r.sum() / 4), 1), "energy_kwh_plan": round(float(p.sum() / 4), 1)})
    return out


def summary(result: dict) -> dict:
    r, p = _hourly(result["routine"]["total"]), _hourly(result["plan"]["total"])
    return {"routine_peak_kw": round(float(r.max()), 1), "routine_peak_hour": int(r.argmax()),
            "plan_peak_kw": round(float(p.max()), 1), "plan_peak_hour": int(p.argmax()),
            "peak_cut_kw": round(float(r.max() - p.max()), 1),
            "energy_kwh_routine": round(float(np.sum(result["routine"]["total"]) / 4), 1),
            "energy_kwh_plan": round(float(np.sum(result["plan"]["total"]) / 4), 1)}
