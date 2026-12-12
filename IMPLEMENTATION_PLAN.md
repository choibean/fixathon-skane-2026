# Implementation Plan: Software-Only Peak-Management Engine (Fixathon Skåne 2026)

> **Positioning (team decision, 2026-12-12):** The technology exists: ABB and others sell energy management, drives and controllers to large industry. What small and mid-sized businesses lack is **execution**: no energy manager, they don't know their power contract, and nobody connects meter, machines and production plan. **We are the execution layer for small businesses**: we find their contract, find their peaks, and tell the operator exactly what to do tomorrow, on the equipment they already have (ABB drives and controllers included). Complement to ABB, not a competitor. Track 2A (ABB), using Rebase data.

This document is the complete technical blueprint and step-by-step execution plan for the **Fixathon Skåne 2026** MVP. It builds directly on the existing repository data (`data/raw/prices/SE-SE4.json`, `data/raw/grid_stress/SE4_insufficient_balance_entsoe.json`, `notes/tariffs_and_factcheck.md`) and upgrades `sim/simulate_factory.py` into a generic, constraint-based peak-management engine with an interactive web demo.

---

## 1. System Architecture & Repository Layout

### High-Level Data Flow

```mermaid
flowchart LR
    A["Raw Data<br/>SE4 Prices + Imbalance<br/>(Rebase / ENTSO-E)"] --> B["Engine Core<br/>(Python + SciPy HiGHS)"]
    C["Sector Templates<br/>Plastics / Bakery / Cold Store<br/>(JSON)"] --> B
    D["DSO Tariff Rules<br/>Kraftringen / Öresundskraft / Kalmar<br/>(JSON)"] --> B
    B --> E["State-Aware MILP Optimizer"]
    B --> F["Monte Carlo Peak-Risk Forecaster<br/>(N=200 scenarios)"]
    B --> G["Constrained Meter Disaggregator<br/>(Partial Submeter + NILM)"]
    B --> H["3-Layer Savings & Billing Engine"]
    E --> I["Operator Plan Generator<br/>(Deterministic + Optional LLM, EN/SV)"]
    E & F & G & H & I --> J["FastAPI Server<br/>(/api/*)"]
    J --> K["Vite + React Interactive Web UI<br/>(Drag-to-Shift, Grid Stress, NILM, Phone)"]
```

### Target Directory Structure

```text
fixathon-skane-2026/
├── pyproject.toml                   # uv project: fastapi, uvicorn, scipy, numpy, pydantic, httpx
├── engine/
│   ├── __init__.py
│   ├── models.py                    # Pydantic schemas: Asset, Precedence, Template, Tariff, Schedule, Overrides
│   ├── data_loader.py               # Load SE4 15-min spot prices & imbalance grid-stress series
│   ├── tariffs.py                   # Declarative billing engine (Kraftringen, Öresundskraft, Kalmar)
│   ├── baseline.py                  # Unoptimized baseline simulator (all shift loads at shift start)
│   ├── optimizer.py                 # State-aware SciPy HiGHS MILP (4 classes + precedence + overrides)
│   ├── multi_day.py                 # Rolling Dec 1–11 simulation tracking month-to-date peak state
│   ├── forecaster.py                # Monte Carlo (N=200) load & P(new billing peak) forecaster
│   ├── disaggregator.py             # Partial-submeter lock-in + constrained QP/MILP NILM solver
│   ├── savings.py                   # Honest 3-layer savings (today / Dec month / tariff-accurate annual)
│   ├── operator_plan.py             # Deterministic plain-language plan (EN/SV) + optional LLM rewrite
│   ├── demo/
│   │   ├── make_customers.py        # Generates the 3 FAKE demo customers (meter CSV + contract + machine form + hidden truth)
│   │   ├── onboarding.py            # Meter CSV in -> last year's peaks, peak fees paid, savings with our plan
│   │   ├── pilot.py                 # 8-week pilot simulation (Jan-Feb 2026): observe, then daily plans with partial follow-through
│   │   └── customers/               # Generated fake customer packs (clearly labelled FAKE)
│   └── config/
│       ├── tariffs.json             # Kraftringen, Öresundskraft, Kalmar 2026 rules
│       └── templates/
│           ├── plastics_factory.json
│           ├── commercial_bakery.json
│           └── cold_storage.json
├── api/
│   ├── __init__.py
│   └── main.py                      # FastAPI app serving /api/* (and built frontend in prod)
├── web/                             # Vite + React + TypeScript + Tailwind
│   ├── package.json
│   ├── vite.config.ts               # Proxy /api -> http://127.0.0.1:8000
│   └── src/
│       ├── App.tsx
│       ├── api/client.ts            # Typed fetch wrappers
│       ├── components/
│       │   ├── TopBar.tsx           # Sector template, DSO tariff, date picker, Re-optimize CTA
│       │   ├── LoadTimelineChart.tsx # Interactive SVG/canvas chart: baseline vs smart, SE4 stress, drag-to-shift
│       │   ├── MachineGanttDrag.tsx # Per-machine draggable start bars + constraint violation badges
│       │   ├── SavingsCards.tsx     # 3-layer honest savings + tariff breakdown
│       │   ├── PeakRiskPanel.tsx    # Hourly P(new billing peak) bars + p10/p50/p90 fan
│       │   ├── OperatorPhone.tsx    # SMS/WhatsApp phone mockup + EN/SV toggle
│       │   ├── DisaggregationTab.tsx # Toggle submeters, inspect NILM reconstruction + residual error
│       │   ├── OnboardingTab.tsx    # Pick a fake customer / upload CSV -> "you paid X, with us Y"
│       │   └── PilotTab.tsx         # 8-week pilot: weekly savings bars, cumulative SEK, pilot report
├── tests/
│   ├── test_tariffs.py
│   ├── test_optimizer.py
│   ├── test_forecaster.py
│   └── test_disaggregator.py
└── scripts/
    └── dev.sh                       # One-command startup (FastAPI + Vite)
```

