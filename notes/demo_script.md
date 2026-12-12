**UPDATED ~16:40: leads with heat treatment on a real KIT plant (Johannes's call). Operator mode, no automation.**

# Demo script (60 seconds)

Numbers are from /api/automate on 9 Dec 2026 with the Kraftringen tariff. **One dataset for everything:** each niche is a real anonymous German SME from KIT "50 industrial plants" (Zenodo 3899018, CC BY 4.0, 15-min, full year). We picked the plant whose size and weekday curve best match the niche: heat treatment LG18 (r = 0.83), moulding LG14 (r = 0.95), laundry LG29 (r = 0.93). The machine split is modelled. The rest of the meter is must-run and never moved. Swedish tariffs, SE4 prices and SMHI weather.

**Before going on stage:** run `scripts/demo.sh`, open http://127.0.0.1:8000 in Firefox, and select Heat treatment + Kraftringen + 9 Dec. It runs offline.

| Time | Click | Say |
|---|---|---|
| 0–10 s | Panel open on Heat treatment | "This is a real factory's meter, picked because its curve matches heat treatment. Furnaces, washer and oil heaters all run in the day shift. Around noon they stack up to 404 kW, and in Sweden that peak sets what you pay all year." |
| 10–20 s | Press **Plan tomorrow**. Point at the risk hours | "At 17:00 the engine forecasts tomorrow from the meter history and the SMHI forecast. It sees where the peak will land." |
| 20–35 s | Point at the chart: routine vs plan | "It plans the whole site. The gas generator and the main process are must-run, so they're never touched. Tempering starts at 03:00 with the night crew, the washer at 04:00. The quench oil is heated overnight. The cooling fans ease off for half an hour at a time. Peak: 404 down to 363 kW." |
| 35–45 s | Point at **Auto-approved** and the task list | "Every change is checked against the owner's rules. At 17:00 the shift lead gets a short task list by text. The operator stays in charge, and production always wins. Next morning the meter shows what was followed." |
| 45–55 s | Point at the money box | "About 135,000 kronor a year for this site. 74,000 is lower peak fees and subscription. About 61,000 is cheaper hours, if they're on a spot-price contract. We take 30 percent of what we measurably save, about 40,000. No saving, no fee." |
| 55–60 s | Point at pooled Skåne MW | "Across many factories, that's megawatts taken off the grid at its worst hours. We turn peaks into income." |

**If there's time (15 s):**
- **Cold morning:** turn on cold morning. The plan still holds 363 kW, and the saving goes up to about 147,000 kr/yr.
- **Other niches:** injection moulding (LG14), 290 → 270 kW, about 54,000 kr/yr. Laundry (LG29), 105 → 98 kW, about 23,000 kr/yr. "Bigger, peakier sites save more. That's who we sell to first."
- **Get started tab:** press **Analyse** on the sample files. The five engine steps light up: read, predict, plan, check, measure.

**If asked "why not automate?":** "Step one isn't automation. It's getting into thousands of factories with nothing to install. A free analysis from the meter data, a short task list for the operator, and we only get paid from what we save. Automation is an option later, for the customers who want it."

**If asked "is this real data?":** "Yes. Every load curve is a real factory from one public dataset, KIT's 50 German industrial plants, billed under real Swedish 2026 tariffs and SE4 prices. The machine split inside each curve is modelled. The industry match is by load shape, because the dataset is anonymous. Today the operator carries out the plan. Later, a small box on site can do it automatically."

**If asked "how good is the forecast?":** "On 23 real factories, tested as if it were 17:00 the day before: more accurate than a simple rule (42 vs 50 percent daily peak error) and half the false alarms (3.8 vs 7.3 a month). We don't need to catch every peak. The plan runs on the risky days, and the set-once changes, like start order and timers, cut the peak every day."

**If asked "is 135,000 realistic?":** "The 74,000 from peaks is solid: it comes straight from the tariff. The cheaper-hours part is an estimate. It needs a spot contract, and it assumes the plan is followed."

**If the app fails:** use the screenshots in the deck and tell the same story.

**Don't say:**
- that E.ON or ABB is a partner
- any funding amount
- "all companies must" about the energy-audit law
- that we control machines today
- "zero overhead" (say "no lost production")
