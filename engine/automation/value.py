"""The full value stack per site and year, in kr, each line tagged measured or estimate.

    value_stack(site_ref, tariff_id="kraftringen", movable=0.10) -> dict

``site_ref`` is a real meter site ``"source:id"`` (e.g. ``"sintef:..."``, see ``meter_data``)
or a demo template id (``engine/automation/sites/<id>.json``). For a template we build a
synthetic year from one planned day (``plan.plan_site``): weekdays run today's routine,
weekends run only fixed, critical and cold-store loads.

Lines (kr/yr, low / mid / high):

a) peak_fees          power fee, annual_billing before/after a site-level shift (measured on real data)
   subscription_follows_peak  subscription saved when the billed peak falls (measured on real data)
   subscription_right_size    bill check: over-sized picked subscription (1.2 x max) vs needed
                      (max after plan + 5%), Öresundskraft/Karlshamn only (estimate)
b) cheaper_hours      movable share of kWh x 0.20 kr/kWh (estimate)
c) closed_hours_waste measured kWh share while closed (weekends + weekdays 22-05) x avoidable
                      10/25/40% x 0.8 kr/kWh all-in SE4 (half measured)
d) heating            district heat (default 50% of electricity kWh) x 10/12.5/15% x 0.9 kr/kWh
e) flex               stress-hour kW cut x 400 kr/kW per winter, site keeps 50% (estimate)
f) audit_and_advisor  100k kr per audit / 4 years, only above 2.78 GWh/yr (10 TJ) (estimate)

Totals remove the overlap between c and d (setback and closed-hours ventilation are the same
action): mid and high subtract 20% of the smaller of c and d. Our fee is 30% of mid.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from . import annual_billing
from .measure import FEE_SHARE, FLEX_SEK_PER_KW_WINTER, STRESS_WINDOWS, _stress_cut_series

CHEAPER_KR_PER_KWH = 0.20
ALL_IN_KR_PER_KWH = 0.80          # SE4 all-in electricity price (spot + grid energy + tax), estimate
HEAT_KR_PER_KWH = 0.90            # district heat, estimate
HEAT_SHARE_OF_ELEC = 0.50         # district heat kWh = 50% of electricity kWh unless given
CLOSED_AVOIDABLE = {"low": 0.10, "mid": 0.25, "high": 0.40}
HEAT_SAVING = {"low": 0.10, "mid": 0.125, "high": 0.15}
FLEX_SITE_SHARE = 0.50
AUDIT_KR, AUDIT_YEARS = 100_000, 4
AUDIT_THRESHOLD_KWH = 10e12 / 3.6e6          # 10 TJ = 2.78 GWh
OVERLAP_SHARE = 0.20
TEMPLATE_DATE = "2026-12-09"
TEMPLATE_YEAR = 2026
RULE_NOTE = "proposed rule prop. 2026/27:20, not yet passed"
LEVELS = ("low", "mid", "high")
OVERSIZE, MARGIN = 1.2, 0.05      # typical over-sized subscription vs needed level + margin (estimate)
# Tariffs where the customer picks the subscribed kW: kr per kW per year (annual_billing rules)
PICKED_SUBSCRIPTION = {"oresundskraft": 963.0, "karlshamn": 190.0}
SUB_RULES = {"kraftringen": "subscription = mean of the 6 highest monthly peaks x 110 kr/kW/month x 12",
             "oresundskraft": "subscribed kW = the year's highest hour x 963 kr/kW/yr (+ winter add-on 270 kr/kW/yr)",
             "karlshamn": "subscribed kW = the year's highest hour x 190 kr/kW/yr"}


# --------------------------------------------------------------------------- site data
def is_template(site_ref: str) -> bool:
    return ":" not in site_ref


def _hourly(curve) -> np.ndarray:
    return np.asarray(curve, float).reshape(24, 4).mean(axis=1)


@lru_cache(maxsize=16)
def _template_plan(site_id: str, tariff_id: str | None) -> dict:
    from . import plan, site_model
    sm = site_model.load_site(site_id)
    r = plan.plan_site(sm, TEMPLATE_DATE, tariff_id)
    weekend_ids = [a["id"] for a in r["template"]["assets"]
                   if a["flex_class"] == "fixed" or sm.site.loads[a["id"]].critical
                   or (a["flex_class"] == "storable" and sm.site.loads[a["id"]].group == "cooling")]
    curves = {k: _hourly(v) for k, v in r["routine"]["asset_curves"].items()}
    plan_curves = {k: _hourly(v) for k, v in r["plan"]["asset_curves"].items()}
    weekend = sum(curves[k] for k in weekend_ids) if weekend_ids else np.zeros(24)
    return {"sm": sm, "assets": r["template"]["assets"], "routine": curves, "plan": plan_curves,
            "weekday_before": _hourly(r["routine"]["total"]), "weekday_after": _hourly(r["plan"]["total"]),
            "weekend": weekend, "weekend_ids": weekend_ids, "name": sm.site.name}


def _year_from_days(weekday: np.ndarray, weekend: np.ndarray, year: int = TEMPLATE_YEAR) -> pd.Series:
    idx = pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="h", inclusive="left")
    days = idx.normalize().unique()
    vals = np.concatenate([weekend if d.day_of_week >= 5 else weekday for d in days])
    return pd.Series(vals, index=idx, name="kw")


@lru_cache(maxsize=32)
def _real_frame(site_ref: str) -> pd.DataFrame:
    from .meter_data import get_source
    source, sid = site_ref.split(":", 1)
    if source == "onboard":   # a company uploaded in Get started
        from .onboard import meter_frame
        return meter_frame(sid)
    return get_source(source).load(sid)


def _template_source(site_ref: str) -> str:
    """Where a template site's year comes from: a real meter day (niche sites) or synthetic."""
    days = (f"one planned day ({TEMPLATE_DATE}) repeated on weekdays; "
            "weekends run only fixed, critical and cold-store loads")
    try:
        from .site_model import load_site
        meter = load_site(site_ref).site.meter
    except Exception:
        meter = None
    if meter:
        return (f"{meter.get('label') or 'real meter of a comparable factory'}. The year is that meter's last 12 full "
                f"months; 'after' cuts each day's peak by the share the plan cut on {TEMPLATE_DATE}")
    return f"template (synthetic): {days}"


