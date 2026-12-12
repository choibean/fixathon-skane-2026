# More_Functions: beyond the peak

**For:** the front-end demo builders.
**What it is:** everything needed to build the "Beyond the peak" demo and the full offer around it:
- the concept and the five extra layers,
- the niches and the EBIT figures,
- the exact logic and formulas,
- what data goes in and what message comes out, per branch,
- the UI layout,
- the honesty rules.

**Reference build (working):** `demo/beyond.html`, in the same folder as demo 1 (`demo/index.html`). It shares `style.css`, `demo-data.js` (the real data) and `replay.js` (the peak model). Open it in Chrome to see every function described here working.

**Labels used in this file:**
- **REAL**: calculated from measured data.
- **MODEL**: a rule of thumb or a sector median, to be verified.
- **ILLUSTRATIVE**: an example text that needs customer data we don't have.

Keep these labels visible in the UI as well.

---

## 1. The idea in one line

> *One data connection → lower peaks, less waste, a cheaper energy mapping, and the right retrofits, paid mostly from what the customer saves.*

- **Demo 1 (peak & timing)** **moves** energy to cheaper moments. The total kWh stays the same.
- **Demo 2 (beyond the peak)** finds energy the factory **doesn't need at all**. The kWh go down.

The customer installs nothing. We give advice only and never control a machine.

---

## 2. The five extra layers

| # | Layer | How | Data needed | Status |
|---|---|---|---|---|
| 1 | **Closed-hours waste** | Load while the factory is closed (nights, weekends) is compared with the plant's **own best** closed periods. | The meter data we already have | **REAL** |
| 2 | **Compressed-air leaks and pressure** | Compressor load while everything else is off means leaks. Lowering the pressure setpoint by 1 bar saves about 7% of compressor energy. | Meter data and compressor specs | MODEL |
| 3 | **AI on the machine mix → retrofits** | Split the plant's measured use over its machine groups, then rank retrofits by payback (drives, servo pumps, heat recovery…). **We sell the advice; a partner sells the hardware.** | A machine list, given once | MODEL |
| 4 | **Smarter start list from external data** | 15-minute prices, weather, the production plan, grid tariff windows, flexibility markets (§4) | Mostly public data | Part of demo 1 |
| 5 | **The energy-mapping law** | Our data covers much of the consultant work in the mandatory energy mapping. | Already collected | MODEL |

**Measured off-hours use in the five real demo factories (REAL)**

| Plant | Share of all kWh used off-hours (weekends, before 05:00, after 22:00) | Weekday night load vs daytime load | Typical weekend load vs daytime load | Weekend MWh per year |
|---|---|---|---|---|
| A, large (1,252 kW) | 39% | 97% (runs 24/7) | 33% | 650 of 4,493 |
| B, mid-size, two shifts (523 kW) | 21% | 36% | 8% | 91 of 1,493 |
| C, small, very peaky (391 kW) | 21% | 18% | 16% | 69 of 584 |
| D, mid-size, steady (369 kW) | 29% | 33% | 34% | 242 of 1,502 |
| E, small workshop (169 kW) | 43% | 80% | 50% | 125 of 526 |

---

## 3. The niches

### Top three, plus the demo wildcard

| # | Niche | Why it works |
|---|---|---|
| **1** | **Batch heat treatment** (hardening, tempering, vacuum furnaces) | Highest saving per site. Furnace heat-ups overlap, and the planner can move the *start* of a recipe without changing temperature or dwell time. |
| **2** | **Plastic injection moulding** | Best balance. 10–30 machines, with dryers and chillers often starting in the same hour. The plant manager owns the start list. |
| **3** | **Metal job shops** (CNC, sheet metal, stamping) | Largest pool: about 412,000 fabricated-metal enterprises in the EU. Peaks come from machines, compressors and washers starting together. Target shops above ~300 kW on a real kW tariff. |
| Wildcard | **Industrial laundries** | Rated 5/5 for fit: sharp morning peaks, and operators already sequence the loads. A strong demo story. |

