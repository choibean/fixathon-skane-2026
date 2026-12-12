"""Run the prediction backtest on every in-range site of a meter source; write results JSON.

    .venv/bin/python -m engine.automation.run_backtest sintef kit cossmic
    .venv/bin/python -m engine.automation.run_backtest csv            # Johan's data in data/customer/
"""
import json
import sys
import time

import numpy as np

from .meter_data import get_source, in_size_range
from .predict import SWEEP, THRESHOLD, backtest_site
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results"


def run(source_name: str, months: int = 12) -> dict:
    src = get_source(source_name)
    if not src.available():
        raise SystemExit(f"{source_name}: data not found (raw data is local only, see notes/real_factory_data.md)")
    sites = {}
    for sid in src.sites():
        df = src.load(sid)
        if not in_size_range(df):
            continue
        t = time.time()
        r = backtest_site(df, src.country, months=months)
        if not r["gbm"]["months"]:
            continue
        sites[sid] = r
        print(f"{source_name}:{sid} peak {r['peak_kw']:.0f} kW  naive {r['naive']['caught']}/{r['naive']['months']}"
              f"  gbm {r['gbm']['caught']}/{r['gbm']['months']}  mape {r['naive']['daily_peak_mape_pct']:.0f}%→"
              f"{r['gbm']['daily_peak_mape_pct']:.0f}%  ({time.time()-t:.0f}s)", flush=True)
    return {"source": source_name, "country": src.country, "sites": sites, "summary": summarize(sites)}


def summarize(sites: dict, day_shift_ratio: float = 1.5) -> dict:
    def agg(rows, model):
        if not rows:
            return {}
        out = {"n_sites": len(rows),
               "median_daily_peak_mape_pct": float(np.median([r[model]["daily_peak_mape_pct"] for r in rows])),
               "median_daily_peak_mae_kw": float(np.median([r[model]["daily_peak_mae_kw"] for r in rows])),
               "sweep": {}}
        for t in map(str, SWEEP):
            s = [r[model]["sweep"][t] for r in rows]
            months = sum(r[model]["months"] for r in rows)
            caught = sum(x["caught"] for x in s)
            out["sweep"][t] = {"caught_share": caught / months if months else np.nan,
                               "caught_per_12": 12 * caught / months if months else np.nan,
                               "caught_day_per_12": 12 * sum(x["caught_day"] for x in s) / months if months else np.nan,
                               "median_alarm_days_per_month": float(np.median([x["alarm_days_per_month"] for x in s])),
                               "median_false_alarms_per_month": float(np.median([x["false_alarms_per_month"] for x in s]))}
        out["headline"] = out["sweep"][str(THRESHOLD)]
        return out
    rows = list(sites.values())
    day = [r for r in rows if r["day_night_ratio"] > day_shift_ratio]
    return {"threshold": THRESHOLD,
            "all": {m: agg(rows, m) for m in ("naive", "gbm")},
            "day_shift": {m: agg(day, m) for m in ("naive", "gbm")},
            "note": "caught_per_12 = billing-peak hours flagged (±1 h) the evening before, scaled to 12 months; "
                    "day_shift = sites whose weekday 09–15 load is >1.5× their night load (factory-like)."}


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or ["sintef"]:
        res = run(name)
        OUT.mkdir(exist_ok=True)
        (OUT / f"backtest_{name}.json").write_text(json.dumps(res, indent=1, default=float))
        print(json.dumps(res["summary"], indent=1, default=float))
