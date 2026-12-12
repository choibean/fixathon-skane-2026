"""Onboarding: "send us your energy bill and your machine information".

Per company, everything lives in data/customer/<slug>/ (gitignored, never committed):
  meter/meter.csv   the grid company's export (any format meter_data.CsvSource reads)
  bill.json         grid company, subscribed kW, contract type, monthly bill (optional)
  bill.pdf          optional, stored only (read by hand in the pilot)
  machines.json     the machine list (with the owner's priority 1-5)
  model.joblib      the forecast model trained on their meter
  results.json      the last analysis

The machine list maps to a site overlay (site_model.Site) + a planning template (the same shape
as Rasmus's templates), so plan.plan_site and approve/dispatch work on it unchanged.

Priority (set by the owner): 1 = production-critical, never touch; 2 = important, move a little;
3 = normal; 4 = flexible; 5 = move / pause first. The optimizer has no per-machine cost weight,
so priority acts through the room each machine gets: the planner can only move a priority-2
machine 30 min, a priority-5 machine anywhere in its window.
"""
from __future__ import annotations

import base64
import json
import re
from datetime import date as Date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2] / "data" / "customer"
TARIFFS = ("kraftringen", "oresundskraft", "eon", "kalmar", "karlshamn", "vaxjo")
TYPES = ("batch", "pause", "store_heat", "store_cold", "store_air", "fixed")
TYPE_LABELS = {"batch": "start-time batch", "pause": "can pause", "store_heat": "store: heat",
               "store_cold": "store: cold", "store_air": "store: air", "fixed": "fixed"}
SHIFT_BY_PRIORITY = {1: 0, 2: 30, 3: 90, 4: 180, 5: 24 * 60}
PAUSE_SLOTS_BY_PRIORITY = {1: 0, 2: 1, 3: 2, 4: 4, 5: 8}
PLAN_DATE = "2026-12-10"          # newest day with SE4 prices in the demo data

EXAMPLE_MACHINES = [
    {"name": "Injection moulder 1", "rated_kw": 40, "type": "batch", "priority": 2, "critical": False,
     "earliest_start": "05:00", "usual_start": "06:00", "latest_finish": "23:00", "run_hours": 14, "max_shift_minutes": 60},
    {"name": "Compressor", "rated_kw": 30, "type": "batch", "priority": 3, "critical": False,
     "earliest_start": "04:30", "usual_start": "05:45", "latest_finish": "23:00", "run_hours": 15, "max_shift_minutes": 90},
    {"name": "Granule dryer", "rated_kw": 15, "type": "store_heat", "priority": 5, "critical": False,
     "earliest_start": "00:00", "usual_start": "07:00", "latest_finish": "23:59", "run_hours": 8, "max_shift_minutes": 600},
    {"name": "Ventilation", "rated_kw": 18, "type": "pause", "priority": 4, "critical": False,
     "earliest_start": "06:00", "usual_start": "06:00", "latest_finish": "22:00", "run_hours": 16, "max_shift_minutes": 30},
    {"name": "Line 3 (customer order)", "rated_kw": 35, "type": "batch", "priority": 1, "critical": True,
     "earliest_start": "06:00", "usual_start": "06:00", "latest_finish": "22:00", "run_hours": 14, "max_shift_minutes": 0},
]
MACHINE_COLUMNS = ["name", "rated_kw", "type", "priority", "critical", "earliest_start", "usual_start",
                   "latest_finish", "run_hours", "max_shift_minutes"]


def slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", name.lower().replace("å", "a").replace("ä", "a").replace("ö", "o")).strip("_")
    if not s:
        raise ValueError("Company name is empty")
    return s[:60]


def folder(slug: str) -> Path:
    if not re.fullmatch(r"[a-z0-9_]{1,60}", slug):
        raise ValueError("Invalid company id")
    return ROOT / slug


def companies() -> list[dict]:
    if not ROOT.is_dir():
        return []
    out = []
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and re.fullmatch(r"[a-z0-9_]{1,60}", p.name)):
        info = _json(d / "company.json") or {"name": d.name}
        res = d / "results.json"
        out.append({"slug": d.name, "name": info.get("name", d.name), "has_meter": (d / "meter" / "meter.csv").is_file(),
                    "has_results": res.is_file(), "analysed_at": res.stat().st_mtime if res.is_file() else 0,
                    "tariff_id": (_json(d / "bill.json") or {}).get("tariff_id") or "kraftringen"})
    return out


