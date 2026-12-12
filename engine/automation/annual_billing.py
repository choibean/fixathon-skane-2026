"""Annual peak-related grid fees under six Swedish grid companies (2026, 400 V), on a real
hourly meter series. Ported from ``analysis/bill_six_dsos.py`` (rules: notes/tariffs_and_factcheck.md).

Here the subscription **follows the peaks** (e.g. Kraftringen = mean of the 6 highest
monthly peaks), so cutting peaks lowers the subscription as well as the power fee.
Energy, spot and fixed fees are excluded: this is the peak-related part of the bill.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WINTER = (11, 12, 1, 2, 3)


def _win(h: pd.Series, month: int, a: int, z: int) -> pd.Series:
    i = h.index
    return h[(i.month == month) & (i.dayofweek < 5) & (i.hour >= a) & (i.hour < z)]


def _topn_days(x: pd.Series, n: int) -> float:
    if not len(x):
        return 0.0
    return float(x.groupby(x.index.date).max().sort_values(ascending=False).head(n).mean())


def _mmax(h, m):
    x = h[h.index.month == m]
    return float(x.max()) if len(x) else 0.0


def kraftringen(h):
    sub_kw = float(h.groupby(h.index.month).max().sort_values(ascending=False).head(6).mean())
    power = sum(_topn_days(_win(h, m, 7, 21), 3) * 60 for m in WINTER)
    return {"subscribed_kw": sub_kw, "subscription_sek": sub_kw * 110 * 12, "power_sek": power,
            "rule": "subscription 110 kr/kW/month on the mean of the 6 highest monthly peaks; "
                    "power fee 60 kr/kW/month Nov–Mar on the mean of the top-3 weekday 07–21 daily peaks"}


def oresundskraft(h):
    sub_kw = float(h.max())
    wint = max(float(_win(h, m, 6, 22).max() or 0) for m in WINTER)
    power = sum(_mmax(h, m) * 202 / 5 for m in WINTER)
    return {"subscribed_kw": sub_kw, "subscription_sek": sub_kw * 963 + wint * 270, "power_sek": power,
            "rule": "subscribed kW set right (= highest hour) at 963 kr/kW/yr + winter add-on 270 kr/kW/yr; "
                    "power fee 202 kr/kW/yr over Nov–Mar monthly maxima"}


def eon(h):
    power = sum(_mmax(h, m) * 120.8 for m in range(1, 13))
    return {"subscribed_kw": 0.0, "subscription_sek": 0.0, "power_sek": power,
            "rule": "120.8 kr/kW/month on each month's highest hour (measurement rule UNCONFIRMED)"}


def kalmar(h):
    power = sum(_topn_days(_win(h, m, 6, 20), 3) * 76.5 for m in range(1, 13))
    return {"subscribed_kw": 0.0, "subscription_sek": 0.0, "power_sek": power,
            "rule": "76.5 kr/kW/month on the mean of the top-3 weekday 06–20 daily peaks"}


def karlshamn(h):
    sub_kw = float(h.max())
    power = sum(_topn_days(_win(h, m, 6, 22), 2) * 594 / 5 for m in WINTER)
    return {"subscribed_kw": sub_kw, "subscription_sek": sub_kw * 190, "power_sek": power,
            "rule": "190 kr/kW/yr on the highest hour; 594 kr/kW/yr on the mean of the 2 highest winter weekday 06–22 days"}


def vaxjo(h):
    power = sum(_topn_days(_win(h, m, 7, 20), 3) * 100 for m in WINTER)
    return {"subscribed_kw": 0.0, "subscription_sek": 0.0, "power_sek": power,
            "rule": "100 kr/kW/month Nov–Mar on the mean of the top-3 weekday 07–20 daily peaks"}


TARIFFS = {"kraftringen": ("Kraftringen", kraftringen), "oresundskraft": ("Öresundskraft", oresundskraft),
           "eon": ("E.ON (rule unconfirmed)", eon), "kalmar": ("Kalmar", kalmar),
           "karlshamn": ("Karlshamn", karlshamn), "vaxjo": ("Växjö", vaxjo)}
SKANE = ("kraftringen", "oresundskraft", "eon")   # grid companies serving Skåne


def annual_bill(h: pd.Series, tariff_id: str) -> dict:
    name, fn = TARIFFS[tariff_id]
    r = fn(h.dropna())
    r.update({"tariff_id": tariff_id, "name": name, "total_sek": r["subscription_sek"] + r["power_sek"],
              "peak_kw": float(h.max())})
    return r


def shave(h: pd.Series, movable: float) -> pd.Series:
    """Site-level re-schedule: each day, cap the load at the lowest level C such that the energy
    above C (at most ``movable`` × the day's peak) fits into that day's hours below C. Energy kept."""
    out = h.copy()
    for _, day in h.groupby(h.index.date):
        v = day.to_numpy(float)
        if not np.isfinite(v).all() or v.max() <= 0:
            continue
        lo, hi = (1 - movable) * v.max(), v.max()
        for _ in range(40):
            c = (lo + hi) / 2
            if np.clip(v - c, 0, None).sum() <= np.clip(c - v, 0, None).sum():
                hi = c
            else:
                lo = c
        c = hi
        excess = np.clip(v - c, 0, None).sum()
        room = np.clip(c - v, 0, None)
        nv = np.minimum(v, c)
        if room.sum() > 0:
            nv = nv + room / room.sum() * excess
        out.loc[day.index] = nv
    return out


def last_full_year(h: pd.Series) -> pd.Series:
    """The last 12 complete months of a series (a bill covers a year of peaks)."""
    h = h.dropna()
    end = (h.index.max() + pd.Timedelta(hours=1)).to_period("M").to_timestamp()   # drop a partial last month
    start = end - pd.DateOffset(months=12)
    return h[(h.index >= start) & (h.index < end)]


def bill_site(df_or_series, tariffs=tuple(TARIFFS), movable=(0.10, 0.20)) -> dict:
    """One call for any loaded site: bills before/after a site-level shift under every tariff."""
    h = df_or_series["kw"] if isinstance(df_or_series, pd.DataFrame) else df_or_series
    h = last_full_year(h)
    if len(h) < 24 * 300:
        raise ValueError("Need about a year of hourly data to bill a site")
    shaved = {f: shave(h, f) for f in movable}
    rows = {}
    for t in tariffs:
        before = annual_bill(h, t)
        rows[t] = {"before": before, "after": {}}
        for f, s in shaved.items():
            after = annual_bill(s, t)
            rows[t]["after"][str(f)] = {**after, "saved_sek": before["total_sek"] - after["total_sek"],
                                        "subscription_saved_sek": before["subscription_sek"] - after["subscription_sek"],
                                        "power_saved_sek": before["power_sek"] - after["power_sek"],
                                        "peak_cut_kw": before["peak_kw"] - after["peak_kw"],
                                        "subscribed_kw_cut": before["subscribed_kw"] - after["subscribed_kw"]}
    return {"period": [str(h.index.min()), str(h.index.max())], "peak_kw": float(h.max()), "tariffs": rows,
            "assumption": "Peak-related grid fees only (2026, 400 V, excl. VAT). 'movable' = share of each day's "
                          "peak that can move to other hours of the same day, energy unchanged."}
