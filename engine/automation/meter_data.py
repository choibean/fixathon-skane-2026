"""Swappable meter-history sources for the prediction model.

Every source returns the same thing: an hourly ``pandas.DataFrame`` indexed by
local naive timestamps (start of hour) with columns

* ``kw``     – average load in that hour (kW), NaN where the meter has no value
* ``temp_c`` – outdoor temperature (°C), NaN if the source has none

Sources today: the open real-company sets in ``data/raw/open_factory`` (see
``notes/real_factory_data.md``). Johan's data plugs in through ``CsvSource``:
CSVs with ``timestamp, site_id, kwh[, temp_c]`` columns.
Raw data is gitignored, so callers must handle a missing folder.
"""
from __future__ import annotations

import glob
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OPEN = ROOT / "data/raw/open_factory"


def _hourly(series: pd.Series) -> pd.Series:
    s = series[~series.index.duplicated()].sort_index()
    s = s.resample("h").mean()
    return s


@dataclass
class SintefSource:
    """45 Norwegian industrial-area grid customers, hourly kWh, 2019–2022, daily temperature."""
    folder: Path = OPEN / "sintef_norway"
    country: str = "NO"
    name: str = "sintef"

    def available(self) -> bool:
        return self.folder.is_dir() and bool(glob.glob(str(self.folder / "*.txt")))

    def sites(self) -> list[str]:
        return sorted(Path(f).stem for f in glob.glob(str(self.folder / "*.txt")))

    def _temperature(self) -> pd.Series:
        p = self.folder / "temperature_data_DiB.csv"
        if not p.is_file():
            return pd.Series(dtype=float)
        t = pd.read_csv(p, sep=";", encoding="utf-8-sig")
        t = t[pd.to_numeric(t.iloc[:, 3], errors="coerce").notna()]
        idx = pd.to_datetime(t["Date"], format="%d.%m.%Y")
        return pd.Series(t.iloc[:, 3].astype(float).values, index=idx).groupby(level=0).mean()

    def load(self, site: str) -> pd.DataFrame:
        d = pd.read_csv(self.folder / f"{site}.txt", sep=";")
        idx = pd.to_datetime(d["Timestamp"], format="%d/%m/%Y %H:%M:%S")
        kw = _hourly(pd.Series(d["Load_kWh"].astype(float).values, index=idx))
        temp = self._temperature()
        daily = temp.reindex(kw.index.normalize()).values if len(temp) else np.nan
        return pd.DataFrame({"kw": kw.values, "temp_c": daily}, index=kw.index)


@dataclass
class KitSource:
    """KIT 50 German industrial plants, 15-min kW, one year each (2016 or 2017). No temperature."""
    folder: Path = OPEN / "kit_50plants"
    country: str = "DE"
    name: str = "kit"
    _cache: dict = field(default_factory=dict, repr=False)

    def available(self) -> bool:
        return self.folder.is_dir() and bool(glob.glob(str(self.folder / "*.csv")))

    def _frame(self, year: str) -> pd.DataFrame:
        if year not in self._cache:
            f = glob.glob(str(self.folder / f"*_{year}.csv"))[0]
            d = pd.read_csv(f, sep=";", skiprows=1, decimal=".")
            # The repeated DST hour is marked " b": drop it (keeps one value per clock time).
            stamp = d.iloc[:, 0].astype(str)
            d = d[~stamp.str.endswith(" b")]
            d.index = pd.to_datetime(stamp[~stamp.str.endswith(" b")].str.strip(), format="%d.%m.%Y %H:%M:%S")
            d = d.drop(columns=d.columns[0]).apply(pd.to_numeric, errors="coerce")
            # 15-min values are labelled at period end: shift to period start.
            d.index = d.index - pd.Timedelta(minutes=15)
            self._cache[year] = d
        return self._cache[year]

    def sites(self) -> list[str]:
        out = []
        for year in ("2016", "2017"):
            if glob.glob(str(self.folder / f"*_{year}.csv")):
                out += [f"{year}_{c.replace(' ', '')}" for c in self._frame(year).columns]
        # 2017 LG 27 and LG 28 are identical columns: count once.
        return [s for s in out if s != "2017_LG28"]

    def load(self, site: str) -> pd.DataFrame:
        year, col = site.split("_")
        d = self._frame(year)
        col = col.replace("LG", "LG ")
        kw = _hourly(d[col])
        return pd.DataFrame({"kw": kw.values, "temp_c": np.nan}, index=kw.index)


@dataclass
class CossmicSource:
    """OPSD/CoSSMic: small industrial sites in Konstanz (DE), 15-min cumulative kWh, 2015–2017."""
    path: Path = OPEN / "opsd_cossmic/household_data_15min_singleindex.csv"
    country: str = "DE"
    name: str = "cossmic"

    def available(self) -> bool:
        return self.path.is_file()

    def sites(self) -> list[str]:
        return ["industrial1", "industrial3"]   # industrial2 is ~1.5 kW with a battery: not a factory

    def load(self, site: str) -> pd.DataFrame:
        col = f"DE_KN_{site}_grid_import"
        d = pd.read_csv(self.path, usecols=["utc_timestamp", col]).dropna()
        idx = pd.to_datetime(d["utc_timestamp"], utc=True).dt.tz_convert("Europe/Berlin").dt.tz_localize(None)
        energy = pd.Series(d[col].astype(float).values, index=idx)
        kw = (energy.diff() * 4).clip(lower=0)            # cumulative kWh per 15 min -> kW
        kw = _hourly(kw.iloc[1:])
        return pd.DataFrame({"kw": kw.values, "temp_c": np.nan}, index=kw.index)


