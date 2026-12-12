# Factory Peak Advisor

**Tomorrow's start list for every factory. No hardware, no risk, paid from what the customer saves.**

> We tell batch factories which machines to start when tomorrow, to cut their electricity peak charges.
> The customer installs nothing, and the system never touches a machine.
> Before they pay anything, we replay their last 12 months and show what they would have saved.

*Energy Fixathon 2026, business idea. Working name. Every number below comes from a multi-model AI analysis from December 2026 (see [Method and sources](#method-and-sources)). The numbers are models, not customer results.*

---

## Contents

1. [The problem](#1-the-problem)
2. [The solution](#2-the-solution)
3. [Our real advantages](#3-our-real-advantages)
4. [The real savings](#4-the-real-savings)
5. [Where it works, and where it does not](#5-where-it-works-and-where-it-does-not)
6. [First pilot leads](#6-first-pilot-leads)
7. [Market size](#7-market-size)
8. [Competition, honestly](#8-competition-honestly)
9. [Five upgrades that keep it simple](#9-five-upgrades-that-keep-it-simple)
10. [Business model](#10-business-model)
11. [Risks and honest limits](#11-risks-and-honest-limits)
12. [Pitch: what to say and what not to say](#12-pitch-what-to-say-and-what-not-to-say)
13. [Method and sources](#method-and-sources)

---

## 1. The problem

Many factories pay a **capacity (peak) charge**, a monthly fee per kW of their highest load. A large part of that peak is **coincidence, not need**. Machines, dryers, compressors and furnaces start in the same hour because "that's how we always start the shift".

- In the modelled Swedish (SE4, Skåne) batch factories, **capacity charges are about 25–35% of the electricity bill**.
- One bad morning can set the peak for the whole month. With some tariffs it raises the **subscribed capacity for a whole year**.
- Spot prices swing a lot during the day. Moving flexible loads a few hours changes what the energy costs.
- Small and mid-sized factories have **no energy manager**. Big platforms (ABB, Siemens, Schneider) are priced for projects, not for a plant that saves 100,000 SEK a year.

## 2. The solution

```
 12 months of meter data      Machine list + production calendar
 (from the grid company)      (from the plant)
            \                       /
             v                     v
        +---------------------------------+
        |  Model: when are the peaks,     |
        |  which loads overlap, what can  |
        |  move, what it costs            |
        +---------------------------------+
                       |
                       v
  Every evening: "Start press 3 at 06:40 instead of 06:00 - saves 1,200 SEK"
                       |
                       v
         The operator decides. We never control anything.
```

**How a customer starts:**

1. **Replay, before any purchase.** We take the last 12 months of meter data, the invoices and the tariff. We recreate the bills and show what the plant would have saved with our start lists.
2. **Right-size the subscription.** We check whether the subscribed capacity is too high. This is often a one-off saving with no change in behaviour.
3. **Daily start list.** Every evening, one short message (SMS or Teams) gives the operator tomorrow's start order.
4. **Verify on the invoice.** We compare the savings with the real monthly invoice, not with a dashboard estimate.

**What the customer needs to give us:** access to their meter data (the customer has a legal right to it), the latest invoices, a machine list, and the shift or job calendar.

**What the customer needs to buy:** nothing.

## 3. Our real advantages

What makes this different. Each point is checked against the competitors the models found.

| # | Advantage | Why it matters | Who does *not* have it |
|---|---|---|---|
| 1 | **Proof before purchase** | We replay the last 12 months against the real invoice before the customer pays. No risk for the customer. | EMS platforms sell monitoring first and show the savings later. Auditors sell a report. |
| 2 | **A decision, not a dashboard** | One concrete start list per day. The 2026 ABB survey found that Swedish industry struggles to turn intent into practice, so we deliver the practice. | ABB, Siemens and Schneider give visibility and alarms. Auditors give a report every four years. |
| 3 | **Zero hardware, zero integration, zero control** | No capex, no IT/OT project, no downtime risk. 31% of Swedish respondents in the ABB survey cite downtime risk as a barrier. | Batteries need capex. Aggregators (Sympower) need controllable MW. EMS platforms need integration. |
| 4 | **Priced for small and mid-sized plants** | A saving of 70,000–190,000 SEK a year is too small for a project team but large enough for us. The models call this the real gap in the market. | Incumbents need projects. Aggregators want megawatts. |
| 5 | **Fast yes** | The plant manager owns the start order and can approve a trial in weeks. No capex committee. | Anything with hardware or integration. |
| 6 | **Honest qualification** | We walk away from plants that cannot move a machine, such as glass furnaces or 24/7 processes. That builds trust with the jury and with customers. | Platforms that sell to everyone. |
| 7 | **Scales like software** | Same data format, same model, same evening message. Every new site is configuration, not engineering. | Hardware-based solutions. |

**The real gap, in one sentence:** nobody has packaged "data you already have → tomorrow's start list → savings checked on the invoice" for small and mid-sized batch factories. The savings are too small for the big players and the risk is too high for anyone who wants control.

## 4. The real savings

### Important: we move energy, we do not reduce it

The total kWh stays the same. What goes down is:

- **the peak (kW)**, which cuts the capacity charge, and
- **the energy price per kWh**, because flexible loads move to cheaper hours.

### Savings per site and month (Sweden, SE4 / Skåne)

| Niche | Consumption | Peak today → cut | Energy moved | Bill today / month | **Saving / month** | Payback on 45,000 SEK |
|---|---|---|---|---|---|---|
| **Batch heat treatment** (GPT) | 150 MWh/month | 600 → 500 kW (−17%) | 15 MWh (10%) | 259,000 SEK | **16,000 SEK** (6%) | 2.8 months |
| Batch heat treatment (Grok / Opus) | 208–333 MWh/month | 700–1,200 kW | – | ~248,000 SEK | **17,200 SEK** (~5%) | 2.6–5 months |
| **Plastic injection moulding** (Grok) | 167 MWh/month | 600 → 528 kW (−12%) | 13 MWh (8%) | 203,000 SEK | **11,000 SEK** (5.4%) | 4.1 months |
| Plastic injection moulding (GPT) | 120 MWh/month | 450 → 385 kW | 9 MWh | ~204,000 SEK | **10,200 SEK** (5%) | ~4.4 months |
| **Metal job shops** (GPT) | 80 MWh/month | 360 → 300 kW | 5 MWh | ~144,000 SEK | **8,600 SEK** (6%) | ~5 months |
| Metal job shops (Grok) | 100 MWh/month | 400 kW | – | 126,000 SEK | **6,800 SEK** (5%) | ~7 months |
| Industrial laundries (Grok / GPT) | 80–83 MWh/month | 300–330 kW (−50 kW) | 6 MWh | 100,000–137,000 SEK | **7,600–8,300 SEK** | 5–6 months |

### Worked example: injection-moulding plant in Skåne (Grok)

A modelled site, not a named customer: 2,000 MWh a year, 600 kW peak, two shifts, about 15 machines, Skånska Energi 2026 tariff, 2025 SE4 spot price.

| Line | Today | With start lists |
|---|---|---|
| Energy | 133,250 SEK | 130,583 SEK (8% of kWh moved at a 20 öre spread) |
| Capacity charge (72 + 44 SEK/kW/month) | 69,600 SEK | 61,248 SEK (peak 600 → 528 kW) |
| Fixed | 500 SEK | 500 SEK |
| **Total per month** | **203,350 SEK** | **192,330 SEK** |
| **Saving** | | **11,020 SEK/month = 132,000 SEK/year** |

- **Payback** on the 45,000 SEK fee: **4.1 months**. After the fee the customer is about **87,000 SEK a year better off**, or **2.9×** the fee.
- **If operators follow only half of the advice:** 5,500 SEK/month. Payback is then 8.2 months. The case is still positive, but no longer an easy yes.

### Worked example: batch heat treater in Skåne (GPT)

1,800 MWh a year, 600 kW peak, E.ON SE4 low-voltage tariff (120.80 SEK/kW/month).

- Peak 600 → 500 kW: **12,080 SEK/month**
- 15 MWh moved at a 250 SEK/MWh spread: **~3,940 SEK/month**
- **Total: 16,021 SEK/month = 192,000 SEK/year.** Payback is 2.8 months.
- **Downside:** with only a 40 kW cut and no gain from timing, the saving is 58,000 SEK a year, just above the fee.

**Rule of thumb from the models:** only sell where the modelled gross saving is **at least 2× the fee (≥ 90,000 SEK/year)**. On the E.ON tariff, the fee breaks even at about a **31 kW** lower peak every month.

## 5. Where it works, and where it does not

### Top three niches

| # | Niche | Why it works | Models |
|---|---|---|---|
| **1** | **Batch heat treatment** (hardening, tempering, vacuum furnaces) | Highest saving per site. Furnace heat-up ramps overlap, and the planner can move the *start* of a recipe without changing its temperature or dwell time. | GPT #1, Opus #1, Grok highest saving per site |
| **2** | **Plastic injection moulding** | Best balance. 10–30 machines, dryers and chillers often start in the same hour. The plant manager owns the start list. | Grok #1, GPT #3 |
| **3** | **Metal job shops** (CNC, sheet metal, stamping) | Largest pool of sites: about 412,000 fabricated-metal enterprises in the EU. Peaks come from machines, compressors and washers starting together. Target only shops above ~300 kW on a real kW tariff. | GPT #2, Grok #3 |

**Wildcard for the demo: industrial laundries.** Grok rated them 5/5 for fit: sharp morning peaks, and operators already sequence the loads. That fits a story about a laundry in Skåne at 07:15.

### Poor fits (say it on stage)

The models agree that these plants have no start time worth optimising:

- container and flat glass (the furnace must always stay hot),
- pulp and paper, primary steel, continuous chemicals,
- 24/7 dairies and slaughter lines,
- most foundries, where the melt is the constraint,
- bakeries and plating shops, where the saving is below the fee,
- sites on a pure energy tariff with no kW charge.

**Sweden is the right pilot market for data access, not the best economic market.** Germany, the Netherlands and Belgium have stronger capacity prices.

## 6. First pilot leads

These are **outreach leads named by the AI models**. We have not contacted them and have no relationship with them. Check the tariff, the loads and who approves a trial before any pitch.

| Niche | Company / site | Why |
|---|---|---|
| Heat treatment | Bodycote, Malmö | GPT's best Skåne lead |
| Heat treatment | Härdservice Norden, Halmstad | Vacuum hardening and batch furnaces |
| Heat treatment | Bodycote, Angered | Second site in the same group |
| Injection moulding | Nolato Polymer, Torekov | Grok's clearest named pilot |
| Injection moulding | Nolato Polymer, Ängelholm | Second site, same company |
| Injection moulding | KB Components, Örkelljunga | Ask for one plant, not corporate energy |
| Injection moulding | Rosti, Malmö | Same: one plant, not headquarters |
| Injection moulding | Holmgrens Plast, Gnosjö | Heater and dryer sequencing around mould changes |
| Metal | Herman Anderssons Plåt, Skåne | Laser, waterjet and bending |
| Cluster | Gislaved / Gnosjö | Sweden's densest plastics and metal SME cluster. Pull companies with 20–100 employees. |

**Leads with a reported ABB link** (useful with ABB in the room, but weaker pilots):

- Lyckeby Stärkelsen, Kristianstad (ABB control system, partial fit)
- Delicato (ABB robotics)
- Ljunghäll, Södra Vi (ABB robots, but the melt sets the peak)

**Not pilots:** Ardagh Limmared, Saint-Gobain Sekurit Eslöv, SSAB, pulp mills.

## 7. Market size

| | Grok | GPT-6.2 Sol Pro | Opus |
|---|---|---|---|
| Qualified sites, Sweden | ~400 | ~600 | – |
| Qualified sites, EU-27 | ~8,000 | ~15,000 | ~15,000 |
| Our revenue if every qualified EU site buys (45,000 SEK ≈ €4,000 / year) | €32M / year | €60M / year | – |
| **Customer savings, 5% adoption** | **€4M / year** | **€4.5M / year** | €14M / year |
| **Customer savings, 20% adoption** | €16M / year | **€18M / year** | €58M / year |
| Peak demand reduced, 20% adoption | 80 MW | 120 MW | – |
| Energy moved, 20% adoption | 160 GWh / year | 180 GWh / year | – |
| Realistic first 2–3 years | 25 Swedish sites ≈ 1.1M SEK revenue a year | 30 Swedish sites ≈ 1.35M SEK revenue a year | – |

**Stage-safe number:**

> *If 5% of an estimated 8,000–15,000 European batch factories adopt, they save about €4–5 million a year; at 20%, about €16–18 million. This is a model, and it excludes every plant that cannot move a machine.*

**CO2:** do not claim it for Sweden. Swedish electricity is almost fossil-free, so moving an hour avoids almost no CO2. In fossil-heavy EU markets it may count, but only with marginal-emission data.

## 8. Competition, honestly

| Company | Country | What they do | Overlap | Our difference |
|---|---|---|---|---|
| **Skye** | Sweden | Re-plans industrial production against spot prices and grid tariffs | **High, closest rival** | Small sites, operator-approved advice, no plant integration |
| encentive (flexOn) | Germany | AI that schedules and *controls* industrial loads | High | They control assets and target large sites. We advise. |
| SnerpaPower | Iceland | Forecasting, scheduling and trading for large users | High | A narrow start list, not a trading platform |
| etalytics | Germany | Dispatch for coupled industrial energy systems | High | Job-start advice, not system dispatch |
| ABB Ability (Energy Manager, OPTIMAX) | Switzerland / Sweden | Monitoring, forecasting, optimisation | Medium | Needs a project and usually hardware. We can **complement** installed ABB systems. |
| Siemens SIMATIC Energy Manager | Germany | EMS inside the automation stack | Medium | Sold to the automation budget, not the plant manager's peak bill |
| Schneider EcoStruxure | France | Metering, demand alerts, shadow billing | Low–medium | Hardware first. We install nothing. |
| Sympower | Netherlands / Sweden | Aggregates industrial flexibility for reserve markets | Medium | Needs controllable MW. A 70 kW stagger is not their product. |
| CheckWatt, Ingrid Capacity, battery suppliers | Sweden | Batteries and peak shaving | Medium | No capex. We move work, not electrons. |
| E.ON / Vattenfall energy services | Sweden | Own the tariff and the meter file | **Strategic threat** | They hold the data. Partner or move faster. |
| Energy auditors (AFRY and others) | Sweden | Audits every four years | Medium | A daily instruction, not a report. Possible referral partner. |

**The jury will most likely mention:** ABB, Siemens, Skye, and "why not just a battery?"

**One-line answer:** *They sell hardware, control or megawatts. We sell a replay of last year and a start list, and we walk away if the site cannot move a machine.*

## 9. Five upgrades that keep it simple

The rule: **only add what runs on the same data.** No sensors, no automatic control, no batteries of our own.

### 1. Subscription right-sizing (biggest and fastest)
Many plants subscribe to more capacity than they need. It shows directly in the 12-month data. Fixing it takes one call to the grid company and no change in behaviour. We make it **step one of every replay**, so the customer saves money before the first start list arrives.

### 2. Gain-share pricing: no saving, no fee
Instead of a fixed 45,000 SEK, we take for example **30% of the saving verified on the invoice**. The replay makes this possible to calculate, and it takes the customer's risk to zero. This is the strongest sales argument we have.

### 3. Turn peaks into income
We pool the flexible loads of many customers and offer them to the grid company, through local flexibility markets (for example NODES-based markets or DSO programmes). It is still advice only: *"Can you move dryer 2 to 09:00 tomorrow? You earn 800 SEK."* This speaks directly to the grid capacity shortage in Skåne, and to grid companies such as E.ON.

### 4. One message per evening, with an AI to ask
- **The message:** *"Start press 3 at 06:40 instead of 06:00, saves 1,200 SEK."*
- **The operator can ask:** *"Can I run the dryer now?"*
- **The model learns** which advice operators actually follow and adapts the start list. This is AI people see and use, not another dashboard.

### 5. Energy mapping included
Under the new Swedish law (proposed start 1 April 2027), companies with total energy use above 10 TJ (about 2.78 GWh) a year must map their energy use. Our data covers much of that work. The customer then pays from the **compliance budget** instead of a savings budget, and stays longer.

### Deliberately *not* added
Sensors, automatic machine control and our own batteries. They would destroy the simplicity that separates us from ABB, Siemens and Skye. When a battery makes sense, we refer the customer to a partner.

## 10. Business model

| Model | Price | When |
|---|---|---|
| **Replay pilot** | Fixed price, or free with the gain-share model | Step one with every customer |
| **Subscription** | ~45,000 SEK (≈ €4,000) per site per year | Plants with a stable, proven saving ≥ 90,000 SEK/year |
| **Gain-share** | ~30% of the saving verified on the invoice | Default offer: no saving, no fee |
| **Flexibility income** | Share of the payment from the grid company | When customers are pooled into flexibility offers |
| **Compliance add-on** | Included or a small extra fee | Plants under the energy-mapping law |

**Go-to-market:** Skåne and Gnosjö first, with direct sales. Then partners (grid companies, energy auditors, possibly ABB) for the Nordics and DACH.

## 11. Risks and honest limits

| Risk | Why it matters | Mitigation |
|---|---|---|
| **Operators ignore the advice** | Half compliance halves the saving. | Gain-share pricing, evening messages, learning which advice is followed |
| **One missed peak** | It can reset the subscribed capacity for a year. | Focus the advice on the few expensive hours, not the average hour |
| **The meter does not show which batch can move** | It shows *when* the peak happened, not *why*. | Ask for the operator's job calendar together with the meter data |
| **Tariff changes in Sweden** | The universal effect-tariff requirement was stopped in 2026. Many small connections have no kW fee. | Qualify every lead on its invoice, and lead with larger connections |
| **Utilities move first** | E.ON and Vattenfall already hold the data. | Partner with them, or build the customer base faster |
| **Direct competitors** | Skye, encentive and others already optimise schedules. | Win on simplicity, price and proof before purchase in the SME segment |
| **12 months of 15-minute data is not guaranteed** | The right to quarter-hour data started in November 2023. | Fall back to hourly data and invoices |

## 12. Pitch: what to say and what not to say

### One-liners

> *"We tell heat treaters and injection moulders which machines to start tomorrow, cutting their peak charges by 10,000–16,000 SEK a month, with no hardware and no control."*

> *"No hardware, no risk: we replay your last year for free, and only get paid from what you save. Then we turn your peaks into income."*

### The three numbers to say on stage

1. **10,000–17,000 SEK a month** for a typical Skåne heat treater or injection moulder (modelled, payback 3–4 months).
2. **About 400–600 target sites in Sweden** and **8,000–15,000 in the EU**, after a flexibility filter. Not the 45,000 Swedish manufacturing companies.
3. **€4–18 million a year** in European customer savings at 5–20% adoption (modelled).

Say the downside in the same breath: if operators ignore half the start list, payback slips toward eight months, and without a kW charge there is no sale.

### Fact-check of earlier claims (Grok and GPT agree)

| Claim | Verdict | Say instead |
|---|---|---|
| "Factories lose 0.6–1.4 billion SEK a year" | **Unverified** | Drop it. |
| "A site saves 180–430k SEK a year" | That is the top end | "66,000–190,000 SEK a year, depending on how well operators follow the advice." |
| "800 companies must map energy from April 2027" | Partly | The law is proposed to start 1 April 2027 for total energy above 10 TJ (2.78 GWh), all energy carriers. First audits mostly in 2028. About 800 industrial companies and 3,100 in other sectors. |
| "Svenska kraftnät pauses connections" | Overstated | The pause covers withdrawals of 50 MW and more, 3 Dec 2026 – 30 Jun 2027, mainly data centres. Do not say factories cannot connect. |
| "ABB: execution, not technology" | Partly | 31% cite downtime risk. Cost (43%) is a bigger barrier. Use it as a paraphrase, never in quotation marks. |
| "Meter data and machine specs are all we need" | Too strong | Add the operator's production calendar. |
| "Grid companies must provide interval data" | Verified, with a nuance | Customers have a right to their data and can request 15-minute metering. A clean 12-month history is not guaranteed. |

**Closing line:**
> *"Which of your customers should we run the replay with first?"*

---

## Method and sources

- **How it was made.** One structured prompt was sent to several AI models through OpenRouter, on 12 December 2026, with web search on.
  - Complete answers came from **Grok 4.7** and **GPT-6.2 Sol Pro**.
  - **Claude Opus 5.5** gave its executive summary and assumptions only.
  - Sonar Reasoning Pro returned an error, and Sonar Deep Research was not run.
- **Agreement between models.** Where the models agree, this document says so. Where they disagree, both values are shown.
- **The numbers are models, not measurements.** The site counts in the sub-segments are estimates. The savings assume that operators follow the advice. Verify every number before you use it externally.
- **Sources cited by the models include:**
  - Nord Pool and elspotpriser.se (SE3/SE4 spot prices),
  - E.ON, Skånska Energi and Kraftringen 2026 tariffs,
  - Eurostat (industrial electricity prices and enterprise counts),
  - Energimarknadsinspektionen (metering rights),
  - Energimyndigheten and Government proposition 2026/27:20 (energy-mapping law),
  - Svenska kraftnät (3 Dec 2026 connection notice),
  - ABB press release, 10 March 2026 (survey of 2,700 decision-makers),
  - company websites of the named leads and competitors.
- **Machine-readable figures** are in [`data/savings-model.json`](data/savings-model.json).

*Disclaimer: this is a hackathon business case. The named companies are potential leads identified by AI research. We have not contacted them and have no relationship with them.*