def _site_meter(site_ref: str) -> dict | None:
    try:
        from .site_model import load_site
        return load_site(site_ref).site.meter
    except Exception:
        return None


def load_site_year(site_ref: str, year: int | None = None, tariff_id: str | None = None) -> dict:
    """Hourly kW for one year of a site, plus the planned year for templates.

    Real sites: the last 12 full months (or calendar ``year``). Templates: synthetic year.
    """
    meter = _site_meter(site_ref) if is_template(site_ref) else None
    if meter:
        # Niche site on a real factory meter: bill its real year; the plan's day cut sets the movable share.
        t = _template_plan(site_ref, tariff_id)
        h = _real_frame(f"{meter['source']}:{meter['site']}")["kw"].resample("1h").mean().dropna()
        h = h[h.index.year == year] if year else annual_billing.last_full_year(h)
        cut = 1 - float(np.max(t["weekday_after"])) / max(float(np.max(t["weekday_before"])), 1e-9)
        return {"kind": "real", "name": t["name"], "hourly": h, "after": annual_billing.shave(h, max(cut, 0.0)),
                "template": t, "plan_cut_share": round(cut, 3), "source": _template_source(site_ref)}
    if is_template(site_ref):
        t = _template_plan(site_ref, tariff_id)
        y = year or TEMPLATE_YEAR
        return {"kind": "template", "name": t["name"], "hourly": _year_from_days(t["weekday_before"], t["weekend"], y),
                "after": _year_from_days(t["weekday_after"], t["weekend"], y), "template": t,
                "source": _template_source(site_ref)}
    df = _real_frame(site_ref)
    h = df["kw"].dropna()
    h = h[h.index.year == year] if year else annual_billing.last_full_year(h)
    if not len(h):
        raise ValueError(f"No meter data for {site_ref} in {year}")
    return {"kind": "real", "name": site_ref, "hourly": h, "after": None, "template": None,
            "source": "real meter data (" + {"kit": "KIT 50 plants, Germany", "sintef": "SINTEF, Norway", "cossmic": "CoSSMic, Germany",
                                              "mtu": "MTU, Ireland", "onboard": "your uploaded meter"}.get(site_ref.split(":", 1)[0], "open data")
                      + "), billed with Swedish 2026 tariffs"}


# --------------------------------------------------------------------------- measured pieces
def closed_mask(index: pd.DatetimeIndex) -> np.ndarray:
    """Closed hours: weekends, and weekdays 22:00-05:00."""
    return (index.day_of_week >= 5) | (index.hour >= 22) | (index.hour < 5)


def closed_share(h: pd.Series) -> float:
    """Share of kWh used while the site is closed (hourly kW series, so kW = kWh per hour)."""
    h = h.dropna()
    total = float(h.sum())
    return float(h[closed_mask(h.index)].sum() / total) if total > 0 else 0.0


def _stress_cut_days(before: np.ndarray, after: np.ndarray) -> float:
    def s(h):
        return float(np.mean([h[a:z].max() for a, z in STRESS_WINDOWS]))
    return s(before) - s(after)


