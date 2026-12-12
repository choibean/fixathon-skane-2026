# Our intelligence layer, explained

**One line for the stage:** "Every evening, our engine predicts tomorrow's load, works out the cheapest safe plan for the whole site, checks it against the owner's rules, and sends the shift lead three tasks. The next day it measures what happened and learns."

**Explaining it to judges in 30 seconds:**
- "We predict. Our model forecasts tomorrow hour by hour, and it beats a simple guess on real factory data."
- "We plan. An optimiser finds the cheapest schedule that still meets every production deadline."
- "We check. The plan never breaks the owner's rules, so it can be approved automatically."
- "We measure. The meter shows what each plan saved. That's what we charge for, and it's how the system gets better."

---

## The five steps, every evening at 17:00

### 1. Read: turn messy customer files into clean data
- **What it does:** reads a meter export, a bill (PDF) and a machine list in any layout, in Swedish or English.
- **How:**
  - a rule-based reader that recognises Swedish and English column names and Swedish number formats (1 234,5)
  - it works offline
  - an optional AI reader (Claude) handles unusual layouts
- **Why it matters:** the customer sends what they have. No forms, no consultant visit.
- **Code:** `engine/automation/reader.py`, `onboard.py`

### 2. Predict: tomorrow's load, hour by hour
- **Model:** gradient boosting with quantile loss (scikit-learn HistGradientBoosting).
- **Output:** for each hour, a low, likely and high value (p10, p50, p90). So we know how sure we are, not just one number.
- **What it learns from (12 inputs):**
  - hour, weekday, month, holidays
  - the same hour 2 days and 7 days ago
  - yesterday up to 17:00
  - the 7-day average
  - **tomorrow's temperature** (SMHI forecast)
  - this month's peak so far, and the typical recent peak
- **Risk of a new peak:** for each hour, the chance that tomorrow sets a new billing peak. That's how much of the p10–p90 range lies above the peak to beat: the higher of this month's peak and the typical recent peak.
- **Tested honestly:** each forecast is made at 17:00 the day before, using only data known at that time, on 23 real factories (KIT, Germany, full year).
  - **Daily peak error:** 42% for our model vs 50% for "same as the last 4 same weekdays".
  - **False alarms:** 3.8 a month vs 7.3 for the simple rule, so half as many.
  - **Monthly peaks caught:** about 2.5 of 12 vs 3.0. About the same. That's why the plan acts on risky days, and why the set-once changes (start order, timers) matter: they cut the peak every day.
- **Code:** `engine/automation/predict.py`

### 3. Plan: the cheapest safe schedule for the whole site
- **Method:** mathematical optimisation (mixed-integer linear programming, solved with HiGHS). It's the same kind of maths airlines use for crew schedules.
- **It minimises:** energy cost at SE4 15-minute prices, the power fee, and the subscription, which follows the peak.
- **It must respect:**
  - when each machine must be finished
  - how long it runs
  - how long it may pause
  - the temperature or level band of tanks, dryers and cold rooms
  - machines marked "never touch"
- **High-risk hours from step 2 weigh more,** so the plan works hardest where a new peak is likely.
- **Code:** `engine/optimizer.py`, `engine/automation/plan.py`

### 4. Check: the owner's rules, automatically
- Every change is checked against the owner's limits:
  - must-run machines don't change
  - finish times are met
  - pauses and shifts stay within limits
  - the peak target is met
- **If a change breaks a rule, it's dropped,** and the rest of the plan stays. Nobody has to answer anything.
- The result is a short task list for the shift lead (at most 3 on a risky day), plus changes that only need setting once.
- **Code:** `engine/automation/approve.py`, `dispatch.py`

### 5. Measure and learn
- **Measure:** the next day's meter data is compared with what the old routine would have used on the same day at the same prices. That gives kronor and kW saved, and our 30% fee is based on it.
- **Learn:**
  - the forecast retrains on every new day
  - we track which tasks get done ("Will do / Not possible"), and stop sending tasks that don't
- **Code:** `engine/automation/measure.py`, `record.py`

---

## Beyond the peak: finding waste (`notes/more_functions.md`)

| Function | What it finds | Label |
|---|---|---|
| Closed-hours waste | Use on nights and weekends compared with the site's own best closed periods | REAL (from the meter) |
| Compressed air | Leaks seen as compressor load while everything else is off. A Sunday leak test gives the exact figure. | MODEL |
| Retrofits | Splits measured use over machine groups and ranks upgrades by payback | MODEL |
| Energy-mapping prep | Cleaned data, use per machine group, and measures, ready for the auditor | MODEL (the law is not passed yet) |

---

## What's built and what isn't

| Built and tested | Not built yet |
|---|---|
| Reader, forecast, optimiser, rules check, savings measurement, energy record, closed-hours waste | Learning from "Will do / Not possible" replies (no message buttons yet) |
| 91 tests, backtests on real factory data | Retraining on live data each night (no live meter feed yet) |
| | Compressed air, retrofits and profit effect in the app (spec only) |

## Why it's hard to copy
- **Swedish tariff logic is built in.** Every grid company bills differently, and the subscription follows the peak.
- **Forecast, optimiser and rules work as one loop.** Most tools only forecast, or only show a dashboard.
- **Every plan is checked against the meter.** That builds data on what factories actually do. The more sites we run, the better the forecast and the task choice get.

## Don't overclaim
- Say "machine learning forecast" and "optimiser", not "AI that runs your factory".
- We don't control machines. The operator acts.
- Peaks caught is about 2–3 of 12 at the median. Say "more accurate, half the false alarms, and set-once changes cut the peak every day", not "catches every peak".
