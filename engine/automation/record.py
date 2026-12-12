"""The energy record: a compliance export per site and year.

    energy_record(site_ref, year=None) -> dict
    to_csv(record) -> str

kWh and peak kW per month, the share of kWh used while closed, load groups, the top measures
with kr/yr (from ``value.value_stack``) and whether the site is above 10 TJ a year.
"""
from __future__ import annotations

import csv
import io

import numpy as np

from . import value

NOTE = ("Supports the energy audit and the action plan under the proposed Swedish rule "
        "(prop. 2026/27:20, not yet passed). A certified auditor signs the audit.")


def _load_groups(site: dict) -> list[dict]:
    h = site["hourly"]
    total = float(h.sum())
    if site["kind"] != "template":
        return [{"group": "whole site", "kwh": total, "share": 1.0, "basis": "one main meter"}]
    t = site["template"]
    days = h.index.normalize().unique()
    n_weekend = int(np.sum(days.day_of_week >= 5))
    n_weekday = len(days) - n_weekend
    by_class: dict[str, float] = {}
    for a in t["assets"]:
        aid = a["id"]
        kwh_day = float(np.sum(t["routine"][aid]))
        kwh = kwh_day * n_weekday + (kwh_day * n_weekend if aid in t["weekend_ids"] else 0.0)
        by_class[a["flex_class"]] = by_class.get(a["flex_class"], 0.0) + kwh
    return [{"group": k, "kwh": v, "share": v / total if total else 0.0, "basis": "by asset flex class"}
            for k, v in sorted(by_class.items(), key=lambda kv: -kv[1])]


def energy_record(site_ref: str, year: int | None = None, tariff_id: str = "kraftringen",
                  stack: dict | None = None, hourly=None) -> dict:
    """``hourly`` (kW series) overrides the meter loader (tests, uploaded data)."""
    if hourly is not None:
        from . import annual_billing
        h = hourly.dropna()
        h = h[h.index.year == year] if year else annual_billing.last_full_year(h)
        site = {"kind": "real", "name": site_ref, "hourly": h, "template": None, "source": "given hourly series"}
    else:
        site = value.load_site_year(site_ref, year, tariff_id=tariff_id if value.is_template(site_ref) else None)
        h = site["hourly"]
    stack = stack or value.value_stack(site_ref, tariff_id, hourly=hourly)
    monthly = h.groupby(h.index.to_period("M"))
    months = [{"month": str(p), "kwh": float(g.sum()), "peak_kw": float(g.max()),
               "peak_at": str(g.idxmax()), "closed_share": value.closed_share(g)} for p, g in monthly]
    measures = sorted(({"measure": l["label"], "key": l["key"], "kr_yr_mid": l["mid"], "kr_yr_low": l["low"],
                        "kr_yr_high": l["high"], "tag": l["tag"], "basis": l["basis"]}
                       for l in stack["lines"] if l["mid"] > 0 or l["key"].startswith("subscription")),
                      key=lambda m: -m["kr_yr_mid"])
    return {
        "site": site_ref, "site_name": site["name"], "source": site["source"],
        "period": [str(h.index.min()), str(h.index.max())],
        "months": months,
        "elec_kwh_yr": float(h.sum()), "heat_kwh_yr": stack["heat_kwh_yr"],
        "total_energy_kwh_yr": stack["total_energy_kwh_yr"],
        "total_energy_tj_yr": stack["total_energy_kwh_yr"] * 3.6e6 / 1e12,
        "peak_kw_yr": float(h.max()),
        "closed_share": value.closed_share(h),
        "closed_hours": "weekends and weekdays 22-05",
        "load_groups": _load_groups(site),
        "top_measures": measures,
        "totals_kr_yr": stack["totals"], "tariff_id": stack["tariff_id"],
        "above_10_tj": stack["energy_audit_obligation"],
        "energy_audit_rule": value.RULE_NOTE,
        "note": NOTE,
    }


def to_csv(record: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["section", "item", "value", "unit", "note"])
    w.writerow(["site", record["site"], record["site_name"], "", record["source"]])
    w.writerow(["site", "period", f"{record['period'][0]} to {record['period'][1]}", "", ""])
    for m in record["months"]:
        w.writerow(["month", m["month"], round(m["kwh"], 1), "kWh", ""])
        w.writerow(["month_peak", m["month"], round(m["peak_kw"], 1), "kW", m["peak_at"]])
    w.writerow(["year", "electricity", round(record["elec_kwh_yr"]), "kWh", "metered" if "real" in record["source"] else "synthetic"])
    w.writerow(["year", "district heat", round(record["heat_kwh_yr"]), "kWh", "estimate unless given"])
    w.writerow(["year", "total energy", round(record["total_energy_tj_yr"], 2), "TJ", ""])
    w.writerow(["year", "peak", round(record["peak_kw_yr"], 1), "kW", ""])
    w.writerow(["year", "share of kWh while closed", round(record["closed_share"], 4), "share", record["closed_hours"]])
    for g in record["load_groups"]:
        w.writerow(["load_group", g["group"], round(g["kwh"]), "kWh", g["basis"]])
    for m in record["top_measures"]:
        w.writerow(["measure", m["measure"], round(m["kr_yr_mid"]), "kr/yr", f"{m['tag']}: {m['basis']}"])
    w.writerow(["compliance", "above 10 TJ", str(record["above_10_tj"]).lower(), "", record["energy_audit_rule"]])
    w.writerow(["compliance", "note", "", "", record["note"]])
    return buf.getvalue()
