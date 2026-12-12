"""End-to-end check of the automated peak engine as it exists today.

    .venv/bin/python scripts/engine_check.py            # 5 SINTEF + 5 KIT day-shift sites, naive + GBM
    .venv/bin/python scripts/engine_check.py --fast     # skip the GBM model (seconds instead of minutes)
    .venv/bin/python scripts/engine_check.py --all      # every in-range SINTEF and KIT site

Real sites: meter data -> prediction backtest -> annual bill under 6 Swedish tariffs with 10% and
20% movable -> measure (kr, kW, fee, flex) -> pool per Skåne grid company.
Template: optimizer on plastics_factory, Kraftringen, 2026-12-09 -> measure.
Writes notes/engine_check_results.md. Real data is open data (DE/NO), not Swedish customers.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402

from engine.automation import annual_billing, pool as pool_mod  # noqa: E402
from engine.automation.measure import measure_site_annual  # noqa: E402
from engine.automation.predict import backtest_site  # noqa: E402

MOVABLE = (0.10, 0.20)
LABEL = "Real open data (DE/NO), billed with Swedish 2026 tariffs; not Swedish customers."


def check_site(args):
    sid, df, country, models, dso = args
    warnings.filterwarnings("ignore")
    t = time.time()
    bt = backtest_site(df, country, models=models)
    bill = annual_billing.bill_site(df, movable=MOVABLE)
    m = {f: measure_site_annual(bill, dso, f, hourly=df, site_id=sid, grid_company=dso) for f in MOVABLE}
    return {"site_id": sid, "grid_company": dso, "backtest": bt, "bill": bill, "measure": m,
            "day_night": pool_mod.day_night_ratio(df), "seconds": time.time() - t}


def med(xs):
    xs = [x for x in xs if x is not None and np.isfinite(x)]
    return float(np.median(xs)) if xs else float("nan")


def kr(x):
    return f"{x:,.0f}".replace(",", " ")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=5, help="day-shift sites per source (default 5)")
    ap.add_argument("--all", action="store_true", help="every in-range SINTEF and KIT site")
    ap.add_argument("--fast", action="store_true", help="skip the GBM model in the backtest")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 2))
    ap.add_argument("--out", default=str(ROOT / "notes/engine_check_results.md"))
    a = ap.parse_args()
    models = ("naive",) if a.fast else ("naive", "gbm")
    t0 = time.time()

    # 1. Load real sites
    jobs = []
    sources = {"sintef": "NO", "kit": "DE"}
    for name, country in sources.items():
        for sid, df in pool_mod.day_shift_sites(name, None if a.all else a.n):
            dso = pool_mod.SKANE[len(jobs) % len(pool_mod.SKANE)]
            jobs.append((sid, df, country, models, dso))
    if not jobs:
        raise SystemExit("No meter data found in data/raw/open_factory (raw data is local only).")
    print(f"{len(jobs)} real sites, models {models}, {a.workers} workers", flush=True)

    # 2-4. Backtest, bill, measure (parallel)
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(check_site, jobs))

    # 5. Template path
    tpl = pool_mod.measure_template("plastics_factory", "kraftringen", "2026-12-09")
    others = [pool_mod.measure_template(s, pool_mod.SKANE[i % 3], "2026-12-09")
              for i, s in enumerate(("cold_storage", "commercial_bakery"))]

    # 6. Pool
    real10 = [r["measure"][0.10] for r in rows]
    pooled_real = pool_mod.pool(real10)
    pooled_all = pool_mod.pool(real10 + [tpl] + others)

    # ---- print
    hdr = f"{'site':22} {'DSO':13} {'peak':>6} {'d/n':>4} {'naive':>6} {'gbm':>6} {'kW cut':>7} {'flex':>5} {'kr/yr':>9} {'fee':>8}"
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        bt, m = r["backtest"], r["measure"][0.10]
        caught = lambda k: f"{bt[k]['caught']}/{bt[k]['months']}" if k in bt else "-"
        print(f"{r['site_id'][:22]:22} {r['grid_company']:13} {bt['peak_kw']:6.0f} {r['day_night']:4.1f} "
              f"{caught('naive'):>6} {caught('gbm'):>6} {m['kw_cut']:7.1f} {m['flex_kw_offered']:5.1f} "
              f"{kr(m['kr_saved_yr']):>9} {kr(m['our_fee_sek']):>8}")

    tariff_ids = list(annual_billing.TARIFFS)
    per_tariff = {t: {f: med([r["bill"]["tariffs"][t]["after"][str(f)]["saved_sek"] for r in rows]) for f in MOVABLE}
                  for t in tariff_ids}
    print("\nMedian kr/yr saved per site, by tariff (peak-related fees only):")
    for t in tariff_ids:
        print(f"  {annual_billing.TARIFFS[t][0]:24} 10%: {kr(per_tariff[t][0.10]):>8}   20%: {kr(per_tariff[t][0.20]):>8}")

    def model_summary(k):
        got = [r["backtest"][k] for r in rows if k in r["backtest"] and r["backtest"][k]["months"]]
        if not got:
            return None
        months = sum(g["months"] for g in got)
        return {"caught_per_12": 12 * sum(g["caught"] for g in got) / months, "months": months,
                "mape": med([g["daily_peak_mape_pct"] for g in got]),
                "false_alarms": med([g["false_alarms_per_month"] for g in got])}
    bts = {k: model_summary(k) for k in models}
    for k, s in bts.items():
        if s:
            print(f"Backtest {k}: caught {s['caught_per_12']:.1f} of 12 billing peaks, median daily-peak error "
                  f"{s['mape']:.0f}%, median false alarms {s['false_alarms']:.1f}/month ({s['months']} site-months)")

    s10 = {k: med([m[k] for m in real10]) for k in ("kr_saved_yr", "kw_cut", "our_fee_sek", "flex_kw_offered")}
    s20 = {k: med([r["measure"][0.20][k] for r in rows]) for k in ("kr_saved_yr", "kw_cut", "our_fee_sek")}
    print(f"\nMedian real site, assigned grid company, 10% movable: {kr(s10['kr_saved_yr'])} kr/yr, "
          f"{s10['kw_cut']:.1f} kW cut, fee {kr(s10['our_fee_sek'])} kr, flex {s10['flex_kw_offered']:.1f} kW")
    print(f"Median real site, 20% movable: {kr(s20['kr_saved_yr'])} kr/yr, {s20['kw_cut']:.1f} kW cut, fee {kr(s20['our_fee_sek'])} kr")
    for title, p in (("Pool, real sites", pooled_real), ("Pool, real sites + 3 templates", pooled_all)):
        t = p["total"]
        print(f"{title}: {t['sites']} sites, {t['mw_cut']:.2f} MW cut, {t['mw_flex']:.2f} MW flex, "
              f"{t['msek_saved']:.2f} MSEK/yr saved, {t['msek_fees']:.2f} MSEK/yr fees")
        for g, v in p["by_grid_company"].items():
            print(f"    {g:13} {v['sites']:2} sites  {v['mw_cut']:.2f} MW  {v['mw_flex']:.2f} MW flex  {v['msek_saved']:.2f} MSEK")
    print(f"\nTemplate plastics_factory, Kraftringen, 2026-12-09: peak {tpl['peak_kw_before']:.0f} -> "
          f"{tpl['peak_kw_after']:.0f} kW ({tpl['kw_cut']:.0f} kW cut), today {kr(tpl['today_kr_saved'])} kr, "
          f"{kr(tpl['kr_saved_yr'])} kr/yr (peak {kr(tpl['peak_kr_saved_yr'])}, energy {kr(tpl['energy_kr_saved_yr'])}), "
          f"fee {kr(tpl['our_fee_sek'])} kr, flex {tpl['flex_kw_offered']:.0f} kW")
    for o in others:
        print(f"Template {o['site_id']}, {o['grid_company']}: peak {o['peak_kw_before']:.0f} -> {o['peak_kw_after']:.0f} kW, "
              f"{kr(o['kr_saved_yr'])} kr/yr (peak {kr(o['peak_kr_saved_yr'])}, energy {kr(o['energy_kr_saved_yr'])})")
    elapsed = time.time() - t0
    print(f"\nDone in {elapsed:.0f} s")

    write_md(Path(a.out), rows, models, bts, per_tariff, s10, s20, pooled_real, pooled_all, tpl, others, a, elapsed)
    print(f"Wrote {a.out}")


def write_md(path, rows, models, bts, per_tariff, s10, s20, pooled_real, pooled_all, tpl, others, a, elapsed):
    L = ["# Engine check results", "",
         f"**{LABEL}**", "",
         f"Run: `.venv/bin/python scripts/engine_check.py{' --all' if a.all else ''}{' --fast' if a.fast else ''}` "
         f"({len(rows)} real sites, models: {', '.join(models)}, {elapsed:.0f} s).", "",
         "What it does, per real site: load the meter data. Backtest the prediction (forecast made by 17:00 the "
         "evening before). Bill the last 12 full months under 6 Swedish tariffs, before and after moving 10% or "
         "20% of each day's peak to other hours of the same day. Measure kr, kW, our 30% fee and flex kW. Pool "
         "the sites per Skåne grid company. Grid companies are assigned round-robin for the demo.", "",
         "## Headline", "",
         f"- Median real site (10% movable, its assigned grid company): **{kr(s10['kr_saved_yr'])} kr/yr** saved, "
         f"**{s10['kw_cut']:.1f} kW** cut at the billing peak, our fee **{kr(s10['our_fee_sek'])} kr/yr**, "
         f"flex {s10['flex_kw_offered']:.1f} kW in stress hours.",
         f"- With 20% movable: {kr(s20['kr_saved_yr'])} kr/yr, {s20['kw_cut']:.1f} kW, fee {kr(s20['our_fee_sek'])} kr/yr.",
         f"- Pool of {pooled_real['total']['sites']} real sites: {pooled_real['total']['mw_cut']:.2f} MW cut, "
         f"{pooled_real['total']['mw_flex']:.2f} MW flex, {pooled_real['total']['msek_saved']:.2f} MSEK/yr saved, "
         f"{pooled_real['total']['msek_fees']:.2f} MSEK/yr fees.",
         f"- Pool with the 3 templates: {pooled_all['total']['sites']} sites, {pooled_all['total']['mw_cut']:.2f} MW cut, "
         f"{pooled_all['total']['mw_flex']:.2f} MW flex, {pooled_all['total']['msek_saved']:.2f} MSEK/yr saved.",
         f"- Template plastics_factory, Kraftringen, 2026-12-09: peak **{tpl['peak_kw_before']:.0f} to "
         f"{tpl['peak_kw_after']:.0f} kW**, {kr(tpl['kr_saved_yr'])} kr/yr: peak part {kr(tpl['peak_kr_saved_yr'])} "
         f"(subscription {kr(tpl['annual_breakdown']['subscription_saved_sek'])}, power fee "
         f"{kr(tpl['annual_breakdown']['power_fee_saved_sek'])}) plus energy {kr(tpl['energy_kr_saved_yr'])} "
         f"(estimate at average 2026 spreads), "
         f"fee {kr(tpl['our_fee_sek'])} kr/yr, flex {tpl['flex_kw_offered']:.0f} kW.", ""]
    for k, s in bts.items():
        if s:
            L.append(f"- Prediction, {k}: caught {s['caught_per_12']:.1f} of 12 billing peaks the evening before, "
                     f"median daily-peak error {s['mape']:.0f}%, median {s['false_alarms']:.1f} false alarms a month.")
    L += ["", "## Per site (10% movable)", "",
          "| site | grid company | peak kW | day/night | naive caught | gbm caught | kW cut | flex kW | kr/yr | fee kr/yr |",
          "|---|---|--:|--:|--:|--:|--:|--:|--:|--:|"]
    for r in rows:
        bt, m = r["backtest"], r["measure"][0.10]
        c = lambda k: f"{bt[k]['caught']}/{bt[k]['months']}" if k in bt else "not run"
        L.append(f"| {r['site_id']} | {r['grid_company']} | {bt['peak_kw']:.0f} | {r['day_night']:.1f} | {c('naive')} | "
                 f"{c('gbm')} | {m['kw_cut']:.1f} | {m['flex_kw_offered']:.1f} | {kr(m['kr_saved_yr'])} | {kr(m['our_fee_sek'])} |")
    L += ["", "## Median kr/yr saved per site, by tariff", "", "| tariff | 10% movable | 20% movable |", "|---|--:|--:|"]
    for t, v in per_tariff.items():
        L.append(f"| {annual_billing.TARIFFS[t][0]} | {kr(v[0.10])} | {kr(v[0.20])} |")
    L += ["", "## Pool per grid company (real sites + templates)", "",
          "| grid company | sites | MW cut | MW flex | MSEK/yr saved | MSEK/yr fees |", "|---|--:|--:|--:|--:|--:|"]
    for g, v in pooled_all["by_grid_company"].items():
        L.append(f"| {g} | {v['sites']} | {v['mw_cut']:.2f} | {v['mw_flex']:.2f} | {v['msek_saved']:.2f} | {v['msek_fees']:.2f} |")
    L += ["", "Other templates (one day, 2026-12-09, annualised):", ""]
    for o in others:
        L.append(f"- {o['site_id']}, {o['grid_company']}: peak {o['peak_kw_before']:.0f} to {o['peak_kw_after']:.0f} kW, "
                 f"{kr(o['kr_saved_yr'])} kr/yr (peak part {kr(o['peak_kr_saved_yr'])}, energy {kr(o['energy_kr_saved_yr'])}).")
    L += ["", "## How to read this", "",
          "- Real sites: kr/yr counts only peak-related grid fees (subscription and power fee). Energy is not counted.",
          "- The shift is a site-level reschedule. It keeps each day's energy and moves the top of the peak to other hours.",
          "- Templates: one simulated day, optimizer against the old routine, then scaled to a year. Energy saving "
          "counts 250 weekdays, scaled by min(0.5, average 2026 daily SE4 spread / that day's spread). It is an estimate.",
          "- Our fee is 30% of the measured annual saving. Zero saving means zero fee.",
          "- Flex kW is the cut in SE4 stress hours 06 to 09 and 16 to 20. We value it at 400 kr/kW per winter. "
          "That is our estimate.",
          "- MW cut adds each site's own peak cut. Sites peak at different hours, so the cut at the grid at one moment is lower.",
          "- E.ON's measurement rule is not confirmed. For the E.ON template day we use its power fee only.",
          f"- {LABEL}", ""]
    path.write_text("\n".join(L))


if __name__ == "__main__":
    main()
