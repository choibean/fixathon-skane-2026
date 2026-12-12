# Plan: build the full automated engine (Fixathon Skåne 2026)

## Context
Decided today (HANDOFF.md): the product **automates the whole site**. It forecasts tomorrow's peak, plans every flexible load, auto-approves within the owner's rules and writes the plan into the site's controls (simulated for the fixathon), keeps critical systems untouched, and reports **kronor saved and kW/MW saved**. That turns peaks into income: avoided peak fees, cheaper hours, and flex sold on E.ON's local market.

What exists now:
- Rasmus's `engine/` + `api/` + `web/`. It has a MILP optimizer (`engine/optimizer.py: optimize()`), baseline (`engine/baseline.py`), billing (`engine/tariffs.py: bill()`), savings (`engine/savings.py: calculate_savings()`), month runner (`engine/multi_day.py`), a Monte Carlo forecaster on a simulated schedule (`engine/forecaster.py`), operator text (`engine/operator_plan.py`) and FastAPI (`api/main.py`). It runs on 3 simulated templates and SE4 prices for Dec 1–11 2026.
- Herdr session: step 1 is done (`engine/automation/site_model.py`, `sites/*.json`: critical flag, control type, owner rules, `planning_template()`). It is now on step 2 (prediction) and holding before step 3.
- Real data, not yet in the engine: 38 real company curves (DE/NO, CC BY 4.0) in `data/raw/open_factory/`, and the analysis scripts `analysis/bill.py` and `analysis/bill_six_dsos.py` (6 Swedish tariffs). **Johan's data is coming.**

Known gaps (`notes/app_review.md`): the subscription fee never falls when the peak falls, which hides about 150k kr/yr. The output is a list of start times. The baseline peaks at 06:00, while real data peaks at 08–15. There is no real data in the app.

## Approach: two layers, one engine
**Layer A: site level (meter only, real data).** It answers "how much, how sure":
meter history → prediction model → risk of a new peak → whole-site shift (movable share from the site model) → annual bill under 6 tariffs → kr + kW saved → backtest.

**Layer B: asset level (automation demo on the templates).** It answers "how it runs":
site model → forecast risk hours → optimizer plan → approval → dispatch log → peak guard → kr, kW, MW pooled, fee, flex → energy record.

Both layers live in `engine/automation/`. Edits to Rasmus's files stay small and are called out below.

## Steps (owner: Herdr session; this session reviews each push)
Priority **M** = must by the 16:30 freeze, **S** = should, **C** = cut if late.

1. ✅ Site model (done, `dbb95be`).
2. **M Meter data + prediction model:** `engine/automation/meter_data.py`, `engine/automation/predict.py`.
   - One loader with adapters for SINTEF (with temperature), KIT 50, CoSSMic, MTU, and a **generic CSV for Johan's data** (`timestamp, site_id, kwh[, temp_c]`, 15-min or hourly). The output is an hourly kW series.
   - Models: naive (average of the last 4 same weekdays) and a quantile gradient-boosting model (sklearn HistGradientBoosting, p10/p50/p90). Chronos is optional (**C**).
   - P(new monthly peak per hour) = the share of the quantile spread above the month-to-date peak.
   - Backtest (`backtest()`): rolling, using data up to 17:00 the evening before. Outputs: peak error, **caught X of 12**, false alarms per month, per site plus the median.
3. **M Billing that follows the peak:** `engine/automation/annual_billing.py`.
   - Port the 6-tariff rules from `analysis/bill_six_dsos.py`: Kraftringen, Öresundskraft, E.ON (flagged unconfirmed), Kalmar, Karlshamn, Växjö. Subscription is derived from the peaks, e.g. Kraftringen = the average of the 6 highest monthly peaks.
   - Small fix in Rasmus's `savings.py`: when the tariff's subscription follows the peaks, `annual.subscription_saved_sek` = the cut in billed kW × rate × 12 (instead of 0). Add a test.
