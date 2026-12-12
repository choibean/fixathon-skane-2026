"""Seeded scenario-based uncertainty bands; these are synthetic forecasts, not measurements."""
from __future__ import annotations

import numpy as np


def forecast(template: dict, schedule: dict, billing_state: dict, n: int = 200, seed: int = 42) -> dict:
    """Forecast hourly site load under synthetic operational perturbations.

    A draw shares one multiplier across each asset's day, so persistent load
    uncertainty is not mistaken for independent quarter-hour measurement noise.
    """
    if n < 1:
        raise ValueError("n must be positive")
    rng = np.random.default_rng(seed)
    assets = template["assets"]
    draws = np.zeros((n, len(assets), 96), dtype=float)
    ambient = rng.normal(0, 2.5, n)
    for i, asset in enumerate(assets):
        curve = np.asarray(schedule["asset_curves"][asset["id"]], dtype=float)
        if curve.shape != (96,):
            raise ValueError("asset curves must contain 96 quarter-hours")
        scale = np.clip(rng.normal(1, .08, n), .75, 1.30)
        storable = asset.get("storable") or {}
        direction = storable.get("charge_direction")
        if direction == "cooling":
            scale *= np.clip(1 + .015 * ambient, .8, 1.2)
        elif direction == "heating":
            scale *= np.clip(1 - .015 * ambient, .8, 1.2)
        if asset["flex_class"] == "shiftable":
            for k, shift in enumerate(rng.integers(-1, 2, n)):
                if shift == -1:
                    draws[k, i, :-1] = curve[1:] * scale[k]
                elif shift == 1:
                    draws[k, i, 1:] = curve[:-1] * scale[k]
                else:
                    draws[k, i] = curve * scale[k]
        else:
            draws[:, i, :] = scale[:, None] * curve
    # Synthetic extra equipment cycles; explicit rather than attributing it to a measured asset.
    extra = np.zeros((n, 96))
    events = rng.random(n) < .1
    for k in np.flatnonzero(events):
        start = int(rng.integers(28, 80))
        extra[k, start:start + 4] = 8.0
    hourly_assets = draws.reshape(n, len(assets), 24, 4).mean(axis=-1)
    hourly = hourly_assets.sum(axis=1) + extra.reshape(n, 24, 4).mean(axis=-1)
    monthly_peak = float(billing_state.get("mtd_max_hour", 0))
    subscription = float(billing_state.get("subscribed_kw", 0))
    peak_probability = (hourly > monthly_peak).mean(axis=0)
    over_probability = (hourly > subscription).mean(axis=0)
    risk_hour = max(range(24), key=lambda h: (peak_probability[h], float(np.median(hourly[:, h]))))
    contribution = hourly_assets[:, :, risk_hour].mean(axis=0)
    top = sorted(range(len(assets)), key=lambda i: contribution[i], reverse=True)[:3]
    levels = ["high" if p >= .35 else "medium" if p >= .12 else "low" for p in peak_probability]
    quantiles = np.percentile(hourly, [10, 50, 90], axis=0)
    return {"p10": quantiles[0].tolist(), "p50": quantiles[1].tolist(),
            "p90": quantiles[2].tolist(), "p_new_monthly_peak": peak_probability.tolist(),
            "p_overuttag": over_probability.tolist(), "risk_level": levels,
            "highest_risk_hour": risk_hour,
            "top_contributors": [{"id": assets[i]["id"], "name": assets[i]["name"],
                                  "kw": float(contribution[i])} for i in top],
            "scenarios": n, "seed": seed,
            "assumption": "Synthetic uncertainty scenarios, not a trained forecast"}
