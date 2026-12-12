# HANDOFF FOR HERDR: Fixathon Skåne 2026, Team 4 (complete context)

Written 2026-12-12 ~14:10 by the main Claude session, to move all work into Herdr. Read this file top to bottom before doing anything.
Also read: `HANDOFF.md` (short version), `notes/HANDOFF_deepdive_session.md` (other session), `IMPLEMENTATION_PLAN.md` (the build plan).

---

## 0. TL;DR

- **Event:** Fixathon Skåne, Sat 12 Dec 2026, X-Lab / LU Innovation, Lund. **Stop building 17:45.** Submit: Google Slides deck + prototype link (video dropped for now).
- **Product:** software that **forecasts tomorrow's power peak** at a small/mid-sized factory, **creates an optimized machine schedule**, sends **one message to the operator** the evening before, and **measures the savings**. Advice, never control. No sensors, no batteries, no installation.
- **Positioning:** "The technology exists (ABB and others). What small businesses lack is execution. We are the execution layer." Track 2A (ABB), using Rebase Energy data.
- **State:** research, data, plan, one factory template and a presentation site (`showcase/`) exist. **The plan's code (`engine/`, `api/`, `web/`) has NOT been started.** That is the biggest risk.
- **Immediate next steps:** (1) assign the 4 build tracks, (2) build the floor-plan scrollytelling presentation in `showcase/` reusing `archive/twin/` + `showcase/engine.js`, (3) slides by 17:30.

---

## 1. Event, team, rules

| Item | Detail |
|---|---|
| Event | Norrsken Fixathon 2026, Lund edition (Fixathon Skåne). Challenge area "Energy & Sustainable Industry". |
| Place | X-Lab, LU Innovation, Kommunikationsvägen 5, Lund |
| Team 4 | Johannes Wolter (calls Claude "Jimmy"), William Kalläne, Johan Källstrand, Rasmus Alpsten (wrote `IMPLEMENTATION_PLAN.md`). William Lundin left the team. |
| Schedule | Build 11:00–17:45. Jury walks tables 17:45–18:30 (~6 min per team). Top 3 chosen 18:30. Final pitches 18:45 (4 min pitch + 4 min Q&A). Winner ~19:10–19:30. |
| Submission | Google Slides deck + prototype link (GitHub or Lovable). Video: **dropped for now** (Johannes). |
| Prize | 10,000 SEK from LU Innovation. Top 3 go to Norrsken's Stockholm jury → Fixathon final. |
| Judging | A. Problem · B. Solution and AI · C. Impact and path forward · D. Team and submission |
| Tracks | 1 SeaPattern (hydrokinetic) · **2 ABB "Reinventing Sustainable Industry", Alt A: reinvent industrial processes** (our fit) · 3 Rebase Energy (own energy idea, Rebase Grid API data). |
| Organizer advice | "Build something small, working and credible. One decision you can show working in a day. Be honest about what the data supports. Useful to a real operator." |

**Repo:** https://github.com/choibean/fixathon-skane-2026 (private, gh account `choibean`).
Collaborators: johankallstrand (write), Rasalp1 = Rasmus Alpsten (write), **williamk-ui = William Kalläne (invited 14:00, must accept)**.
Local path: `~/projects/fixathon-2026`.

