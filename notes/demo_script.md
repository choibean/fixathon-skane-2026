**UPDATED ~16:45: leads with injection moulding (Johannes's call). Operator mode, no automation.**

# Demo script (60 seconds)

Numbers are from /api/automate on 9 Dec 2026 with the Kraftringen tariff. The site is a real meter day (SINTEF open data, Wed 8 Dec 2021) plus our modelled machines. Load we can't explain is marked must-run and never moved.

**Before going on stage:** run `scripts/demo.sh`, open http://127.0.0.1:8000 in Firefox, and select Injection moulding · Helsingborg (the default) + Kraftringen + 9 Dec. It runs offline.

| Time | Click | Say |
|---|---|---|
| 0–10 s | Panel open on Injection moulding · Helsingborg | "This is a plastics moulder in Helsingborg. Real meter data. In the morning, moulders, the granule dryer, the chiller and the heating all ramp up together. That one hour sets its peak, and the peak sets what it pays all year." |
| 10–20 s | Press **Plan tomorrow**. Point at the risk hours | "At 17:00 the engine forecasts tomorrow from the meter history. It sees the peak coming at 10:00: 214 kW." |
| 20–35 s | Point at the chart: routine vs plan | "It plans the whole site. Moulder 3 runs a customer order, so it's never touched. The others start one at a time, from early morning with the night shift. The dryer and heating work overnight. The chiller eases off for half an hour at a time. Peak: 214 down to 185 kW." |
| 35–45 s | Point at **Auto-approved** and the task list | "The plan is checked against the owner's rules. At 17:00 the shift lead gets a short task list by text. The operator stays in charge, and production always wins. Next morning the meter shows what was followed." |
| 45–55 s | Point at the money box | "About 72,000 kronor a year for this site. 47,000 is lower peak fees and subscription. About 25,000 is cheaper hours, if they're on a spot-price contract. We take 30 percent of what we measurably save. No saving, no fee." |
| 55–60 s | Point at pooled Skåne MW | "Across many factories, that's megawatts taken off the grid at its worst hours. We turn peaks into income." |

**If there's time (15 s):**
- **Cold morning:** turn on cold morning. The peak rises to 217 kW, the plan still holds 185, and the saving goes up to about 78,000 kr/yr.
- **Other niches, bigger sites:** laundry in Kristianstad, 368 → 324 kW, about 138,000 kr/yr. Heat treatment in Malmö, 886 → 833 kW, about 318,000 kr/yr. "The bigger the site, the bigger the saving."

**If asked "is this real data?":** "The meter curves are real factories from open data, billed with real Swedish 2026 tariffs and SE4 prices. We place modelled machines inside the real day. The forecast is tested on 44 real sites. Today the operator carries out the plan. Later, a small box on site can do it automatically."

**If asked "is 72,000 realistic?":** "The 47,000 from peaks is solid: it comes straight from the tariff. The cheaper-hours part is an estimate. It needs a spot contract, and it assumes the plan is followed."

**If the app fails:** use the screenshots in the deck and tell the same story.

**Don't say:**
- that E.ON or ABB is a partner
- any funding amount
- "all companies must" about the energy-audit law
- that we control machines today
- "zero overhead" (say "no lost production")
