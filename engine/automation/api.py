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
    owner_answer: Literal["yes", "no"] | None = None
    temp_c: float | None = Field(default=None, ge=-30, le=35)


def _wrap(fn, *a, **k):
    try:
        return fn(*a, **k)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/sites")
def sites():
    return [{"id": s, "name": load_site(s).site.name, "tariff_id": load_site(s).site.tariff_id} for s in list_sites()]


@router.post("/automate")
def automate(req: AutomateRequest):
    return _wrap(service.automate, req.site_id, req.date, req.tariff_id, req.overrides, req.owner_answer, req.temp_c)


@router.get("/real-sites")
def real_sites():
    return {"sites": _wrap(service.real_sites), "backtest_summary": service.backtest_summary()}


@router.post("/real-sites/{real_id}/backtest")
def real_backtest(real_id: str, recompute: bool = False):
    return _wrap(service.real_backtest, real_id, recompute)


@router.post("/real-sites/{real_id}/bill")
def real_bill(real_id: str):
    return _wrap(service.real_bill, real_id)