---

## 2. Data Schemas & Domain Contracts

### 2.1 Time Grid Convention
- **Resolution**: 15-minute slots (`Q = 15`), `T = 96` slots per day (`q = 0` is `00:00`, `q = 95` is `23:45` local CET `UTC+1`).
- **Billing Hour Mapping**: Every hour `h ∈ {0..23}` aggregates 4 quarter-hours `q ∈ {4h, 4h+1, 4h+2, 4h+3}`. Hourly mean power is `P_h = (1/4) * sum_{q=4h}^{4h+3} P_q` (matching Swedish DSO hourly billing rules).
- **Real Market Data (`engine/data_loader.py`)**:
  - `data/raw/prices/SE-SE4.json`: Rebase Grid API format (`points: [{valid_time, value}]`, `EUR/MWh`, `PT15M`). Convert to `SEK/kWh` via `value * EUR_SEK / 1000.0` (`EUR_SEK = 11.0`, labelled assumption).
  - `data/raw/grid_stress/SE4_insufficient_balance_entsoe.json`: same schema (`EUR/MWh`, `PT15M`). Compute **grid-stress spread** `spread_q = imbalance_sek_kwh[q] - spot_sek_kwh[q]`. Flag a slot as **Grid-Stressed** when `spread_q >= 0.40 SEK/kWh` or `imbalance_sek_kwh[q] >= 90th percentile` of the window.

### 2.2 Generic 4-Class Asset Schema (`engine/models.py`)
Every asset in every sector template shares the same base fields and discriminates on `flex_class`:

```json
{
  "id": "imm5",
  "name": "Injection Moulder 5",
  "category": "production",
  "flex_class": "shiftable | storable | interruptible | fixed",
  "rated_kw": 18.0,
  "startup_kw": 40.0,
  "startup_slots": 2,
  "duty_cycle": 1.0,
  "has_submeter": false,

  "shiftable": {
    "earliest_start_slot": 18,
    "latest_start_slot": 24,
    "run_slots": 64,
    "must_finish_by_slot": 88,
    "timer_capable": true
  },

  "storable": {
    "unit": "°C | bar | kWh",
    "capacity_kwh": 120.0,
    "state_min": 2.0,
    "state_max": 4.0,
    "state_init": 3.0,
    "state_target_end": 3.0,
    "charge_rate_per_slot": -0.45,
    "loss_rate_per_slot": 0.12,
    "ambient_sensitivity": 0.015,
    "allowed_slots": [0, 95],
    "charge_direction": "cooling | heating | energy",
    "daily_energy_kwh": 80.0
  },

  "interruptible": {
    "active_window": [24, 88],
    "curtailed_kw": 4.0,
    "max_pause_slots": 4,
    "min_uptime_slots": 4,
    "max_curtailments_per_day": 3
  },

  "fixed": {
    "active_window": [24, 88],
    "idle_kw": 2.0
  }
}
```

### 2.3 Cross-Asset Precedence Schema
Declared at the template level (`precedence: [...]`):

```json
{
  "predecessor_id": "comp1",
  "successor_id": "imm1",
  "min_lead_slots": 1,
  "description": "Compressor 1 must pre-fill air receiver before Moulder 1 starts"
}
```
Constraint semantics: `start_slot(successor) >= start_slot(predecessor) + min_lead_slots` (for `shiftable` pairs) or `state[predecessor, start_slot(successor)] >= required_state` (when predecessor is `storable`).

### 2.4 Sector Templates (`engine/config/templates/*.json`)
All three templates run through the **exact same engine**:

1. **`plastics_factory.json`** (Flagship — 2-shift `06:00–22:00`, weekday production):
   - `shiftable`: 6 Injection Moulders (`imm1–4`: 14 kW / 32 kW startup 2 slots; `imm5–6`: 18 kW / 40 kW startup 2 slots; barrel pre-heat timer window `04:30–06:00`), Compressor 1 & 2 (`18 kW / 30 kW startup`, `04:30–06:00`).
   - `storable`: Granule Dryer (`15 kW`, `150 kWh/day` dried resin buffer), Hot Water + Space Heat (`20 kW`, `80 kWh/day` thermal tank, `55–75 °C`), Regrind/Granulator (`12 kW`, `36 kWh/day` shift-only buffer).
   - `interruptible`: Process Chiller (`25 kW`, can coast to `8 kW` for up to 2 slots), Ventilation (`16 kW`, VSD step-down to `8 kW` for up to 2 slots).
   - `fixed`: Lighting & Office (`8 kW` during shift, `1.5 kW` night baseload).
   - `precedence`: `comp1` and `chill` must start at least 1 slot before `imm1–6`.
   - `default_submeters`: `["imm5", "chill"]` (demonstrates partial submetering).

2. **`commercial_bakery.json`** (Early shift `03:00–15:00`, Skåne bakery story):
   - `shiftable`: Deck Oven 1 & 2 (`32 kW` preheat for 3 slots, `16 kW` baking; "at temp by `05:00`"), Rack Oven 3 (`38 kW` preheat for 3 slots, `20 kW` baking; "at temp by `05:30`"), Spiral Mixers (`14 kW`, start `04:30–05:15`), Proofing Cabinet (`12 kW`, start `03:30–04:30`).
   - `storable`: Cold Room (`18 kW`, thermal mass `2.0–4.0 °C`, pre-cool overnight and coast through `07:00–09:00`), Hot Water Tank (`15 kW`, `60 kWh/day`, `55–80 °C`).
   - `interruptible`: Bakery Exhaust & HVAC (`14 kW`, VSD step-down to `6 kW`).
   - `fixed`: Packaging & Shop Lighting (`6 kW` `05:00–17:00`).
   - `precedence`: `mixer1` finishes/runs before `oven1–2` baking window; `proofer` leads `oven1`.