def _json(p: Path):
    return json.loads(p.read_text()) if p.is_file() else None


def load_company(slug: str) -> dict:
    f = folder(slug)
    if not f.is_dir():
        raise ValueError(f"Unknown company: {slug}")
    return {"slug": slug, "company": _json(f / "company.json"), "bill": _json(f / "bill.json"),
            "machines": _json(f / "machines.json"), "has_meter": (f / "meter" / "meter.csv").is_file(),
            "has_pdf": (f / "bill.pdf").is_file(), "results": _json(f / "results.json")}


# ------------------------------------------------------------------ saving inputs
def save_inputs(company: str, meter_csv: str | None = None, bill: dict | None = None,
                machines: list[dict] | None = None, bill_pdf_b64: str | None = None) -> dict:
    slug = slugify(company)
    f = folder(slug)
    (f / "meter").mkdir(parents=True, exist_ok=True)
    (f / "company.json").write_text(json.dumps({"name": company}, ensure_ascii=False))
    if meter_csv:
        p = f / "meter" / "meter.csv"
        p.write_text(meter_csv, encoding="utf-8")
        meter_frame(slug)                       # validate now: a clear error beats a silent bad file
    if bill is not None:
        b = clean_bill(bill)
        (f / "bill.json").write_text(json.dumps(b, ensure_ascii=False, indent=1))
    if machines is not None:
        ms = [clean_machine(m) for m in machines if str(m.get("name", "")).strip()]
        (f / "machines.json").write_text(json.dumps(ms, ensure_ascii=False, indent=1))
    if bill_pdf_b64:
        raw = base64.b64decode(bill_pdf_b64.split(",", 1)[-1])
        if not raw.startswith(b"%PDF"):
            raise ValueError("The bill file is not a PDF")
        (f / "bill.pdf").write_bytes(raw)
    return load_company(slug)


def clean_bill(b: dict) -> dict:
    tariff = str(b.get("tariff_id", "kraftringen"))
    if tariff not in TARIFFS:
        raise ValueError(f"Unknown grid company: {tariff}")
    contract = str(b.get("contract", "spot"))
    if contract not in ("spot", "fixed"):
        raise ValueError("Contract must be spot or fixed")
    def num(k):
        v = b.get(k)
        return None if v in (None, "") else float(str(v).replace(",", ".").replace(" ", ""))
    return {"tariff_id": tariff, "subscribed_kw": num("subscribed_kw"), "contract": contract,
            "monthly_bill_sek": num("monthly_bill_sek")}


def _hhmm(v, default: str) -> int:
    s = str(v or default).strip().replace(".", ":")
    m = re.fullmatch(r"(\d{1,2}):?(\d{2})?", s)
    if not m:
        raise ValueError(f"Time must be HH:MM, got {v!r}")
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if not (0 <= h <= 24 and 0 <= mi < 60):
        raise ValueError(f"Time out of range: {v!r}")
    return min(24 * 60 - 1, h * 60 + mi)


def clean_machine(m: dict) -> dict:
    t = str(m.get("type", "batch")).strip().lower()
    t = {v: k for k, v in TYPE_LABELS.items()}.get(t, t)
    if t not in TYPES:
        raise ValueError(f"Unknown machine type {m.get('type')!r} for {m.get('name')!r}")
    pr = int(float(m.get("priority") or 3))
    if not 1 <= pr <= 5:
        raise ValueError("Priority must be 1-5")
    crit = str(m.get("critical", "")).strip().lower() in ("yes", "ja", "true", "1", "y") or m.get("critical") is True or pr == 1
    kw = float(str(m.get("rated_kw", 0)).replace(",", "."))
    if not 0 < kw <= 5000:
        raise ValueError(f"rated_kw must be 0-5000 for {m.get('name')!r}")
    out = {"name": str(m["name"]).strip()[:60], "rated_kw": kw, "type": t, "priority": 1 if crit else pr, "critical": crit,
           "earliest_start": f"{_hhmm(m.get('earliest_start'), '06:00') // 60:02d}:{_hhmm(m.get('earliest_start'), '06:00') % 60:02d}",
           "latest_finish": f"{_hhmm(m.get('latest_finish'), '22:00') // 60:02d}:{_hhmm(m.get('latest_finish'), '22:00') % 60:02d}",
           "run_hours": float(str(m.get("run_hours") or 8).replace(",", ".")),
           "max_shift_minutes": int(float(m.get("max_shift_minutes") or SHIFT_BY_PRIORITY[pr] if pr < 5 else 600))}
    us = m.get("usual_start") or out["earliest_start"]
    out["usual_start"] = f"{_hhmm(us, '06:00') // 60:02d}:{_hhmm(us, '06:00') % 60:02d}"
    return out