### Poor fits (say it openly)
These plants have no start time worth optimising, or the saving is below the fee:
- container and flat glass, pulp and paper, primary steel, continuous chemicals,
- 24/7 dairies and slaughter lines,
- most foundries,
- bakeries and plating shops,
- sites on a pure energy tariff with no kW charge.

### Peak & timing savings per site from the research (SE4 / Skåne, MODEL)

| Niche | Bill today / month | Saving / month | Payback on 45k SEK |
|---|---|---|---|
| Batch heat treatment | ~250,000 SEK | 16,000–17,200 SEK | 2.6–5 months |
| Injection moulding | ~203,000 SEK | 10,200–11,000 SEK | ~4 months |
| Metal job shops | 126,000–144,000 SEK | 6,800–8,600 SEK | 5–7 months |
| Industrial laundries | 100,000–137,000 SEK | 7,600–8,300 SEK | 5–6 months |

**Sales rule:** only sell where the gross saving is **at least 2× the fee (≥ 90,000 SEK/year)**.

---

## 4. External data that makes the advice smarter

| Data | Why it matters |
|---|---|
| **15-minute day-ahead prices** (live since 1 Oct 2025; visible in our SE4 data) | Quarter-hour price swings are now real money. Demo 1 already uses them. |
| **Weather forecast** | Temperature drives chillers, cold rooms and ventilation, so the peak risk can be predicted the day before. Cold weather also enables free cooling. |
| **Production plan** (ERP or Excel export) | Moves the advice from "some flexible load" to "press 3". The biggest accuracy gain. |
| **Grid tariff windows** | New time-of-use tariffs are proposed for 2027 and every grid company calculates them differently. We keep that logic updated. |
| **Local flexibility markets** in SE4 (DSO programmes, NODES-type markets) | Payment for moving load at congested hours. Small money today, but it fits the Skåne capacity story. |
| **Reserve markets** (FCR-D, mFRR) | **Partner with an aggregator** (e.g. Sympower, CheckWatt) rather than build it. Prices are falling as batteries flood the market: a bonus, not the business case. |

---

## 5. The energy-mapping law

- **Who:** under the proposed Swedish law (from 1 April 2027), companies above **10 TJ (2.78 GWh) of total energy a year** must map their energy use **every four years**. Above **85 TJ (23.6 GWh)** they need an **energy management system**.
- **How many:** about 800 industrial companies and about 3,100 others (from our AI research).
- **Cost today:** a typical mapping costs about **300,000 SEK**, of which about **150,000 SEK is consultant time** (from our AI research).
- **What our data covers:**
  - 12 months of cleaned 15-minute load data,
  - use per machine group,
  - closed-hours waste and base load,
  - ranked measures with paybacks,
  - before/after proof from the real invoices.
- **Saving for the customer:** 30–50% of the consultant hours (demo default 40%). That is **about 50–100k SEK per four-year cycle**, or roughly 12–25k SEK a year, plus a mapping that is always up to date.
- **The catch:** a certified energy auditor still has to sign it. **Partner with auditors** (AFRY, Sweco, smaller firms) so they become a sales channel instead of competitors.
- **Sales angle:** the customer pays from the **compliance budget**, not the savings budget, and stays longer.

---

## 6. EBIT and EBITDA: how much the saving lifts profit (MODEL)

**Assumptions**
- **Annual use:** about 3,000 full-load hours, so 500 kW ≈ 1.5 GWh/yr and 1,000 kW ≈ 3.0 GWh/yr.
- **Electricity price:** about 1.35 SEK/kWh all-in (SE4 2025), so the bill is ≈ 2.0 MSEK/yr at 500 kW and ≈ 4.0 MSEK/yr at 1,000 kW.
- **Peak+timing saving:** ≈ 100k SEK/yr at 500 kW and ≈ 185k at 1,000 kW.
- **Full stack saving:** ≈ 250k and ≈ 450k SEK/yr.

