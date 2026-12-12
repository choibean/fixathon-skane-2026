"""FastAPI routes for the automation loop (mounted from api/main.py with one include_router)."""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from . import service
from .site_model import list_sites, load_site

router = APIRouter(prefix="/api")


class AutomateRequest(BaseModel):
    site_id: str = "plastics_factory"
    date: str = "2026-12-09"
    tariff_id: str | None = None
    overrides: dict[str, Literal["hold"]] = {}
    temp_c: float | None = Field(default=None, ge=-30, le=35)
    cold_morning: bool = False


def _wrap(fn, *a, **k):
    try:
        return fn(*a, **k)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/sites")
def sites():
    warm_up()
    return [{"id": s, "name": load_site(s).site.name, "tariff_id": load_site(s).site.tariff_id} for s in list_sites()]


@router.post("/automate")
def automate(req: AutomateRequest):
    if not service.PRICE_DATES[0] <= req.date <= service.PRICE_DATES[1]:
        raise HTTPException(status_code=400, detail=f"No price data for that date (available "
                                                    f"{service.PRICE_DATES[0]} to {service.PRICE_DATES[1]})")
    return _wrap(service.automate, req.site_id, req.date, req.tariff_id, req.overrides, req.temp_c, req.cold_morning)


@router.get("/real-sites")
def real_sites():
    cached = service.cached_backtest_ids()
    sites = [{**s, "has_backtest": s["id"] in cached} for s in _wrap(service.real_sites)]
    return {"sites": sites, "backtest_summary": service.backtest_summary()}


@router.post("/real-sites/{real_id}/backtest")
def real_backtest(real_id: str, recompute: bool = False):
    return _wrap(service.real_backtest, real_id, recompute)


@router.post("/real-sites/{real_id}/bill")
def real_bill(real_id: str):
    return _wrap(service.real_bill, real_id)


_POOL: dict = {}
SKANE_FIRMS = 800   # manufacturers 10–199 staff in Skåne (SCB 2025, scaled; estimate)


def _warm_pool():
    try:
        from . import pool
        r = pool.demo_portfolio()
        total = r["pool"]["total"]
        per_site_kw = 1000 * total["mw_cut"] / max(total["sites"], 1)
        per_site_msek = total["msek_saved"] / max(total["sites"], 1)
        _POOL["v"] = service._clean({
            "available": True, "pool": r["pool"], "label": r["label"], "n_sites": len(r["sites"]),
            "skane_estimate": {"firms": SKANE_FIRMS, "mw": SKANE_FIRMS * per_site_kw / 1000,
                               "msek_per_year": SKANE_FIRMS * per_site_msek,
                               "label": "estimate: portfolio average per site × ~800 Skåne manufacturers"}})
    except Exception as exc:   # pool.py missing or data not on this machine: report it, never crash the UI
        _POOL["v"] = {"available": False, "label": "estimate", "reason": type(exc).__name__}


def warm_up():
    """Precompute the slow parts (pool, real-site list) in the background, once (first API call)."""
    if _POOL.get("started"):
        return
    _POOL["started"] = True
    import threading
    threading.Thread(target=lambda: (service.real_sites(), _warm_pool()), daemon=True).start()


@router.get("/pool")
def pool_figure():
    """Pooled MW / kr across the demo portfolio (pool.py, step 8)."""
    warm_up()
    return _POOL.get("v", {"available": False, "status": "calculating"})


# --------------------------------------------------------------------------- extras (each guarded)
LADDER = [(0, "Meter only"), (1, "Operator plan (SMS)"), (2, "Live peak warnings"), (3, "Whole-site plan + follow-up"), (4, "Pooled flex")]


def _guard(fn):
    try:
        return {"available": True, **service._clean(fn())}
    except Exception as exc:   # a missing module or data hides that card; never breaks the page
        return {"available": False, "reason": f"{type(exc).__name__}: {exc}"[:200]}


@router.get("/extras")
def extras(site_id: str = "plastics_factory", tariff_id: str = "kraftringen", date: str = "2026-12-09",
           cold_morning: bool = False):
    def value():
        from . import value as v
        return v.value_stack(site_id, tariff_id=tariff_id)

    def outlook():
        from . import weather as w
        fc = w.demo_week_forecast(start=date, cold_dates=(date,) if cold_morning else ())
        days = [d for d in w.outlook(fc, tariff_id) if not d.get("partial_day")]
        live = None
        try:
            ld = [d for d in w.outlook(w.get_forecast("lund"), tariff_id) if not d.get("partial_day")]
            risky = next((d for d in ld if d.get("risk") == "high"), None)
            live = {"days": ld, "headline": risky["advice"] if risky else None}
        except Exception:
            pass
        return {"days": days, "source": "demo week (SMHI archive pattern)", "live_lund": live}

    def billed():
        from . import timing as t
        out = t.billed_hours(tariff_id, date)
        return {"hours": list(out["billed_hours"]), "reason": out.get("reason", "")}

    return {"value": _guard(value), "outlook": _guard(outlook), "billed_hours": _guard(billed),
            "ladder": {"levels": [{"level": n, "label": l} for n, l in LADDER], "site_level": 3 if ":" not in site_id else 0},
            "record_available": _guard(lambda: (__import__("engine.automation.record", fromlist=["x"]), {})[1])["available"]}


@router.get("/record.csv")
def record_csv(site_id: str = "plastics_factory"):
    from fastapi.responses import Response
    try:
        from . import record
        csv = record.to_csv(record.energy_record(site_id))
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Energy record not available: {type(exc).__name__}") from exc
    return Response(csv, media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="energy_record_{site_id}.csv"'})
