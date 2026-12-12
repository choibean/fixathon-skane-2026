# NUMBERS: every figure for the pitch, the slides and the video

> **Team decisions override this file (12 Dec):**
> - **Price:** 30% of measured savings, no fixed fee. Ignore the 45k SEK fee and the payback-on-fee rows.
> - **Headline factory:** our heat treatment demo site, ~229k SEK/yr. Plants A–E are supporting evidence.
> - **Energy-mapping law:** a proposal (prop. 2026/27:20), not passed. Never say "must".
> - **Never call E.ON or ABB a partner.**

**Labels**
- **REAL**: calculated from measured 15-minute data from 5 real factories (KIT, Zenodo 3899018, CC BY 4.0), replayed on real SE4 day-ahead prices for 2025 (Energy-Charts, CC BY 4.0).
- **MODEL**: from our research, sector medians or rules of thumb. Say "around" or "typically".
- **SCENARIO**: our own arithmetic from the figures in this file. Always say "if…".

**Bill model used everywhere**
- Price per kWh: spot × 1.05 + 0.096 SEK/kWh, FX 11.0 SEK/EUR. The real 2025 average is **0.79 SEK/kWh**.
- Peak tariff: **116 SEK/kW/month** (Skånska Energi). This figure is from AI research and must be verified.

---

## 0. The 12 headline numbers (for slides)

| # | Number | What it means | Tag |
|---|---|---|---|
| 1 | **3 hours a year** | Decide **27–46%** of a factory's electricity bill (12 peak quarter-hours) | REAL |
| 2 | **1.59 MSEK** | Plant A's yearly peak charge, out of a 5.35 MSEK bill | REAL |
| 3 | **Up to 43%** | Share of all electricity used outside working hours | REAL |
| 4 | **−0.28 → 5.71 SEK/kWh** | The SE4 price range in 2025 | REAL |
| 5 | **231,000 SEK/yr** | Plant A's saving from the start list alone, with payback **2.3 months** | REAL |
| 6 | **9–11% of the bill** | Full stack (peak + waste + compressed air + retrofits + law) | MODEL on REAL load |
| 7 | **+16% EBIT** | Heat treatment plant, 500 kW, full stack | MODEL |
| 8 | **100k SEK saved = 2 MSEK of new sales** | At a 5% EBIT margin | MODEL |
| 9 | **8,000–15,000** | Qualified factories in the EU (400–600 in Sweden) | MODEL |
| 10 | **€29–55M a year** | Customer savings in the EU at 20% adoption, full stack | SCENARIO |
| 11 | **80–120 MW** | Peak removed from European grids at 20% adoption | MODEL |
| 12 | **2.2 months** | The customer's payback on our 45k SEK fee at the full stack | SCENARIO |

---

## 1. The three best niches, ranked by EBIT benefit

The three best are **heat treatment, industrial laundries and injection moulding**. Metal job shops are fourth: a volume play with a lower EBIT effect.

**Per site (MODEL)**
- **Use:** 500 kW ≈ 1.5 GWh/yr, so the bill ≈ 2.0 MSEK/yr. 1,000 kW ≈ 3.0 GWh/yr, so the bill ≈ 4.0 MSEK/yr.
- **Peak+timing saving:** ≈ 100k SEK/yr at 500 kW and 185k at 1,000 kW.
- **Full stack saving:** ≈ 250k and 450k SEK/yr.

| Rank | Niche | Size | Electricity / revenue | Revenue | EBITDA (margin) | EBIT (margin) | Peak+timing → EBIT | **Full stack → EBIT** | Full stack → EBITDA | **The same as new sales** |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | **Heat treatment** | 500 kW | ~10% | 20 MSEK | 3.6 MSEK (18%) | 1.6 MSEK (8%) | +6% | **+16%** | +7% | **3.1 MSEK** |
| | | 1,000 kW | ~10% | 40 MSEK | 7.2 MSEK (18%) | 3.2 MSEK (8%) | +6% | **+14%** | +6% | **5.6 MSEK** |
| **2** | **Industrial laundry** | 500 kW | ~6% | 33 MSEK | 4.6 MSEK (14%) | 2.0 MSEK (6%) | +5% | **+12%** | +5% | **4.2 MSEK** |
| | | 1,000 kW | ~6% | 67 MSEK | 9.3 MSEK (14%) | 4.0 MSEK (6%) | +5% | **+11%** | +5% | **7.5 MSEK** |
| **3** | **Injection moulding** | 500 kW | ~4% | 50 MSEK | 5.0 MSEK (10%) | 2.5 MSEK (5%) | +4% | **+10%** | +5% | **5.0 MSEK** |
| | | 1,000 kW | ~4% | 100 MSEK | 10 MSEK (10%) | 5.0 MSEK (5%) | +4% | **+9%** | +5% | **9.0 MSEK** |
| 4 | Metal job shop | 500 kW | ~2.5% | 80 MSEK | 8.0 MSEK (10%) | 4.8 MSEK (6%) | +2% | +5% | +3% | 4.2 MSEK |
| | | 1,000 kW | ~2.5% | 160 MSEK | 16 MSEK (10%) | 9.6 MSEK (6%) | +2% | +5% | +3% | 7.5 MSEK |

