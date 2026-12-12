"""Value stack on 5 real day-shift sites (SINTEF, NO open data) under Kraftringen, 10% movable.

    .venv/bin/python scripts/value_check.py [--source sintef] [--n 5] [--tariff kraftringen]
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402

from engine.automation import pool, value  # noqa: E402

KEYS = ("peak_fees", "subscription_follows_peak", "subscription_right_size", "cheaper_hours",
        "closed_hours_waste", "heating", "flex", "audit_and_advisor")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="sintef")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--tariff", default="kraftringen")
    a = ap.parse_args()
    rows = []
    for sid, df in pool.day_shift_sites(a.source, a.n):
        value._real_frame.cache_clear()
        vs = value.value_stack(sid, a.tariff, hourly=df["kw"])
        rows.append(vs)
    if not rows:
        raise SystemExit("No meter data found (raw data is local only).")
    line = lambda vs, k: next(l for l in vs["lines"] if l["key"] == k)
    hdr = f"{'site':16} {'MWh':>6} {'closed':>6} " + " ".join(f"{k[:9]:>9}" for k in KEYS) + f" {'low':>8} {'mid':>8} {'high':>8} {'fee':>7} {'%':>5}"
    print(hdr)
    for vs in rows:
        print(f"{vs['site_ref'][:16]:16} {vs['elec_kwh_yr'] / 1000:6.0f} {line(vs, 'closed_hours_waste')['closed_share']:6.0%} "
              + " ".join(f"{line(vs, k)['mid']:9.0f}" for k in KEYS)
              + f" {vs['totals']['low']:8.0f} {vs['totals']['mid']:8.0f} {vs['totals']['high']:8.0f} {vs['our_fee']:7.0f} "
              f"{vs['saving_pct_of_spend']['mid']:5.1f}")
    med = lambda xs: float(np.median(xs))
    print("median", " ".join(f"{k}={med([line(v, k)['mid'] for v in rows]):.0f}" for k in KEYS))
    print("median totals", {k: round(med([v['totals'][k] for v in rows])) for k in ("low", "mid", "high")},
          "fee", round(med([v["our_fee"] for v in rows])), "spend", round(med([v["energy_spend_estimate"] for v in rows])),
          "pct", round(med([v["saving_pct_of_spend"]["mid"] for v in rows]), 1),
          "closed", round(med([line(v, "closed_hours_waste")["closed_share"] for v in rows]), 3),
          "MWh", round(med([v["elec_kwh_yr"] / 1000 for v in rows])),
          "flex_kw", round(med([line(v, "flex")["flex_kw"] for v in rows]), 1),
          "audit", sum(v["energy_audit_obligation"] for v in rows))


if __name__ == "__main__":
    main()