| Sector | Size | Electricity share of revenue | Revenue | EBITDA (margin) | EBIT (margin) | Peak+timing → EBIT | Full stack → EBIT |
|---|---|---|---|---|---|---|---|
| **Heat treatment** | 500 kW | ~10% | 20 MSEK | 3.6 MSEK (18%) | 1.6 MSEK (8%) | **+6%** | **+16%** |
| | 1,000 kW | ~10% | 40 MSEK | 7.2 MSEK (18%) | 3.2 MSEK (8%) | **+6%** | **+14%** |
| **Injection moulding** | 500 kW | ~4% | 50 MSEK | 5.0 MSEK (10%) | 2.5 MSEK (5%) | +4% | +10% |
| | 1,000 kW | ~4% | 100 MSEK | 10 MSEK (10%) | 5.0 MSEK (5%) | +4% | +9% |
| **Metal job shop** | 500 kW | ~2.5% | 80 MSEK | 8.0 MSEK (10%) | 4.8 MSEK (6%) | +2% | +5% |
| | 1,000 kW | ~2.5% | 160 MSEK | 16 MSEK (10%) | 9.6 MSEK (6%) | +2% | +5% |
| **Industrial laundry** | 500 kW | ~6% | 33 MSEK | 4.6 MSEK (14%) | 2.0 MSEK (6%) | +5% | +12% |
| | 1,000 kW | ~6% | 67 MSEK | 9.3 MSEK (14%) | 4.0 MSEK (6%) | +5% | +11% |

*The uplift is the gross saving divided by EBIT. Subtract our fee for the net effect.*

**What it shows**
- **Heat treatment and laundries:** energy is a big share of their costs, so profit rises by **6–16%**. They are the best first customers.
- **Metal job shops:** only **2–5%**. They need volume, or the full stack, to care.
- **A line for the jury:** *at a 5% EBIT margin, saving 100k SEK is worth the same as 2 MSEK of new sales, with no new customers and no capex.*

**Source warning:** the margins and electricity shares are typical sector medians from our analysis, **not looked-up accounts**. Check a few real companies per SNI code on allabolag.se or UC before the pitch.

---

## 7. What one customer could be worth

**Two versions, both valid.** They differ because the demo page calculates more conservatively.

| Layer | Earlier estimate, Plant B (523 kW, ~2 MSEK bill) | Demo 2 result, Plant B as a laundry |
|---|---|---|
| Peak & timing (demo 1) | ~100k SEK | 99,415 SEK (REAL replay) |
| Closed-hours waste | 20–60k SEK | 25,828 SEK (REAL) |
| Compressed-air leaks and pressure | 15–25k SEK | 16,526 SEK |
| Retrofits (partner capex) | 50–80k SEK | 53,346 SEK (top 3, payback ≤ 5 yrs) |
| Lower audit cost | 12–25k SEK | 15,000 SEK |
| Flexibility income | 0–20k SEK | not in the demo |
| Overlap, so nothing counts twice | – | −14,355 SEK |
| **Total** | **~200–300k SEK/yr (10–15% of the bill)** | **195,759 SEK/yr = 9.6% of the bill, +10% EBIT** |

**Demo 2 results for Plant B under each branch** (same real load data; branch sets the machine mix and the sector medians):

| Branch | Full stack per year | Share of bill | EBIT uplift |
|---|---|---|---|
| Industrial laundry | 195,759 SEK | 9.6% | +10% |
| Heat treatment | 180,937 SEK | 8.9% | +11% |
| Injection moulding | 198,897 SEK | 9.8% | +8% |
| Metal job shop | 226,338 SEK | 11.1% | +5% |

---

## 8. Exact logic and formulas (what the code does)

### Shared constants
| Constant | Value |
|---|---|
| FX | 11.0 SEK/EUR |
| Price per kWh (SEK) | spot (EUR/MWh) × 11 / 1000 × 1.05 + 0.096 |
| Average 2025 SE4 price | the mean of that per-kWh price over all slots of the year |
| Fee | 45,000 SEK/year |

### 8.1 Closed-hours waste (REAL)

**Periods**
- **Weekends:** Saturday 00:00 to Monday 00:00 (52 a year).
- **Weeknights:** Monday–Thursday, 22:00 to 05:00 the next morning (~208 a year).

**When a period counts as "closed"**
- Its **highest 15-minute load is below 60%** of the weekday daytime median.
- The daytime median is the median 15-minute load Monday–Friday, 09:00–15:00.

