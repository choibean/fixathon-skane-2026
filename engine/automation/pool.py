"""Step 8: pool measured sites into MW per grid company (Skåne).

``pool()`` sums any list of measured sites. ``demo_portfolio()`` builds the demo pool: the 3
template sites (one day, optimizer vs old routine, annualised) plus real open-data meter sites
(SINTEF NO, KIT DE) billed for a year with Swedish 2026 tariffs, assigned round-robin to the
Skåne grid companies. The real sites are not Swedish customers.
"""
from __future__ import annotations

import json
from pathlib import Path

from .. import baseline, data_loader, multi_day, optimizer, tariffs
from . import annual_billing
from .measure import measure, measure_site_annual

SKANE = annual_billing.SKANE          # ("kraftringen", "oresundskraft", "eon")
SITES_DIR = Path(__file__).resolve().parent / "sites"

# E.ON is not in engine/config/tariffs.json. For the one-day template path we use the power
# fee from annual_billing.eon (120.8 kr/kW/month on the month's highest hour, rule UNCONFIRMED)
# and no energy transfer fee, so the day's energy saving under E.ON is spot only.
EON_DAY = {"id": "eon", "name": "E.ON (rule unconfirmed; power fee only)", "subscription_per_kw_month": 0,
           "power_fee": 120.8, "window": [0, 24], "top_k": 1, "winter_months": list(range(1, 13)),
           "transfer_base": 0.0, "transfer_spot": 0.0, "overuse_per_kw_year": 0, "subscription_model": "none"}


def _get(r: dict, *keys, default=0.0) -> float:
    for k in keys:
        if r.get(k) is not None:
            return float(r[k])
    return default


def pool(results: list[dict]) -> dict:
    """Totals per grid company and overall. Each result needs site_id, grid_company, kw_cut,
    flex_kw (or flex_kw_offered), kr_saved_yr and fee_sek (or our_fee_sek)."""
    def zero():
        return {"sites": 0, "site_ids": [], "kw_cut": 0.0, "flex_kw": 0.0, "kr_saved_yr": 0.0, "fee_sek": 0.0}
    groups: dict[str, dict] = {}
    total = zero()
    for r in results:
        g = groups.setdefault(str(r.get("grid_company")), zero())
        for acc in (g, total):
            acc["sites"] += 1
            acc["site_ids"].append(r.get("site_id"))
            acc["kw_cut"] += _get(r, "kw_cut")
            acc["flex_kw"] += _get(r, "flex_kw", "flex_kw_offered")
            acc["kr_saved_yr"] += _get(r, "kr_saved_yr")
            acc["fee_sek"] += _get(r, "fee_sek", "our_fee_sek")

    def out(a):
        return {"sites": a["sites"], "site_ids": a["site_ids"], "mw_cut": a["kw_cut"] / 1000,
                "mw_flex": a["flex_kw"] / 1000, "msek_saved": a["kr_saved_yr"] / 1e6, "msek_fees": a["fee_sek"] / 1e6}
    return {"by_grid_company": {k: out(v) for k, v in groups.items()}, "total": out(total),
            "note": "MW cut adds each site's own billing-peak cut; sites peak at different hours, so the "
                    "coincident MW at the grid is lower. MW flex = kW offered in SE4 stress hours."}


def day_tariff(tariff_id: str) -> dict:
    return EON_DAY if tariff_id == "eon" else data_loader.load_tariff(tariff_id)


def billing_state(tariff: dict, prior_days: list[dict], subscribed_kw: float) -> dict:
    """Month-to-date state from earlier smart days, built like engine/multi_day.py and api/main.py."""
    hourly = [tariffs.hourly_means(d["total"]) for d in prior_days]
    lo, hi = tariff["window"]
    return {"subscribed_kw": float(subscribed_kw),
            "mtd_top_peaks": sorted((float(max(h[lo:hi])) for h in hourly), reverse=True)[:tariff["top_k"]],
            "mtd_max_hour": max((float(max(h)) for h in hourly), default=0)}