*"The same as new sales" = the yearly saving ÷ the EBIT margin, i.e. the extra revenue needed to earn the same profit.*

**After our fee (SCENARIO)**
- With gain-share at 30%, the customer keeps 70%.
- Heat treatment at 500 kW then gets **+11% EBIT net**, laundry +9%, injection moulding +7%.

**Company value (SCENARIO)**
- Small manufacturing companies typically sell for 5–7× EBITDA.
- So 250k SEK of extra EBITDA adds about **1.25–1.75 MSEK of company value**, every year the saving holds.

---

## 2. Real results: demo 1, peak & timing (REAL)

Settings: 12% lower peak target, 3% smart timing, 3-hour window, 100% follow-through.

| Plant | Peak | Average load (load factor) | Yearly bill | Peak charge / yr (share) | **Saving / yr** | Of which peak | Of which timing | Saving / month | Average monthly peak cut | Payback, 45k fee | Mornings to act / yr |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A**, large | 1,252 kW | 513 kW (41%) | 5.35 MSEK | 1.59 MSEK (30%) | **231,023 SEK** (4.3%) | 140,963 | 90,059 | 19,252 | 101 kW (8.9%) | **2.3 months** | 73 |
| **B**, two shifts | 523 kW | 170 kW (33%) | 2.03 MSEK | 0.67 MSEK (33%) | **99,415 SEK** (4.9%) | 65,869 | 33,546 | 8,285 | 47 kW (9.8%) | 5.4 months | 113 |
| **C**, very peaky | 391 kW | 67 kW (17%) | 0.98 MSEK | 0.45 MSEK (46%) | **66,489 SEK** (6.8%) | 53,745 | 12,744 | 5,541 | 39 kW (12.0%) | 8.1 months | 68 |
| **D**, steady | 369 kW | 171 kW (46%) | 1.81 MSEK | 0.49 MSEK (27%) | **71,356 SEK** (4.0%) | 39,394 | 31,963 | 5,946 | 28 kW (8.0%) | 7.6 months | 146 |
| **E**, small | 169 kW | 60 kW (36%) | 0.66 MSEK | 0.22 MSEK (33%) | 36,500 SEK (5.6%) | 25,464 | 11,036 | 3,042 | 18 kW (11.8%) | 14.8 months → **we say no** | 90 |

**More real facts**
- **The total kWh is unchanged in demo 1:** we move energy, we don't remove it.
- **Plant A in June:**
  - Peak 1,252 kW → 1,102 kW.
  - The peak charge goes from 145,232 → 127,804 SEK; the whole June saving is **23,556 SEK**.
- **Follow-through:**
  - At 80% follow-through, **79%** of the saving remains (Plant A: 15,199 instead of 19,252 SEK/month).
  - One missed morning sets the whole month.
- **Without smart timing** (peak only), Plant A still saves **≈ 141,000 SEK/yr**.
- **Monthly peaks in the morning start-up (05–11):**

| Plant | A | B | C | D | E |
|---|---|---|---|---|---|
| Monthly peaks at start-up | 3 of 12 | 8 of 12 | **12 of 12** | 6 of 12 | 8 of 12 |

---

## 3. Real results: demo 2, beyond the peak

**Closed-hours waste (REAL; 50% of the gap fixed)**

| Plant | Share of kWh used outside working hours | Closed weekends | Always-on load | Saving / yr |
|---|---|---|---|---|
| A | 39% | 3 of 52 (runs 24/7) | – | 0, honestly nothing to find |
| **B** | 21% | 42 of 52 | 23 kW (weekend), 37 kW (night) | **25,828 SEK** (81 MWh above its own best) |
| **C** | 21% | 52 of 52 | 14–15 kW | **16,978 SEK** |
| D | 29% | 23 of 52 | 62–71 kW | 7,282 SEK |
| E | 43% | 4 of 52 | 11 kW | 469 SEK |

- **The single worst closed weekend** (Plant B, January): **3,133 kWh**, against 1,107 kWh on its best weekends. That is **2.8×**, with nobody working.

**The full stack, Plant B (523 kW) under each branch (MODEL on REAL load)**

