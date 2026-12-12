"""Export real SE4 15-min prices (local time, SEK/kWh) for the twin page -> twin/data.js.

Run: python3 twin/build_data.py
"""
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "data", "raw", "prices", "SE-SE4.json")
EUR_SEK = 11.0  # ASSUMPTION, same as sim/
TZ = ZoneInfo("Europe/Stockholm")

pts = json.load(open(SRC))["points"]
days = {}
for p in pts:
    if p["value"] is None:
        continue
    t = datetime.fromisoformat(p["valid_time"].replace("Z", "+00:00")).astimezone(TZ)
    q = (t.hour * 60 + t.minute) // 15
    days.setdefault(t.strftime("%Y-%m-%d"), [None] * 96)[q] = round(p["value"] * EUR_SEK / 1000, 3)

out = {}
for d, arr in sorted(days.items()):
    if None in arr[:4] and arr.count(None) > 8:
        continue  # incomplete day
    last = next(v for v in arr if v is not None)
    fixed = []
    for v in arr:  # DST gaps: carry previous quarter
        last = v if v is not None else last
        fixed.append(last)
    out[d] = fixed

with open(os.path.join(HERE, "data.js"), "w") as f:
    f.write("// Real SE4 day-ahead prices, SEK/kWh, 15-min, local time. Source: ENTSO-E via Rebase Grid API. EUR/SEK 11.0.\n")
    f.write("window.PRICES=" + json.dumps(out, separators=(",", ":")) + ";\n")
print(len(out), "days", min(out), "to", max(out), file=sys.stderr)