3. **`cold_storage.json`** (24/7 Cold-Storage Warehouse):
   - `storable`: Deep Freezer Hall (`55 kW`, `-22.0 to -18.0 °C`, heavy thermal mass, pre-cool in cheap night slots), Chilled Produce Hall (`35 kW`, `2.0–4.0 °C`), Forklift Fleet Chargers (`24 kW`, `120 kWh/day`, ready by `06:00`), EV Delivery Vans (`22 kW`, `88 kWh/day`, ready by `06:30`).
   - `shiftable`: Electric Defrost Cycle A & B (`28 kW` each, 3 slots duration, must run once per 24h — baseline runs at `08:00` & `14:00`, optimizer shifts outside `07:00–21:00`).
   - `interruptible`: Dock Air Curtains & Condensers (`18 kW`, can step down to `6 kW` for 2 slots).
   - `fixed`: Warehouse Controls & Lighting (`12 kW` 24/7).
   - `precedence`: `defrost_a` and `defrost_b` must not overlap (staggered by >= 4 slots).

### 2.5 Declarative Tariff Rules (`engine/config/tariffs.json`)
Grounded in `notes/tariffs_and_factcheck.md` (2026 SEK excl. VAT):

| DSO | `id` | Subscribed Fee | Monthly Power Fee | Peak Window | Averaging Rule | Overuse (`overuttag`) | Energy Transfer Fee | Winter Months |
|---|---|---|---|---|---|---|---|---|
| **Kraftringen Nät** | `kraftringen` | `110 SEK/kW/mo` (avg of 6 highest monthly hourly peaks) | `60 SEK/kW/mo` | Weekdays `07:00–21:00` | Top 3 hourly peaks on different weekdays | Soft ratchet (raises subscribed kW) | `0.07 + 0.05·spot` SEK/kWh | Nov–Mar (5 mo) |
| **Öresundskraft Elnät** | `oresundskraft` | `963 SEK/kW/yr` (`80.25/mo`) + `270 SEK/kW/yr` winter add-on | `40.4 SEK/kW/mo` (202/5 winter mo) | Weekdays `06:00–22:00` | Highest 1-hour mean per month | **2.0× subscription fee** (`+1926 SEK/kW/yr` marginal!) above `subscribed_kw` | `0.042 + 0.05·spot` SEK/kWh | Nov–Mar (5 mo) |
| **Kalmar Energi Elnät** | `kalmar` | `0` (no subscribed power) | `76.5 SEK/kW/mo` (all 12 mo) | Weekdays `06:00–20:00` | Top 3 hourly peaks on different weekdays | None | `0.0279 + 0.0747·spot` SEK/kWh | All 12 mo |

---

## 3. Mathematical Formulation of the State-Aware MILP (`engine/optimizer.py`)

We use **`scipy.optimize.milp`** (backed by the **HiGHS** C++ solver) with sparse CSC constraint matrices (`scipy.sparse.csc_matrix`). For `T = 96` slots and `12–16` assets, this produces ~600–1,200 variables and solves to global optimality in **30–180 ms**.

### 3.1 Decision Variables
- **Per-asset power**: `p[i, q] >= 0` (kW drawn by asset `i` in quarter-hour `q ∈ {0..95}`).
- **Shiftable assets**: binary start indicator `y[i, s] ∈ {0, 1}` for `s ∈ [earliest_start_slot, latest_start_slot]`:
  - Exactly one start slot: `sum_s y[i, s] == 1`
  - Power mapping: `p[i, q] == sum_s y[i, s] * profile_kw(i, q - s)` where `profile_kw(i, dt)` returns `startup_kw` for `0 <= dt < startup_slots`, `rated_kw * duty_cycle` for `startup_slots <= dt < run_slots`, else `0`.
  - **Manual override pinning**: if the user dragged asset `i` to slot `s*`, fix `y[i, s*] == 1` (and validate whether any precedence constraint is violated so the UI can flag it without crashing!).
- **Storable assets** (two clean modes under one unified state equation):
  - Continuous charge/run variable `u[i, q] ∈ [0, 1]` (or binary if discrete), with `p[i, q] == rated_kw[i] * u[i, q]`, and `u[i, q] == 0` outside `allowed_slots`.
  - State trajectory `S[i, q]` for `q ∈ {0..96}`:
    - `S[i, 0] == state_init`
    - `S[i, q+1] == S[i, q] + charge_rate * u[i, q] + loss_rate + ambient_sensitivity * (T_amb[q] - T_ref)`
    - Bounds: `state_min <= S[i, q] <= state_max` for all `q`, and end-of-day recovery `S[i, 96] >= state_target_end` (or `<=` for cooling).
    - If `daily_energy_kwh` is specified (e.g. dryer, forklift charging), enforce `sum_q p[i, q] * 0.25 == daily_energy_kwh`.
- **Interruptible assets**:
  - Binary curtailment indicator `c[i, q] ∈ {0, 1}` inside `active_window` (0 outside).
  - Power: `p[i, q] == rated_kw[i] - (rated_kw[i] - curtailed_kw[i]) * c[i, q]`.
  - Max consecutive pause: for every window of `max_pause_slots + 1` consecutive slots, `sum c <= max_pause_slots`.
  - Event start indicator `e[i, q] >= c[i, q] - c[i, q-1]`, `sum_q e[i, q] <= max_curtailments_per_day`.
  - Min uptime between curtailments: if `e[i, q] == 1`, then `c[i, q-1..q-min_uptime] == 0`.
