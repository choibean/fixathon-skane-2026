# Fixathon Skåne 2026 – Team 4, Energy & Sustainable Industry

> **Where to build:** everything new goes in `engine/`, `api/` and `web/`, following [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md).
> **The digital twin:** one plastics factory, defined in [`engine/config/templates/plastics_factory.json`](engine/TWIN.md). Everyone builds on that one.
> Older prototypes (`sim/`, `twins/`, `twin/`) are in [`archive/`](archive/README.md): reference only.


## The idea: convert the peaks into income
A factory's power peaks are a cost today. We turn them into money three ways:
1. **Avoid** the peak: lower grid fees (the few hours a month that set the bill).
2. **Move** energy to cheap SE4 hours.
3. **Sell** the movable kW, pooled across many sites, to E.ON's local flex markets when the grid needs it.

How: we find the **peak**, anticipate tomorrow's (**anticipated peak**), know **what you can move** (critical systems never touched), and do the **load shifting**: AI proposes, the owner approves, the site's own controls carry it out. Pricing: a percentage of measured savings, so no savings, no fee.

Real-data basis (38 real companies billed with Swedish 2026 tariffs, see [`notes/real_factory_data.md`](notes/real_factory_data.md)): Skåne ≈14–76 MSEK/yr in avoidable peak fees and 9–18 MW freed; Sweden ≈60–420 MSEK/yr and 50–130 MW (our estimates). Details and decisions: [`HANDOFF.md`](HANDOFF.md).

Load shifting for small and medium manufacturers: read a factory's power use, predict tomorrow's peaks and prices, and plan when each flexible load runs. No battery, no investment.

## Contents
- `archive/sim/simulate_factory.py` – simulation of a 2-shift plastics factory on real SE4 day-ahead prices (1–11 Dec 2026). Baseline (everything starts at 06:00) vs smart (staggered starts, flexible loads in cheap quarter-hours).
- `archive/sim/out/` – results: `timeseries.csv` (15-min, per machine), `summary.json`, `machines.json`.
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
- Simulation uses Kraftringen's real 2026 tariff; scheduling is a simple stagger. The app in `engine/` adds the real optimizer and asset flexibility classes.
- Biggest data gap: one real customer's meter export (anonymized, with permission).

## Interactive peak-management demo

Run `npm run dev` from the project root, then open http://localhost:5173. The first run installs the Python and frontend dependencies if needed; Python 3.12 or 3.13, `uv`, and Node.js are required. For a production frontend, run `npm --prefix web run build` and start `.venv/bin/uvicorn api.main:app`; the API serves the built app on http://127.0.0.1:8000. Run the Python checks with `.venv/bin/pytest`.

The engine uses synthetic factory assets and schedules with observed SE4 day-ahead and imbalance prices published by the ENTSO-E Transparency Platform via Rebase Grid API. Market data are converted at an assumed 11 SEK/EUR. Billing and annual projections are illustrations, not invoices: the December run covers only 1–11 December, annual results assume 250 representative production weekdays, and VAT, energy tax, supplier margins and fixed customer fees are excluded. The 2027 Kalmar transfer rates are used as a proxy; Öresundskraft's power/add-on tariff column is uncertain, and the Kraftringen subscription ratchet is an approximation. See `notes/tariffs_and_factcheck.md` for sources and qualifications.

Optimization has a one-second solver limit and a 2% requested MIP gap; a feasible schedule may not be proven globally optimal, and the dashboard displays the reported gap. The rolling simulation excludes weekends for every template, including 24/7 cold storage; the day view applies the selected template on weekends rather than modeling closures. The month-to-date state is derived from earlier simulated weekdays unless explicitly supplied to the API. The six-month Kraftringen ratchet cannot be calculated from this partial-month dataset, so billing holds the entered subscription fixed. Thermal parameters are synthetic; some heating buffers use generic stored-energy units rather than measured temperatures.

The disaggregator illustrates plausible asset allocations from an aggregate meter; accurate aggregate fit does not prove that individual machine loads have been identified. Submeter data in the demo are synthetic. Optional LLM rewriting is off unless explicitly requested via the API and a provider key is configured.

The original standalone simulation remains available with `python3 archive/sim/simulate_factory.py`.
