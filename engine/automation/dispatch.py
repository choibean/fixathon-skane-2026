"""Carry out the approved plan (simulated): turn it into control actions per load and log them.

One action per change of mode, written through an adapter chosen by the load's control
type. For the fixathon every write goes to ``SimulatedAdapter`` (logged, nothing sent).
Loads with ``manual`` control get an advice line for a person instead of a write.
Critical / never-touch loads never get an action.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .site_model import SiteModel

PROTOCOL = {"bms": "BACnet/IP (building management)", "cold_store_controller": "Modbus TCP (refrigeration controller)",
            "timer": "Modbus relay / smart timer", "abb_drive": "ABB drive (Modbus TCP / fieldbus)", "manual": "operator"}


def hhmm(slot: int) -> str:
    return f"{slot // 4:02d}:{slot % 4 * 15:02d}"


class Adapter:
    name = "abstract"

    def write(self, action: dict) -> dict:
        raise NotImplementedError


@dataclass
class SimulatedAdapter(Adapter):
    """Logs every write instead of sending it. The fixathon prototype runs on this."""
    name: str = "simulated"
    log: list = field(default_factory=list)

    def write(self, action: dict) -> dict:
        entry = {**action, "adapter": self.name, "status": "logged (simulated)"}
        self.log.append(entry)
        return entry


class _Roadmap(Adapter):
    def write(self, action: dict) -> dict:
        raise NotImplementedError(f"{self.name} adapter is on the roadmap; use SimulatedAdapter")


class ModbusAdapter(_Roadmap): name = "modbus_tcp"
class BacnetAdapter(_Roadmap): name = "bacnet_ip"
class OpcUaAdapter(_Roadmap): name = "opc_ua"
class AbbDriveAdapter(_Roadmap): name = "abb_drive"


def _runs(mode):
    q, out = 0, []
    while q < len(mode):
        e = q
        while e < len(mode) and mode[e] == mode[q]:
            e += 1
        out.append([q, e, int(mode[q])])
        q = e
    return out


def _segments(diff: np.ndarray, tol: float, min_slots: int = 1):
    """Runs of mode: +1 plan above routine, -1 below, 0 same. Runs shorter than ``min_slots``
    join the neighbouring run, so a controller gets a few setpoint changes, not one per quarter."""
    mode = np.where(diff > tol, 1, np.where(diff < -tol, -1, 0))
    for _ in range(len(mode)):
        runs = _runs(mode)
        short = [i for i, (lo, hi, m) in enumerate(runs) if hi - lo < min_slots and len(runs) > 1]
        if not short:
            break
        i = short[0]
        lo, hi, _m = runs[i]
        mode[lo:hi] = runs[i - 1][2] if i > 0 else runs[i + 1][2]
    return [tuple(r) for r in _runs(mode)]


def actions_for(sm: SiteModel, result: dict) -> list[dict]:
    template, routine, plan = result["template"], result["routine"], result["plan"]
    states = plan.get("states", {})
    untouch = sm.untouchable()
    out = []

    def add(slot, aid, action, text, value=None, unit=None):
        load = sm.site.loads[aid]
        advice = load.control == "manual"
        out.append({"slot": int(slot), "time": hhmm(int(slot)), "asset_id": aid, "name": sm.assets[aid]["name"],
                    "control": load.control, "via": PROTOCOL[load.control], "mode": "advice" if advice else "control",
                    "action": action, "value": value, "unit": unit,
                    "text": ("Advice to operator: " + text) if advice else text})

    for a in template["assets"]:
        aid, cls = a["id"], a["flex_class"]
        if aid in untouch:
            continue
        r = np.asarray(routine["asset_curves"][aid], float)
        p = np.asarray(plan["asset_curves"][aid], float)
        if np.abs(r - p).max() < 0.1:
            continue
        name = a["name"]
        if cls == "shiftable":
            s, s0 = plan["starts"][aid], routine["starts"][aid]
            add(s, aid, "start", f"{name}: start at {hhmm(s)} (today {hhmm(s0)})", hhmm(s))
        elif cls == "interruptible":
            c = a["interruptible"]
            for lo, hi, mode in _segments(p - r, 0.1):
                if mode < 0:
                    pct = round(100 * c["curtailed_kw"] / a["rated_kw"])
                    add(lo, aid, "reduce", f"{name}: {'VSD' if sm.site.loads[aid].control in ('bms', 'abb_drive') else 'output'} "
                        f"{pct}% for {(hi - lo) * 15} min", pct, "%")
                    add(hi, aid, "resume", f"{name}: back to 100%", 100, "%")
        elif cls == "storable":
            st = a["storable"]
            unit = st["unit"]
            if unit == "°C" and aid in states:
                # Setpoint schedule from the planned temperature: one value per 2-hour block,
                # written only when it changes by >= 0.3 °C.
                last_level = None
                for lo in range(0, 96, 8):
                    hi = lo + 8
                    level = float(states[aid][hi])
                    if last_level is not None and abs(level - last_level) < 0.3:
                        continue
                    more = p[lo:hi].sum() - r[lo:hi].sum()
                    verb = ("pre-cool" if st["charge_direction"] == "cooling" else "pre-heat") if more > 1 \
                        else "coast" if more < -1 else "hold"
                    if last_level is None and verb == "hold":
                        continue
                    last_level = level
                    add(lo, aid, "setpoint", f"{name}: setpoint {level:.1f} °C ({verb})", round(level, 1), "°C")
                continue
            last = None
            for lo, hi, mode in _segments(p - r, 0.25, min_slots=4):
                if mode == 0 and last is None:
                    continue
                last = mode
                kw = float(np.mean(p[lo:hi]))
                if kw < 0.5:
                    add(lo, aid, "off", f"{name}: off until {hhmm(hi % 96)} (moved out of the peak)", 0, "kW")
                else:
                    add(lo, aid, "on", f"{name}: on at {kw:.0f} kW until {hhmm(hi % 96)}", round(kw, 1), "kW")
    out.sort(key=lambda x: (x["slot"], x["name"]))
    return out


def dispatch(sm: SiteModel, result: dict, adapter: Adapter | None = None) -> dict:
    """Write the approved plan through the adapter. Nothing is written unless approved."""
    status = result.get("approval", {}).get("status")
    if status not in ("auto_approved", "approved_by_owner"):
        return {"written": [], "advice": [], "skipped": f"plan not approved ({status})", "adapter": None}
    adapter = adapter or SimulatedAdapter()
    acts = actions_for(sm, result)
    written = [adapter.write(a) for a in acts if a["mode"] == "control"]
    advice = [a for a in acts if a["mode"] == "advice"]
    return {"written": written, "advice": advice, "adapter": adapter.name,
            "untouched": sorted(sm.untouchable()), "n_writes": len(written)}