- **Fixed assets**: `p[i, q]` fixed directly to `rated_kw` in `active_window`, `idle_kw` outside.
- **Precedence constraints**:
  - For shiftable pair `(pred, succ)` with `min_lead_slots = L`:
    `sum_s s * y[succ, s] >= sum_s s * y[pred, s] + L` (linear!).
  - Non-overlap pair (e.g. defrost A & B): `y[a, s_a] + y[b, s_b] <= 1` whenever `|s_a - s_b| < L`.

### 3.2 Hourly Mean & State-Aware Tariff Linearization
Let total site load in slot `q` be `P_q = sum_i p[i, q]`, and hourly mean load be:
`H_h = 0.25 * (P_{4h} + P_{4h+1} + P_{4h+2} + P_{4h+3})` for `h ∈ {0..23}`.

Pass the **Month-to-Date Billing State** into the optimizer:
- `subscribed_kw`: site's current subscribed power (e.g. `220 kW`).
- `mtd_top_peaks`: sorted list of top-K daily peaks recorded earlier this month (e.g. `[212, 205, 198]`). Let `floor_peak` be the K-th highest peak so far (`198 kW`, or `0` on day 1).
- `mtd_max_hour`: highest hourly peak so far this month.

Introduce continuous epigraph variables:
1. **Today's any-hour peak**: `M_any >= H_h` for all `h ∈ {0..23}`.
2. **Today's peak-window peak**: `M_win >= H_h` for all `h` in the tariff's peak window (e.g., `07:00–21:00` on weekdays).
3. **Incremental peak above MTD floor**:
   - `delta_win >= M_win - floor_peak`, `delta_win >= 0` (exact marginal increase to the top-3 average: costs `power_fee / K` per kW!).
   - `delta_any >= M_any - mtd_max_hour`, `delta_any >= 0` (exact marginal increase to monthly max).
4. **Overuse (`overuttag`) above subscribed kW**:
   - `over_kw >= M_any - subscribed_kw`, `over_kw >= 0` (priced at Öresundskraft's 2× penalty or Kraftringen's ratchet weight).

### 3.3 Objective Function (Minimize Total Daily Marginal Cost in SEK)
```text
Minimize:
  sum_{q=0..95} 0.25 * P_q * (spot_sek[q] + grid_energy_base + grid_energy_spot_pct * spot_sek[q])
  + w_win_marginal * delta_win
  + w_any_marginal * delta_any
  + w_overuttag    * over_kw
  + eps_smooth     * (M_any + M_win)          # small tie-breaker (e.g. 0.5 SEK/kW) so optimizer still shaves peaks even below MTD floor
  + eps_stress     * sum_q 0.25 * P_q * stress_flag[q]   # optional tiny tie-breaker (0.05 SEK/kWh) to avoid SE4 grid-stress quarters
```
- **Why this works so well**: On day 1 of the month (`floor_peak = 0`), the optimizer aggressively minimizes `M_win` and `M_any`. On day 8 when `mtd_top_peaks = [212, 205, 198]`, it knows the exact marginal SEK/kW of crossing `198 kW` and the massive cliff at `subscribed_kw` under Öresundskraft!

---

## 4. Analytical Monte Carlo Peak-Risk Forecaster (`engine/forecaster.py`)

Given a sector template, a scheduled plan (baseline or optimized), ambient temperature curve `T_amb[q]`, and month-to-date peak state:
1. Run `N = 200` seeded Monte Carlo draws (`np.random.default_rng(42)`):
   - **Start-time jitter**: shiftable machines randomly slip by `{-1, 0, +1}` quarter-hours (e.g. operator starts 15 min late/early).
   - **Load & duty variance**: multiplicative Gaussian noise `N(1.0, 0.08)` clipped to `[0.75, 1.30]` per active asset.
   - **Ambient temperature perturbation**: `dT ~ N(0, 2.5 °C)` scaling cooling/heating storable loads.
   - **Occasional unplanned overlap**: 10% chance a backup compressor or secondary machine cycles on during peak hours.
2. Aggregate each draw into 24 hourly mean powers `H_draw[n, h]`.
3. Compute per-hour outputs:
   - `p10[h]`, `p50[h]`, `p90[h]` (kW uncertainty band).
   - `p_new_monthly_peak[h] = mean_n(H_draw[n, h] > mtd_max_hour)` — probability hour `h` sets a new monthly billing peak.
   - `p_overuttag[h] = mean_n(H_draw[n, h] > subscribed_kw)` — probability hour `h` triggers overuse penalty.
   - `risk_level[h]`: `"high"` (`>= 0.35`), `"medium"` (`0.12–0.35`), `"low"` (`< 0.12`).
   - Top 3 contributing assets during the highest-risk hour.

---

## 5. Constrained Meter Disaggregator / NILM (`engine/disaggregator.py`)

Demonstrates: *"Where assets aren't metered, it splits the site's total load into assets using their profiles as constraints."*

1. **Input**:
   - Raw 15-min total site meter curve `Y_total[0..95]` (either generated from a realistic noisy ground-truth day with hidden random start times, or uploaded via CSV).
   - Sector template asset catalogue.
   - List of `submetered_ids` (e.g. `["imm5", "chill"]`) whose exact curves `P_known[i, q]` are locked in.
2. **Residual Curve**:
   - `Y_res[q] = max(0, Y_total[q] - sum_{i in submetered} P_known[i, q])`.
