"""Constrained synthetic NILM reconstruction with optional locked submeters.

This infers a plausible allocation, not necessarily the actual asset loads. Aggregate
meter fit alone cannot validate identification of individual machines.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix


def disaggregate(template: dict, meter_kw, known_curves: dict | None = None) -> dict:
    known_curves = known_curves or {}
    meter = np.asarray(meter_kw, dtype=float)
    if meter.shape != (96,) or not np.isfinite(meter).all() or (meter < 0).any():
        raise ValueError("meter_kw must contain 96 finite, non-negative values")
    assets = template["assets"]
    ids = {a["id"] for a in assets}
    if set(known_curves) - ids:
        raise ValueError("unknown submeter asset")
    known = {}
    for key, values in known_curves.items():
        arr = np.asarray(values, dtype=float)
        if arr.shape != (96,) or not np.isfinite(arr).all() or (arr < 0).any():
            raise ValueError("submeter curves must contain 96 finite, non-negative values")
        known[key] = arr
    residual_target = meter - sum(known.values(), np.zeros(96))

    costs, lower, upper, integrality, rows = [], [], [], [], []
    def var(lo=0., hi=np.inf, cost=0., integer=0):
        index = len(costs); costs.append(cost); lower.append(lo); upper.append(hi); integrality.append(integer)
        return index
    def row(coeff, lo, hi):
        rows.append((coeff, lo, hi))
    expr = [dict() for _ in range(96)]
    curves = {}; starts = {}
    for asset in assets:
        aid = asset["id"]
        if aid in known:
            continue
        rated = float(asset["rated_kw"])
        kind = asset["flex_class"]
        if kind == "shiftable":
            spec = asset["shiftable"]
            run = int(spec["run_slots"])
            earliest, latest = int(spec["earliest_start_slot"]), int(spec["latest_start_slot"])
            latest = min(latest, int(spec.get("must_finish_by_slot", 96)) - run, 96 - run)
            choices = {}
            for start in range(earliest, latest + 1):
                index = var(hi=1, integer=1); choices[start] = index
                for q in range(start, start + run):
                    value = float(asset.get("startup_kw", rated)) if q - start < int(asset.get("startup_slots", 0)) else rated * float(asset.get("duty_cycle", 1))
                    expr[q][index] = value
            if not choices:
                raise ValueError(f"no plausible starts for {aid}")
            row({i: 1 for i in choices.values()}, 1, 1)
            starts[aid] = choices
        else:
            if kind == "storable":
                spec = asset["storable"]; start, end = spec.get("allowed_slots", [0, 95]); end += 1
            else:
                spec = asset.get(kind) or {}; start, end = spec.get("active_window", [0, 96])
            vars_ = []
            for q in range(96):
                if kind == "fixed":
                    value = rated if start <= q < end else float(spec.get("idle_kw", 0))
                    index = var(lo=value, hi=value)
                elif kind == "interruptible":
                    active = start <= q < end
                    index = var(lo=float(spec.get("curtailed_kw", 0)) if active else 0, hi=rated if active else 0)
                else:
                    index = var(hi=rated if start <= q < end else 0)
                vars_.append(index); expr[q][index] = 1.
                if q:
                    delta = var(cost=.015)
                    row({delta: 1, index: -1, vars_[q-1]: 1}, 0, np.inf)
                    row({delta: 1, index: 1, vars_[q-1]: -1}, 0, np.inf)
            curves[aid] = vars_
            expected = spec.get("daily_energy_kwh")
            if expected is not None:
                plus, minus = var(cost=.1), var(cost=.1)
                coeff = {index: .25 for index in vars_}; coeff[plus] = 1; coeff[minus] = -1
                row(coeff, float(expected), float(expected))
    for q in range(96):
        plus, minus = var(cost=1), var(cost=1)
        coeff = dict(expr[q]); coeff[plus] = 1; coeff[minus] = -1
        row(coeff, residual_target[q], residual_target[q])
    matrix = lil_matrix((len(rows), len(costs)), dtype=float)
    for j, (coeff, _, _) in enumerate(rows):
        for i, value in coeff.items(): matrix[j, i] = value
    result = milp(np.asarray(costs), integrality=np.asarray(integrality),
                  bounds=Bounds(lower, upper),
                  constraints=LinearConstraint(matrix.tocsc(), [r[1] for r in rows], [r[2] for r in rows]),
                  options={"time_limit": 15, "mip_rel_gap": .01})
    if result.x is None:
        raise ValueError("could not reconstruct meter data")
    x = result.x
    out = []
    for asset in assets:
        aid = asset["id"]; start = None
        if aid in known:
            curve = known[aid]
        elif aid in starts:
            start = max(starts[aid], key=lambda s: x[starts[aid][s]])
            curve = np.zeros(96)
            for q in range(start, start + int(asset["shiftable"]["run_slots"])):
                curve[q] = float(asset.get("startup_kw", asset["rated_kw"])) if q - start < int(asset.get("startup_slots", 0)) else float(asset["rated_kw"]) * float(asset.get("duty_cycle", 1))
        else:
            curve = x[curves[aid]]
        out.append({"id": aid, "name": asset["name"], "power_kw": curve.tolist(),
                    "submetered": aid in known, "inferred_start_slot": start,
                    "confidence": 1.0 if aid in known else None})
    reconstructed = sum((np.asarray(a["power_kw"]) for a in out), np.zeros(96))
    residual = meter - reconstructed
    sse = float(np.sum(residual ** 2)); sst = float(np.sum((meter - meter.mean()) ** 2))
    return {"meter_kw": meter.tolist(), "reconstructed_kw": reconstructed.tolist(),
            "residual_kw": residual.tolist(), "unexplained_residual_kw": residual.tolist(),
            "assets": out, "mae_kw": float(np.mean(np.abs(residual))),
            "r2_score": 1 - sse / sst if sst > 1e-12 else (1.0 if sse < 1e-12 else 0.0),
            "warning": "An aggregate meter cannot uniquely identify asset loads; unmetered confidence is unknown."}
