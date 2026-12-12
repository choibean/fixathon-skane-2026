"""Tomorrow's site load per hour and P(new monthly peak), plus an honest backtest.

Two models, one interface (``predict(hist, day) -> Forecast``):

* ``naive``  – tomorrow = mean of the last 4 same weekdays, per hour. What we must beat.
* ``gbm``    – gradient boosting with quantile loss (p10/p50/p90 per hour).

Information rule (same in backtest and production): the forecast for day D is
made at **17:00 on D-1**. Features may use meter data up to D-1 16:59 and the
temperature for D (forecast in production, measured in the backtest).

The billing reference is the level tomorrow must not exceed:
``max(month-to-date peak, 90th percentile of daily peaks over the last 30 days)``.
Flagging only on the month-to-date peak would alarm every day early in a month.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

CUTOFF_HOUR = 17
QUANTILES = (0.1, 0.5, 0.9)
FEATURES = ["hour", "weekday", "month", "holiday", "lag_d2", "lag_d7", "d1_same", "d1_mean_to_cutoff",
            "roll7", "temp", "mtd_peak", "ref30"]


# --------------------------------------------------------------------------- calendar
def _easter(y: int) -> date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return date(y, month, (h + l - 7 * m + 114) % 31 + 1)


def holidays(year: int, country: str) -> set[date]:
    e = _easter(year)
    days = {date(year, 1, 1), e - timedelta(2), e + timedelta(1), date(year, 5, 1),
            e + timedelta(39), date(year, 12, 25), date(year, 12, 26)}
    if country == "NO":
        days |= {e - timedelta(3), date(year, 5, 17), e + timedelta(50)}
    elif country == "DE":
        days |= {date(year, 10, 3), e + timedelta(50)}
    elif country == "SE":
        midsummer_eve = next(date(year, 6, d) for d in range(19, 26) if date(year, 6, d).weekday() == 4)
        days |= {date(year, 1, 6), date(year, 6, 6), midsummer_eve, date(year, 12, 24), date(year, 12, 31)}
    return days


# --------------------------------------------------------------------------- features
@dataclass
class Grid:
    """Hourly history reshaped to (days, 24)."""
    days: list[date]
    kw: np.ndarray        # (D, 24)
    temp: np.ndarray      # (D,)
    country: str

    @classmethod
    def from_frame(cls, df: pd.DataFrame, country: str = "SE") -> "Grid":
        start, end = df.index.min().normalize(), df.index.max().normalize()
        idx = pd.date_range(start, end + pd.Timedelta(hours=23), freq="h")
        kw = df["kw"].reindex(idx).to_numpy(float).reshape(-1, 24).copy()
        temp = df["temp_c"].reindex(idx).to_numpy(float).reshape(-1, 24)
        with np.errstate(all="ignore"):
            t = np.where(np.isnan(temp).all(axis=1), np.nan, np.nanmean(np.where(np.isnan(temp), 0, temp), axis=1)
                         * 24 / np.maximum(1, (~np.isnan(temp)).sum(axis=1)))
        return cls([d.date() for d in pd.date_range(start, end, freq="D")], kw, t, country)

    def index(self, d: date) -> int:
        return (d - self.days[0]).days


def _nanmax(a) -> float:
    a = np.asarray(a, float)
    return float(np.nanmax(a)) if np.isfinite(a).any() else np.nan


def known_until_cutoff(g: Grid, d: int) -> np.ndarray:
    """All load values known at 17:00 on day d-1, flattened (days 0..d-2 full, d-1 to 16:59)."""
    return np.concatenate([g.kw[:max(0, d - 1)].ravel(), g.kw[d - 1, :CUTOFF_HOUR]]) if d >= 1 else np.array([])


def day_context(g: Grid, d: int) -> dict:
    """Billing context for target day d, using only data known at the cutoff."""
    month = (g.days[d].year, g.days[d].month)
    same = [j for j in range(max(0, d - 31), d) if (g.days[j].year, g.days[j].month) == month]
    vals = [g.kw[j] for j in same if j < d - 1] + ([g.kw[d - 1, :CUTOFF_HOUR]] if d - 1 in same else [])
    mtd = _nanmax(np.concatenate(vals)) if vals else 0.0
    daily = [_nanmax(g.kw[j]) for j in range(max(0, d - 31), max(0, d - 1))]
    daily = [x for x in daily if np.isfinite(x)]
    ref30 = float(np.percentile(daily, 90)) if len(daily) >= 10 else np.nan
    mtd = 0.0 if not np.isfinite(mtd) else mtd
    ref = max(mtd, ref30) if np.isfinite(ref30) else mtd
    return {"mtd_peak": mtd, "ref30": ref30, "reference_kw": ref}


def features(g: Grid, d: int) -> pd.DataFrame:
    """24 rows (one per hour) of features for target day index d (needs d >= 8)."""
    day = g.days[d]
    hol = int(day in holidays(day.year, g.country))
    ctx = day_context(g, d)
    h = np.arange(24)
    with np.errstate(all="ignore"):
        roll7 = np.nanmean(g.kw[d - 8:d - 1], axis=0)
        d1_mean = np.nanmean(g.kw[d - 1, :CUTOFF_HOUR])
    d1_same = np.where(h < CUTOFF_HOUR, g.kw[d - 1], np.nan)
    return pd.DataFrame({"hour": h, "weekday": day.weekday(), "month": day.month, "holiday": hol,
                         "lag_d2": g.kw[d - 2], "lag_d7": g.kw[d - 7], "d1_same": d1_same,
                         "d1_mean_to_cutoff": d1_mean, "roll7": roll7, "temp": g.temp[d],
                         "mtd_peak": ctx["mtd_peak"], "ref30": ctx["ref30"]})


def _cached_features(g: Grid, d: int) -> pd.DataFrame:
    cache = g.__dict__.setdefault("_feat", {})
    if d not in cache:
        cache[d] = features(g, d)
    return cache[d]


def design(g: Grid, day_ids) -> tuple[pd.DataFrame, np.ndarray]:
    X = pd.concat([_cached_features(g, d) for d in day_ids], ignore_index=True)
    y = np.concatenate([g.kw[d] for d in day_ids])
    return X, y


# --------------------------------------------------------------------------- models
@dataclass
class Forecast:
    p10: np.ndarray
    p50: np.ndarray
    p90: np.ndarray
    p_exceed: np.ndarray     # per hour, P(load > reference)
    reference_kw: float
    mtd_peak: float

    @property
    def p_day(self) -> float:
        return float(np.max(self.p_exceed))

    def to_dict(self) -> dict:
        return {"p10": self.p10.round(2).tolist(), "p50": self.p50.round(2).tolist(), "p90": self.p90.round(2).tolist(),
                "p_new_peak": self.p_exceed.round(3).tolist(), "p_day": round(self.p_day, 3),
                "reference_kw": round(self.reference_kw, 2), "mtd_peak_kw": round(self.mtd_peak, 2),
                "peak_hour": int(np.argmax(self.p50)), "peak_kw_p50": round(float(self.p50.max()), 2)}


def _p_exceed(p10, p50, p90, ref):
    sigma = np.maximum((p90 - p10) / 2.5631, 1e-6)
    z = (ref - p50) / sigma
    return np.array([0.5 * math.erfc(v / math.sqrt(2)) for v in z])


class NaiveModel:
    """Mean of the last 4 same weekdays (as known at the cutoff); p10/p90 = their min/max."""
    name = "naive"

    def fit(self, g: Grid, train_days):
        return self

    def predict(self, g: Grid, d: int) -> Forecast:
        past = [g.kw[j] for j in range(d - 7, -1, -7)][:4]
        arr = np.array(past) if past else np.full((1, 24), np.nan)
        with np.errstate(all="ignore"):
            p50 = np.nan_to_num(np.nanmean(arr, axis=0))
            lo = np.nan_to_num(np.nanmin(arr, axis=0), nan=p50)
            hi = np.nan_to_num(np.nanmax(arr, axis=0), nan=p50)
        ctx = day_context(g, d)
        return Forecast(lo, p50, hi, _p_exceed(lo, p50, hi, ctx["reference_kw"]), ctx["reference_kw"], ctx["mtd_peak"])


class GBMModel:
    """HistGradientBoosting with quantile loss, one model per quantile."""
    name = "gbm"

    def __init__(self, max_iter: int = 150, learning_rate: float = 0.08):
        self.max_iter, self.learning_rate = max_iter, learning_rate
        self.models = {}

    def fit(self, g: Grid, train_days):
        from sklearn.ensemble import HistGradientBoostingRegressor
        X, y = design(g, train_days)
        ok = np.isfinite(y)
        for q in QUANTILES:
            m = HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=self.max_iter,
                                              learning_rate=self.learning_rate, max_leaf_nodes=31,
                                              categorical_features=None, random_state=0)
            self.models[q] = m.fit(X[FEATURES][ok], y[ok])
        return self

    def predict(self, g: Grid, d: int) -> Forecast:
        X = _cached_features(g, d)[FEATURES]
        p10, p50, p90 = (self.models[q].predict(X) for q in QUANTILES)
        p10, p50, p90 = np.sort(np.vstack([p10, p50, p90]), axis=0)
        ctx = day_context(g, d)
        return Forecast(p10, p50, p90, _p_exceed(p10, p50, p90, ctx["reference_kw"]), ctx["reference_kw"], ctx["mtd_peak"])


MODELS = {"naive": NaiveModel, "gbm": GBMModel}


def forecast_tomorrow(df: pd.DataFrame, target: date, model: str = "gbm", country: str = "SE",
                      temp_forecast_c: float | None = None) -> dict:
    """Production entry point: train on all history before ``target`` and forecast it."""
    hist = df[df.index < pd.Timestamp(target) - pd.Timedelta(hours=24 - CUTOFF_HOUR)].copy()
    full = pd.date_range(hist.index.min().normalize(), pd.Timestamp(target) + pd.Timedelta(hours=23), freq="h")
    hist = hist.reindex(full)
    if temp_forecast_c is not None:
        hist.loc[hist.index.normalize() == pd.Timestamp(target), "temp_c"] = temp_forecast_c
    g = Grid.from_frame(hist, country)
    d = g.index(target)
    if d < 40:
        raise ValueError("Need at least 40 days of meter history")
    m = MODELS[model]().fit(g, range(8, d - 1))
    return m.predict(g, d).to_dict()


# --------------------------------------------------------------------------- backtest
THRESHOLD = 0.1          # headline operating point: flag tomorrow if P(new peak) >= 10 % in any hour
SWEEP = (0.05, 0.1, 0.2, 0.3, 0.5)


def _score(days, peak_day, peak_hour, threshold):
    caught = caught_day = False
    alarms = false_alarms = 0
    for d, p, actual, ref in days:
        flagged = np.flatnonzero(p >= threshold)
        if len(flagged):
            alarms += 1
            false_alarms += int(np.isfinite(actual) and actual < ref)
            if d == peak_day:
                caught_day = True
                caught = caught or bool(np.min(np.abs(flagged - peak_hour)) <= 1)
    return caught, caught_day, alarms, false_alarms


def backtest_site(df: pd.DataFrame, country: str, months: int = 12, min_train_days: int = 60,
                  models=("naive", "gbm"), thresholds=SWEEP) -> dict:
    """Rolling backtest. Models are retrained at the start of every test month on data before it;
    every daily forecast uses only data up to 17:00 the evening before.

    Billing peak of a month = the hour with the highest load (what sets the subscription).
    *Caught* = that day was flagged the evening before AND a flagged hour is within ±1 h of it.
    *Alarm* = a flagged day. *False alarm* = flagged, but the day stayed below the reference.
    """
    g = Grid.from_frame(df, country)
    complete = []
    for (y, m) in sorted({(d.year, d.month) for d in g.days}):
        ids = [i for i, d in enumerate(g.days) if (d.year, d.month) == (y, m)]
        if ids[0] >= min_train_days and len(ids) >= 28 and np.isfinite(g.kw[ids]).mean() > 0.9:
            complete.append(ids)
    complete = complete[-months:]
    out = {}
    for name in models:
        per_month, abs_err, pct_err = [], [], []
        for ids in complete:
            flat = np.nanargmax(g.kw[ids])
            peak_day, peak_hour = ids[flat // 24], int(flat % 24)
            model = MODELS[name]().fit(g, range(8, ids[0] - 1))
            days = []
            for d in ids:
                fc = model.predict(g, d)
                actual = _nanmax(g.kw[d])
                if np.isfinite(actual):
                    abs_err.append(abs(float(fc.p50.max()) - actual))
                    pct_err.append(abs(float(fc.p50.max()) - actual) / max(actual, 1e-6))
                days.append((d, fc.p_exceed, actual, fc.reference_kw))
            per_month.append({"month": f"{g.days[ids[0]]:%Y-%m}", "peak_day": str(g.days[peak_day]),
                              "peak_hour": peak_hour, "peak_kw": round(float(g.kw[peak_day, peak_hour]), 1),
                              "p_on_peak_day": round(float(days[ids.index(peak_day)][1].max()), 3),
                              "by_threshold": {str(t): dict(zip(("caught", "caught_day", "alarm_days", "false_alarms"),
                                                                _score(days, peak_day, peak_hour, t))) for t in thresholds}})
        sweep = {}
        for t in thresholds:
            rows = [m["by_threshold"][str(t)] for m in per_month]
            sweep[str(t)] = {"caught": sum(r["caught"] for r in rows), "caught_day": sum(r["caught_day"] for r in rows),
                             "alarm_days_per_month": float(np.mean([r["alarm_days"] for r in rows])) if rows else np.nan,
                             "false_alarms_per_month": float(np.mean([r["false_alarms"] for r in rows])) if rows else np.nan}
        out[name] = {"months": len(per_month), **sweep[str(THRESHOLD)], "threshold": THRESHOLD, "sweep": sweep,
                     "daily_peak_mae_kw": float(np.mean(abs_err)) if abs_err else np.nan,
                     "daily_peak_mape_pct": 100 * float(np.mean(pct_err)) if pct_err else np.nan,
                     "detail": per_month}
    out["peak_kw"] = float(np.nanmax(g.kw))
    wd = np.array([d.weekday() < 5 for d in g.days])
    with np.errstate(all="ignore"):
        out["day_night_ratio"] = float(np.nanmean(g.kw[wd, 9:15]) / max(np.nanmean(g.kw[wd, 0:5]), 0.1))
    return out