3. **Constrained Disaggregation Solver**:
   - For each unmetered `shiftable` asset `i`, allow binary start selection `y[i, s]` across its plausible shift window (giving the exact startup-spike signature!).
   - For unmetered `storable` / `interruptible` / `fixed` assets, allow continuous bounded load `0 <= p[i, q] <= rated_kw[i]` inside allowed windows, subject to daily energy / duty-cycle priors.
   - Introduce non-negative slack variables `e_pos[q], e_neg[q] >= 0` with `sum_{i unmetered} p[i, q] + e_pos[q] - e_neg[q] == Y_res[q]`.
   - **Objective** (L1-regularized MILP via SciPy HiGHS):
     `Minimize sum_q (e_pos[q] + e_neg[q]) + lambda_smooth * sum_{i,q} |p[i,q] - p[i,q-1]| + lambda_prior * |sum_q 0.25*p[i,q] - expected_kwh[i]|`.
4. **Outputs**:
   - Estimated per-asset 15-min curves `P_est[i, q]`, inferred start times, `submetered` boolean flag.
   - Fit metrics: `mae_kw`, `r2_score`, `unexplained_residual_kw[0..95]` (useful for flagging compressed-air leaks at night!), and per-asset confidence score.

---

## 6. Honest 3-Layer Savings Engine (`engine/savings.py`)