**Working rules (Johannes):**
- Always commit + push without asking (author "Johannes Wolter", trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`). Public deploys need his explicit OK.
- **ONE place to build.** Never start a parallel folder/implementation. Old prototypes live in `archive/`. Code goes in `engine/`, `api/`, `web/` (plan); the presentation goes in `showcase/`.
- Open links for him in Firefox: `/usr/bin/open -a Firefox <url-or-file>`.
- New features/prototypes: short plan + his approval first (he answers fast).
- Writing: plain English, short sentences, no em-dashes in drafts he'll paste; drafts in plain code blocks.
- **GoldenSpike data is NOT used here** (`data/goldenspike/` is gitignored, local only). GoldenSpike work only via its own Herdr chat.
- **The cosmetics client's data is confidential:** anonymize, use only with permission, never show the name or raw data.
- Keep large raw data out of git (OSM, SMHI, Open-Meteo are local only; `data/raw/prices`, `grid_stress`, `rebase` are in git).
- Laptop IP is banned on Overpass API: use Geofabrik or a teammate's machine.

---

## 2. Product (what we build and pitch)

### 2.1 One paragraph (in `Grill-me.md`)
Software-only peak-management engine for every high-energy asset in a small or mid-sized facility (compressors, ovens, furnaces, hot water, chillers, cold stores, ventilation, dryers, pumps, drives, lines, welding, kilns, EV/forklift charging). Every asset is modelled the same way: rated power, start-up profile, duty cycle and a **flexibility class**: shiftable (can start later), storable (heat/cold/air can be stored), interruptible (can pause briefly) or fixed, plus constraints ("oven hot by 08:00", "cold store 2–4 °C"). Inputs: grid-company meter export (15-min/hourly), any machine data, shift plan, SE4 day-ahead prices (ENTSO-E via Rebase), the site's tariff as billing rules. Forecast tomorrow's load and P(new billing peak) per hour → optimizer schedules flexible assets → plain-language day-ahead plan → savings vs a baseline. Sector templates, not new code, for bakery / plastics / food / cold storage.

### 2.2 The flow (full table in `notes/product_flow.md`)
1. **Onboarding (owner, 5 min):** upload meter CSV ("Mina sidor") + invoice photo → **contract finder** (AI reads the invoice; grid company from the address; subscribed kW inferred from meter if missing, flagged "estimated") → "You're on Kraftringen, ~220 kW. Correct?" → machine form / sector template → **backtest hook: "Last year 12 hours set your bill. They cost X kr. We'd have caught N of them and saved Y kr."** (12-month strip, missed peaks shown with reason).
2. **Every evening (operator, 30 s):** 14:00 prices arrive (Rebase) → 17:00 forecaster (200 scenarios → P(new peak) per hour given month-to-date peaks) + optimizer → 18:00 **SMS in Swedish**: "Tomorrow 06–07 high risk (81%). Start compressor 2 06:30 instead of 06:00 … Saves ~1,900 kr." → operator replies "can't, delivery at 06" → AI turns it into a rule → re-plan.
3. **Planner (optional screen):** timeline per machine, drag a start time or **type a rule** ("compressor 2 must run before 06:30") → live re-plan. Strongest jury moment: let a judge type a rule.
4. **Monthly report (owner):** measured vs counterfactual (same days simulated with old routine), follow-through %, "automate next" suggestions (→ timers/controllers, ABB drives later).

### 2.3 Positioning and USPs (team decisions)
- **Execution, not technology.** ABB etc. serve big plants with energy engineers. Small factories lack: an energy manager, knowledge of their contract, someone to connect meter + machines + production plan.
- **The data is already there.** Meter data exists every 15 min/hour at the grid company. No new sensors, no capex.
- **Advice, never control.** We never touch a machine; the operator decides.
- **Proof before purchase.** Backtest of last 12 months, then a fixed-price pilot.
- **Complement to ABB:** we're a channel to ~5,700 Swedish SMEs; when a site wants automation it gets ABB drives/controllers. Don't claim ABB is a partner. Ask the ABB judge: "Which of your customers should we pilot with first?"
- **"When you start up, so does Skåne":** SE4 grid also peaks 06–09.
- **"You pay twice for your morning":** grid peak fee + higher energy price (SE4 weekdays 06–09 avg 1.52 SEK/kWh vs 0.95 at night, past year).

- **Two headlines, both important (decided):** money saved = why the customer buys (kr per factory, Sweden ≈230–410 MSEK/yr). MW freed = why Skåne cares (20–50 MW Skåne manufacturers, ~140–375 MW Sweden, estimates; compare E.ON's >70 MW flex demand and 1,000 MW queue). Same factory size behind both.

### 2.4 The digital twin
- **The twin is a presentation stage, NOT the product.** Never pitch "we build digital twins". Pitch line: "This factory is a simulation we use to show the product. The product is the forecast and the plan."
- The one factory: `engine/config/templates/plastics_factory.json` (plan schema 2.2): 6 injection moulders (shiftable, timer 04:30–06:00), 2 compressors (shiftable), dryer / hot water / granulator (storable), chiller + ventilation (interruptible), lighting (fixed); precedence comp1 → moulders; default submeters imm5, chill; subscribed 220 kW; Kraftringen.
- Open question in the template: "chiller before moulders" rule is infeasible as written → give the chiller a start window or drop the rule.

---

## 3. Numbers (use these; sources in notes)

| Claim | Number | Source / status |
|---|---|---|
| Showcase factory (simulated, Kraftringen, 9 Dec 2026 real prices) | worst hour 285 → 182 kW, ≈13,500 kr/month peak fees saved, solves in ~3 ms | `showcase/engine.js` |
| Twin full year (other session) | hourly peak 294 → 195 kW, bill ~1.85 → ~1.60 MSEK | `notes/HANDOFF_deepdive_session.md` |
| Older Python twins (5 sites, minute models) | peak cuts 24–66 kW, 4,500–7,400 kr/month (plastics/metal/bakery), food ~1,200 | `archive/twins/` |
| SMEs in Sweden (manufacturing 10–49 + 50–199) | 4,472 + 1,212 ≈ 5,700 | SCB FDB 2025 (`notes/research/swedish_datasets.md`) |
| SMEs in Skåne | ≈597 + ≈201 ≈ 800 (estimate) | same |
| Savings pool Sweden | ≈230–410 MSEK/yr avoidable peak fees | our estimate (50–90k kr/firm/yr, 80% addressable). `pitch_outline.md` still says 560 MSEK (old): UPDATE |
| Grid capacity freed, Skåne | **20–50 MW** (≈800 × 24–66 kW) | our estimate. **Never use 12–36 MW** (Johannes dropped it). |
| Price | ≈20–25k kr/yr or 30% of measured savings. Customer keeps 2–4×. | **Not 45k** (pasted USP text said 45k; too high vs 50–90k savings) |
| E.ON Skåne queue | requests for 1,000 MW more vs 2,900 MW subscribed (start 2025) | Länsstyrelsen Skåne (verified by researcher) |
| Time to build grid | 7 yrs best, up to 15 with appeals | report for Ei (verified) |
| Reinforcement cost | 330–451 kr/kW → 20–50 MW ≈ 7–23 MSEK avoided | Energiforsk / Power Circle (verified), our multiplication |
| E.ON flex markets | 22 of 33 Skåne municipalities, 31 MSEK this winter, >70 MW demand | E.ON release 20 Oct 2026 (verified) |
| Svk | paused decisions on new ≥50 MW connections until 30 Jun 2027 | verified. Hits data centers, not our factories. |
| SE4 grid (Rebase, Nov 1–Dec 12 2026) | imports in every quarter-hour (up to 2,872 MW); own generation 47% of load in Dec; morning ramp 2,698 → 3,264 MW (05→07); max load 3,847 MW (26 Nov 17:45); 243 quarter-hours with up-regulation ≥500 €/MWh; 10,000 €/MWh on 10 Nov; 1,960 €/MWh 9 Dec 08:00 | `data/raw/rebase/SE-SE4/` |
| Peak share of bill | 22–24% (Kraftringen, Öresundskraft, E.ON), 13–15% (Kalmar, Karlshamn), 4–7% (Växjö) → sell in the first three first | `notes/problem_deepdive.md` |
| Tariffs per kW/yr 2026 (400 V) | Kraftringen ~1,620 SEK; Öresundskraft ~1,165–1,435 + double for overuse; Kalmar ~918; Karlshamn ~784 (+50% overuse); Växjö ~500 | `notes/tariffs_and_factcheck.md` |
| Bankruptcies | No official count by cause. Sweden 8,465 Jan–Oct 2026; Creditsafe Jan–Nov −7%, industry −11%. Damage = production stops/layoffs. | `notes/bankruptcy_research.md` |
| Business electricity price | +18.8% H1 2026, most in EU (Eurostat via Företagarna) | VERIFY before slide |
| News wall | A-plast (95 staff, 1.6 MSEK Nov bill, paused 3 factories; "full order books" VERIFY), Nybro Glasbruk, Bergdala, ~10 more considering pauses, Elupproret 700 companies. Kosta: 55 jobs notice Sep, 38 leave Nov, reason = profitability (NOT electricity). Orrefors 130 jobs = 2012. | `notes/bankruptcy_research.md` |

### Open conflicts (resolve before slides)
1. **Flex vs peaks:** FCR-D ≈290 SEK/kW/yr (estimate, needs aggregator, min bids 0.1–1 MW) < peak fees ≈400 SEK/kW/yr. → Pitch **peaks first, flex as upside**.
2. **Factory size:** twins 20–66 kW cuts on ~200–300 kW factories vs `pitch_outline.md` sizing 100–800 kW peaks. Pick one consistent set for the market slide.
3. **Skåne queue:** grid note says E.ON 1,000 MW requests (2025); deep dive says Skåne/Blekinge consumption queue ~33 MW (Sep 2025). Different definitions? Check before quoting either.

### Never say on stage
- "Power tariffs become mandatory in 2027" (requirement dropped, govt decision 12/13 Mar 2026; tariffs now optional, most DSOs still charge them; industrial capacity contracts have 2026 prices).
- "Skåne has no grid capacity" / name a company refused a connection (none found).
- "12–36 MW". "43 real machines". "Eneryield is our partner". "ABB partner".
- Unverified: "ABB 2026 survey says execution / 31% fear downtime", "~800 companies must map energy use from April 2027", "national data hub cancelled 2025". Verify or drop.

---

## 4. Repo map

```
README.md                 entry point (where to build, twin pointer)
HANDOFF.md                short handoff + next build brief
HANDOFF_HERDR.md          THIS FILE
IMPLEMENTATION_PLAN.md    the build plan (Rasmus) + positioning + 9b demo/pilot/contract finder/backtest
Grill-me.md               product paragraph
engine/
  TWIN.md                 the one factory concept
  config/templates/plastics_factory.json   THE factory template (plan schema 2.2)
  (models.py, tariffs.py, baseline.py, optimizer.py, forecaster.py, ... NOT STARTED)
showcase/                 presentation site (scrollytelling)
  index.html              v1 scrollytelling: 11 steps, sticky 3D floor, lens switch (customer / behind / value)
  engine.js               in-browser engine: baseline/evaluate/optimize/parseRule(EN+SV)/diff, Kraftringen fees
  data.js                 built by build_data.py: template + real SE4 9 Dec 2026 prices, eSett up-reg, SE4 load/wind
  build_data.py
archive/                  REFERENCE ONLY, do not build here
  twin/index.html+engine.js+data.js   working top-down SVG floor plan (drawFloor/machineArt/POS), play-day clock, drag/optimize, bill per DSO × contract
  twins/                  Python minute-level asset physics (assets.py), 5 site configs (plastics, metal, food, bakery, glass), tariffs.json, wireframes
  sim/                    first sim + bill_anatomy.py (full-year SE4 × 6 tariffs)
notes/
  product.md, product_flow.md, pitch_outline.md (market table OUTDATED), machine_profiles.md, optimization_catalogue.md
  tariffs_and_factcheck.md, bankruptcy_research.md, grid_capacity_without_new_grid.md, problem_deepdive.md
  HANDOFF_deepdive_session.md, research/{branch_A_rootcauses_and_alternatives, branch_B_segments_and_system, eu_data_apis, swedish_datasets}.md
data/raw/ (in git: prices/, grid_stress/, rebase/ ; local only: osm, smhi, openmeteo, jrc, abb, fixathon, sweden)
  prices/SE-SE1|SE3|SE4.json        day-ahead 15-min 2025-12-01..2026-12-12, EUR/MWh
  grid_stress/SE4_insufficient_balance_entsoe.json   imbalance price Nov–Dec 2026
  rebase/SE-SE4/*.json              16 series Nov 1–Dec 12 2026 (load, load forecast, wind/solar forecast, generation per type, imbalance price/volume, eSett up/down regulation, JAO net position)
```

### Data access notes
- **Rebase Grid API:** `https://grid.rebase.energy/api/v1`. No key: 20 timeseries/min per IP. Free key (signup with an email, ask Johannes first) = 240/min. List series: `/entities/SE-SE4/timeseries`. Values: `/entities/SE-SE4/timeseries/<name>/values?provider=<entsoe|esett|svk|jao>&start=...Z&end=...Z`. SE4 has 104 series. 445 "plants" in SE4 are power stations, not consumers.
- **No public 15-min data for individual Swedish factories.** Meter data belongs to the customer (grid company holds it; export via Mina sidor or power of attorney). Best real data route: the cosmetics client's export (ask today, anonymized, with permission).
- **Grid capacity data:** Svenska kraftnät capacity map (web, transmission level, Skåne layer; download not confirmed). No public DSO capacity maps from E.ON/Kraftringen/Öresundskraft. Ask E.ON directly.
- Johan is gathering more data via OpenRouter (LLM). Rule: every number needs a real source link; LLM-generated statistics must be verified.

---

## 5. The build plan (IMPLEMENTATION_PLAN.md) and status

Architecture: Python engine (Pydantic models, SE4 data loader, declarative tariffs Kraftringen/Öresundskraft/Kalmar, baseline, **MILP optimizer via scipy HiGHS** with 4 flex classes + precedence + overrides + month-to-date peak state, multi-day Dec 1–11 run, **Monte Carlo forecaster N=200**, NILM disaggregator, 3-layer honest savings, EN/SV operator plan + optional LLM) → FastAPI (`/api/meta`, `/api/optimize`, `/api/evaluate-overrides`, `/api/disaggregate`, `/api/simulate-month`, `/api/demo/customers`, `/api/onboard`, `/api/pilot`) → Vite + React + Tailwind UI (TopBar, LoadTimelineChart, MachineGanttDrag, SavingsCards, PeakRiskPanel, OperatorPhone, DisaggregationTab, OnboardingTab, PilotTab).

Phases: 0 setup · 1 data/models/configs · 2 billing + baseline · 3 optimizer + multi-day · 4 forecaster + NILM · **4b demo customers (3 FAKE: Exempel Plast/Bageri/Kyllager AB) + contract finder + onboarding backtest + 8-week pilot Jan 5–Mar 1 2026** · 5 operator plan + API · 6 web · 7 verify + demo script.

**Status: only the template exists. No engine/api/web code.**

**Owners (decided):** data = Johan Källstrand; implementation plan and its build = Rasmus Alpsten.

**Proposed 4 tracks (not yet confirmed by the team):**
| Track | Scope |
|---|---|
| 1 Engine | Phases 1–3 (reuse `showcase/engine.js` logic, `archive/twins/config/tariffs.json`, `archive/twin/build_data.py`) |
| 2 Intelligence | forecaster + backtest "caught X/12", contract finder, operator plan EN/SV, pilot (4b) |
| 3 API + web | FastAPI + React against mock JSON first; planner with drag + **text-to-constraint** (judge types a rule) |
| 4 Story + visuals | slides, verify claims, news wall, showcase floor-plan scrollytelling, demo script |

Stretch / cut if late: NILM, LLM SMS polish, Monte Carlo fan UI, pilot tab.
Suggested checkpoints: interfaces frozen ASAP · engine bill+baseline · optimizer+backtest · web on real API · **feature freeze 16:30** · slides done 17:15 · submit 17:30.

Suggested additions not yet in the plan: **text-to-constraint** (LLM: plain Swedish/English rule → JSON constraint → re-optimize) and **backtest vs a naive baseline** (last week's profile) for the research judges.

---

## 6. NEXT BUILD: showcase floor-plan scrollytelling (Johannes's latest ask)

Feedback on `showcase/index.html` v1: **too "dashboard" / "Claude-fied"** (panels, KPI numbers, mono labels everywhere).

Build:
- A **real top-down floor plan** of the factory: walls, halls (moulding hall, utilities, material store, office), machines drawn as equipment, cables/pipes to the **grid meter at the gate**, people/shift. Start from `archive/twin/index.html` (`drawFloor`, `machineArt`, `POS`): reuse, do not rewrite from scratch.
- An **interactive map of what's actually happening**, scrollytelling style: scroll drives time and story. Power visibly flows through cables, heat-ups glow, the meter at the gate goes red at 06:00; the forecast appears as tomorrow's risky hour burning; the **optimized schedule visibly moves machines in time**; the SMS arrives; the calm morning; zoom out to Skåne (800 dots, 20–50 MW).
- Keep the **three lenses**: what the customer sees / behind the scenes (for presenters: real vs simulated, data sources, forecaster, optimizer) / value created.
- Make super clear: **we forecast tomorrow's peak; we create the optimized schedule; the operator decides; real vs simulated.**
- Reuse `showcase/engine.js` + `data.js`. Build in `showcase/` only. Later: real facility data, 3D models (glTF).
- Aesthetic reference: Johannes's Horizon Bio site (`~/projects/horizon-site`, dark, Fraunces display + Instrument Sans + JetBrains Mono, scroll-driven, immersive). Energy palette used so far: night navy, amber = peak, cyan = running, mint = smart plan.

---

## 7. Pitch material

- **Opening (human, not a number):** "Every morning at 06:00 a small factory in Skåne switches on its machines, and sets its electricity bill for the whole month. They don't even know what their power contract is." (Use the real anonymized customer story with permission.)
- **Slide skeleton:** 1 news wall · 2 one morning sets the month's bill · 3 execution, not technology · 4 demo (hook → judge types a rule → SMS) · 5 caught X of 12 · 6 market (Sweden ≈5,700 SMEs, 230–410 MSEK/yr) · 7 grid (20–50 MW Skåne, E.ON queue, 7–15 yrs, E.ON flex market) · 8 roadmap (now → pilot 3–5 factories → automatic via Modbus/OPC UA/ABB → pooled flexibility → Europe) · 9 team / why us · 10 close with a question to the ABB judge.
- **Be honest before they ask:** "The factory is simulated, prices/tariffs/grid data are real. We never control machines. Next step is a real pilot."
- **Q&A prep:** Why not solved? (meter data sits with ~170 grid companies, consultants do one-off audits, nobody does it every morning) · Why AI, not a spreadsheet? (forecast tomorrow with uncertainty, attribute to machines, turn plain language into a constrained schedule) · Tariffs going away? (requirement dropped; industrial capacity contracts remain with 2026 prices; peaks first, flex as upside).
- Pasted USP guide (Swedish) was fact-checked in chat; corrections listed in section 3 "Never say".

---

## 8. Pending asks / people
- **Decided:** William Kalläne gets real, anonymized data from one of his customers → `data/customer/` (gitignored). Becomes the base for money and MW headlines.
- Ask the cosmetics client (via the teammate) for: anonymized meter export + invoice photo + permission. Check their grid company (likely Öresundskraft) and the "~180k SEK/month extra" figure (seemed inconsistent per kW).
- Decide: tracks, chiller rule, price, factory-size basis, text-to-constraint in plan.
- Update `notes/pitch_outline.md` market table (still 560 MSEK).

## 9. Environment notes
- Background downloader `data/fetch_raw.py` may still be running (Open-Meteo Norway rate limits). Harmless.
- Showcase works by opening `showcase/index.html` directly (no server). Engine testable in Node: `node -e "global.window={};require('./showcase/data.js');const E=require('./showcase/engine.js').make(window.SHOWCASE.template);..."`.
- Older artifact: deep-dive twin live at a claude.ai artifact link (see `notes/HANDOFF_deepdive_session.md`).
