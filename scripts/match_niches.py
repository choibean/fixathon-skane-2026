"""Match each core niche to the real single-site meter whose winter weekday load curve best fits
the Danish industry profile (Energinet ConsumptionDK3619IndustryHour). Writes
engine/automation/results/niche_matches.json and notes/niche_matching.md.

Profile = mean hourly kW on winter (Nov-Feb) weekdays, divided by its own mean (shape only).
Score = Pearson r of the 24-h shapes; candidates outside the niche's size band are excluded.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from engine.automation.meter_data import get_source

ROOT = Path(__file__).resolve().parents[1]
ENERGINET = ROOT / "data/raw/energinet/dk_industry_hour_CG_CH_S.csv"
NICHES = {  # niche: (DK36 code, industry name, size band of the yearly peak in kW)
    "injection_moulding": ("CG", "Plast-, glas- og betonindustri (plastics, glass, concrete)", (80, 600)),
    "heat_treatment": ("CH", "Metalindustri (metal industry)", (300, 1500)),
    "industrial_laundry": ("S", "Andre serviceydelser (other services, incl. laundries)", (80, 600)),
}
WINTER = (11, 12, 1, 2)


def shape(kw: pd.Series) -> tuple[np.ndarray, float]:
    """(24-h winter-weekday shape normalised to mean 1, weekend/weekday energy ratio)."""
    kw = kw.dropna()
    w = kw[kw.index.month.isin(WINTER)]
    wd = w[w.index.dayofweek < 5]
    prof = wd.groupby(wd.index.hour).mean().reindex(range(24)).to_numpy(float)
    we = w[w.index.dayofweek >= 5]
    ratio = float(we.mean() / wd.mean()) if len(we) and wd.mean() > 0 else np.nan
    return prof / np.nanmean(prof), ratio


def hourly(df: pd.DataFrame) -> pd.Series:
    s = df["kw"]
    return s.resample("1h").mean() if (s.index[1] - s.index[0]) < pd.Timedelta("1h") else s


def candidates():
    seen = []
    for src in ("kit",):   # one dataset for everything: KIT 50 German industrial plants (Zenodo 3899018)
        try:
            s = get_source(src)
            ids = s.sites()
        except Exception as e:
            print("skip", src, e); continue
        for sid in ids:
            try:
                h = hourly(s.load(sid))
            except Exception:
                continue
            if h.dropna().empty or h.index.month.isin(WINTER).sum() < 24 * 30:
                continue
            prof, ratio = shape(h)
            if np.isnan(prof).any():
                continue
            if any(len(x) == len(h) and np.allclose(x.to_numpy(), h.to_numpy(), equal_nan=True) for x in seen):
                print("duplicate meter, counted once:", src, sid)   # LG27 and LG28 (2017) are identical
                continue
            seen.append(h)
            w = h[h.index.month.isin(WINTER) & (h.index.dayofweek < 5)]
            typical = float(w.groupby(w.index.date).max().median())   # typical winter weekday peak (size)
            yield {"source": src, "site": str(sid), "peak_kw": round(float(h.max()), 1), "typical_kw": round(typical, 1),
                   "profile": prof, "we_ratio": ratio}


def _ref(night, day, start, end):
    """A reference weekday shape (our assumption): ``night`` share outside start-end, ``day`` inside."""
    return np.array([day if start <= h < end else night for h in range(24)], float)


# Used until the Energinet industry file is on disk: typical weekday shapes of each niche (assumption).
REFERENCE = {"injection_moulding": _ref(0.45, 1.0, 6, 22),    # 2 shifts, barrels and chillers idle at night
             "heat_treatment": _ref(0.70, 1.0, 6, 22),        # furnaces hold temperature around the clock
             "industrial_laundry": _ref(0.15, 1.0, 7, 17)}    # one day shift, washers and dryers off at night


def sectors():
    if not ENERGINET.is_file():
        return {n: {"profile": p / p.mean(), "we_ratio": float("nan"), "hours": 0, "basis": "reference"}
                for n, p in REFERENCE.items()}
    d = pd.read_csv(ENERGINET)
    d["time"] = pd.to_datetime(d["time_dk"])
    out = {}
    for niche, (code, name, _) in NICHES.items():
        s = d[d["dk36_code"] == code].set_index("time")["consumption_mwh"].astype(float)
        prof, ratio = shape(s)
        out[niche] = {"profile": prof, "we_ratio": ratio, "hours": int(len(s)), "basis": "energinet"}
    return out


def main():
    sec = sectors()
    cands = list(candidates())
    print(len(cands), "candidate sites")
    all_rows = {}
    result, md = {}, ["# Niche matching: real factory meters vs Danish industry profiles", "",
                      "Industry profile: Energinet ConsumptionDK3619IndustryHour (hourly Danish consumption per DK36 industry, "
                      "Dec 2025-Nov 2026). Shape = mean hourly load on winter (Nov-Feb) weekdays / its mean. "
                      "Score = Pearson r of the 24-h shapes, among the KIT 50 German industrial plants (Zenodo 3899018, CC BY 4.0, "
                      "15-min, one full year each) in the niche's size band; LG27/LG28 2017 are identical and counted once. "
                      "Written by scripts/match_niches.py.", ""]
    for niche, (code, name, (lo, hi)) in NICHES.items():
        p = sec[niche]["profile"]
        rows = []
        for c in cands:
            if not lo <= c["typical_kw"] <= hi:
                continue
            r = float(np.corrcoef(p, c["profile"])[0, 1])
            rows.append({**{k: v for k, v in c.items() if k != "profile"}, "r": round(r, 3),
                         "we_ratio": None if np.isnan(c["we_ratio"]) else round(c["we_ratio"], 2)})
        rows.sort(key=lambda x: -x["r"])
        all_rows[niche] = rows
        result[niche] = {"dk36": code, "industry": name, "basis": sec[niche]["basis"], "sector_we_ratio": round(sec[niche]["we_ratio"], 2),
                         "size_band_kw": [lo, hi], "n_candidates": len(rows), "best": rows[0], "top3": rows[:3],
                         "sector_profile": [round(x, 3) for x in p]}
        basis = ("Danish industry curve (Energinet)" if sec[niche]["basis"] == "energinet"
                 else "OUR REFERENCE weekday shape (assumption; Energinet check pending)")
        md += [f"## {niche.replace('_', ' ').capitalize()} ← DK36 {code} {name}", "", f"Matched against: {basis}", "",
               f"Size band {lo}-{hi} kW · {len(rows)} candidates · sector weekend/weekday = {sec[niche]['we_ratio']:.2f}", "",
               "| Rank | Source | Site | Typical weekday peak kW | Year peak kW | r | Weekend/weekday |", "|---|---|---|---|---|---|---|"]
        md += [f"| {i+1} | {x['source']} | {x['site']} | {x['typical_kw']:.0f} | {x['peak_kw']:.0f} | {x['r']:.2f} | {x['we_ratio']} |" for i, x in enumerate(rows[:3])]
        md += [""]
        print(niche, [(x["source"], x["site"], x["peak_kw"], x["r"]) for x in rows[:3]])
    # Each niche gets a different plant: assign greedily by r (best pair first).
    taken, pairs = set(), sorted(((x["r"], n, x["site"]) for n, rs in all_rows.items() for x in rs), reverse=True)
    for r, n, site in pairs:
        if "assigned" in result[n] or site in taken:
            continue
        result[n]["best"] = next(x for x in all_rows[n] if x["site"] == site); result[n]["assigned"] = True; taken.add(site)
    md += ["## Chosen (each niche a different plant)", "", "| Niche | KIT plant | Typical weekday peak kW | r |", "|---|---|---|---|"]
    md += [f"| {n} | {v['best']['site']} | {v['best']['typical_kw']:.0f} | {v['best']['r']:.2f} |" for n, v in result.items()]
    (ROOT / "engine/automation/results/niche_matches.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    (ROOT / "notes/niche_matching.md").write_text("\n".join(md))


if __name__ == "__main__":
    main()