# ------------------------------------------------------------------ machines -> site model
def _aid(i: int, name: str) -> str:
    return f"m{i + 1}_" + (re.sub(r"[^a-z0-9]+", "", name.lower())[:12] or "load")


def machines_to_site(machines: list[dict], company: str, tariff_id: str = "kraftringen"):
    """Machine list -> (site_model.SiteModel, template dict). Priority bounds how far each load may move."""
    from .site_model import Site, SiteModel
    ms = [clean_machine(m) for m in machines]
    if not ms:
        raise ValueError("No machines")
    assets, loads, rules, routine = [], {}, [], {}
    for i, m in enumerate(ms):
        aid = _aid(i, m["name"])
        kw, pr = m["rated_kw"], m["priority"]
        e, f = _hhmm(m["earliest_start"], "06:00") // 15, -(-(_hhmm(m["latest_finish"], "22:00") + 1) // 15)
        u = _hhmm(m["usual_start"], "06:00") // 15
        run = max(1, min(96, round(m["run_hours"] * 4)))
        room = min(SHIFT_BY_PRIORITY[pr], m["max_shift_minutes"] if pr < 5 else 24 * 60) // 15
        base = {"id": aid, "name": m["name"], "rated_kw": kw, "startup_kw": kw, "startup_slots": 1, "duty_cycle": 1.0,
                "has_submeter": False, "shiftable": None, "storable": None, "interruptible": None, "fixed": None,
                "category": "production" if m["type"] == "batch" else "utility"}
        control = "timer"
        if m["type"] == "batch" and not m["critical"]:
            lo = max(e, u - room)
            hi = max(lo, min(f - run, u + room))
            base.update(flex_class="shiftable", shiftable={
                "earliest_start_slot": lo, "latest_start_slot": hi, "run_slots": run,
                "must_finish_by_slot": min(96, max(f, hi + run)), "timer_capable": True, "baseline_start_slot": u})
            routine[aid] = m["usual_start"]
        elif m["type"].startswith("store") and not m["critical"]:
            energy = kw * m["run_hours"]
            base.update(flex_class="storable", storable={
                "unit": "kWh", "capacity_kwh": energy, "state_min": 0.0, "state_max": energy, "state_init": 0.0,
                "state_target_end": energy, "charge_rate_per_slot": kw / 4, "loss_rate_per_slot": 0.0,
                "ambient_sensitivity": 0.0, "allowed_slots": (e, max(e, min(95, f - 1))),
                "charge_direction": {"store_heat": "heating", "store_cold": "cooling"}.get(m["type"], "energy"),
                "daily_energy_kwh": energy, "ambient_reference": 20})
            routine[aid] = m["usual_start"]
            control = "bms"
        elif m["type"] == "pause" and not m["critical"]:
            base.update(flex_class="interruptible", interruptible={
                "active_window": (e, min(96, f)), "curtailed_kw": kw * 0.5,
                "max_pause_slots": PAUSE_SLOTS_BY_PRIORITY[pr], "min_uptime_slots": 4, "max_curtailments_per_day": 3})
            control = "bms"
            rules.append({"kind": "max_pause_minutes", "asset_id": aid, "minutes": PAUSE_SLOTS_BY_PRIORITY[pr] * 15 or 15,
                          "text": f"{m['name']} pauses at most {PAUSE_SLOTS_BY_PRIORITY[pr] * 15} min (priority {pr})"})
        else:   # fixed, or critical: runs exactly as today
            win = (u, min(96, u + run)) if m["type"] == "batch" else (e, min(96, f))
            base.update(flex_class="fixed", fixed={"active_window": win, "idle_kw": 0.0})
            control = "manual"
        assets.append(base)
        loads[aid] = {"critical": m["critical"], "control": control, "group": "process", "note": f"priority {pr}"}
        if m["critical"] and m["type"] != "fixed":
            pass
    tmpl = {"id": f"customer_{slugify(company)}", "name": company, "assets": assets, "precedence": [],
            "default_submeters": 0, "default_subscribed_kw": round(sum(a["rated_kw"] for a in assets)),
            "baseline_start_slot": 24}
    max_shift = max([m["max_shift_minutes"] for m in ms if not m["critical"]] or [60])
    site = Site.model_validate({"id": f"customer_{slugify(company)}", "name": company, "template_id": tmpl["id"],
                                "tariff_id": tariff_id, "loads": loads, "rules": rules, "routine": routine,
                                "approval": {"max_shift_minutes": min(24 * 60, max(15, max_shift)), "contact": "Operator (SMS)"}})
    return SiteModel(site, tmpl), tmpl


