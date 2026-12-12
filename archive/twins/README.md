# Digital twins: peak engine (data-driven)

Everything that can change is data, not code.

| What | File |
|---|---|
| Sites, assets, schedules (baseline + smart) | `config/sites/<site>.json` |
| Grid tariffs as billing rules | `config/tariffs.json` |
| Price file, dates, zone, EUR/SEK | `config/scenario.json` |
| Asset physics (compressor, oven, cold store, ...) | `assets.py` |
| Engine: simulate, bill, write outputs | `engine.py` |
| Wireframe UI (open in a browser, no server) | `wireframe/index.html` |

Run: `python3 twins/engine.py` (all sites) or `python3 twins/engine.py bakery` (one site, skips demo.json).
Outputs: `out/engine/<site>/timeseries_15min.csv`, `out/engine/<site>/summary.json`, `out/engine/demo.json` + `demo.js`.

## Add a site
Copy a JSON in `config/sites/`, change assets. Each asset: `model` (function in `assets.py`), `class`
(fixed / shiftable / storable / interruptible), `params`, and a `baseline` and `smart` schedule.
Schedule keys per model: `on`/`off` (most), `melts` (induction_furnace), `plug` (charger),
`defrost_at` / `coast` (cold_store), `heat_windows` + `draw` (hot_water_tank), `also` (second window for flat), `speed` (fans).
`always_on: true` runs the asset on non-production days too.

## Status
- Smart schedules are hand-written in the configs (the plan an optimizer would output). Next: an optimizer that writes `smart` itself.
- Sites and assets are typical values, not a real customer. Prices are real (SE4, ENTSO-E via Rebase).
- Lesson in `food.json`: coasting a freezer through production causes a rebound peak; with hourly billing keep defrost out of production instead.
- `twins.py` is the older flat-power version (kept for reference).
