# Handoff from the deep-dive / twin session (12 Dec 2026)

This lists what the main session may not have. Read it before the next build step.

## Files nothing points to yet
- `notes/problem_deepdive.md`: the full problem deep dive. It covers:
  - bill breakdown across 6 grid tariffs
  - steel-plant peak timing
  - segments, system side, competitors
  - an assumptions table with pitch-safe wording (section 6)
- `notes/research/`:
  - `branch_A_rootcauses_and_alternatives.md`
  - `branch_B_segments_and_system.md`
  - `eu_data_apis.md`
  - `swedish_datasets.md`
- `archive/sim/bill_anatomy.py`: full-year real SE4 prices × 6 tariffs → `bill_anatomy.json`.
- `data/raw/sweden/` (local only, gitignored): SCB, Svenska kraftnät (eSett) and SMHI pulls.
- **Floor-plan twin, working:** `archive/twin/index.html` + `engine.js` + `data.js`. Live: https://claude.ai/artifact/SDWuvVD9pQBpDXeu9v9pPD
  - Top-down SVG factory floor (moulding hall, utility room, material, office, grid meter). Machines glow by live kW, and a play-day clock drives it.
  - Drag-to-reschedule and an Optimize button.
  - Bill per grid company × contract.
  - Reuse `drawFloor()` / `machineArt()` / `POS` for the scrollytelling floor plan.

## Findings that live only in chat
1. **Where to sell first.** Peak fees are 22–24% of the yearly bill at Kraftringen, Öresundskraft and E.ON, 13–15% at Kalmar and Karlshamn, and 4–7% at Växjö. Start in Kraftringen, Öresundskraft and E.ON areas.
2. **Contract type changes the savings.** On a fixed or monthly-average contract, moving load to cheap hours saves ~0 on energy. Only peak fees and standby waste count. On a 15-min spot contract the factory saves both. First question to a customer: "which contract do you have?"
3. **Pitch line:** "You pay twice for your morning: once in the grid fee, once in the energy price." Weekdays 06–09 average 1.52 SEK/kWh, against 0.95 at night (SE4, past year).
4. **When you start up, so does Skåne.** ~25 of the 100 highest SE4 winter hours each year fall at 06–09 (eSett; units to verify). Shifting load to 17–18 does not help, because that is the grid's second peak.
5. **The lunch restart matters.** In the real steel plant, monthly peaks come 1–3 h after the morning start AND after the lunch restart. The worst hour is only ~12% above the 10th-worst, so a whole band of hours has to come down. That argues for an optimizer over a single rule.
6. **Standby waste is a lever under any contract.** Example: compressors running unloaded at night, at ~30% of rated power.
7. **Twin result (Kraftringen, full year):** hourly peak 294 → 195 kW, bill ~1.85 → ~1.60 MSEK. The factory is simulated; prices and tariffs are real.

## Conflicts to resolve before the slides
- **Flex markets vs tariffs.** `notes/grid_capacity_without_new_grid.md` says "sell on flex markets, not tariffs". Branch B research finds FCR-D at ~290 SEK/kW/yr (estimate), against ~400 SEK/kW/yr saved on peak fees. Small firms also need an aggregator (minimum bids 0.1–1 MW). Power fees are voluntary from 2027, but most local grid companies still charge them. Suggest: peaks first, flex as upside.
- **Factory size.** That note says 20–60 kW factories. `pitch_outline.md` market sizing and the deep dive assume 100–800 kW peaks. Pick one before the market slide.

## Do not say on stage
- "Power tariffs become mandatory in 2027" (stopped 13 Mar 2026).
- "Skåne has no grid capacity". The Svk pause covers only loads of 50 MW or more, and the Skåne/Blekinge consumption queue was ~33 MW (Sep 2025).
