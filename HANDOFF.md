# HANDOFF (2026-12-12, ~14:00) – read this first after /compact

Fixathon Skåne 2026, Team 4 (Johannes, William Kalläne, Johan Källstrand, Rasmus Alpsten).
Submit by **17:45** (Google Slides deck + prototype link; video dropped for now). Jury at tables 17:45–18:30 (~6 min), top 3 pitch 18:45 (4+4 min).
Repo: https://github.com/choibean/fixathon-skane-2026 (private). Rule: always commit + push. Build only in ONE place.

## Decisions made today
- **Product:** forecast tomorrow's peak → create the optimized schedule → one message to the operator → measured savings. Software only, advice never control, no sensors/batteries.
- **Positioning:** "The technology exists (ABB etc.). What small businesses lack is execution." Track 2A (ABB), using Rebase data. Complement to ABB, not competitor.
- **Digital twin = presentation stage only**, not the product. Do not pitch "we build digital twins".
- **Customers don't know their power contract** → contract finder (invoice photo + address → grid co., tariff, subscribed kW; else infer from meter, flagged "estimated").
- **Hook:** "We'd have caught X of your 12 monthly peaks, which cost Y kr" (backtest with only evening-before data; missed peaks shown).
- **Demo data:** 3 FAKE customers (plastics/bakery/cold storage) + 8-week pilot Jan–Feb 2026 (plan section 9b, Phase 4b).
- **Two headlines, both important (decided):** money saved = why the customer buys (kr per factory, Sweden ≈230–410 MSEK/yr). MW freed = why Skåne cares (20–50 MW Skåne manufacturers, ~140–375 MW Sweden, vs E.ON's >70 MW flex demand and 1,000 MW queue). Use one consistent factory size so both numbers come from the same base.
- **Numbers to use:** Skåne **20–50 MW** (≈800 firms × 24–66 kW). **Never use 12–36 MW.** Sweden ≈5,700 SMEs (SCB), ≈230–410 MSEK/yr avoidable peak fees. Price ≈20–25k kr/yr or 30% of savings (NOT 45k).
- Video: not now.

## The four words of the pitch (decided)
1. **Peak**: the few hours a month that set the grid bill (real data: mostly weekdays 08–15, when machines overlap).
2. **Anticipated peak**: tomorrow's risky hours, forecast the evening before (weather, production plan, month-to-date peaks, the site's tariff).
3. **What you can move**: every load sorted into critical (never touched) / pre-condition (heat, cool) / storable (compressed-air tank, hot water, charging) / pausable (ventilation, chillers) / fixed. Real Irish factory: ~10–13% of peak-hour load is movable.
4. **Load shifting**: the plan that moves it out of the anticipated peak (pre-heat before arrival, pre-cool, fill tanks, stagger), energy unchanged, sent to the operator as one message.

## Product logic in Johannes's words (decided)
- **Critical systems stay up**: never touched (process lines, safety, IT, anything the operator marks critical).
- The system looks at **tomorrow's anticipated peak** (weather forecast + production plan + month-to-date peaks + the site's grid tariff) and decides **when to turn X, Y and Z on**.
- Example: "It is going to be super cold tomorrow → heat the building before anyone arrives → heating doesn't run during the morning ramp when people and machines start." Same for pre-cooling cold stores, filling the compressed-air tank, charging forklifts.
- One lever alone is small (real cooling test: ~5 kW); the **whole site is planned together** for the few risky hours.
- Caveat: pre-heating only saves on the power bill where heating is **electric** (heat pumps, electric heaters). Many Swedish factories use district heating: ask at onboarding.
- Evidence: SE4 demand rises ~83 MW per °C colder at 06–09 (`notes/research/swedish_datasets.md`), so cold mornings are also grid-stress mornings.

## DECISION (12 Dec ~15:00): automate the whole site
Replaces "advice, never control". The product runs the site's flexible loads automatically: AI forecasts tomorrow and plans the whole site, the owner sets the rules once (and approves exceptions), and the plan is written into the site's own controls. Critical systems are never touched; anyone can override at any time and the plan adapts. Sites without connectable controls start in advice mode. The engine is built in this repo (`engine/`).

## How it connects (IoT, decided direction)
The engine sequences when each flexible load runs and writes that straight into the site's systems: an IoT/control layer. Prefer existing controls (building management, PLCs, cold-store controllers, ABB drives) via Modbus TCP, BACnet, OPC UA or MQTT through one small on-site gateway; add cheap smart relays only where nothing is connectable. Meter data from the grid company/meter. Outbound-only connection; if the link drops, the site falls back to its normal schedule; critical systems are never wired in. Pitch: "Software where possible, a small gateway where needed. No new sensors, no batteries."

