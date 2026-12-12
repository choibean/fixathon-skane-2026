"""One call that runs the whole automation loop for a site and a day, plus real-site helpers.

forecast → plan → approve → dispatch (simulated) → measure. Used by ``/api/automate``.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from engine import savings as rasmus_savings

from . import annual_billing, meter_data, predict
from .approve import plan_and_approve
from .dispatch import dispatch
from .plan import _hourly, summary
from .site_model import load_site

RESULTS = Path(__file__).resolve().parent / "results"
STRESS_HOURS = list(range(6, 9)) + list(range(16, 20))   # SE4 grid-stress hours 06–09, 16–20
FEE_SHARE = 0.30
FLEX_SEK_PER_KW_WINTER = 400   # our estimate: E.ON local flex 31 MSEK / >70 MW


def _measure(result: dict) -> dict:
    """kr and kW saved vs the counterfactual. Uses measure.measure() when it exists."""
    routine, plan = result["routine"], result["plan"]
    try:
        from . import measure as m   # owned by the other builder (step 8)
        return {"source": "measure.py", **m.measure(routine["total"], plan["total"], result["tariff"]["id"],
                                                    result["date"], result["market"])}
    except (ImportError, AttributeError, TypeError):
        pass
    from engine import data_loader
    tariff = data_loader.load_tariff(result["tariff"]["id"])
    sub_kw = float(result["billing_state"].get("subscribed_kw", 0))
    s = rasmus_savings.calculate_savings(result["template"], tariff, result["market"], routine, plan, sub_kw, date=result["date"])
    r, p = _hourly(routine["total"]), _hourly(plan["total"])
    annual = float(s["annual"]["total_saved_sek"])
    cut = float(r.max() - p.max())
    stress = float(r[STRESS_HOURS].max() - p[STRESS_HOURS].max())
    today = float(s["month"]["total_saved_sek"])
    return {"source": "fallback (engine/savings.py)", "today_kr_saved": today,
            "peak_kw_before": round(float(r.max()), 1), "peak_kw_after": round(float(p.max()), 1), "kw_cut": round(cut, 1),
            "kw_cut_stress_hours": round(stress, 1), "kr_saved_yr": annual,
            "annual_breakdown": {k: v for k, v in s["annual"].items() if isinstance(v, (int, float)) and k != "total_saved_sek"},
            "our_fee_sek": FEE_SHARE * annual, "customer_keeps_sek": (1 - FEE_SHARE) * annual, "fee_share": FEE_SHARE,
            "flex_kw_offered": round(stress, 1), "flex_value_sek_per_winter": FLEX_SEK_PER_KW_WINTER * stress,
            "flex_value_label": "estimate",
            "assumptions": ["Annual figures repeat this day's cut every month (engine/savings.py).",
                            "Fee 30% of measured savings; flex ~400 kr/kW per winter (our estimate)."]}


PRICE_DATES = ("2026-12-01", "2026-12-11")

# Towns of the niche demo sites (SMHI points); the weather module's own table has Lund and Malmö.
SITE_TOWNS = {"helsingborg": (56.05, 12.69), "kristianstad": (56.03, 14.16)}


def site_location(site_id: str) -> str:
    """The SMHI location for a site's weather: its own town, Lund if unknown."""
    from . import weather
    for town, ll in SITE_TOWNS.items():
        weather.LOCATIONS.setdefault(town, ll)
    try:
        loc = load_site(site_id).site.location
    except Exception:
        return "lund"
    return loc if loc in weather.LOCATIONS else "lund"