def measure_template(site_id: str, tariff_id: str | None = None, date: str = "2026-12-09",
                     grid_company: str | None = None) -> dict:
    """Template path: old routine vs optimizer plan for one day (billing state from Dec 1 up to the day)."""
    site = json.loads((SITES_DIR / f"{site_id}.json").read_text())
    tariff_id = tariff_id or site["tariff_id"]
    template = data_loader.load_template(site["template_id"])
    tariff = day_tariff(tariff_id)
    subscribed = float(template["default_subscribed_kw"])
    month = multi_day.simulate_month(template, tariff, subscribed, start="2026-12-01", end=date)
    prior = [d for d in month["histories"]["smart"] if d["date"] < date]
    market = data_loader.load_day(date)
    before = baseline.simulate(template)
    after = optimizer.optimize(template, tariff, market, date, billing_state(tariff, prior, subscribed))
    r = measure(before["total"], after["total"], tariff, date, market,
                {"site_id": site_id, "grid_company": grid_company or tariff_id, "subscribed_kw": subscribed})
    r["source"] = "template (synthetic site, observed SE4 prices)"
    return r


def day_night_ratio(df) -> float:
    """Weekday 09–15 mean load over weekday 00–05 mean load (as in predict.backtest_site)."""
    kw = df["kw"]
    wd = kw[kw.index.dayofweek < 5]
    day = wd[(wd.index.hour >= 9) & (wd.index.hour < 15)].mean()
    night = wd[wd.index.hour < 5].mean()
    return float(day / max(night, 0.1))


def day_shift_sites(source_name: str, n: int | None = 5, min_ratio: float = 1.5,
                    lo_kw: float = 50, hi_kw: float = 2000) -> list[tuple[str, object]]:
    """First ``n`` sites (by id) of a meter source in the size range with a clear day shift.
    ``n=None`` = all in-range sites, day shift or not. Empty if the raw data is not present."""
    from .meter_data import get_source, in_size_range
    src = get_source(source_name)
    if not src.available():
        return []
    out = []
    for sid in src.sites():
        df = src.load(sid)
        if not in_size_range(df, lo_kw, hi_kw) or len(annual_billing.last_full_year(df["kw"])) < 24 * 300:
            continue
        if n is not None and day_night_ratio(df) <= min_ratio:
            continue
        out.append((f"{source_name}:{sid}", df))
        if n is not None and len(out) >= n:
            break
    return out


def measure_real_site(site_id: str, df, grid_company: str, movable: float = 0.10) -> dict:
    res = annual_billing.bill_site(df, tariffs=(grid_company,), movable=(movable,))
    r = measure_site_annual(res, grid_company, movable, hourly=df, site_id=site_id, grid_company=grid_company)
    r["source"] = "real open data (DE/NO), billed with Swedish 2026 tariffs; not a Swedish customer"
    return r


def demo_portfolio(n_per_source: int = 5, movable: float = 0.10, date: str = "2026-12-09",
                   sources=("sintef", "kit"), grid_companies=SKANE) -> dict:
    """3 templates + real day-shift sites, round-robin over the Skåne grid companies, then pooled."""
    entries = [("template", sid, None) for sid in sorted(p.stem for p in SITES_DIR.glob("*.json"))]
    for name in sources:
        entries += [("real", sid, df) for sid, df in day_shift_sites(name, n_per_source)]
    results = []
    for i, (kind, sid, df) in enumerate(entries):
        dso = grid_companies[i % len(grid_companies)]
        r = measure_template(sid, dso, date) if kind == "template" else measure_real_site(sid, df, dso, movable)
        results.append(r)
    return {"sites": results, "pool": pool(results), "movable": movable, "date": date,
            "label": "Templates are synthetic sites; real sites are open data (DE/NO) billed with Swedish 2026 "
                     "tariffs, not Swedish customers. Grid companies are assigned round-robin for the demo."}


def compact(r: dict) -> dict:
    """The few fields the API and the pool need."""
    return {k: r.get(k) for k in ("site_id", "grid_company", "kw_cut", "kw_cut_stress_hours", "kr_saved_yr",
                                  "our_fee_sek", "customer_keeps_sek", "flex_kw_offered", "flex_value_sek_per_winter",
                                  "peak_kw_before", "peak_kw_after", "source")}

