# Problem deep dive (Team 4, 12 Dec 2026)

Status: v3. All six branches done (sources in `notes/research/`). No interviews this phase: section 6 lists assumptions with desk evidence instead.

## Problem tree
1. Bill anatomy: how much of the bill is driven by peaks?
2. Root causes: why do peaks happen, and why don't firms fix them?
3. Who has the problem, and how badly?
4. System side: grid capacity, regulation, flexibility markets
5. What already exists, and why it hasn't solved the problem
6. Customer voice: hypotheses and interview guide

---

## 1. Bill anatomy (computed: `sim/bill_anatomy.py` → `sim/out/bill_anatomy.json`)

Method: one full year (Dec 2025 – Nov 2026) of real SE4 15-min prices. Six real 2026 grid tariffs from `notes/tariffs_and_factcheck.md`. The load shape is our simulated two-shift plastics factory (same weekday profile all year, 8% base load at night and weekends), scaled to a 100, 250 and 800 kW peak. The run also includes the "smart" staggered schedule. VAT, reactive power and overuse penalties are excluded. Energy tax is the reduced manufacturing rate (assumption, verify).

**Share of the annual bill set by peaks (baseline), and yearly saving from smart scheduling:**

| Grid company | Peak-driven share | Saved/yr, 100 kW | Saved/yr, 250 kW | Saved/yr, 800 kW |
|---|---|---|---|---|
| Kraftringen | 24% | 55k SEK | 137k SEK | 437k SEK |
| Öresundskraft | 23% | 54k | 135k | 432k |
| E.ON (tariff unconfirmed) | 22% | 56k | 139k | 445k |
| Kalmar Energi | 15% | 42k | 106k | 340k |
| Karlshamn Energi | 13% | 41k | 102k | 325k |
| Växjö Energi | 4–7% | 27k | 68k | 196k |

Saving = peak fees plus spot cost moved to cheaper hours, about 8–10% of the total bill (except Växjö, about 5%). Total bill for a 250 kW peak factory: about 1.3–1.4 MSEK/yr.

What it tells us:
- **Tariff design decides the value.** Grid companies with a subscribed power fee set by a few worst hours (Kraftringen, Öresundskraft, E.ON) make peaks about a quarter of the bill. Växjö charges mostly a fixed fee by fuse size, so peaks matter less there. **Go-to-market: start in Kraftringen, Öresundskraft and E.ON areas.**
- **One bad hour carries a long tail.** At Kraftringen, a peak in any month raises the subscription for up to 12 months (average of the 6 worst months). Öresundskraft and Karlshamn set the subscription from the year's worst hour.
- **Price timing matters too.** Real SE4 prices over the year (SEK/kWh):

| Price fact (Dec 2025 – Nov 2026) | Value |
|---|---|
| Mean | 1.13 (winter 1.29, summer 1.01) |
| SE4 above SE3 | in 77% of quarters, by 0.28 on average |
| Weekday 06–09 | 1.52, vs 0.95 at night (00–05): the morning start-up is in the most expensive window |
| Daily max minus min | median 1.47, worst 10% of days above 2.39 |
| Quarters above 2 SEK | 12% |
| Range | −0.17 to 8.77 |

Caveats: the load shape is simulated. Seasonal heating is missing, which would raise winter peaks. E.ON's tariff year and how it measures peaks are unconfirmed.

## Real load-curve check: when do peaks happen? (UCI steel dataset)

Data: a Korean steel company, 15-min kWh, all of 2018 (UCI "Steel Industry Energy Consumption"). This is not a Swedish SME, but it is the only real factory curve we have.

