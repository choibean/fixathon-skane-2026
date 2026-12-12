# Build steps: the automated engine (12 Dec 2026, ~15:15)

Decision (see `HANDOFF.md`): **automate the whole site.** AI forecasts tomorrow and plans the whole site; the owner sets rules once and approves exceptions; the plan is written into the site's own controls; critical systems never touched; anyone can override. Fixathon scope: the loop must work end to end; hardware writes are **simulated** (logged), not real.

Build in this repo. Reuse Rasmus's `engine/` (optimizer, forecaster, billing, API, web). New code for the automation loop goes in `engine/automation/` so nobody edits the same file at once. Run `.venv/bin/pytest` and `npm --prefix web run build` before every push. Commit + push after each step.

## Steps
1. **Site model.** Extend the templates: per load add `critical: bool`, `control` (`bms` | `cold_store_controller` | `timer` | `abb_drive` | `manual`), and owner rules (e.g. cold store 2–4 °C, building warm by 06:00, "never touch line 3"). Loader + validation.
2. **Prediction model.** Forecast tomorrow's site load per hour and P(new monthly peak) from meter history + calendar + temperature + month-to-date peaks. Start simple (gradient boosting or seasonal baseline + temperature). **Backtest**: for each month, using only data up to the evening before, did it flag the hour that set the bill? Report "caught X of 12" vs a naive "same as last week" rule. Real company curves: `data/raw/open_factory/` (CC BY 4.0, see `notes/real_factory_data.md`; Norwegian set has temperature). **Swap in Johan's data when it arrives.**
3. **Plan the whole site.** Call the existing optimizer with the forecast; include pre-heat / pre-cool / tank fill / ventilation pause. Fix in the optimizer/billing: **subscribed kW must follow the optimized peaks** (Kraftringen: average of the 6 highest monthly peaks); today it is fixed at the input, which hides ~150k kr/yr.
4. **Approve.** Policy: a plan inside the owner's rules is auto-approved; anything outside asks the owner (one message). Operator override → re-plan.
5. **Carry it out (simulated).** Dispatcher turns the plan into control actions per load and logs them, e.g. `03:00 cold_store setpoint 2.0 °C`, `07:00 ventilation VSD 60%`. Adapter interface ready for Modbus/BACnet/OPC UA/ABB later.
6. **Live peak guard (simulated).** Replay the day; if the load approaches the target, pause a non-critical load; log it.
7. **Measure and get paid.** Savings vs counterfactual (same day, old routine), our fee = 30% of measured savings, and the kW the site can offer the flex market (E.ON local flex, ~400 kr/kW/winter, our estimate).
   - **Always report both: kronor saved AND kW/MW saved.** Per site: kW cut at the billing peak, kW cut in the grid's stress hours (SE4 06–09 / 16–20), kW offered to flex. Pooled: MW across all sites per grid area (e.g. "Skåne: 12.4 MW freed this month").
8. **Energy records (compliance).** Generate the energy-use record a company must keep: consumption per month and per load group, peaks, actions taken, savings. Driver: EU Energy Efficiency Directive (EU) 2023/1791 art. 11 requires an energy audit every 4 years above ~10 TJ/yr (~2.8 GWh) and an energy management system above ~85 TJ/yr (~23.6 GWh), regardless of company size; Sweden already has energikartläggning for large companies. **Verify the Swedish implementation and dates before putting it on a slide.**
9. **API + web.** One endpoint `/api/automate` returning forecast, plan, approvals, action log, guard events, savings, fee, flex kW, record. One panel in the web app showing the plan being carried out.

## Data
Use the open real-company data now; **Johan's data replaces it when it arrives** (wait for it before final numbers). William's customer data (anonymized) goes in `data/customer/` (gitignored) only.
