# Fixathon Skåne 2026 – Team 4, Energy & Sustainable Industry

Load shifting for small and medium manufacturers: read a factory's power use, predict tomorrow's peaks and prices, and tell the operator when to run each machine. No battery, no investment.

## Contents
- `sim/simulate_factory.py` – simulation of a 2-shift plastics factory on real SE4 day-ahead prices (1–11 Dec 2026). Baseline (everything starts at 06:00) vs smart (staggered starts, flexible loads in cheap quarter-hours).
- `sim/out/` – results: `timeseries.csv` (15-min, per machine), `summary.json`, `machines.json`.
- `data/raw/prices/` – SE1/SE3/SE4 day-ahead prices, Dec 2025–Dec 2026, 15-min (ENTSO-E via Rebase Grid API).
- `data/fetch_raw.py` – downloads the other raw data (SMHI, Open-Meteo, JRC, OSM, Fixathon materials). Not committed: too large.
- `notes/optimization_catalogue.md` – what can be optimized, from compressors to bakeries to heavy industry.

## Run
```
python3 sim/simulate_factory.py
```
Assumptions (peak fee, subscribed power, overuse penalty, exchange rate) are at the top of the script and labelled. The factory and machines are simulated; the prices are real.