- Weekday shape: about 17–21 kW at night. It **jumps to 248 kW at 08:00** at shift start. It **drops at the 12:00 lunch break and restarts at 13:00**.
- **The monthly peak hour always lands in production hours and clusters after start-ups:** 09:00 (4 months), 11:00 (3), 14:00–16:00 (4), 19:00 (1). Of the top 10 hours each month, most fall at 09–11 and 14–16. That is the first 1–3 hours after the morning start and after the lunch restart.
- **The peak is 5× the average load** (max 564 kW vs mean 110 kW). That is a load factor of about 20%, so the grid capacity is paid for but barely used.
- **The monthly peak sits only about 12% above the 10th-highest hour.** So the billing peak is not one freak event but a band of near-peak hours. To cut it, a whole set of hours has to come down. Delaying one machine once is not enough, and that is an argument for an optimizer over a single rule.

Implication for the product: target the morning start and the lunch restart (our sim only models the morning). The twin must model restarts after breaks, not just the shift start.

---

## 2. Root causes (full evidence: `notes/research/branch_A_rootcauses_and_alternatives.md`)
- **Why firms don't fix it: time, not money.** In a Swedish study of 14 manufacturing SMEs, the top barriers were lack of time, other priorities, slim organisation and lack of expertise. Capital ranked fifth. The sample is tiny, so treat it as indicative.
- **No visibility.** In UK data, small manufacturers monitor mainly through the bill and the site meter. Only 13% of small firms monitor both usage and efficiency. Energiforsk (Jan 2026) says customers' grasp of kW versus kWh is low.
- **Audits and aid miss this customer.** The 2020 audit aid closed. The new aid (from Oct 2026) needs at least 2.78 GWh a year, above most of our targets.
- **Gaps:** no measured Nordic study of start-up peaks at SMEs, and no Swedish survey of SME awareness of power tariffs. That makes our steel-plant check and a real customer meter export more valuable.

## 3. Who has it (full evidence: `notes/research/branch_B_segments_and_system.md`)
- **Sweden:** 5,684 manufacturing firms with 10–199 employees. **Skåne:** 6,294 manufacturing workplaces, 55,780 FTE. Firms with 10–249 employees are an estimated 600–700 in Skåne and about 1,100 in Skåne plus Kronoberg, Kalmar and Blekinge. That is an estimate, because SCB has no county × size table.
- **Energy cost:** purchased energy is 1.2–2.2% of production value (3–11% of value added) in plastics, food, metal and wood, and 3.7% (12.7% of value added) in glass and ceramics. For most SMEs it is a margin problem, not a survival problem, except in energy-heavy niches.
- **Pilot sectors:** plastics and rubber (SNI 22), food and beverage (SNI 10–11: cold stores, ovens), metal products (SNI 25: ovens, compressors).

## 4. System side
- **Power tariffs are NOT mandatory from 2027.** The government stopped the requirement (EIFS 2022:1) on 13 Mar 2026, and a new model is due 12 Apr 2027. Each grid company decides for itself until then. → Never pitch "mandatory in 2027".
- **"Skåne is full" is only half true.** Svenska kraftnät's Skåne/Blekinge connection queue was small (about 33 MW of consumption, Sep 2025). The Dec 2026 pause on connection decisions covers only loads of 50 MW or more. → Pitch peaks as a cost and grid-fee problem, not a "no capacity left" problem.
- **SE4 is the expensive zone:** 106.7 against 79.6 EUR/MWh for SE3 over the past year, with higher volatility.
- **Flexibility revenue is small next to peak savings.** Minimum bids are 0.1 MW (FCR) to 1 MW (mFRR/aFRR), so SMEs need an aggregator. FCR-D is about 290 SEK/kW/yr at full availability (estimate), against about 400 SEK/kW/yr saved on peak fees. → Flexibility stays "later upside" in the pitch, not the core.
- E.ON runs 12 local flex markets, with more than 70 MW of winter demand.

## 5. What exists (branch A)
- C&I batteries cost EUR 400–720 per kWh installed (vendor, 2026), with no independent payback figure.
- Flexibility players serve other customers. Sympower works at MW scale. Flower and CheckWatt need a battery. Emulate sells to utilities. Ngenic, Greenely and Tibber serve households. ABB, Schneider and Siemens show no prices and aim at large sites. E.ON Switch pays for flexibility in congested areas.
- **Gap:** nobody sells meter-data-only "when should each machine start" advice to factories with 20–200 employees.