@dataclass
class MtuSource:
    """MTU Ireland manufacturing plant: main incomer mi_a, 15-min, Jun–Dec 2025 (7 months)."""
    folder: Path = OPEN / "mtu_ireland"
    country: str = "IE"
    name: str = "mtu"

    def _dir(self) -> Path | None:
        hits = glob.glob(str(self.folder / "*" / "data_csv" / "asset_id=mi_a"))
        return Path(hits[0]) if hits else None

    def available(self) -> bool:
        return self._dir() is not None

    def sites(self) -> list[str]:
        return ["mi_a"]

    def load(self, site: str) -> pd.DataFrame:
        files = glob.glob(str(self._dir() / "**" / "*.csv"), recursive=True)
        d = pd.concat(pd.read_csv(f, usecols=["Phase", "window_start_utc", "Demand_kW"]) for f in files)
        d = d[d.Phase == "ALL"] if (d.Phase == "ALL").any() else d
        s = d.groupby("window_start_utc")["Demand_kW"].sum()
        s.index = pd.to_datetime(s.index, utc=True).tz_convert("Europe/Dublin").tz_localize(None)
        kw = _hourly(s[s.index >= "2025-06-01"])
        return pd.DataFrame({"kw": kw.values, "temp_c": np.nan}, index=kw.index)


_ALIASES = {"timestamp": ("timestamp", "tid", "datum", "time", "date", "tidpunkt"),
            "site_id": ("site_id", "site", "anläggning", "anlaggning", "anläggnings-id", "meter_id"),
            "kwh": ("kwh", "energy_kwh", "förbrukning", "forbrukning", "förbrukning (kwh)", "kwh_15m"),
            "temp_c": ("temp_c", "temperature", "temperatur", "temp")}


def _read_meter_csv(path) -> pd.DataFrame:
    """Read a meter export in either international (',' + '.') or Swedish (';' + ',') format."""
    with open(path, encoding="utf-8-sig") as fh:
        head = fh.readline()
    swedish = head.count(";") > head.count(",")
    d = pd.read_csv(path, sep=";" if swedish else ",", decimal="," if swedish else ".", encoding="utf-8-sig")
    rename = {}
    for col in d.columns:
        key = col.strip().lower()
        for std, names in _ALIASES.items():
            if key in names:
                rename[col] = std
    d = d.rename(columns=rename)
    missing = {"timestamp", "kwh"} - set(d.columns)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)} (need timestamp, site_id, kwh[, temp_c])")
    if "site_id" not in d:
        d["site_id"] = Path(path).stem
    for col in ("kwh", "temp_c"):
        if col in d and d[col].dtype == object:
            d[col] = pd.to_numeric(d[col].astype(str).str.replace(",", ".").str.replace(" ", ""), errors="coerce")
    return d


@dataclass
class CsvSource:
    """Generic meter export, e.g. Johan's data: CSV files with columns
    ``timestamp, site_id, kwh[, temp_c]`` (15-min or hourly; kWh per interval).

    The interval length is read from the timestamps, so kWh -> kW works for both.
    Timestamps with an offset are converted to Swedish local time. Default folder
    ``data/customer/`` (gitignored).
    """
    folder: Path = ROOT / "data/customer"
    country: str = "SE"
    name: str = "csv"

    def _frame(self) -> pd.DataFrame:
        files = sorted(glob.glob(str(self.folder / "*.csv")))
        if not files:
            raise ValueError(f"No CSV files in {self.folder}")
        return pd.concat(_read_meter_csv(f) for f in files)

    def available(self) -> bool:
        return self.folder.is_dir() and bool(glob.glob(str(self.folder / "*.csv")))

    def sites(self) -> list[str]:
        return sorted(self._frame()["site_id"].astype(str).unique())

    def load(self, site: str) -> pd.DataFrame:
        d = self._frame()
        d = d[d["site_id"].astype(str) == site]
        if d.empty:
            raise ValueError(f"Unknown site {site}")
        stamp = d["timestamp"].astype(str)
        if stamp.str.contains(r"(?:Z|[+-]\d\d:?\d\d)$").any():
            idx = pd.to_datetime(stamp, utc=True, format="mixed")
        else:   # local Swedish time; the repeated DST hour collapses into one hour
            idx = pd.to_datetime(stamp, format="mixed", dayfirst=not stamp.iloc[0][:4].isdigit())
        if getattr(idx.dt, "tz", None) is not None:
            idx = idx.dt.tz_convert("Europe/Stockholm").dt.tz_localize(None)
        kwh = pd.Series(d["kwh"].astype(float).values, index=idx.values).sort_index()
        step_h = pd.Series(kwh.index).diff().dt.total_seconds().median() / 3600
        kw = _hourly(kwh / step_h)
        temp = (_hourly(pd.Series(d["temp_c"].astype(float).values, index=idx.values)).reindex(kw.index).values
                if "temp_c" in d else np.nan)
        return pd.DataFrame({"kw": kw.values, "temp_c": temp}, index=kw.index)


def get_source(name: str, **kw):
    sources = {"sintef": SintefSource, "kit": KitSource, "cossmic": CossmicSource, "mtu": MtuSource, "csv": CsvSource}
    if name not in sources:
        raise ValueError(f"Unknown meter source {name}; choose from {sorted(sources)}")
    return sources[name](**kw)


def in_size_range(df: pd.DataFrame, lo_kw: float = 50, hi_kw: float = 2000) -> bool:
    peak = float(df["kw"].max())
    return lo_kw <= peak <= hi_kw
