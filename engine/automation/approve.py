"""Approve tonight's plan automatically against the owner's rules (set once, at setup).

The engine never asks in the daily flow. Any change that would break a rule or go beyond the
owner's limits (e.g. a start moved further than allowed) is dropped: that load is held at
today's routine, the site is re-planned, and the plan is **auto-approved** with an FYI line
("owner notified in the monthly report"). If no rule-abiding plan can be found the status is
**blocked** and nothing is written. Anyone on site can still override a load ("keep as today").
"""
from __future__ import annotations

import numpy as np

from .plan import _hourly, plan_site, summary
from .site_model import SiteModel, slot_of


def _check(ok: bool, kind: str, asset_id: str | None, text: str, hard: bool = True) -> dict:
    return {"ok": bool(ok), "kind": kind, "asset_id": asset_id, "text": text, "hard": hard}


def check_plan(sm: SiteModel, result: dict, target_kw: float | None = None) -> list[dict]:
    routine, plan = result["routine"], result["plan"]
    states = plan.get("states", {})
    held = set(result.get("pinned", []))
    checks = []
    for aid in sorted(sm.untouchable()):
        same = np.allclose(routine["asset_curves"][aid], plan["asset_curves"][aid], atol=1e-6)
        why = "critical" if sm.site.loads[aid].critical else "never touch"
        checks.append(_check(same, "untouched", aid, f"{sm.assets[aid]['name']} ({why}) runs exactly as today"))
    for r in sm.site.rules:
        a = sm.assets[r.asset_id]
        if r.kind == "state_band" and r.asset_id in states and r.asset_id not in held:
            x = np.asarray(states[r.asset_id])
            checks.append(_check(x.min() >= r.min - 1e-6 and x.max() <= r.max + 1e-6, "state_band", r.asset_id,
                                 r.text or f"{a['name']} stays {r.min}–{r.max} {r.unit} "
                                 f"(plan {x.min():.1f}–{x.max():.1f})"))
        elif r.kind == "ready_by" and r.asset_id in states and r.asset_id not in held:
            level = float(states[r.asset_id][slot_of(r.time)])
            checks.append(_check(level >= r.min_state - 1e-6, "ready_by", r.asset_id,
                                 f"{r.text or a['name']} (plan: {level:.1f} at {r.time})"))
        elif r.kind == "max_pause_minutes":
            c = a["interruptible"]
            lo, hi = c["active_window"]
            paused = np.asarray(plan["asset_curves"][r.asset_id][lo:hi]) < a["rated_kw"] - 1e-6
            longest, run = 0, 0
            for p in paused:
                run = run + 1 if p else 0
                longest = max(longest, run)
            checks.append(_check(longest * 15 <= r.minutes, "max_pause", r.asset_id,
                                 f"{r.text or a['name']} (longest pause {longest * 15} min)"))
    limit = sm.site.approval.max_shift_minutes
    for aid, s in plan["starts"].items():
        moved = abs(s - routine["starts"].get(aid, s)) * 15
        if moved:
            checks.append(_check(moved <= limit, "shift", aid,
                                 f"{sm.assets[aid]['name']} start moved {moved} min (owner limit {limit} min)", hard=False))
    s = summary(result)
    target = s["routine_peak_kw"] if target_kw is None else float(target_kw)
    checks.append(_check(s["plan_peak_kw"] <= target + 0.5, "peak", None,
                         f"Plan peak {s['plan_peak_kw']:.0f} kW ≤ target {target:.0f} kW"))
    return checks


def decide(sm: SiteModel, result: dict, target_kw: float | None = None) -> dict:
    checks = check_plan(sm, result, target_kw)
    hard = [c for c in checks if not c["ok"] and c["hard"]]
    soft = [c for c in checks if not c["ok"] and not c["hard"]]
    if hard:
        status, question = "blocked", None
    elif soft:
        s = summary(result)
        items = "; ".join(c["text"] for c in soft)
        status = "needs_owner"
        question = (f"Tomorrow's plan cuts the peak {s['peak_cut_kw']:.0f} kW ({s['routine_peak_kw']:.0f} → "
                    f"{s['plan_peak_kw']:.0f} kW) but goes beyond your rules: {items}. "
                    f"Reply YES to allow it once, NO to keep those loads as today.")
    else:
        status, question = "auto_approved", None
    return {"status": status, "question": question, "to": sm.site.approval.contact if question else None,
            "checks": checks, "failed": [c for c in checks if not c["ok"]]}


def plan_and_approve(sm: SiteModel, date: str, overrides: dict | None = None, max_rounds: int = 4,
                     **plan_kw) -> dict:
    """Plan → check → drop rule-breaking changes (hold those loads) → re-plan, until approved.

    ``overrides``: {asset_id: "hold"} from anyone on site ("keep ventilation as normal").
    Status is ``auto_approved`` or ``blocked``.
    """
    plan_kw.pop("owner_answer", None)
    held = {aid for aid, action in (overrides or {}).items() if action == "hold"}
    unknown = held - set(sm.assets)
    if unknown:
        raise ValueError(f"Unknown load in override: {sorted(unknown)}")
    dropped, history = [], []
    for _ in range(max_rounds):
        result = plan_site(sm, date, extra_pins=held, **plan_kw)
        approval = decide(sm, result)
        history.append({"status": approval["status"], "held": sorted(held), "peak": summary(result)})
        if approval["status"] == "auto_approved":
            break
        offending = {c["asset_id"] for c in approval["failed"] if c["asset_id"]} - held
        if not offending:
            break
        dropped += [c["text"] for c in approval["failed"] if c["asset_id"] in offending]
        held |= offending
    status = "auto_approved" if approval["status"] == "auto_approved" else "blocked"
    note = None
    if dropped and status == "auto_approved":
        n = len(dropped)
        note = (f"Auto-approved: {n} change{'s' if n > 1 else ''} dropped ({'; '.join(dropped)}); "
                "those loads run as today. Owner notified in the monthly report.")
    result["approval"] = {**approval, "status": status, "question": None, "to": None, "note": note,
                          "dropped": dropped, "rounds": history, "held": sorted(held),
                          "held_by_override": sorted(held)}
    return result
