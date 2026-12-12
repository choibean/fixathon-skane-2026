"""Build showcase/data.js from the ONE twin template + real SE4 data. Run: python3 showcase/build_data.py"""
import json, os
from datetime import datetime, timedelta
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DAY = "2026-12-09"  # a weekday with a real grid-stress spike at 08:00
EUR_SEK = 11.0

def series(path, scale=1.0):
    out = [None] * 96
    for p in json.load(open(os.path.join(R, path)))["points"]:
        t = (datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")) + timedelta(hours=1)).replace(tzinfo=None)
        if t.strftime("%Y-%m-%d") == DAY and p["value"] is not None:
            out[(t.hour * 60 + t.minute) // 15] = round(p["value"] * scale, 3)
    for i in range(96):  # fill gaps (hourly series) forward
        if out[i] is None: out[i] = out[i - 1] if i else 0
    return out

data = {
    "day": DAY,
    "template": json.load(open(os.path.join(R, "engine/config/templates/plastics_factory.json"))),
    "price_sek_kwh": series("data/raw/prices/SE-SE4.json", EUR_SEK / 1000),
    "upreg_eur_mwh": series("data/raw/rebase/SE-SE4/esett__price.imbalance.single_price_imbalance_settlement.up_regulation_price.json"),
    "se4_load_mw": series("data/raw/rebase/SE-SE4/entsoe__consumption.realised_load.total_load.json"),
    "se4_wind_mw": series("data/raw/rebase/SE-SE4/entsoe__production.realised_output.actual_generation_per_type.wind_onshore.json"),
    "sources": "Prices: ENTSO-E day-ahead via Rebase Grid API. Grid stress: eSett up-regulation price via Rebase. SE4 load and wind: ENTSO-E via Rebase. EUR/SEK 11 (assumption). Factory: engine/config/templates/plastics_factory.json (simulated).",
}
open(os.path.join(R, "showcase", "data.js"), "w").write("window.SHOWCASE=" + json.dumps(data, ensure_ascii=False) + ";\n")
print("ok", DAY, "price max", max(data["price_sek_kwh"]), "upreg max", max(data["upreg_eur_mwh"]), "load max", max(data["se4_load_mw"]))