def priority_summary(machines: list[dict]) -> list[dict]:
    ms = [clean_machine(m) for m in machines]
    names = {1: "production-critical (never touch)", 2: "important (move a little)", 3: "normal", 4: "flexible", 5: "move / pause first"}
    out = []
    for p in range(1, 6):
        g = [m for m in ms if m["priority"] == p]
        if not g:
            continue
        free = 0.0 if p == 1 else sum(m["rated_kw"] * (0.5 if m["type"] == "pause" else 1.0) for m in g)
        out.append({"priority": p, "label": names[p], "machines": [m["name"] for m in g],
                    "kw": round(sum(m["rated_kw"] for m in g), 1), "can_free_kw": round(free, 1)})
    return out


def plan_tasks(machines: list[dict], company: str, tariff_id: str, date: str = PLAN_DATE) -> dict:
    """Tomorrow's plan for the machine list: tasks, loads by machine (routine vs plan), checks."""
    from .approve import plan_and_approve
    from .dispatch import actions_for
    from .plan import summary
    sm, tmpl = machines_to_site(machines, company, tariff_id)
    r = plan_and_approve(sm, date, tariff_id=tariff_id)
    acts = actions_for(sm, r) if r["approval"]["status"] == "auto_approved" else []
    prio = {a["id"]: int(sm.site.loads[a["id"]].note.split()[-1]) for a in tmpl["assets"]}
    for a in acts:
        a["priority"] = prio.get(a["asset_id"], 3)
    hourly = lambda c: [round(float(np.mean(c[4 * h:4 * h + 4])), 2) for h in range(24)]
    stack = {"names": {a["id"]: a["name"] for a in tmpl["assets"]}, "priority": prio,
             "routine": {k: hourly(v) for k, v in r["routine"]["asset_curves"].items() if k in prio},
             "plan": {k: hourly(v) for k, v in r["plan"]["asset_curves"].items() if k in prio}}
    moved = sorted({a["asset_id"] for a in acts if a.get("mode") == "control"}, key=lambda k: -prio.get(k, 3))
    return {"date": date, "status": r["approval"]["status"], "summary": summary(r), "actions": acts,
            "checks": r["approval"]["checks"], "note": r["approval"].get("note"), "stack": stack,
            "moved_first": [{"name": stack["names"][k], "priority": prio[k]} for k in moved],
            "untouched": [stack["names"][k] for k in sm.untouchable()]}


# ------------------------------------------------------------------ analysis
def meter_frame(slug: str) -> pd.DataFrame:
    from .meter_data import CsvSource
    src = CsvSource(folder=folder(slug) / "meter", name=f"onboard:{slug}")
    sites = src.sites()
    if not sites:
        raise ValueError("No meter rows found in the file")
    df = src.load(sites[0])
    if len(df) < 24 * 14:
        raise ValueError(f"Need at least 14 days of meter data, got {len(df) / 24:.0f}")
    return df