4. **M Plan the whole site:**
   - `engine/automation/plan.py` calls `optimizer.optimize()` with `SiteModel.planning_template()`.
   - Critical and never-touch loads are held at today's routine.
   - The forecast's high-risk hours are passed in as a heavier weight on peak hours.
   - The template baseline is shifted toward an 08–11 overlap (in the site overlay, not Rasmus's template) so the story matches real data.
5. **M Approve:** `engine/automation/approve.py`.
   - Checks ready_by, state_band, max_pause, never_touch, and that the plan's peak is ≤ the target.
   - Inside the rules → auto-approved. Outside → returns one owner question.
   - `override(asset, action)` → re-plan with that load pinned.
6. **M Dispatch (simulated):** `engine/automation/dispatch.py`.
   - Plan → per-load control actions by control type, e.g. `03:00 cold_store setpoint 2.0 °C`, `07:00 ventilation VSD 60%`, timer on/off.
   - Loads with `manual` control become advice lines.
   - Adapter interface with a `SimulatedAdapter` that logs. Modbus, BACnet, OPC UA and ABB are stubs named on the roadmap.
7. **S Peak guard (simulated):** `engine/automation/guard.py`. Replays the day with noise. If the rolling hour comes within 5% of the target, it pauses the cheapest non-critical interruptible load and logs it.
8. **M Measure and get paid:** `engine/automation/measure.py`.
   - Saving vs the counterfactual (same day, old routine).
   - **Kronor saved and kW saved** (at the billing peak and in SE4 stress hours 06–09/16–20).
   - Our fee: 30% of the measured saving.
   - kW offered to flex, worth about 400 kr/kW per winter (our estimate).
   - `engine/automation/pool.py` sums **MW per grid area** across a portfolio (the 3 templates plus real companies mapped to Skåne grid companies).
9. **S Energy record:** `engine/automation/record.py`. Consumption per month and load group, peaks, actions, and savings as JSON + CSV. It notes the energy-audit bill prop. 2026/27:20 (10 TJ / 85 TJ thresholds, **not passed yet**).
10. **M API + web:**
    - Add `POST /api/automate` (site_id, date, tariff_id). It returns forecast, plan, approval, actions, guard events, kr, kW, fee, flex kW and the record.
    - Add `GET /api/real-sites`, `POST /api/real-sites/{id}/backtest` and `/bill`.
    - One web panel, "Tonight's plan → carried out": the action timeline, peak before/after, kr + kW saved, fee, and Skåne MW pooled.
    - Small edits to `api/main.py` and `web/src` only.
11. **C Swap in Johan's data:** once it lands, run the backtest and billing on it. Those numbers replace the open-data numbers on the slides.

## Order and coordination
- Herdr runs steps 2 → 3 → 4 → 5 → 6 → 8 → 10 (M first), then 7 and 9.
- Each step is one commit: tests plus `npm --prefix web run build` green, then pull --rebase and push.
- This session reviews each push against the plan and reports to Johannes.
- Tell Rasmus about the small edits to `savings.py`, `api/main.py` and `web/src`, so he doesn't change the same lines at the same time.
- New dependencies: scikit-learn, pandas (pyarrow only if the MTU parquet is used).

## Verification
- `.venv/bin/pytest`: the existing 31 tests plus new ones per module:
  - billing follows the peak: the subscription falls when the peak falls
  - approval rejects a never_touch change
  - dispatch writes nothing to critical loads
  - backtest output shape
  - pool sums MW
- `npm --prefix web run build` passes.
- End to end:
  - Start `uvicorn api.main:app`.
  - `curl POST /api/automate` (plastics_factory, Kraftringen, 2026-12-09): expect a peak of about 263 → 170 kW, a non-zero `subscription_saved_sek` (~150k kr/yr) and an action log with no critical loads.
  - `POST /api/real-sites/{id}/backtest` on a SINTEF site: expect "caught X of 12" for both models.
- Open http://127.0.0.1:8000 in Firefox and walk through the demo: cold morning → plan → approved → actions → kr + MW.