| Branch | Peak & timing | Closed hours | Compressed air | Retrofits (top 3) | Law | Overlap | **Total / yr** | % of bill | EBIT |
|---|---|---|---|---|---|---|---|---|---|
| Industrial laundry | 99,415 | 25,828 | 16,526 | 53,346 | 15,000 | −14,355 | **195,759 SEK** | **9.6%** | **+10%** |
| Heat treatment | 99,415 | 25,828 | 13,771 | 56,309 | 0 | – | **180,937 SEK** | **8.9%** | **+11%** |
| Injection moulding | 99,415 | 25,828 | 16,526 | 74,684 | 0 | – | **198,897 SEK** | **9.8%** | **+8%** |
| Metal job shop | 99,415 | 25,828 | 44,068 | 79,426 | 0 | – | **226,338 SEK** | **11.1%** | **+5%** |

- **kWh actually removed** (laundry case): ≈ **100 MWh a year**, about **7% of the factory's electricity**. That is real energy gone, not just moved.
- **The law layer** is 0 for heat treatment, injection moulding and metal here, because Plant B's total energy in those branches is below the 2.78 GWh limit.

---

## 4. Per 100 factories in the top-3 niches (SCENARIO)

Full stack per site: 250k SEK (500 kW) or 450k SEK (1,000 kW). Peak cut ≈ 10% (real range 8–12%). kWh removed ≈ 7% (demo 2).

| Per 100 sites | 500 kW sites | 1,000 kW sites |
|---|---|---|
| **Customer savings = EBIT added** | **25 MSEK / yr** | **45 MSEK / yr** |
| The same as new sales: heat treatment (8% margin) | 312 MSEK | 562 MSEK |
| The same as new sales: laundry (6%) | 417 MSEK | 750 MSEK |
| The same as new sales: injection moulding (5%) | 500 MSEK | 900 MSEK |
| **Peak taken off the grid** | **5 MW** | **10 MW** |
| **Electricity removed** | **~10 GWh / yr** | **~21 GWh / yr** |
| Our revenue: fixed fee (45k SEK) | 4.5 MSEK / yr | 4.5 MSEK / yr |
| Our revenue: gain-share (30%) | 7.5 MSEK / yr | 13.5 MSEK / yr |

---

## 5. The mega numbers: Sweden and Europe

**The market (MODEL, from the multi-model research)**

| | Sweden | EU-27 |
|---|---|---|
| Qualified sites | **400–600** | **8,000–15,000** |
| Fabricated-metal enterprises (the pool behind niche 4) | – | **~412,000** |
| Realistic first 2–3 years | 25–30 sites ≈ 1.1–1.35 MSEK revenue / yr | – |

**Peak & timing only (MODEL, from the research)**

| Adoption, EU | Customer savings / yr | Peak removed | Energy moved |
|---|---|---|---|
| 5% | **€4–5M** | – | – |
| 20% | **€16–18M** | **80–120 MW** | **160–180 GWh / yr** |
| 100% (theoretical) | our revenue €32–60M / yr at €4,000 per site | – | – |

**Full stack (SCENARIO: ~200k SEK, ≈ €18k, per site and year, the demo 2 average)**

| Adoption | Sites | **Customer savings / yr** | Electricity removed / yr | Our gain-share revenue (30%) |
|---|---|---|---|---|
| Sweden, 20% | 80–120 | **16–24 MSEK** | 8–12 GWh | 5–7 MSEK |
| Sweden, 100% | 400–600 | **80–120 MSEK** | 40–60 GWh | 24–36 MSEK |
| EU, 5% | 400–750 | **€7–14M** | 40–75 GWh | €2–4M |
| **EU, 20%** | 1,600–3,000 | **€29–55M** | **160–300 GWh** | **€9–16M** |
| EU, 100% (ceiling) | 8,000–15,000 | **€145–270M** | 0.8–1.5 TWh | €44–82M |

---

## 6. The grid

| Number | Meaning | Tag |
|---|---|---|
| **80–120 MW** | Peak removed from European grids at 20% adoption | MODEL |
| **5–10 MW per 100 factories** | Peak removed, top-3 niches | SCENARIO |
| **1.39 MSEK / yr per MW** | What southern-Swedish grid tariffs charge for 1 MW of peak (116 SEK/kW/month × 12) | MODEL |
| **€10–15M / yr** | 80–120 MW valued at that tariff. This is the capacity factories stop paying for, and capacity the grid doesn't have to serve at peak. | SCENARIO |
| **20–30 MW** | Peak removed if all 400–600 Swedish sites adopt (~50 kW each) | SCENARIO |
| **1,375 negative quarter-hours** | SE4 2025: hours when the grid paid people to use power | REAL |
| **186 days** | SE4 2025: days with a price swing above 1 SEK/kWh, when moving load pays | REAL |
| **20 minutes** | A typical start moved: no new hardware, no lost production | REAL (demo logic) |

