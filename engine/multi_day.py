"""Rolling weekday simulations with separate baseline and optimized billing state."""
from datetime import date, timedelta
import numpy as np
from . import baseline, data_loader, optimizer, tariffs


def simulate_month(template: dict, tariff: dict, subscribed_kw: float,
                   start: str = "2026-12-01", end: str = "2026-12-11") -> dict:
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    if last < first or (last - first).days > 31:
        raise ValueError("invalid simulation period")
    histories = {"baseline": [], "smart": []}
    daily = []
    day = first
    while day <= last:
        if day.weekday() < 5:
            date_text = day.isoformat(); market = data_loader.load_day(date_text)
            before = baseline.simulate(template)
            prior = histories["smart"]
            previous_peaks = []
            for previous in prior:
                h = np.asarray(previous["total"]).reshape(24, 4).mean(axis=1)
                window = tariff["window"]
                previous_peaks.append(float(h[window[0]:window[1]].max()))
            state = {"subscribed_kw": float(subscribed_kw), "mtd_top_peaks": sorted(previous_peaks, reverse=True)[:tariff["top_k"]],
                     "mtd_max_hour": max((max(np.asarray(x["total"]).reshape(24, 4).mean(axis=1)) for x in prior), default=0)}
            after = optimizer.optimize(template, tariff, market, date_text, state)
            for name, schedule in (("baseline", before), ("smart", after)):
                histories[name].append({"date": date_text, "total": schedule["total"], "spot": market["spot"]})
            daily.append({"date": date_text,
                          "baseline_peak_kw": float(max(np.asarray(before["total"]).reshape(24, 4).mean(axis=1))),
                          "smart_peak_kw": float(max(np.asarray(after["total"]).reshape(24, 4).mean(axis=1)))})
        day += timedelta(days=1)
    if not daily:
        raise ValueError("simulation period has no weekdays")
    return {"days": daily, "histories": histories, "baseline": tariffs.bill(tariff, histories["baseline"], subscribed_kw),
            "smart": tariffs.bill(tariff, histories["smart"], subscribed_kw),
            "simulated_weekdays": len(daily), "start": start, "end": end,
            "assumption": "Weekdays only; billing comparison uses the simulated period, not a complete month."}
