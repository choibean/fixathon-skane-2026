# Peakwise app check (12 Dec 2026, ~15:00)

Checked by running it, not by reading every file.

## Works
- `pytest`: 21/21 pass. `npm --prefix web run build`: builds. API runs (`uvicorn api.main:app`), serves the built app on http://127.0.0.1:8000.
- Optimizer (HiGHS MILP) solves the plastics factory on Kraftringen, 9 Dec 2026: hourly peak **263 → 170 kW (−35%)**, within 1% of optimal. Same every weekday Dec 1–11.
- Monte Carlo risk, meter disaggregation, month simulation, operator plan EN/SV all respond.

## Doesn't match the story yet (priority order)
1. **Peak money is understated; energy dominates.** Annual saving shows 84k kr, of which energy 76k, power fee 8k, **subscription 0**. The subscribed fee is fixed at the input 220 kW, so cutting the peak by 93 kW never lowers it. Under Kraftringen the subscribed kW follows the average of the 6 highest monthly peaks → ~93 kW × ~1,620 kr ≈ **150k kr/yr** in peak fees. Fix: let subscription follow the optimized peaks (or show "you can lower your subscription to 170 kW → X kr/yr"). This is our headline.
2. **Output is machine start-up instructions** ("04:30 Start Compressor 1 … 04:45 Start Injection Moulder 1–6"). Team direction now: AI proposes a plan, owner approves, the site's own controls carry it out; critical systems never touched. Show the plan as grouped actions to approve (pre-heat, pre-cool, fill tank, pause ventilation), not a start list. All six moulders at 04:45 at once also looks odd to a judge.
3. **Baseline peak is at 06:00** (shift start). Real data (100+ real companies) says peaks mostly 08–15 when machines overlap. The risk panel already says highest risk at 11:00, so the baseline story and the risk panel disagree.
4. **Only the simulated factory.** No real company curve. `analysis/` has 38 real companies (DE/NO, CC BY 4.0) billed with 6 Swedish tariffs; a "real company" mode would make the demo credible.
5. Only 3 tariffs (Kraftringen, Öresundskraft, Kalmar) and dates Dec 1–11. Fine for the demo.

## Not yet in the app
- Forecast backtest "caught X of 12 monthly peaks" (the AI proof).
- Flex-market income (third income stream).
- Pricing = % of measured savings.