def analyse(slug: str, backtest_months: int = 6) -> dict:
    from . import predict
    from .annual_billing import bill_site
    f = folder(slug)
    info = load_company(slug)
    bill = info["bill"] or clean_bill({})
    tariff = bill["tariff_id"]
    df = meter_frame(slug)
    hourly = df["kw"]
    out: dict = {"company": (info["company"] or {}).get("name", slug), "tariff_id": tariff, "bill": bill,
                 "meter": {"from": str(df.index.min()), "to": str(df.index.max()), "days": int(len(df) / 24),
                           "peak_kw": round(float(hourly.max()), 1), "kwh": round(float(hourly.sum()))},
                 "labels": {"meter": "your meter data", "estimate": "estimate"}}
    errors = {}
    target = (df.index.max() + timedelta(days=1)).date()
    try:
        fc = predict.forecast_tomorrow(df, target, model="gbm", country="SE")
        out["forecast"] = fc
    except Exception as exc:
        errors["forecast"] = str(exc)
    try:
        model = predict.GBMModel()
        try:
            import joblib
            joblib.dump(model, f / "model.joblib")
        except Exception:
            pass
    except Exception:
        pass
    try:
        year, extrapolated = _year_series(hourly)
        b = bill_site(year, tariffs=(tariff,))
        b["extrapolated_from_days"] = int(len(hourly) / 24) if extrapolated else None
        out["annual_bill"] = b
    except Exception as exc:
        errors["annual_bill"] = str(exc)
    try:
        from .value import value_stack
        out["value"] = value_stack(f"onboard:{slug}", tariff_id=tariff, hourly=hourly)
    except Exception as exc:
        errors["value"] = str(exc)
    try:
        bt = predict.backtest_site(df, "SE", months=backtest_months, min_train_days=30)
        out["backtest"] = _bt_summary(bt)
    except Exception as exc:
        errors["backtest"] = str(exc)
    if info["machines"]:
        try:
            out["plan"] = plan_tasks(info["machines"], out["company"], tariff)
            out["priorities"] = priority_summary(info["machines"])
        except Exception as exc:
            errors["plan"] = str(exc)
    else:
        out["plan_note"] = "Add your machines to get the task list."
    out["meter_profile"] = [round(float(x), 2) for x in hourly.groupby(hourly.index.hour).mean().reindex(range(24)).fillna(0)]
    out["errors"] = errors
    from .service import _clean
    out = _clean(out)
    (f / "results.json").write_text(json.dumps(out, ensure_ascii=False))
    return out


def _year_series(hourly: pd.Series) -> tuple[pd.Series, bool]:
    """A year of hourly kW. Less than a year: repeat the last 8 weeks (weekday-aligned) over the
    missing months, labelled extrapolated (estimate)."""
    h = hourly.asfreq("h").interpolate(limit=6).fillna(hourly.median())
    if len(h) >= 365 * 24 - 48:
        return h, False
    end = h.index.max()
    idx = pd.date_range(end - pd.Timedelta(hours=365 * 24 - 1), end, freq="h")
    block = h.iloc[-min(len(h), 8 * 7 * 24):]
    period = len(block) - len(block) % (7 * 24) or len(block)
    block = block.iloc[-period:]
    vals = np.resize(block.values, len(idx) - len(h))
    filled = pd.Series(np.concatenate([vals, h.values]), index=idx)
    return filled, True


def _bt_summary(bt: dict) -> dict:
    """Headline of predict.backtest_site: caught X of Y monthly peaks (AI vs naive) at P >= 0.1."""
    def pick(model):
        m = (bt.get("models") or {}).get(model) or bt.get(model) or {}
        th = m.get("thresholds", {}).get("0.1") or m.get("thresholds", {}).get(0.1) or m
        return {"caught": th.get("caught"), "months": th.get("months", bt.get("months")),
                "alarm_days_per_month": th.get("alarm_days_per_month"), "mape": m.get("mape")}
    return {"gbm": pick("gbm"), "naive": pick("naive"), "raw_keys": sorted(bt)[:20]}


def record_csv(slug: str) -> str:
    from .record import energy_record, to_csv
    info = load_company(slug)
    tariff = (info["bill"] or {}).get("tariff_id", "kraftringen")
    return to_csv(energy_record(f"onboard:{slug}", tariff_id=tariff, hourly=meter_frame(slug)["kw"]))


def meter_template_csv() -> str:
    start = pd.Timestamp("2026-01-01 00:00")
    rows = ["Tid;Anläggning;Förbrukning (kWh)"]
    for i in range(8):
        t = start + pd.Timedelta(minutes=15 * i)
        rows.append(f"{t:%Y-%m-%d %H:%M};735999100000000000;{12.5 + i * 0.3:.2f}".replace(".", ",", 1) if False else
                    f"{t:%Y-%m-%d %H:%M};735999100000000000;{str(round(12.5 + i * 0.3, 2)).replace('.', ',')}")
    return "\n".join(rows) + "\n"


def machines_template_csv() -> str:
    lines = [";".join(MACHINE_COLUMNS)]
    for m in EXAMPLE_MACHINES:
        lines.append(";".join(TYPE_LABELS[m[c]] if c == "type" else ("yes" if m[c] else "no") if c == "critical" else str(m[c])
                              for c in MACHINE_COLUMNS))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ the uploaded company as a plan-tab site
