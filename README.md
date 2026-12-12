# Fixathon Skåne 2026 – Team 4, Energy & Sustainable Industry

> **Where to build:** everything new goes in `engine/`, `api/` and `web/`, following [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md).
> **The digital twin:** one plastics factory, defined in [`engine/config/templates/plastics_factory.json`](engine/TWIN.md). Everyone builds on that one.
> Older prototypes (`sim/`, `twins/`, `twin/`) are in [`archive/`](archive/README.md): reference only.


Load shifting for small and medium manufacturers: read a factory's power use, predict tomorrow's peaks and prices, and tell the operator when to run each machine. No battery, no investment.

## Contents
- `sim/simulate_factory.py` – simulation of a 2-shift plastics factory on real SE4 day-ahead prices (1–11 Dec 2026). Baseline (everything starts at 06:00) vs smart (staggered starts, flexible loads in cheap quarter-hours).
- `sim/out/` – results: `timeseries.csv` (15-min, per machine), `summary.json`, `machines.json`.
- `data/raw/prices/` – SE1/SE3/SE4 day-ahead prices, Dec 2025–Dec 2026, 15-min (ENTSO-E via Rebase Grid API).
- `data/fetch_raw.py` – downloads the other raw data (SMHI, Open-Meteo, JRC, OSM, Fixathon materials). Not committed: too large.
- `Grill-me.md` – the product in one paragraph (technical).
- `notes/product.md` – product definition: customer, problem, what it does, demo scope.
- `notes/pitch_outline.md` – slide outline plus market and impact estimate.
- `notes/machine_profiles.md` – typical power profiles per asset and the recommended start-up sequence.
- `notes/tariffs_and_factcheck.md` – real 2026 business grid tariffs (Kraftringen, Öresundskraft, Kalmar, Karlshamn, Växjö, E.ON) and the Kosta/Orrefors fact-check.
- `notes/bankruptcy_research.md` – what is (and isn't) known about bankruptcies and layoffs from energy bills; pitch-safe lines.
- `notes/optimization_catalogue.md` – what can be optimized, from compressors to bakeries to heavy industry.
- `data/raw/grid_stress/` – SE4 imbalance prices Nov–Dec 2026 (grid-stress signal).

## Status / next steps
- Simulation uses Kraftringen's real 2026 tariff; scheduling is a simple stagger. Next: a real optimizer (minimize billing peak under asset constraints) and asset flexibility classes (shiftable / storable / interruptible / fixed).
- Forecast model not built yet (idea: train on the UCI steel plant 15-min data, `data/fetch_raw.py` downloads it).
- Biggest data gap: one real customer's meter export (anonymized, with permission).

## Run
```
python3 archive/sim/simulate_factory.py
```
Assumptions (peak fee, subscribed power, overuse penalty, exchange rate) are at the top of the script and labelled. The factory and machines are simulated; the prices are real.