**Say:** *"Every factory peak we remove is capacity Skåne's grid doesn't have to serve at 07:15."*
**Don't say:** CO2 savings for Sweden (the grid is almost fossil-free).

---

## 7. The energy-mapping law (MODEL, from AI research; proposed start 1 April 2027)

| Number | Meaning |
|---|---|
| **2.78 GWh (10 TJ)** | Total energy a year above which a mapping is required every 4 years |
| **23.6 GWh (85 TJ)** | Above this, an energy management system is required |
| **~800 + ~3,100** | Industrial + other Swedish companies in scope |
| **~300,000 SEK** | Cost of one mapping (about half is consultant time) |
| **~1.2 BSEK per 4-year cycle** | Total mapping cost in Sweden (~3,900 × 300k), ≈ 290 MSEK / yr (SCENARIO) |
| **30–50%** | Consultant work our data can replace |
| **50–100k SEK per site and cycle** | Customer saving (12–25k SEK / yr) |
| **~175–290 MSEK per cycle** | Swedish total, if everyone used it (SCENARIO) |

---

## 8. Unit economics, from the customer's side

| Number | Meaning | Tag |
|---|---|---|
| **45,000 SEK / yr** | Fixed fee (≈ €4,000) | MODEL |
| **30%** | Gain-share: we only earn when the invoice proves a saving | MODEL |
| **≥ 90,000 SEK / yr** | Our sales rule: the saving must be at least 2× the fee, or we say no | MODEL |
| **2.3 months** | Plant A's payback, peak & timing only | REAL |
| **2.2 months / 5.6×** | Payback / return on the fee, full stack at 500 kW (250k SEK) | SCENARIO |
| **0 kr** | Hardware, installation, integration | Fact |
| **~1 hour** | The customer's setup time, then one tap per message (~6–8 a month) | MODEL |
| **~6 mornings / month** | How often the operator actually needs to act (Plant A: 73 a year) | REAL |

---

## 9. Prices and the problem (REAL, SE4 2025)

- **Spot range:** −0.28 to **5.71 SEK/kWh**. The average is 60.4 EUR/MWh (≈ 0.66 SEK/kWh spot; ≈ 0.79 SEK/kWh with our surcharges).
- **Daily swings:** the median day swings **1.02 SEK/kWh** between its cheapest and most expensive quarter-hour. On **186 days** the swing is above 1 SEK.
- **Negative prices:** **1,375** negative quarter-hours (~344 hours).
- **15-minute prices** since 1 Oct 2025: every quarter-hour now has its own price.
- **Peak charges:** 12 quarter-hours a year (**3 hours of 8,760 = 0.03%**) set **27–46%** of the bill in our five factories.

---

## 10. Earlier research cases (MODEL, from the multi-model analysis)

| Niche | Bill / month | Saving / month | Payback |
|---|---|---|---|
| Batch heat treatment | ~250,000 SEK | **16,000–17,200 SEK** | 2.6–5 months |
| Injection moulding (600 → 528 kW) | 203,350 SEK | **11,020 SEK** (132k / yr) | 4.1 months |
| Metal job shop | 126,000–144,000 SEK | 6,800–8,600 SEK | 5–7 months |
| Industrial laundry | 100,000–137,000 SEK | 7,600–8,300 SEK | 5–6 months |

- **Breakeven:** on the E.ON tariff (120.8 SEK/kW/month), our fee breaks even at a **31 kW** lower peak every month.
- **Compressed air (rule of thumb):** often ~10% of industrial electricity. Leaks are typically 20–30%. Every bar of pressure lowered saves ~7% of compressor energy.
- **Retrofits (rule of thumb):** variable-speed drives save ~20% on fans and pumps. Servo pumps save ~30% on hydraulics. Free cooling saves ~25% of chiller energy in a Swedish winter.

---

## 11. Rules for using these numbers

1. **REAL** numbers can be said straight. **MODEL** numbers need "around" or "typically". **SCENARIO** numbers always start with "if".
2. The factories are **anonymous German plants on real Swedish 2025 prices**. Say "real factory data, real Swedish prices".
3. **The tariffs (116 / 120.8 SEK/kW/month) are not verified.** Peak-charge shares and grid values depend on them.
4. The EBIT and EBITDA figures are **sector medians from our analysis, not looked-up accounts**. Check a few companies per niche on allabolag.se before the final pitch.
5. **Never add the peak-only and full-stack market numbers together.** The full stack already includes peak & timing.