Computes transparent, jury-proof savings comparing **Baseline** (everything starts at shift start) vs **Optimized** (or user's manually dragged schedule):

1. **Layer 1 — Today's Operational Impact**:
   - `peak_cut_kw` (hourly mean peak shaved today).
   - `peak_15min_cut_kw` (15-min spike shaved).
   - `overuttag_avoided_kw` & `overuttag_avoided_sek` (critical under Öresundskraft).
   - `grid_stress_kwh_avoided` (kWh shifted out of SE4 imbalance-stressed quarters).
2. **Layer 2 — Simulated Billing Month (Dec 1–11 Rolling Run)**:
   - Runs `engine/multi_day.py` across all weekdays in `2026-12-01` to `2026-12-11` using real SE4 prices.
   - Computes exact tariff bill for Baseline vs Smart:
     - `spot_cost_sek` + `grid_energy_fee_sek`
     - `subscribed_fee_sek_month`
     - `power_fee_sek_month` (exact top-3 weekday average for Kraftringen/Kalmar, or max winter hour for Öresundskraft)
     - `overuttag_penalty_sek_month`
   - Clearly splits savings into **Peak-fee savings (SEK/mo)** vs **Spot-energy savings (SEK/mo)**.
3. **Layer 3 — Tariff-Accurate Annual Projection**:
   - Explicitly respects seasonal billing rules (no naive `× 12` inflation!):
     - **Kraftringen**: `subscribed_fee_saved * 12 + power_fee_saved * 5` (Nov–Mar only) + `energy_saved_per_weekday * 250`.
     - **Öresundskraft**: `subscription_saved_yr + winter_addon_saved_yr + power_fee_saved * 5 + overuttag_saved_yr + energy_saved * 250`.
     - **Kalmar**: `power_fee_saved * 12 + energy_saved * 250`.
   - Every assumption (exchange rate, 250 production weekdays, excludes energy tax/VAT) is returned in an `assumptions` object and shown in the UI tooltip.

---

## 7. Operator Day-Ahead Plan Generator (`engine/operator_plan.py`)

1. **Deterministic Core (Always Runs, 0 ms latency)**:
   - Diffs the optimized schedule against baseline for each flexible asset.
   - Computes each asset's attributable peak contribution and SEK/mo impact.
   - Formats crisp chronological instructions in **English (`en`)** and **Swedish (`sv`)**, e.g.:
     - *EN*: `04:45 — Start Moulder 5 & 6 barrel heaters (timer) → avoids 38 kW morning overlap (~4,180 SEK/mo)`
     - *SV*: `04:45 — Starta Formsputa 5 & 6 cylindervärme (timer) → undviker 38 kW morgontopp (~4 180 kr/mån)`
   - Includes a headline summary: tomorrow's highest-risk hour, expected peak reduction (kW), and total monthly SEK saved.
2. **Optional LLM Polish**:
   - If `GEMINI_API_KEY` or `OPENAI_API_KEY` is present in environment variables (and `?use_llm=true`), calls the LLM with the structured JSON deltas to rewrite the message into natural SMS/WhatsApp prose while strictly preserving exact times, kW, and SEK numbers.
   - Automatically falls back to the deterministic message on missing key, timeout (>3s), or error.

---

## 8. FastAPI Backend Contract (`api/main.py`)

All endpoints return JSON and run locally on `http://127.0.0.1:8000`:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/meta` | Lists available sector templates, DSO tariffs, available dates (`2026-12-01`–`2026-12-11`), and default `subscribed_kw` per template |
| `POST` | `/api/optimize` | Runs baseline + state-aware MILP for `{template_id, tariff_id, date, subscribed_kw, mtd_top_peaks, overrides: {asset_id: start_slot}, lang, use_llm}`. Returns baseline/smart 15-min series, per-asset schedules, constraint violations (if any manual override breaks precedence), 3-layer savings, SE4 grid-stress flags, Monte Carlo peak-risk forecast, and operator phone message |
| `POST` | `/api/evaluate-overrides` | Fast (<20 ms) recalculation when the user drags a machine's start time: evaluates exact kW curve, billing fees, and precedence violations WITHOUT re-optimizing other machines |
| `POST` | `/api/disaggregate` | Runs partial-submeter + NILM solver for `{template_id, date, submetered_ids}` (or uploaded CSV `meter_kw[96]`). Returns ground-truth/input meter curve, per-asset reconstructed curves, residual curve, and MAE / R² metrics |
| `GET` | `/api/demo/customers` | Lists the 3 fake demo customers (name, sector, template, tariff, subscribed kW) |
| `POST` | `/api/onboard` | `{customer_id}` or uploaded meter CSV (+ optional invoice) -> found contract, last year's 12 monthly billing peaks, peak fees paid, the hours that set them, **peaks caught X/12 + kr those peaks cost + kr saved**, projected savings with our plan |
| `POST` | `/api/pilot` | `{customer_id, follow_through: 0.6-0.9, seed}` -> 8 weekly rows (baseline vs actual kW peak, SEK saved), cumulative SEK, pilot report text (EN/SV) |
| `POST` | `/api/simulate-month` | Runs rolling multi-day Dec 1–11 simulation for `{template_id, tariff_id, subscribed_kw}` and returns day-by-day peaks + full 3-layer billing comparison |

---

## 9. Interactive Web UI (`web/src/`)

Clean dark-slate industrial dashboard aesthetic (high contrast, instant legibility on a hackathon projector):

1. **Top Control Bar (`TopBar.tsx`)**:
   - Sector Template selector (**Plastics Factory** / **Commercial Bakery** / **Cold Storage**) — switching immediately re-runs the MILP.
   - DSO Tariff selector (**Kraftringen** / **Öresundskraft** / **Kalmar Energi**).
   - Date selector (`2026-12-01` – `2026-12-11`) + editable **Subscribed Power (kW)** input so the jury can see Öresundskraft's 2× overuttag cliff trigger live.
   - Tabs: **1. Day-Ahead Optimizer** | **2. Meter Disaggregation (NILM)** | **3. Multi-Day Dec Simulation**.
2. **Main Load & Grid-Stress Chart (`LoadTimelineChart.tsx`)**:
   - Dual 15-min curve: dashed red **Baseline** vs solid emerald **Optimized** (plus subtle `p10–p90` Monte Carlo uncertainty fan).
   - Horizontal dashed lines for **Subscribed kW** and **MTD Peak Floor**.
   - Shaded amber/red vertical bands for **SE4 Grid-Stress hours** (real ENTSO-E imbalance spikes) and **Tariff Peak Window** (`07–21`).
   - Highlight badge on the **Worst Billing Hour** before vs after.
3. **Interactive Machine Gantt & Drag-to-Shift (`MachineGanttDrag.tsx`)**:
   - One row per asset, color-coded by flexibility class (`shiftable`, `storable`, `interruptible`, `fixed`).
   - Users can **drag any shiftable machine bar left/right** in 15-min increments:
     - Calls `/api/evaluate-overrides` immediately so the load curve, peak kW, and SEK bill update live.
     - Displays an inline amber warning badge if a drag violates a precedence constraint (e.g., *"Moulder 1 starts before Compressor 1"*).
     - Prominent **"Re-optimize around my overrides"** button pins the user's dragged machines and re-runs the HiGHS MILP for all remaining flexible assets.
     - **"Reset overrides"** button returns to full optimal schedule.
4. **Right Sidebar: Savings + Peak Risk + Operator Phone**:
   - **`SavingsCards.tsx`**: 3 stacked cards showing Today's kW Cut, Dec Billing-Month SEK Saved (Peak vs Spot split), and Tariff-Accurate Annual Projection (with expandable formula tooltip).
   - **`PeakRiskPanel.tsx`**: Compact hourly heatmap/bar chart of `P(new billing peak)` before vs after optimization.
   - **`OperatorPhone.tsx`**: Realistic smartphone SMS/WhatsApp frame showing tomorrow's plain-language operator schedule with an **EN / SV** toggle and copy button.
5. **Meter Disaggregation Tab (`DisaggregationTab.tsx`)**:
   - Toggle checkboxes for which machines have real submeters (Modbus / clamp meters) vs unmetered.
   - Stacked area chart comparing raw 15-min site meter curve vs NILM-reconstructed per-asset curves + residual error line, MAE (kW), and R² badge.

---

## 9b. Demo Customers & Pilot Simulation (`engine/demo/`)

Goal: show the jury the product *as a customer meets it*: data in, money out, then a pilot that proves it.

### 9b.1 Three FAKE demo customers (one per template)
Fictional, clearly labelled `FAKE` in every file and in the UI. No real company names.

| id | Fictional name | Template | Grid company | Subscribed kW |
|---|---|---|---|---|
| `demo_plast` | Exempel Plast AB (FAKE) | `plastics_factory` | Kraftringen | 220 |
| `demo_bageri` | Exempel Bageri AB (FAKE) | `commercial_bakery` | Öresundskraft | 160 |
| `demo_kyl` | Exempel Kyllager AB (FAKE) | `cold_storage` | Kalmar Energi | 180 |

Each pack (`engine/demo/customers/<id>/`) holds what a real customer hands over at onboarding:
- `meter_2026.csv`: hourly kWh for all of 2026 in a "Mina sidor"-style layout (`Datum;Tid;Förbrukning (kWh)`), generated by running the template's **baseline** through `engine/baseline.py` for every day with realistic noise (start-time jitter, load variance, holidays, temperature effect on cooling/heating).
- `contract.json`: grid company, tariff id, fuse size, subscribed kW (hidden truth: the customer usually does not know this).
- `invoice.pdf`: a FAKE grid invoice with the contract details, input for the contract finder.
- `machine_form.json`: the short onboarding form a customer fills in (machine type, rated kW, usual start time, can it move?).
- `production_plan.json`: shifts and production days.
- `_hidden_truth.json`: per-asset curves behind the meter. Used ONLY to score the disaggregator (section 5), never shown as input.

### 9b.2 Onboarding flow (`engine/demo/onboarding.py`, `/api/onboard`)
**Reality check: most customers do not know their power contract** (tariff, subscribed kW, fuse size). So onboarding must find it for them:
0. **Contract finder** (`engine/demo/contract_finder.py`):
   - Grid company from the site address/postcode (each address has exactly one DSO; start with a small lookup table for Skåne: Kraftringen, E.ON, Öresundskraft, others).
   - Tariff from our tariff library for that DSO (`engine/config/tariffs.json`).
   - Subscribed kW and fuse size: read from an **uploaded invoice** (PDF/photo -> AI extraction of "abonnerad effekt", "säkring", tariff name), or if no invoice, **infer** from the meter data (subscribed kW ≈ the level the monthly peaks cluster under; flag "estimated").
   - Output: the contract as JSON + a confidence label per field, shown to the customer to confirm ("We think you are on Kraftringen, effekttariff, ~220 kW. Correct?").
   - Each FAKE pack therefore ships `contract.json` as hidden truth plus a FAKE `invoice.pdf` the finder reads, so the demo shows the finder getting it right.
1. Read the meter CSV -> hourly kW.
2. Apply the customer's tariff (`engine/tariffs.py`) month by month -> peak fees actually paid in 2026, and the 12 hours that set them.
3. Run the optimizer on those peak days -> projected peak and fees with our plan.
4. **Peak backtest ("would we have caught it?")**: for each of the 12 months, take the hour that set the billing peak. Run the forecaster (section 4) with only the data available the evening before. A peak counts as **caught** if that hour was flagged high-risk (`p_new_monthly_peak >= 0.35`) in the day-ahead forecast. For each caught peak, the optimizer's plan for that day gives the kW we would have shaved and the fee avoided.
5. Output headline: **"We would have caught X of your 12 monthly peaks. Those peaks cost you Y kr. With our plan you would have paid Z kr less."** Also the total "In 2026 you paid X kr in peak fees; with our plan Y kr", plus the top 3 machines behind the peaks (via the disaggregator).
   - The UI shows a 12-month strip: each month's peak as a dot, green = caught (with kr saved), grey = missed (with the reason, e.g. "unplanned overtime").
   - Honesty rule: missed peaks are shown, never hidden; X/12 comes from the backtest, not from assuming every peak is caught.

### 9b.3 Pilot simulation (`engine/demo/pilot.py`, `/api/pilot`)
- Window: **8 weeks, 2026-01-05 to 2026-03-01** (winter, power-fee season, real SE4 prices from `data/raw/prices/SE-SE4.json`).
- Weeks 1-2: observe only (baseline runs, product learns).
- Weeks 3-8: each evening the optimizer makes tomorrow's plan; the operator follows it with probability `follow_through` (default 0.75) per instruction; missed instructions fall back to baseline timing.
- Savings measured against the **counterfactual**: the same days simulated with baseline behaviour (same weather, same noise seed).
- Outputs: weekly table (peak kW baseline vs actual, peak fees, spot cost), **peak days caught / missed in the pilot**, cumulative SEK, follow-through rate, and a one-page pilot report text in EN/SV.
- Honesty rule: savings shown only for weeks 3-8, and the report states follow-through and that the customer is fictional.

### 9b.4 UI
- `OnboardingTab.tsx`: choose a demo customer (or upload a CSV) -> year chart of monthly peaks, the peak-setting hours highlighted, the X/Y/Z kr headline.
- `PilotTab.tsx`: weekly bars (baseline vs actual peak), a cumulative SEK line that starts at week 3, a follow-through slider (60-90%) that re-runs `/api/pilot`, and the pilot report.

---

## 10. Step-by-Step Implementation Checklist

Execute in strict order so every layer is verified before building the next:

### Phase 0: Environment & Project Setup (~10 min)
- [ ] **Step 0.1**: Initialize Python `uv` environment (`pyproject.toml` with Python `>=3.12,<3.14` so binary wheels for `scipy` and `numpy` install cleanly) and install `scipy`, `numpy`, `fastapi`, `uvicorn`, `pydantic`, `httpx`, `pytest`.
- [ ] **Step 0.2**: Verify `scipy.optimize.milp` solves a 2-variable test problem via `uv run python -c ...`.
- [ ] **Step 0.3**: Scaffold `web/` with Vite + React + TypeScript + Tailwind (`npm create vite@latest web -- --template react-ts`, install `lucide-react` and Tailwind).

### Phase 1: Data Loader, Models & Declarative Configs (~20 min)
- [ ] **Step 1.1**: Implement `engine/models.py` with full Pydantic schemas for the 4 flexibility classes, precedence rules, tariff rules, billing state, overrides, and API payloads.
- [ ] **Step 1.2**: Implement `engine/data_loader.py` to load `data/raw/prices/SE-SE4.json` and `data/raw/grid_stress/SE4_insufficient_balance_entsoe.json`, align to CET 15-min slots, convert EUR/MWh → SEK/kWh, and compute grid-stress flags.
- [ ] **Step 1.3**: Author `engine/config/tariffs.json` (Kraftringen, Öresundskraft, Kalmar Energi — exact 2026 numbers from `notes/tariffs_and_factcheck.md`).
- [ ] **Step 1.4**: Author the 3 sector templates in `engine/config/templates/` (`plastics_factory.json`, `commercial_bakery.json`, `cold_storage.json`).

### Phase 2: Billing Engine & Baseline Simulator (~20 min)
- [ ] **Step 2.1**: Implement `engine/tariffs.py` — computes exact hourly means, top-K weekday peaks, subscribed power fees, winter power fees, overuttag penalties, and energy transfer fees from any `TariffConfig` + load curve.
- [ ] **Step 2.2**: Implement `engine/baseline.py` — simulates unoptimized operation (all shift loads start at shift start, storables charge during shift, defrosts during peak) and validates precedence constraints for any manual schedule.
- [ ] **Step 2.3**: Write `tests/test_tariffs.py` and verify Kraftringen baseline numbers match `sim/simulate_factory.py` within rounding.

### Phase 3: State-Aware MILP Optimizer & Multi-Day Runner (~35 min)
- [ ] **Step 3.1**: Implement `engine/optimizer.py` using `scipy.optimize.milp` (HiGHS):
  - Encode all 4 flexibility classes (`shiftable`, `storable` thermal/energy state dynamics, `interruptible` max-pause/min-uptime, `fixed`).
  - Encode cross-asset precedence constraints and manual override pinning.
  - Encode state-aware hourly peak epigraphs (`delta_win`, `delta_any`, `over_kw`) from `TariffConfig` + `BillingState`.
- [ ] **Step 3.2**: Implement `engine/multi_day.py` (rolling Dec 1–11 simulation updating `mtd_top_peaks` and `mtd_max_hour` day by day) and `engine/savings.py` (3-layer honest savings).
- [ ] **Step 3.3**: Write `tests/test_optimizer.py` verifying:
  - Optimal solve succeeds in `< 500 ms` on all 3 sector templates × all 3 DSO tariffs (9 combinations).
  - Every physical constraint (temperature bounds, daily kWh, max pause, precedence) is strictly satisfied.
  - Optimized bill <= Baseline bill on all 9 combinations.

### Phase 4: Monte Carlo Forecaster & NILM Disaggregator (~25 min)
- [ ] **Step 4.1**: Implement `engine/forecaster.py` (`N=200` vectorized NumPy Monte Carlo scenarios returning `p10/p50/p90`, `p_new_monthly_peak`, `p_overuttag`, and top peak drivers).
- [ ] **Step 4.2**: Implement `engine/disaggregator.py` (partial submeter lock-in + HiGHS L1-regularized constrained MILP decomposition returning per-asset curves, residual, MAE, and R²).
- [ ] **Step 4.3**: Write `tests/test_forecaster.py` and `tests/test_disaggregator.py` (verify disaggregator achieves low MAE on noisy synthetic site meter data and improves further when submeters are locked in).

### Phase 4b: Demo Customers & Pilot (~30 min, parallel to Phase 4, needs Phase 2-3)
- [ ] **Step 4b.1**: `engine/demo/make_customers.py`: generate the 3 FAKE customer packs from the templates via `engine/baseline.py` (full year 2026, hourly).
- [ ] **Step 4b.2**: `engine/demo/contract_finder.py` (address -> DSO, invoice -> subscribed kW/fuse, else infer from meter) + `engine/demo/onboarding.py`: CSV -> monthly peaks, fees paid, projected savings.
- [ ] **Step 4b.3**: `engine/demo/pilot.py`: 8-week pilot with follow-through and counterfactual.
- [ ] **Step 4b.4**: `/api/demo/customers`, `/api/onboard`, `/api/pilot` + `OnboardingTab.tsx`, `PilotTab.tsx`.

### Phase 5: Operator Plan Generator & FastAPI Backend (~20 min)
- [ ] **Step 5.1**: Implement `engine/operator_plan.py` (deterministic EN/SV plain-language generator + optional LLM rewrite with 3s timeout & fallback).
- [ ] **Step 5.2**: Implement `api/main.py` with CORS enabled, all 5 endpoints (`/api/meta`, `/api/optimize`, `/api/evaluate-overrides`, `/api/disaggregate`, `/api/simulate-month`), and clean error handling.
- [ ] **Step 5.3**: Smoke-test all endpoints via `curl` / `pytest` TestClient.

### Phase 6: Interactive Web Demo (`web/`) (~45 min)
- [ ] **Step 6.1**: Build `web/src/api/client.ts` and shared TypeScript types matching `engine/models.py`.
- [ ] **Step 6.2**: Build `TopBar.tsx` (sector/tariff/date/subscribed kW controls + tab navigation) and `SavingsCards.tsx` (3-layer honest savings).
- [ ] **Step 6.3**: Build `LoadTimelineChart.tsx` (baseline vs optimized curves, Monte Carlo `p10–p90` band, subscribed kW line, SE4 grid-stress shaded bands, worst hour callout).
- [ ] **Step 6.4**: Build `MachineGanttDrag.tsx` (interactive horizontal pointer drag in 15-min snaps → live `/api/evaluate-overrides`, inline precedence violation badges, "Re-optimize around my overrides" button).
- [ ] **Step 6.5**: Build `PeakRiskPanel.tsx`, `OperatorPhone.tsx` (EN/SV toggle), and `DisaggregationTab.tsx` (submeter checkboxes + stacked reconstruction vs site meter chart).

### Phase 7: End-to-End Verification & Demo Polish (~15 min)
- [ ] **Step 7.1**: Create `scripts/dev.sh` to start FastAPI and Vite cleanly in one command.
- [ ] **Step 7.2**: Run full `pytest` suite + frontend `npm run build` typecheck.
- [ ] **Step 7.3**: Walk through the 90-second live jury script in the browser:
  1. Start on **Plastics Factory + Kraftringen** → show morning shift-start peak cut & SEK saved.
  2. **Drag** `Injection Moulder 5` back to `06:00` → watch peak & bill jump live + click **"Re-optimize around my overrides"**.
  3. Switch tariff to **Öresundskraft** → show 2× overuttag cliff avoided.
  4. Switch sector to **Commercial Bakery** & **Cold Storage** → same engine, zero code changes.
  5. Open **Disaggregation (NILM)** tab → toggle submeters on/off and show site curve split into machines.
  6. Show **Operator Phone Mockup** in Swedish & English.
  7. **Onboarding**: pick "Exempel Plast AB (FAKE)" -> the product finds the contract from the invoice ("Kraftringen, ~220 kW, correct?") -> "We would have caught 9 of your 12 monthly peaks, which cost you X kr; with our plan Y kr less" (12-month strip, green caught / grey missed).
  8. **Pilot**: show the 8-week pilot, move follow-through from 90% to 60% -> savings shrink but stay positive.
