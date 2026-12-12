"""Local API for the synthetic peak-management demonstration."""
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
import math

import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from engine import baseline, data_loader, disaggregator, forecaster, multi_day, operator_plan, optimizer, savings, tariffs
from engine.models import OptimizeRequest, DisaggregateRequest

app = FastAPI(title="Peak management demo")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])

TEMPLATES = ("plastics_factory", "commercial_bakery", "cold_storage")
TARIFFS = ("kraftringen", "oresundskraft", "kalmar")
DATES = [(date(2026, 12, 1) + timedelta(days=n)).isoformat() for n in range(11)]

class EvaluateRequest(OptimizeRequest):
    schedule: dict

class MonthRequest(BaseModel):
    template_id: str = "plastics_factory"
    tariff_id: str = "kraftringen"
    subscribed_kw: float = Field(default=220, ge=0, allow_inf_nan=False)

class MeterRequest(DisaggregateRequest):
    submeter_curves: dict[str, list[float]] = {}


def require_date(value):
    if value not in DATES:
        raise ValueError("Date must be between 2026-12-01 and 2026-12-11")


def public_schedule(template, schedule):
    return {"total_kw": schedule["total"], "assets": [{"id": a["id"], "name": a["name"],
             "flex_class": a["flex_class"], "start_slot": schedule["starts"].get(a["id"]),
             "power_kw": schedule["asset_curves"][a["id"]],
             "shiftable": a.get("shiftable")} for a in template["assets"]]}


def internal_schedule(template, supplied):
    expected = {a["id"]: a for a in template["assets"]}
    assets = supplied.get("assets")
    if not isinstance(assets, list) or len(assets) != len(expected):
        raise ValueError("Schedule must contain each template asset once")
    curves = {}; starts = {}
    for item in assets:
        aid = item.get("id")
        if aid not in expected or aid in curves:
            raise ValueError("Invalid schedule asset")
        curve = item.get("power_kw")
        if not isinstance(curve, list) or len(curve) != 96 or any(not isinstance(x, (float, int)) or not math.isfinite(x) or x < 0 for x in curve):
            raise ValueError("Invalid schedule curve")
        curves[aid] = curve
        if expected[aid]["flex_class"] == "shiftable":
            slot = item.get("start_slot")
            if not isinstance(slot, int) or not 0 <= slot < 96:
                raise ValueError("Invalid schedule start")
            starts[aid] = slot
    return baseline.make_schedule(template, curves, starts)


@lru_cache(maxsize=24)
def month_cached(template_id, tariff_id, subscribed_kw):
    return multi_day.simulate_month(data_loader.load_template(template_id), data_loader.load_tariff(tariff_id), subscribed_kw)


def billing_state(req, tariff, month):
    if req.mtd_top_peaks or req.mtd_max_hour:
        return {"subscribed_kw": req.subscribed_kw, "mtd_top_peaks": req.mtd_top_peaks, "mtd_max_hour": req.mtd_max_hour}
    previous = [d for d in month.get("histories", {}).get("smart", []) if d["date"] < req.date]
    hourly = [tariffs.hourly_means(day["total"]) for day in previous]
    lo, hi = tariff["window"]
    return {"subscribed_kw": req.subscribed_kw,
            "mtd_top_peaks": sorted((float(max(h[lo:hi])) for h in hourly), reverse=True)[:tariff["top_k"]],
            "mtd_max_hour": max((float(max(h)) for h in hourly), default=0)}