def _line(key, label, low, mid, high, tag, basis, **extra) -> dict:
    return {"key": key, "label": label, "low": float(low), "mid": float(mid), "high": float(high),
            "tag": tag, "basis": basis, **extra}


# --------------------------------------------------------------------------- value stack
def value_stack(site_ref: str, tariff_id: str = "kraftringen", movable: float = 0.10,
                heat_kwh: float | None = None, hourly: pd.Series | None = None) -> dict:
    """Value stack in kr/yr for one site. ``hourly`` (kW series) overrides the meter loader (tests)."""
    if tariff_id not in annual_billing.TARIFFS:
        raise ValueError(f"Unknown tariff {tariff_id}; choose from {sorted(annual_billing.TARIFFS)}")
    if hourly is not None:
        site = {"kind": "real", "name": site_ref, "hourly": annual_billing.last_full_year(hourly),
                "after": None, "template": None, "source": "given hourly series"}
    else:
        site = load_site_year(site_ref, tariff_id=tariff_id if is_template(site_ref) else None)
    h = site["hourly"]
    real = site["kind"] == "real"
    after = site["after"] if site["after"] is not None else annual_billing.shave(h, movable)
    elec_kwh = float(h.sum())
    lines = []

    # a) peak fees, split into the power fee and the subscription that follows the peak
    before_bill, after_bill = annual_billing.annual_bill(h, tariff_id), annual_billing.annual_bill(after, tariff_id)
    tname = annual_billing.TARIFFS[tariff_id][0]
    tag_a = "measured" if real else "estimate"
    how = (f"{movable:.0%} of each day's peak moved within the day, metered year" if real
           else "optimizer plan vs old routine on the template day, synthetic year")
    power_saved = before_bill["power_sek"] - after_bill["power_sek"]
    lines.append(_line("peak_fees", "Lower power fee", power_saved, power_saved, power_saved, tag_a,
                       f"{tname} 2026 power fee before vs after ({how})",
                       peak_kw_before=before_bill["peak_kw"], peak_kw_after=after_bill["peak_kw"]))
    sub_before, sub_after = before_bill["subscribed_kw"], after_bill["subscribed_kw"]
    sub_saved = before_bill["subscription_sek"] - after_bill["subscription_sek"]
    sub_rule = SUB_RULES.get(tariff_id, "no subscription in this tariff (power fee only)")
    lines.append(_line("subscription_follows_peak", "Lower subscription (follows the peak)",
                       sub_saved, sub_saved, sub_saved, tag_a,
                       f"{tname}: {sub_rule}; billed {sub_before:.0f} kW before, {sub_after:.0f} kW after ({how})"
                       if sub_before > 0 else f"{tname}: {sub_rule}",
                       subscribed_kw_before=sub_before, subscribed_kw_after=sub_after))

    # a2) right-size a subscription the customer picks (bill check)
    max_before, max_after = float(h.max()), float(after.max())
    if tariff_id in PICKED_SUBSCRIPTION:
        rate = PICKED_SUBSCRIPTION[tariff_id]
        today_kw, needed_kw = OVERSIZE * max_before, (1 + MARGIN) * max_after
        gross = max(0.0, (today_kw - needed_kw) * rate)
        extra = max(0.0, gross - max(0.0, sub_saved))
        lines.append(_line("subscription_right_size", "Bill check: right-size the subscribed kW", 0.0, extra, extra,
                           "estimate",
                           f"typical over-sized level {OVERSIZE:.1f} x today's max ({today_kw:.0f} kW) vs needed level "
                           f"max after the plan + {MARGIN:.0%} ({needed_kw:.0f} kW) x {rate:,.0f} kr/kW/yr = "
                           f"{gross:,.0f} kr/yr; the part already in subscription_follows_peak is not counted "
                           "twice; low assumes the site is already right-sized",
                           subscribed_kw_today_est=today_kw, subscribed_kw_needed=needed_kw,
                           kr_yr_gross=gross, one_off_action="change the subscribed kW once with the grid company"))
    else:
        lines.append(_line("subscription_right_size", "Bill check: right-size the subscribed kW", 0.0, 0.0, 0.0,
                           "estimate", f"not applicable: {tname} sets the subscription from the metered peaks, so the "
                           "saving is in subscription_follows_peak"))

    # b) cheaper hours
    moved_kwh = movable * elec_kwh
    v = moved_kwh * CHEAPER_KR_PER_KWH
    lines.append(_line("cheaper_hours", "Energy in cheaper hours", v, v, v, "estimate",
                       f"{movable:.0%} of {elec_kwh:,.0f} kWh moved x {CHEAPER_KR_PER_KWH:.2f} kr/kWh spot spread",
                       kwh_moved=moved_kwh))

    # c) closed-hours waste
    share = closed_share(h)
    closed_kwh = share * elec_kwh
    c = {k: closed_kwh * CLOSED_AVOIDABLE[k] * ALL_IN_KR_PER_KWH for k in LEVELS}
    lines.append(_line("closed_hours_waste", "Waste while closed", c["low"], c["mid"], c["high"], "half measured",
                       f"measured: {share:.0%} of kWh used while closed (weekends, weekdays 22-05); estimate: "
                       f"10/25/40% of that avoidable x {ALL_IN_KR_PER_KWH:.2f} kr/kWh all-in SE4",
                       closed_share=share, closed_kwh=closed_kwh))

    # d) heating
    heat_given = heat_kwh is not None
    heat = float(heat_kwh) if heat_given else HEAT_SHARE_OF_ELEC * elec_kwh
    d = {k: heat * HEAT_SAVING[k] * HEAT_KR_PER_KWH for k in LEVELS}
    lines.append(_line("heating", "Heating setback and pre-heat", d["low"], d["mid"], d["high"], "estimate",
                       f"{heat:,.0f} kWh district heat ({'given' if heat_given else 'assumed 50% of electricity'}) "
                       f"x 10-15% saving (about 5% per degree of setback) x {HEAT_KR_PER_KWH:.2f} kr/kWh",
                       heat_kwh=heat))

    # e) flex
    if real:
        stress_cut = _stress_cut_series(h, after)
    else:
        t = site["template"]
        stress_cut = _stress_cut_days(t["weekday_before"], t["weekday_after"])
    stress_cut = max(0.0, stress_cut)
    v = stress_cut * FLEX_SEK_PER_KW_WINTER * FLEX_SITE_SHARE
    lines.append(_line("flex", "Flex sold on the local market", v, v, v, "estimate",
                       f"{stress_cut:.1f} kW cut in stress hours (06-09, 16-20) x {FLEX_SEK_PER_KW_WINTER} kr/kW per "
                       f"winter, site keeps {FLEX_SITE_SHARE:.0%}", flex_kw=stress_cut))

    # f) audit and advisor
    total_energy = elec_kwh + heat
    obliged = total_energy > AUDIT_THRESHOLD_KWH
    v = AUDIT_KR / AUDIT_YEARS if obliged else 0.0
    lines.append(_line("audit_and_advisor", "Energy audit and advisor replaced", v, v, v, "estimate",
                       f"{AUDIT_KR / 1000:.0f}k kr per audit every {AUDIT_YEARS} years; only above 2.78 GWh/yr "
                       f"(10 TJ); site uses {total_energy / 1e6:.2f} GWh/yr; {RULE_NOTE}",
                       energy_audit_obligation=obliged, energy_audit_rule=RULE_NOTE))

    # totals
    overlap = OVERLAP_SHARE * min(c["mid"], d["mid"])
    totals = {}
    for k in LEVELS:
        s = sum(l[k] for l in lines)
        if k != "low":
            s -= OVERLAP_SHARE * min(c[k], d[k])
        totals[k] = s
    spend = elec_kwh * ALL_IN_KR_PER_KWH + heat * HEAT_KR_PER_KWH + before_bill["total_sek"]
    return {
        "site_ref": site_ref, "site_name": site["name"], "kind": site["kind"], "source": site["source"],
        "tariff_id": tariff_id, "movable": movable,
        "period": [str(h.index.min()), str(h.index.max())],
        "elec_kwh_yr": elec_kwh, "heat_kwh_yr": heat, "total_energy_kwh_yr": total_energy,
        "lines": lines,
        "overlap_removed": {"low": 0.0, "mid": overlap, "high": OVERLAP_SHARE * min(c["high"], d["high"]),
                            "basis": "heating setback and closed-hours ventilation are partly the same action: "
                                     "mid and high subtract 20% of the smaller of the two lines"},
        "totals": totals,
        "our_fee": FEE_SHARE * totals["mid"], "fee_basis": f"{FEE_SHARE:.0%} of the mid total",
        "energy_spend_estimate": spend,
        "spend_basis": f"electricity kWh x {ALL_IN_KR_PER_KWH:.2f} + heat kWh x {HEAT_KR_PER_KWH:.2f} + peak fees today",
        "saving_pct_of_spend": {k: 100 * totals[k] / spend if spend > 0 else 0.0 for k in LEVELS},
        "energy_audit_obligation": obliged, "energy_audit_rule": RULE_NOTE,
    }