## Data sources
- EU APIs: `notes/research/eu_data_apis.md`. The top picks are Energinet Energi Data Service, Energy-Charts, Eurostat nrg_pc_205, Svk Mimer, and HIPE (open per-machine industrial load data, useful for the twin).
- Swedish datasets: `notes/research/swedish_datasets.md` (raw pulls in `data/raw/sweden/`). Key numbers:
  - **Firm counts (SCB 2025, SNI 10–33):** 4,472 firms with 10–49 employees and 1,212 with 50–199 in Sweden. In the four southern counties, an estimated ~919 and ~305 (Skåne alone ~597 and ~201), scaled from county shares.
  - **Electricity per employee (own arithmetic on SCB tables):** plastics ~54 MWh, food ~49, metal goods ~25, machinery ~15. This backs plastics and food as the first sectors.
  - **Our factory peak sits on top of the grid's peak.** In SE4, 24–27 of the 100 highest winter hours each year fall at 06–09 (eSett, units unverified). A second block at 17–18 means moving load into the evening does not help.
  - **Weather drives demand:** SE4 weekday demand rises ~74 MW per degree colder (r = −0.94 against Malmö temperature). → Temperature becomes a forecast input.
  - **Industry and construction in Skåne used 2.87 TWh in 2024.** The top municipalities are dominated by single large plants (Bromölla, Malmö, Helsingborg), so this is not an SME map.
  - **Ei has no machine-readable tariff file.** Tariffs stay hand-read per grid company.

## 6. Key assumptions (no interviews possible at the hackathon)
We can't talk to customers yet, so each assumption is backed by desk evidence, carries a confidence level, and states what would prove it wrong in a pilot. On stage, only say the "pitch wording".

| # | Assumption | Desk evidence | Confidence | What would prove it wrong (pilot) | Pitch wording |
|---|---|---|---|---|---|
| A1 | Peaks are a large part of the bill | 13–24% of the yearly bill, depending on grid company (our model, real tariffs + prices) | Medium: tariffs and prices real, load simulated | Real meter export shows peak fees <10% | "Up to a quarter of the bill, depending on your grid company" |
| A2 | The peak comes from machines starting together | Steel plant: monthly peaks 1–3 h after start-up and after lunch; US DOE: 05–07 ramp | Medium: one real plant, not Swedish | Peak hour spread randomly across the day | "In the plants we've looked at, the bill is set in the first hours after start-up" |
| A3 | Firms don't act because of time and expertise, not money | Swedish SME study (n=14), UK monitoring data | Low–medium: small sample | Firms say "we know, it's not worth it" with numbers | "Nobody has time to watch the meter, so we do it for them" |
| A4 | Start-ups can move 15–90 min without hurting production | Machine profile ranges (heat-up, tank pre-fill) | Low: engineering ranges, no operator input | Operators refuse to start earlier (staffing, safety) | "Within the limits you set" (the constraints are part of the product) |
| A5 | No one serves this segment with software only | Competitor scan: batteries, MW-scale aggregators, household apps | Medium | A Swedish product for SMEs turns up | "We found no one doing this for small factories" |
| A6 | Savings are worth paying for | ~100–440k SEK/yr per factory (model) against a 2–10k SEK/month price | Low–medium | Willingness to pay below savings share | Show SEK saved, not our price |
| A7 | Factory peaks coincide with grid peaks | SE4: ~25 of the 100 highest winter hours at 06–09 (eSett, units to verify) | Medium | Units wrong / pattern not stable | "When you start up, so does Skåne" |

**What would replace interviews today:** our teammate's experience with customers (anecdotes only, labelled as such) and one anonymized meter export if a customer agrees. A single real curve would raise A1 and A2 to high confidence.