## Headline idea (Johannes): convert the peaks into income
A peak is a cost today. We turn it into money three ways: (1) **avoid** it (lower grid fees), (2) **move** energy to cheap SE4 hours, (3) **sell** the movable kW to E.ON's local flex market when the grid needs it. Same movable load, three income streams.
Rough per site (Skåne, our estimates): avoided peak fees 17–34k kr/yr (median) or ~100k (≥300 kW) + flex ≈3–10k. Skåne: peak fees 14–76 MSEK/yr + flex ≈4–7 MSEK/yr (9–18 MW × ~400 kr/kW; capped by E.ON's 31 MSEK budget).

## Business model, channels and moat (draft, 12 Dec afternoon)
**Revenue ladder:** 1 bill check (free, then share of first-year savings) → 2 automatic peak guard (subscription; AI proposes, owner approves, system carries it out, critical systems never touched) → 3 pooled flexibility sold to E.ON flex markets / Svk → 4 grid companies as channel.
**Pricing = a percentage of measured savings (decided):** no savings, no fee. Savings measured against a counterfactual (the same days with the old routine). Working number 30% (to test 20–40%). Contractors/partners who bring a site get a cut of our share.
- What it means with real-data savings: median firm 18–36k kr/yr saved → we earn ≈5–11k; sites ≥300 kW ≈100k saved → ≈30k. Skåne at 30%: ≈4–23 MSEK/yr; Sweden ≈18–126 MSEK/yr (our estimate).
- Customer keeps 70% and takes no risk; big sites carry the business, so sell there first.
**Aggregation: collect the sites' movable loads and sell the flexibility in local flex markets (decided direction):**
- We act as aggregator: many small sites (11–23 kW movable each) pooled into blocks big enough to bid (local markets often want 0.1–1 MW). Skåne pool ≈9–18 MW.
- Buyer: E.ON's local flex markets in Skåne (22 of 33 municipalities, 31 MSEK this winter, >70 MW asked for); later Svk balancing markets.
- Rough value: 31 MSEK / >70 MW ≈ 400 kr per kW for the winter (our division, assumes even spend). Per site ≈3–10k kr/yr; split with the site (e.g. 50/50).
- Needs automatic control (step 2) and a measurement baseline; advice-by-SMS can't be sold to a grid company.
- Watch double counting: the same kW can't be paid twice in the same hour. Flex pays when the grid calls; peak savings pay on the site's own peaks. Stack only where the hours differ or the site cuts deeper.

**Energy contracts (add to bill check + plan):**
- Grid contract: right-size subscribed kW, avoid overuse penalties, check fuse/tariff type, reactive power.
- Electricity supply contract: spot vs fixed vs monthly average. Spot customers also gain from moving load to cheap SE4 hours; fixed-price customers gain only on grid fees. Recommend the contract that fits the site's load shape; later earn referral/broker fees from electricity retailers.
**Contractors who serve larger, energy-heavy sites (channel + installers):**
- Building automation / HVAC / electrical installers: they already install and service the controls we write the plan into. They get recurring revenue and a reason to visit; we get installed integrations.
- Energy consultants doing energy audits (energikartläggning) and energy-service companies (EPC contracts): we turn their one-off audit into continuous savings; they bring larger sites.
- ABB partners/system integrators: ABB drives and controllers = the hands, we = the brain (track 2A).
- Upmarket effect: these partners work with 300 kW+ sites, where savings are ≥100k kr/yr.
**Moat (builds over time):** pooled MW (two-sided network: factories + grid companies) · wired into site controls (switching cost) · data per industry (food, plastics) · tariff + contract library for ~170 grid companies · channel deals (grid company, ABB, contractors) · trusted measured-savings method.
Pitch line: "The maths is easy to copy. Thousands of factories wired in, the history that teaches our models each industry, and the megawatts we deliver to the grid are not."

## Who owns what (decided 2026-12-12 afternoon)
- **Data:** Johan Källstrand.
- **Implementation plan (`IMPLEMENTATION_PLAN.md`) and its build:** Rasmus Alpsten.

## Real customer data (coming)
- William Kalläne is getting **real data from one of his customers, anonymized**. It replaces the simulated per-factory cut (today 24–66 kW / 41–103 kW / 103 kW across our sims) as the base for BOTH headlines (money and MW).
- Store in `data/customer/` (gitignored, local only). Never show the name or raw data; only derived, anonymized numbers in slides.
- Ask for: 15-min or hourly meter export for 12 months (Mina sidor CSV), the grid company + tariff (or an invoice), subscribed kW, shift times, the main machines (type, kW, start time), and written OK to use anonymized numbers in the pitch.

## Where things are
- `IMPLEMENTATION_PLAN.md` – the build plan (engine/ api/ web/, MILP, forecaster, NILM, savings, operator plan, FastAPI, React) + positioning + 9b demo/pilot/contract finder/backtest. Nobody has started engine/ code yet (only `engine/config/templates/plastics_factory.json`, `engine/TWIN.md`). Team tracks proposed: 1 engine, 2 intelligence, 3 API+web, 4 story+visuals. Open: chiller precedence rule infeasible (see template `_open_questions`).
- `showcase/` – presentation site: `index.html` (scrollytelling v1, 11 steps, lens switch customer/behind/value), `engine.js` (in-browser model: baseline 285 kW → optimized 182 kW, ~13.5k kr/month, solves in ~3 ms, EN/SV rule parser), `data.js` from `build_data.py` (template + real SE4 9 Dec 2026 prices, eSett up-reg 1,960 €/MWh at 08:00, SE4 load).
- `notes/product_flow.md` – what the customer sees / behind the scenes / result, per moment.
- `notes/grid_capacity_without_new_grid.md` – E.ON 1,000 MW queue in Skåne, 7–15 yrs to build grid, 330–451 kr/kW, E.ON flex markets 31 MSEK / >70 MW, power tariffs optional from 2027, no public DSO capacity maps.
- `data/raw/rebase/SE-SE4/` – 16 real SE4 series Nov 1–Dec 12 2026 (SE4 imports every quarter-hour; own generation 47% of load; morning ramp 2,698→3,264 MW 05→07).
- `notes/research/` (other session) – SCB firm counts, root causes, EU APIs. `archive/` – old sim/, twins/, twin/ (reference only).
- Pitch USP guide (pasted by Johannes) fact-checked in chat: fix 12–36 MW, 45k price, "43 real machines", Eneryield "partner", verify ABB 2026 survey + "800 companies April 2027" + "data hub cancelled".

## NEXT BUILD (Johannes's latest feedback on showcase v1)
- v1 is **too "dashboard" / "Claude-fied"**: panels, KPI numbers, mono labels everywhere.
- Wanted: **a real floor-plan visualization** of the factory (top-down architectural plan: walls, halls, machines drawn as equipment, cables/pipes to the grid meter, people/shift), and **an interactive map of what's actually happening**, scrollytelling style: scroll drives time and the story; things move and flow on the plan (power flowing through cables, heat-ups glowing, the meter at the gate, the schedule shifting machines in time, the SMS arriving), not cards and charts.
- Keep the three lenses (customer sees / behind the scenes for presenters / value created) and make super clear: we forecast tomorrow's peak, we create the optimized schedule, operator decides, real vs simulated.
- Real facility data later (cosmetics client meter export, with permission); 3D models later.
- Reuse `showcase/engine.js` + `data.js` (do not start a parallel engine). Build in `showcase/`.

## From the deep-dive/twin session (read `notes/HANDOFF_deepdive_session.md` too)
1. **Reuse for the floor plan:** `archive/twin/index.html` already has a working top-down floor plan (machines glow by kW, play-day clock, drag/optimize, bill per grid company × contract). Reuse its `drawFloor` / `machineArt` / `POS` in `showcase/` instead of starting from scratch.
2. Peak fees are 22–24% of the bill at Kraftringen / Öresundskraft / E.ON, only 4–7% at Växjö → sell in the first three first.
3. Contract type matters: fixed/monthly energy contracts gain only from peaks + standby.
4. SE4 grid peaks also 06–09: "when you start up, so does Skåne".
5. Open conflicts: flex revenue (~290 SEK/kW/yr) < peak savings (~400); factory size 20–60 kW (twins) vs 100–800 kW (pitch sizing). Resolve before slides.
6. Never say "power tariffs mandatory from 2027" or "Skåne has no capacity".
Full deep dive: `notes/problem_deepdive.md`, `notes/research/`.

## Decisions 12 Dec, ~15:10 (Johannes)
- **Industries: all three, ranked.** 1 plastics, 2 cold storage/food, 3 batch heat treatment (named as next; no demo site). Johan's analysis calls bakeries a poor fit; the bakery stays in the demo only as a third example.
- **Funding ask on stage: pilots only, no amount.** "Which of your customers should we pilot with first?" The funding plan in notes/business_model.md is for follow-up conversations.
- **Pricing: 30% of measured savings** (no saving, no fee). The 45k kr fixed fee from the multi-model analysis is dropped.
- **Demo number:** plastics peak 217 to 170 kW against a realistic 08:00 routine (not 263).

- **Approval is fully automatic (decided ~15:40).** The owner sets rules once at setup; the engine never asks day to day. Changes that would break a rule are dropped and the plan re-made automatically. The owner sees them in the monthly report.

## DECISION 12 Dec 15:30 (Johannes): the operator does it, we don't automate
Replaces "automate the whole site" and "approval fully automatic" as the product mode.
- The engine forecasts, plans the whole site within the owner's rules, and sends the operator a short task list (SMS/Teams, 17:00). The operator carries it out.
- Live warnings before a peak ("pause dryer 2 now"), efficiency alerts ("compressor 2 still running at 22:10"), heating setback as a task.
- The next morning the meter shows what was followed, and the kr saved. The plan learns from skipped tasks.
- Connection to the site is READ-ONLY (meter + machine power over Modbus). No writes to machines.
- Savings assume the plan is followed; at 50% follow-through, roughly half.
- Pitch: "No control, no risk to production: your operator stays in charge, we tell them exactly what to do and prove what it saved."

- **No automation at all (decided ~15:50).** No machine connection or control; the edge agent was dropped. Product = upload meter data, bill and machine list → operator plan + savings + energy record.

## DECISION ~16:50: the three niches (supersedes the "plastics, cold storage, heat treatment" line above)
- **Injection moulding, heat treatment, industrial laundry.** The demo leads with injection moulding (Johannes's call), even though heat treatment saves the most.
- Data: real meter curves from comparable factories anywhere in Europe (now SINTEF/CINELDI, Norway, CC BY 4.0), with our modelled machines placed inside the real day. **Swedish rules are always applied:** Kraftringen/Öresundskraft tariffs, SE4 prices and Swedish weather (SMHI).
- On stage say "a real meter curve from a comparable factory". Never say "a Swedish moulder's data".
- Plastics, bakery and cold storage stay in the code only as extras. They are not niches.

## Added ~16:00: two specs that are now part of the product
- `notes/inputs_important.md`: how the data gets in. Power of attorney → meter data from the grid company, forwarded invoices, a one-page machine list, an optional production number each evening, and "Will do / Not possible" buttons in the message. Also the three-level compressed-air method, including the Sunday leak test.
- `notes/more_functions.md`: "Beyond the peak". Five layers on top of peak and timing (closed-hours waste REAL; compressed air, retrofits and the energy-mapping law MODEL), the overlap rule, EBIT uplift, the message playbook per niche, and positioning.
- **Conflicts with our decisions (ours win unless Johannes says otherwise):**
  - Fee: their 45k SEK/yr flat vs our **30% of measured savings**.
  - Tariff: their Skånska Energi 116 kr/kW/month vs our Kraftringen/Öresundskraft.
  - Data: their KIT + Energy-Charts 2025 vs our SINTEF + ENTSO-E SE4 2026.
  - Niches: they add metal job shops. We keep three.
  - The energy-mapping law is a proposal, from 1 April 2027 at the earliest. Never "must".
- Keep the REAL / MODEL / ILLUSTRATIVE labels visible wherever these figures appear.

## DECISION ~16:30: step one is maximum market reach, not automation
- **Step 1 product:** meter data + bill + machine list → evening task list and set-once changes. Nothing installed, no machine connection, no integration. It works for any site with a kW tariff, so the three niches are where we start selling, not a limit on the product.
- **Remove friction everywhere:**
  - a free first analysis from 12 months of meter data, under a power of attorney
  - no upfront cost: we take 30% of measured savings
  - the customer spends about 1 hour once
- **Later:**
  - live warnings from the meter
  - a box on site for customers who want automation
  - pooled flex
- **Stage line:** "Step one isn't automation. It's getting into thousands of factories with nothing to install."

## Added ~16:40: what we need from clients (`notes/client_data_needed.md`)
- 15 data flows: energy, compressor, machines, production, feedback.
- Three levels:
  - **Start:** meter data, electricity and grid invoices, contracts, machine list.
  - **Plus:** other energy invoices, compressor nameplate and controller log, production volume, shift plan.
  - **Pro:** sub-meters, machine logs, maintenance records.
- Nothing is reported daily: a power of attorney signed once, an invoice email rule, automatic exports, and a tap only when we ask.
- The demo's Get started covers the Start level, as uploads: meter CSV, bill PDF, machine list.

## DECISION ~16:50: one offer, no tiers
- "We offer the whole thing at once... no dumb product offerings" (Johannes).
- One offer: the full package for 30% of measured savings.
- Start/Plus/Pro and the 0–4 ladder are removed from the app. Don't show them in the deck either.
- `notes/client_data_needed.md` keeps its levels only as an internal note on which data unlocks what. They are not products.
- The sign-in page opens with "Continue in demo version".
- The "Looks right" ticks are gone, so Analyse runs straight away.