def make_response(req, template, tariff, market, before, after):
    month = month_cached(req.template_id, req.tariff_id, req.subscribed_kw)
    state = billing_state(req, tariff, month)
    # Replace this day in the simulated period so manual changes have a visible billing impact.
    if "histories" in month and req.date in [d["date"] for d in month["histories"]["smart"]]:
        histories = month["histories"]
        changed = [dict(day, total=after["total"]) if day["date"] == req.date else day for day in histories["smart"]]
        month = {**month, "smart": tariffs.bill(tariff, changed, req.subscribed_kw)}
    results = savings.calculate_savings(template, tariff, market, before, after, req.subscribed_kw, month, req.date)
    risk_before = forecaster.forecast(template, before, state)
    risk_after = forecaster.forecast(template, after, state)
    message = operator_plan.generate_operator_plan(template, before, after, results, req.lang, req.use_llm, risk_after)
    return {"baseline": public_schedule(template, before), "smart": public_schedule(template, after),
            "solver": after.get("solver"), "prices": market["spot"], "stress_flags": market["stress"], "risk": {"baseline": risk_before, "smart": risk_after},
            "savings": results, "operator_plan": message, "violations": after.get("violations", []),
            "tariff_window": tariff["window"], "billing_state": state, "mtd_floor_kw": min(state["mtd_top_peaks"]) if len(state["mtd_top_peaks"]) >= tariff["top_k"] else 0}


@app.get("/api/meta")
def meta():
    templates = [data_loader.load_template(t) for t in TEMPLATES]
    return {"templates": [{"id": t["id"], "name": t["name"], "default_subscribed_kw": t["default_subscribed_kw"],
                           "default_submeters": t["default_submeters"],
                           "assets": [{"id": a["id"], "name": a["name"], "flex_class": a["flex_class"]} for a in t["assets"]]} for t in templates],
            "tariffs": [{"id": t["id"], "name": t["name"]} for t in map(data_loader.load_tariff, TARIFFS)], "dates": DATES}


@app.post("/api/optimize")
def optimize_endpoint(req: OptimizeRequest):
    try:
        require_date(req.date)
        template, tariff, market = data_loader.load_template(req.template_id), data_loader.load_tariff(req.tariff_id), data_loader.load_day(req.date)
        before = baseline.simulate(template)
        state = billing_state(req, tariff, month_cached(req.template_id, req.tariff_id, req.subscribed_kw))
        after = optimizer.optimize(template, tariff, market, req.date, state, req.overrides)
        return make_response(req, template, tariff, market, before, after)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/evaluate-overrides")
def evaluate_endpoint(req: EvaluateRequest):
    try:
        require_date(req.date)
        template, tariff, market = data_loader.load_template(req.template_id), data_loader.load_tariff(req.tariff_id), data_loader.load_day(req.date)
        before = baseline.simulate(template)
        after = baseline.apply_overrides(template, internal_schedule(template, req.schedule), req.overrides)
        return make_response(req, template, tariff, market, before, after)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/disaggregate")
def disaggregate_endpoint(req: MeterRequest):
    try:
        require_date(req.date)
        template = data_loader.load_template(req.template_id)
        truth = baseline.simulate(template)
        ids = set(req.submetered_ids)
        if req.meter_kw is None:
            rng = np.random.default_rng(42)
            meter = np.maximum(0, np.asarray(truth["total"]) + rng.normal(0, .5, 96)).tolist()
            known = {aid: truth["asset_curves"][aid] for aid in ids if aid in truth["asset_curves"]}
        else:
            meter = req.meter_kw
            known = {aid: req.submeter_curves[aid] for aid in ids if aid in req.submeter_curves}
            if set(known) != ids:
                raise ValueError("Uploaded site meter requires a curve for each selected submeter")
        if ids - set(truth["asset_curves"]):
            raise ValueError("Unknown submeter asset")
        return disaggregator.disaggregate(template, meter, known)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/simulate-month")
def month_endpoint(req: MonthRequest):
    try:
        result = month_cached(req.template_id, req.tariff_id, req.subscribed_kw)
        b, s = result["baseline"], result["smart"]
        peak = sum(b[k] - s[k] for k in ("subscribed_fee_sek_month", "power_fee_sek_month", "overuttag_penalty_sek_month"))
        energy = sum(b[k] - s[k] for k in ("spot_cost_sek", "grid_energy_fee_sek"))
        return {**{k:v for k,v in result.items() if k != "histories"}, "savings": {"peak_fee_savings_sek": peak, "spot_energy_savings_sek": energy, "total_sek": peak + energy}}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


from engine.automation.api import router as automation_router  # /api/automate, /api/real-sites, /api/pool
app.include_router(automation_router)

frontend = Path(__file__).resolve().parent.parent / "web" / "dist"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