def automate(site_id: str, date: str, tariff_id: str | None = None, overrides: dict | None = None,
             temp_c: float | None = None, cold_morning: bool = False) -> dict:
    ambient, weather_note = None, None
    if cold_morning and temp_c is None:
        try:
            from . import weather
            wf = weather.demo_forecast(date, cold_morning=True, location=site_location(site_id))
            temp_c, ambient, weather_note = float(wf["morning_temp_c"]), list(wf["ambient"]), wf.get("note")
        except Exception:
            temp_c = -10.0
    if not PRICE_DATES[0] <= date <= PRICE_DATES[1] or len(date) != 10:
        raise ValueError(f"No price data for that date (available {PRICE_DATES[0]} to {PRICE_DATES[1]})")
    sm = load_site(site_id)
    result = plan_and_approve(sm, date, overrides=overrides, tariff_id=tariff_id, temp_c=temp_c, ambient=ambient)
    d = dispatch(sm, result)
    fc = result["forecast"]
    hourly = lambda c: [round(float(x), 2) for x in _hourly(c)]
    return {
        "site": {"id": sm.site.id, "name": sm.site.name, "loads": sm.describe(),
                 "rules": [r.text or r.kind for r in sm.site.rules], "contact": sm.site.approval.contact,
                 "meter": getattr(sm.site, "meter", None)},
        "date": date, "tariff": result["tariff"], "temp_c": temp_c, "weather_note": weather_note,
        "forecast": {"p50_kw": [round(float(x), 1) for x in fc["p50"]], "p10_kw": [round(float(x), 1) for x in fc["p10"]],
                     "p90_kw": [round(float(x), 1) for x in fc["p90"]],
                     "p_new_peak": [round(float(x), 3) for x in fc["p_new_peak"]],
                     "p_day": round(float(fc["p_day"]), 3), "peak_hour": int(fc["peak_hour"]), "source": fc.get("source", ""),
                     "risk_weight": result["risk_weight"]},
        "summary": summary(result),
        "routine_kw": hourly(result["routine"]["total"]), "plan_kw": hourly(result["plan"]["total"]),
        "loads_kw": {a["id"]: {"routine": hourly(result["routine"]["asset_curves"][a["id"]]),
                               "plan": hourly(result["plan"]["asset_curves"][a["id"]])} for a in result["template"]["assets"]},
        "levers": result["levers"],
        "approval": {k: v for k, v in result["approval"].items()},
        "actions": d["written"], "advice": d["advice"], "dispatch": {k: v for k, v in d.items() if k not in ("written", "advice")},
        "guard_events": [],
        "money": _measure(result),
        "mode": "simulated: control writes are logged, not sent",
    }


# --------------------------------------------------------------------------- real sites (Layer A)
SOURCES = ("sintef", "kit", "cossmic", "mtu", "csv")


@lru_cache(maxsize=1)
def real_sites() -> list[dict]:
    out = []
    for name in SOURCES:
        src = meter_data.get_source(name)
        if not src.available():
            continue
        for sid in src.sites():
            df = src.load(sid)
            if not meter_data.in_size_range(df):
                continue
            out.append({"id": f"{name}:{sid}", "source": name, "country": src.country,
                        "peak_kw": round(float(df["kw"].max()), 1), "mean_kw": round(float(df["kw"].mean()), 1),
                        "from": str(df.index.min().date()), "to": str(df.index.max().date()),
                        "has_temperature": bool(df["temp_c"].notna().any())})
    return out


def _load(real_id: str):
    name, _, sid = real_id.partition(":")
    if name not in SOURCES or not sid:
        raise ValueError("Real site id must look like 'sintef:r1v0.23b3'")
    src = meter_data.get_source(name)
    if not src.available():
        raise ValueError(f"{name} data is not on this machine")
    return src, src.load(sid), sid


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def real_backtest(real_id: str, recompute: bool = False) -> dict:
    name, _, sid = real_id.partition(":")
    cached = RESULTS / f"backtest_{name}.json"
    if not recompute and cached.is_file():
        sites = json.loads(cached.read_text())["sites"]
        if sid in sites:
            return _clean({"id": real_id, "cached": True, **sites[sid]})
    if not recompute:
        raise ValueError("No cached backtest for this site yet (run engine.automation.run_backtest, "
                         "or call with recompute=true: ~20 s)")
    src, df, _ = _load(real_id)
    return _clean({"id": real_id, "cached": False, **predict.backtest_site(df, src.country)})


def real_bill(real_id: str) -> dict:
    _, df, _ = _load(real_id)
    return _clean({"id": real_id, **annual_billing.bill_site(df)})


def cached_backtest_ids() -> set[str]:
    out = set()
    for f in RESULTS.glob("backtest_*.json"):
        name = f.stem.removeprefix("backtest_")
        try:
            out |= {f"{name}:{sid}" for sid in json.loads(f.read_text())["sites"]}
        except (ValueError, KeyError):
            continue
    return out


def backtest_summary() -> dict:
    out = {}
    for f in sorted(RESULTS.glob("backtest_*.json")):
        out[f.stem.removeprefix("backtest_")] = _clean(json.loads(f.read_text())["summary"])
    return out