def _scale_assets(assets: list[dict], k: float) -> None:
    """Scale machines by k (kW, kWh) so the list fits inside the real meter curve."""
    for a in assets:
        for f in ("rated_kw", "startup_kw"):
            a[f] = a[f] * k
        for blk, fields in (("storable", ("capacity_kwh", "state_max", "state_target_end", "charge_rate_per_slot", "daily_energy_kwh")),
                            ("interruptible", ("curtailed_kw",)), ("fixed", ("idle_kw",))):
            if a.get(blk):
                for f in fields:
                    a[blk][f] = a[blk][f] * k


def today_from_meter(slug: str) -> str:
    """'Today' for the plan: the latest complete winter weekday in the upload (else the latest weekday)."""
    h = meter_frame(slug)["kw"]
    days = h.groupby(h.index.date).agg(["count", "max"])
    idx = pd.to_datetime(days.index)
    ok = days[(days["count"] == 24) & (idx.dayofweek < 5) & (days["max"] > 0)]
    if ok.empty:
        raise ValueError("No complete weekday in the meter data")
    winter = ok[pd.to_datetime(ok.index).month.isin((11, 12, 1, 2))]
    return str((winter if len(winter) else ok).index[-1])


_SITE_CACHE: dict = {}


def company_site(slug: str):
    """SiteModel for an uploaded company: its machines fitted inside its real meter day, the rest of the
    meter as 'Other loads' (must-run), tariff from its bill, weather for Malmö."""
    import numpy as np
    from .plan import _hourly, real_meter_day, todays_routine   # noqa: F401
    from .site_model import Site, SiteModel
    f = folder(slug)
    stamp = tuple((f / n).stat().st_mtime if (f / n).exists() else 0 for n in ("machines.json", "bill.json", "meter/meter.csv"))
    if _SITE_CACHE.get(slug, (None,))[0] == stamp:
        return _SITE_CACHE[slug][1]
    c = load_company(slug)
    if not c["has_meter"]:
        raise ValueError("Upload a meter export in Get started first")
    if not c["machines"]:
        raise ValueError("Add your machine list in Get started first")
    name = (c["company"] or {}).get("name", slug)
    tariff = ((c["bill"] or {}).get("tariff_id")) or "kraftringen"
    day = today_from_meter(slug)
    real = real_meter_day("onboard", slug, day)
    sm0, tmpl = machines_to_site(c["machines"], name, tariff)
    peak = float(real.max())
    tmpl["assets"].append({"id": "other", "name": "Other loads (from the meter)", "category": "building",
                           "flex_class": "interruptible", "rated_kw": peak, "startup_kw": peak, "startup_slots": 1,
                           "duty_cycle": 1.0, "has_submeter": False, "shiftable": None, "storable": None, "fixed": None,
                           "interruptible": {"active_window": (0, 96), "curtailed_kw": peak, "max_pause_slots": 1,
                                             "min_uptime_slots": 4, "max_curtailments_per_day": 0}})
    tmpl["id"] = tmpl["id"][:60]
    loads = dict(sm0.site.loads)
    data = sm0.site.model_dump()
    data["loads"] = {k: v.model_dump() if hasattr(v, "model_dump") else v for k, v in loads.items()}
    data["loads"]["other"] = {"critical": True, "control": "manual", "group": "other", "note": "The rest of the real meter: never moved"}
    data.update(id=f"onboard:{slug}", location="malmo",
                meter={"source": "onboard", "site": slug, "day": day,
                       "label": f"your uploaded meter ({day} is 'today'); machine list fitted inside it, the rest is 'Other loads'"})
    scaled = 1.0
    for _ in range(8):
        sm = SiteModel(Site.model_validate(data), tmpl)
        curves = todays_routine(sm)["asset_curves"]
        machines = np.sum([np.asarray(v) for k, v in curves.items() if k != "other"], axis=0)
        over = machines - real
        if over.max() <= 0.5:
            break
        k = min(0.98, 0.95 * float(np.min(np.where(machines > 0, real / np.maximum(machines, 1e-9), np.inf))))
        _scale_assets([a for a in tmpl["assets"] if a["id"] != "other"], k)
        scaled *= k
    if scaled < 0.999:
        data["meter"]["label"] += f"; machine kW scaled to {scaled:.0%} to fit the meter"
        sm = SiteModel(Site.model_validate(data), tmpl)
    _SITE_CACHE[slug] = (stamp, sm)
    return sm