**Enough data?**
- At least **8 closed weekends** or **20 closed nights** are needed.
- Otherwise show: *"This factory runs production then, so there is no closed-hours waste to find here."*
- Never invent a saving.

**The calculation**
- **Benchmark:** the **10th percentile** of the kWh of the closed periods (the plant's own best).
- **Gap:** Σ max(0, kWh of the period − benchmark).
- **Saving (SEK/yr):** gap × the average price during those periods × the share fixed (slider 20–80%, default 50%).
- **Always-on load (kW):** benchmark kWh ÷ the period's hours.
- **Worst period:** the closed period with the most kWh. Highlight it in red; it feeds the alert message.

**Real results** (50% fixed)

| Plant | Closed weekends | Always-on load | Weekend gap | Closed weeknights | Always-on load | Night gap | Total saving / yr |
|---|---|---|---|---|---|---|---|
| A | 3 of 52 → runs production | – | – | 10 → runs | – | – | 0 (honest: nothing to find) |
| B | 42 of 52 | 23 kW | 18.6 MWh | ~130 | 37 kW | 62.3 MWh | **25,828 SEK** |
| C | 52 of 52 | 14 kW | 33.3 MWh | ~208 | 15 kW | 20.7 MWh | **16,978 SEK** |
| D | 23 of 52 | 71 kW | 22.9 MWh | 20 | 62 kW | 1.6 MWh | **7,282 SEK** |
| E | 4 of 52 → runs production | – | – | 58 | 11 kW | 1.3 MWh | **469 SEK** |

### 8.2 Compressed air (MODEL)

**Inputs (sliders)**

| Input | Range | Default |
|---|---|---|
| Compressor kW | 5–150 | plant peak × branch share (laundry 6%, heat 5%, injection 6%, metal 15%) |
| Running hours | 2,000–8,000 | 5,000 |
| Leak share | 5–35% | 25% (20–30% is commonly cited for plants without a leak programme) |
| Lower the pressure by | 0–1.5 bar | 0.5 |

**Formula**
- kWh saved = kW × hours × 0.75 (average load) × (leak share × 0.6 [we fix 60% of leaks] + bar × 0.07).
- SEK = kWh × the average price.

**How we detect leaks:** compressor load while production is off. A Sunday leak test (all tools off, compressor running) gives the exact rate.

### 8.3 Retrofits from the machine mix (MODEL)

**Per machine group (editable in a table)**
- **kW** = plant peak × the group's share (used for the cost).
- **Share of use** = a % of the plant's **real measured MWh**.
- **MWh/yr** = plant MWh × share.
- **Saving (SEK/yr)** = MWh × 1000 × the measure's saving % × the average price.
- **Cost (SEK)** = kW × the measure's cost per kW.
- **Payback** = cost ÷ saving.

**Sorting and counting:** sort by payback. **Only the top 3 count in the total, and only if their payback is ≤ 5 years.** The table footer shows the same counted sum.

**Measure table**

| Measure | Saving on that group's electricity | Cost per kW (SEK) |
|---|---|---|
| Variable-speed drive (fans, pumps) | 20% | 2,000 |
| Servo pump retrofit (hydraulics) | 30% | 5,000 |
| Compressor heat recovery (replaces electric heating) | 15% | 1,500 |
| Dryer exhaust heat recovery | 10% | 2,500 |
| Ironer standby in gaps > 20 min | 8% | 300 |
| Furnace idle/holding control (cool down or hold) | 6% | 200 |
| Furnace door seals and insulation | 5% | 800 |
| Barrel insulation jackets | 15% | 600 |
| Free cooling in the Swedish winter | 25% | 2,500 |
| Resin dryer on demand (dew-point control) | 20% | 800 |
| Auto standby on idle CNC machines | 8% | 100 |
| Washer heating timer | 15% | 150 |
| IE4 motors at the next replacement | 3% | 1,500 |

### 8.4 Energy-mapping law (MODEL)

**Inputs (sliders)**

| Input | Range | Default |
|---|---|---|
| Other energy (heat, gas, steam) vs electricity | ×0–3 | laundry 1.5, heat 0.2, injection 0, metal 0.3 |
| Cost of one mapping | 100–600k SEK | 300k |
| Consultant work our data replaces | 20–60% | 40% |

**Formula and output**
- Total GWh = electricity MWh ÷ 1000 × (1 + other).
- **Above 2.78 GWh:** saving per cycle = mapping cost × 0.5 (the consultant share) × the replaced share. Per year = ÷ 4. Default: 60k per cycle, **15k SEK/yr**.
- **Above 23.6 GWh:** show "energy management system required".
- **Below 2.78 GWh:** show "Not required by law". The voluntary review is included at no extra cost. Count 0 SEK.

### 8.5 Peak & timing in the stack
- This is the demo 1 replay at default settings: **12% lower peak, 3% smart timing, 3-hour window, 100% follow-through, tariff 116 SEK/kW/month** (Skånska Energi).
- The "best month" (the largest drop in peak charge) feeds the evening message.

### 8.6 Full stack, overlap and profit
- **Gross** = peak & timing + closed-hours + compressed air + retrofits + law.
- **Overlap** = 15% × (closed-hours + compressed air + retrofits). A leaking compressor, for example, also shows up as closed-hours waste.
- **Total** = gross − overlap. Show it as a SEK figure, as a % of the yearly bill, and per month.
- **Profit:**
  - revenue = bill ÷ the sector's electricity share; EBIT = revenue × the sector's EBIT margin.
  - Show **+X% EBIT** and "the same as Y MSEK of new sales" (total ÷ EBIT margin).
  - Sector values (electricity share / EBIT margin): laundry 6% / 6%, heat treatment 10% / 8%, injection moulding 4% / 5%, metal job shop 2.5% / 6%.

---

## 9. Per branch: exactly what goes in and what message comes out

**Rules for every message**
- It is short, has one action, and gives a SEK value.
- It arrives at a fixed time: the evening before, Monday morning, Sunday night, or quarterly.
- Never a dashboard.
- We learn which advice gets followed and stop sending what isn't.

**Message types (colour tags in the UI):** Start list (blue) · Weekly (purple) · Alert (red) · Investment (green).

**Numbers in the message templates:**
- `{…}` values are filled in from the calculations in §8.
- Fixed numbers inside the weekly messages are **ILLUSTRATIVE**, because they need production data (kg, batches, CNC states, outdoor temperature) that our dataset doesn't have.

### 9.1 Industrial laundry 🧺 (other energy ×1.5, compressor 6% of peak)

**Data in**
1. 15-minute meter data for the last 12 months (from the grid company, with the customer's consent)
2. Invoices: electricity, grid tariff, gas or steam
3. Machine list: dryers and ironer (kW, heat source), tunnel washer, fans, compressor
4. **Kilos of linen per day** (from the production system, or one number typed in each evening)
5. Shift plan and delivery deadlines (e.g. hospital linen out by 06:00)
6. Automatic: SE4 prices, the weather forecast, the grid tariff rules

**Machine mix** (share of use → measure): tumble dryers, electric heat 35% → dryer exhaust heat recovery · flatwork ironer 20% → ironer standby · tunnel washer drives and pumps 10% → VSD · exhaust and ventilation fans 8% → VSD · hot-water and steam pumps 5% → VSD · air compressor 6% → compressor heat recovery.

**Logic**
1. Every day, calculate **kWh per kg of linen** and compare it with the plant's own best 10% of days.
2. The time of day points to the cause:
   - morning heat-ups overlapping: a peak,
   - half-full dryers: high kWh/kg in the middle of the day,
   - the ironer heated with no linen: flat load during gaps,
   - load while closed: fans, compressor or boiler keep-warm.
3. Turn each cause into SEK and send only the top 1–2 actions.
4. Check the next invoice and learn what gets followed.

**Messages out**
- **Evening, 18:00 (Start list):** "Tomorrow is a peak-risk day. Start the **ironer heat-up at 05:30** instead of 06:00, and start **dryers 1–4 ten minutes apart**. Keeps the month's peak near {cap} kW. Worth ≈ {peak saving} SEK this month."
- **Monday, 07:00 (Weekly, ILLUSTRATIVE):** "Last week: **0.92 kWh/kg** (your best weeks: 0.81). Most of the gap was Tue–Wed afternoons, when **dryers ran about 60% full**. Fill dryers to 90% or wait for the next batch. Worth ≈ 2,600 SEK/week."
- **Sunday, 22:00 (Alert):** "Closed weekend **{date}**: the plant used **{kWh}**. Your best closed weekends use {benchmark} kWh. Likely: exhaust fans, the compressor or steam-boiler keep-warm. That weekend cost ≈ {SEK} SEK extra. Check Monday morning."
- **Quarterly (Investment):** "Best measure this quarter: **{group} → {measure}**. ≈ {SEK}/yr, payback about {years}. Next on the list: {measure 2} on {group 2}. Want a partner quote?"

**Weekly KPIs:** kWh per kg of linen (and your best week) · monthly peak kW against target · closed-hours base load kW · SEK saved, checked on the invoice.

### 9.2 Heat treatment 🔥 (other energy ×0.2, compressor 5% of peak)

**Data in**
- 15-minute meter data for 12 months, plus invoices and tariff
- Furnace list: kW, type, max load (kg), heat-up time
- Batch log: start and end, kg per batch, recipe
- Order backlog with due dates
- Automatic: SE4 prices, weather, grid tariff rules

**Machine mix:** batch hardening furnaces 45% → idle/holding control · tempering furnaces 20% → door seals and insulation · quench-oil circulation pumps 5% → VSD · cooling-water pumps and fans 8% → VSD · parts washer 7% → washer heating timer · air compressor 5% → compressor heat recovery.

**Logic**
1. Stagger furnace **heat-ups** so two never ramp in the same 15 minutes.
2. **Batch fill rate** (kg per batch against max): combine orders with the same recipe.
3. **Hold or cool down?** Compare the kWh to keep a furnace hot over a gap with the kWh to reheat it, and advise the cheaper option.
4. Track **holding power at the same temperature** week by week. A rise means a worn door seal or insulation.

**Messages out**
- **Evening (Start list):** "Tomorrow: start **furnace 2 at 04:30** and **furnace 4 at 06:15**, not both at 05:30. Peak stays near {cap} kW. Worth ≈ {SEK} this month."
- **Monday (Weekly, ILLUSTRATIVE):** "Batch fill was **64%** last week (your best weeks: 82%). Orders 4471 and 4480 share a recipe: run them together on Thursday. Saves one batch ≈ 900 kWh."
- **Sunday (Alert):** the closed-hours alert. Likely causes: furnaces held hot without a batch, or cooling pumps left running.
- **Quarterly (Investment):** "Best measure this quarter: {group} → {measure}. ≈ {SEK}/yr, payback {years}. Also watch: holding power per furnace, week by week; a rise means a worn door seal."

**KPIs:** kWh per kg treated · batch fill rate · hours held hot without a batch · monthly peak kW against target.

### 9.3 Injection moulding 🧩 (other energy ×0, compressor 6% of peak)

**Data in**
- 15-minute meter data for 12 months, plus invoices and tariff
- Machine list: tonnage, hydraulic or servo, heater kW
- Dryers and chillers: kW, setpoints
- Production plan: mould changes, planned stops, shots per day
- Automatic: SE4 prices, outdoor temperature, grid tariff rules

**Machine mix:** hydraulic injection machines 35% → servo pump retrofit · barrel heaters 20% → barrel insulation jackets · resin dryers 12% → dryer on demand · chillers 12% → free cooling · cooling-tower pumps 5% → VSD · air compressor 6% → compressor heat recovery.

**Logic**
1. Stagger **restarts after mould changes**, because heaters and dryers ramping together create the peak.
2. **Idle-hot detection:** heating load during planned stops means heaters were left on.
3. **Free cooling:** when it is cold outside, chillers can largely be bypassed.
4. Rank machines by **kWh per 1,000 shots** to find retrofit candidates.

**Messages out**
- **Evening (Start list):** "Tomorrow, after the 06:00 mould change, restart **machines 7, 9 and 12 ten minutes apart**. Peak stays near {cap} kW. Worth ≈ {SEK} this month."
- **Monday (Weekly, ILLUSTRATIVE):** "It was **below 6 °C all week**: free cooling could have carried most of the chiller load. Switch to winter mode. Worth ≈ 3,000 SEK/month in winter."
- **Sunday (Alert):** the closed-hours alert. Likely causes: barrel heaters or resin dryers left on during stops.
- **Quarterly (Investment):** "Top retrofit: **{group} → {measure}**. ≈ {SEK}/yr, payback about {years}. Want a partner quote?"

**KPIs:** kWh per kg or per 1,000 shots · idle-hot hours · chiller kWh against outdoor temperature · monthly peak kW against target.

### 9.4 Metal job shop ⚙️ (other energy ×0.3, compressor 15% of peak)

**Data in**
- 15-minute meter data for 12 months, plus invoices and tariff
- Machine list: CNCs (kW, standby kW), presses, washers, fans
- Compressors: kW, pressure setpoint, the pressure the tools actually need
- Shift plan
- Automatic: SE4 prices, weather, grid tariff rules

**Machine mix:** CNC machines 40% → auto standby · presses and laser 15% → IE4 motors · extraction and ventilation fans 10% → VSD · parts washers 10% → washer heating timer · hydraulic units 5% → servo retrofit · air compressors 15% → compressor heat recovery.

**Logic**
1. **Leaks:** compressor load while all machines are off means air escaping.
2. **Pressure:** compare the setpoint with what the tools need. Each bar lower ≈ 7% less compressor energy.
3. **Standby:** night load in steps of one CNC's standby kW means machines were left on.
4. Time washer heating **before** the shift starts, so it doesn't add to the morning peak.

**Messages out**
- **Evening (Start list):** "Tomorrow: start the **parts-washer heat-up at 05:15**, before the CNCs start at 06:00. Peak stays near {cap} kW. Worth ≈ {SEK} this month."
- **Monday (Weekly, ILLUSTRATIVE):** "**6 of 14 CNCs** stayed in standby overnight Tue–Thu (about 3 kW each). Auto-sleep after 30 minutes idle. Worth ≈ 9,000 SEK/yr."
- **Sunday (Alert):** the closed-hours alert. Likely causes: compressed-air leaks or machines left in standby.
- **Quarterly (Investment):** "Compressed air: lowering the pressure {bar} bar and a one-day leak walk with an ultrasound detector. Worth ≈ {SEK}/yr."

**KPIs:** closed-hours base load kW · compressor kWh per shift · machines left on overnight · monthly peak kW against target.

---

## 10. UI layout of the demo page (as built in `beyond.html`)

**Top bar**
- Logo and the name "Factory Peak Advisor".
- Page tabs: **"1 · Peak & timing" | "2 · Beyond the peak"**.
- Legend pills: REAL (green) = measured data, MODEL (amber) = rule of thumb.

**Hero**
- *"Beyond the peak. Energy that can simply disappear."*
- One paragraph: demo 1 moved energy; this page removes it.

**Main column, five numbered cards**
1. **Closed-hours waste** (REAL)
   - Toggle: Weekends / Weeknights 22–05.
   - Bar chart with one bar per period: closed in blue, production in grey (not counted), the worst one in red. A green line shows "Your best: X kWh".
   - Three callouts: always-on kW, MWh above the plant's best, SEK saved per year.
   - Slider: share of the gap fixed.
   - Empty state when the plant runs production on those periods.
2. **Compressed air** (MODEL)
   - Four sliders.
   - A big green output: SEK per year and MWh less.
   - A "how we detect it" text that quotes the plant's real always-on kW.
3. **Retrofits** (MODEL)
   - Table: machine group · kW (editable) · share of use (editable) · MWh · measure · saving % · SEK/yr · cost · payback.
   - The top 3 rows are highlighted; the footer shows the counted sum.
4. **Energy-mapping law** (MODEL)
   - Three sliders.
   - Output box: in scope or not, and the saving per cycle.
   - A list of what we hand to the auditor.
5. **Playbook**
   - Two boxes, "Data in" and "The logic".
   - Four phone-style message cards (dark), with a time and a type tag.
   - A KPI list.
   - A note that the weekly numbers are illustrative.

**Sticky side panel**
- **KPI card:** "Full stack per year · Plant X · Branch".
  - The big SEK figure, the % of the bill and SEK per month.
  - A stacked bar of the five layers.
  - A legend with SEK per layer and the overlap line.
  - The profit-effect box (+X% EBIT, the same as Y MSEK of new sales).
- **Controls:**
  - Branch buttons: laundry, heat treatment, injection moulding, metal job shop.
  - Real-factory buttons A–E.
  - Note: the load data is real; the branch sets the machine list and the playbook.

**Footer:** method and sources (§12).

**Layout:** the panel stacks above the content below 1,080 px. The page must not scroll sideways on mobile.

---

## 11. Positioning against competitors

| Who | What they sell | Our angle |
|---|---|---|
| **Skye, encentive** | Control and optimisation of production schedules | The whole saving picture from data the plant already has, with no integration |
| **ABB, Siemens, Schneider** | Hardware and platforms | **We feed them qualified retrofit leads** (the ABB hook: our data shows exactly where their drives pay back) |
| **Auditors (AFRY, Sweco…)** | A report every four years | We deliver the data behind it continuously and make their audit cheaper, so they become a partner and channel |
| **Aggregators and batteries (Sympower, CheckWatt)** | They need megawatts or capex | We plug into them through partnerships |
| **E.ON / Vattenfall energy services** | They own the tariff and the meter data | Strategic threat or partner: they hold the data |

**One-line answer for the jury:** *They sell hardware, control or megawatts. We sell a replay of last year and a start list, and we walk away if the site cannot move a machine.*

**Deliberately not added:** sensors, automatic machine control, our own batteries. They would kill the simplicity.

---

## 12. Data sources and honesty rules

**REAL**
- **Factory load:** 15-minute data from the KIT dataset "Load profile data of 50 industrial plants in Germany" (Zenodo 3899018, CC BY 4.0). The plants are anonymous, and their machines are unknown. Days are mapped to 2025 by weekday.
- **Prices:** SE4 day-ahead prices for 2025 from Energy-Charts (CC BY 4.0, Bundesnetzagentur | SMARD.de). Hourly until 30 Sep 2025, 15-minute from 1 Oct 2025.

**MODEL**
- Compressed-air rates, retrofit percentages and costs.
- The law's costs and the number of companies (from our AI research).
- Sector margins and electricity shares, which are not looked-up accounts.
- Tariffs (116 SEK/kW/month for Skånska Energi, 120.8 for E.ON) come from our AI research. **Verify them before external use.**

**ILLUSTRATIVE**
- The weekly kWh/kg, batch, CNC and temperature figures in the messages.

**Say on stage**
- Machine lists are typical for each branch, not the real plants' machines.
- Total kWh is unchanged in demo 1. Demo 2 is where kWh actually go down.
- Don't claim CO2 savings for Sweden: the grid is almost fossil-free.
- Show the plants we would say **no** to (Plant A has no closed-hours waste; Plant E is below the fee in demo 1). It builds trust.

---

## 13. Files

| File | What |
|---|---|
| `demo/index.html` | Demo 1: peak & timing (live replay) |
| `demo/beyond.html` | Demo 2: beyond the peak (this spec) |
| `demo/style.css` | Shared styles |
| `demo/demo-data.js` | Real data: 5 plants × 35,040 slots, plus SE4 2025 prices (`window.DEMO_DATA`) |
| `demo/replay.js` | Peak & timing model (`window.Replay.replay(load, prices, days, opts)`) |
| `demo/build-data.js` | Rebuilds `demo-data.js` from `data/raw/` |
| `data/raw/` | The original KIT CSV files and the SE4 price JSON |
| `data/savings-model.json` | Savings model figures from the research |
| `README.md` | The full business case: niches, market, competition, pilot leads, risks |
