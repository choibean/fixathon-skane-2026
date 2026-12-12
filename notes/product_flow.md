# Product flow: what the user sees, what happens, what comes out

Two users: the **owner** (CEO/finance, monthly) and the **operator** (shift lead, daily).
Module names refer to `IMPLEMENTATION_PLAN.md`. Numbers in quotes are placeholders until the engine runs.

## 1. Onboarding (owner, first 5 minutes)

| Step | What the user sees | What actually happens behind the scenes | Result |
|---|---|---|---|
| 1a. Upload | "Drop your meter file from Mina sidor, and a photo of an invoice." | CSV parsed to hourly/15-min kW (`onboarding.py`). Invoice read by an LLM: grid company, tariff name, subscribed kW, fuse size (`contract_finder.py`). | Clean load curve for 12 months + contract draft |
| 1b. Confirm contract | "You're on Kraftringen, power tariff, about 220 kW. Correct?" | Grid company also checked against the address. Missing fields inferred from the meter data (subscribed kW = the level monthly peaks cluster under), flagged "estimated". | Confirmed contract = billing rules loaded from `tariffs.json` |
| 1c. Machines | Short form: "2 compressors 37 kW, start 06:00, can move? yes" (or pick a sector template and adjust) | Form mapped to the 4 flexibility classes + constraints (`models.py`, template). Disaggregator splits the meter curve into machines and checks the form is plausible (`disaggregator.py`). | A digital twin of their factory |
| 1d. The hook | **"Last year 12 hours set your power bill. They cost you 186,000 kr. We'd have caught 9 of them and saved 64,000 kr."** 12-month strip: green caught, grey missed with reason. | Billing engine finds each month's peak hour and its cost (`tariffs.py`). Backtest: forecaster run with only data available the evening before each peak day; caught = flagged high-risk. Optimizer run on caught days gives kW shaved and kr saved (`forecaster.py`, `optimizer.py`). | Proof of value before they pay anything |

## 2. Every evening (operator, 30 seconds)

| Step | What the user sees | What actually happens behind the scenes | Result |
|---|---|---|---|
| 2a. 14:00 | Nothing | Tomorrow's real SE4 prices arrive (Rebase Grid API). Grid-stress hours flagged from imbalance prices. | Tomorrow's price and stress curve |
| 2b. 17:00 | Nothing | Forecaster: 200 scenarios of tomorrow's load (production plan, weather, start jitter) -> chance each hour sets a new billing peak, given the month's peaks so far. Optimizer picks start times, pre-heating, pre-cooling, pauses within every constraint. | Tomorrow's optimal plan + expected savings |
| 2c. 18:00 | SMS in Swedish: "Tomorrow 07-08 is high risk (81%). Start compressor 2 at 06:30 instead of 06:00, moulder 5 at 05:45. Saves ~1,900 kr. Everything else as usual." | Plan diffed against their normal day; only changes are sent, max 3-4 lines, biggest saving first (`operator_plan.py`). | One decision for tomorrow morning |
| 2d. Reply | Operator replies "OK", or "can't, delivery at 06" | Reply parsed into a constraint (text-to-constraint, LLM -> JSON), optimizer re-runs around it, new SMS. | Plan the operator can actually follow |

## 3. The planner (optional screen, operator or owner)

| Step | What the user sees | What actually happens behind the scenes | Result |
|---|---|---|---|
| 3a. View | Tomorrow as a timeline: one bar per machine, total curve on top, worst hour marked, grid-stress hours shaded | `/api/optimize` returns per-machine 15-min curves for baseline and plan | See why the plan looks the way it does |
| 3b. Drag or type | Drag a machine, or type "compressor 2 must run before 06:30" | Drag = pinned start (`/api/evaluate-overrides`, <20 ms). Typed rule = LLM -> constraint -> optimizer re-runs the other machines. Rule breaks flagged ("moulder 1 before compressor 1"). | Curve, peak kW and kronor update live |

## 4. Monthly report (owner)

| Step | What the user sees | What actually happens behind the scenes | Result |
|---|---|---|---|
| 4a. Report | "December: peak 204 kW instead of 235 kW. Saved 4,500 kr. You followed 78% of the plans." | Actual meter data compared with a counterfactual: same days simulated with their old habits (`savings.py`, `multi_day.py`). | Measured, not promised, savings |
| 4b. Next steps | "3 machines could be automated with a timer: +1,200 kr/month" | Plans the operator often skips or follows late = candidates for automation (roadmap: Modbus/OPC UA, ABB drives). | Path from advice to automation |

## What we show where

| Moment | Length | Screens |
|---|---|---|
| Video (submission) | 60 s | 1d hook -> 2c SMS on a phone -> 3a curve flattens -> 4a kronor saved |
| Jury at the table | 6 min | 1d hook -> **3b a judge types a rule** -> 2c SMS |
| Pitch (top 3) | 4 min | Opening story -> 1d -> 3b live -> market + grid -> "which of your customers should we pilot with first?" |

## Honesty line (say it before they ask)
The factory and its meter data are simulated (FAKE customers). Prices, grid stress and tariffs are real (SE4, Rebase, 2026 tariffs). We never control machines: the operator decides. Next step is a real pilot.
