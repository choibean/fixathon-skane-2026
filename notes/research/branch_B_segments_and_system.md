# Branch 3 + 4: who has the problem, and the system side
Research date: 2026-12-12. Author: research agent. All numbers below are either read on a page / pulled from an official database (verified), derived by me with stated assumptions (estimate), or a single quote (anecdote).

## Summary (10 lines)
1. The mandatory power tariff is dead for now: Ei's rule (EIFS 2022:1) said every grid company must have time-differentiated power fees by 1 Jan 2027. The government stopped this on 13 Mar 2026, Ei repealed the rule, a new model is due to the government by 12 Apr 2027. Do not say "power tariffs become mandatory in 2027" in the pitch.
2. Svenska kraftnät (Svk) proposed (Feb 2026) a new transmission power fee based on the average of the 3 highest hours per month, plus a fee for exceeding the subscription. This is the cost grid companies want to pass down. Status of adoption not checked.
3. "Skåne has no capacity" is only half true. Svk's connection queue for Skåne+Blekinge was only ~33 MW of consumption (+~17 MW generation) in Sep 2025. Svk says the Malmö transmission limits are "built away", and +1,000 MW is coming. Svk paused connections only for loads of 50 MW or more (3 Dec 2026). Small manufacturers are not being refused by Svk. The pain for SMEs is price (SE4) and local flex needs, not a connection ban.
4. SE4 vs SE3, our own ENTSO-E file (Dec 2025 to 12 Dec 2026): SE4 averaged 106.7 EUR/MWh vs SE3 79.6. The gap exploded in autumn: Oct 2026 140.6 vs 73.7, Nov 238.0 vs 166.8. SE4 quarter-hour price volatility (std dev 82 EUR/MWh) is 38% higher than SE3 (60).
5. Firms: Sweden has 5,684 manufacturing firms with 10-199 employees (+259 with 200-499). Estimate for Skåne: ~600-700; for Skåne + Kronoberg + Kalmar + Blekinge: ~1,070-1,100.
6. Skåne manufacturing 2024: 6,294 workplaces, 55,780 FTE, 254 bn SEK turnover, 65 bn SEK value added (SCB). Skåne has 10.7% of national manufacturing FTE.
7. Purchased energy is 1.2-2.2% of production value (3.4-11% of value added) in the SME-typical sectors plastics, food, metal products, wood. Only 3.7% / 12.7% in mineral products (glass, cement). Electricity is a margin problem, not a survival problem for most; it hurts most in energy-heavy niches.
8. Proposed pilot sectors: (1) plastics and rubber (SNI 22), (2) food and beverage with cold stores/ovens (SNI 10-11), (3) metal products with ovens, compressors and surface treatment (SNI 25). Glass/ceramics (SNI 23) and wood drying (SNI 16) are phase 2 (more continuous or more regional to Småland).
9. Flexibility markets: Svk minimum bids are 0.1 MW (FCR-D, FCR-N), 1 MW (aFRR and mFRR), 0.5-5 MW (FFR, aggregation allowed). An SME with 20-100 kW movable load needs an aggregator. FCR-D price fell to <3 EUR/MW,h in Feb 2025 (about 290 SEK per kW per year at full availability, our estimate); batteries dominate supply. E.ON runs 12 local flex markets with >70 MW winter demand (Oct 2026).
10. Biggest gaps: no public figure for SME share of SE4 peak demand (our estimate: SME manufacturing is ~8-9% of E.ON's Skåne grid peak before coincidence, so lower in practice); no verified aggregator payout per kW; no verified list of real mid-size Skåne firms per sector with headcount.

---

## BRANCH 3: who has the problem, how badly

### 3.1 How many firms (SNI 10-33, 10-249 employees)
- SCB only publishes firm counts by size class nationally (table FDBR07N, 2025). SCB's size classes are 10-19, 20-49, 50-99, 100-199, 200-499. There is no 200-249 cut, so "10-249" cannot be exact. I use 10-199 (lower bound) and show 200-499 separately.
- National 2025, SNI 10-33: 2,518 (10-19), 1,954 (20-49), 811 (50-99), 401 (100-199) = 5,684 firms with 10-199 employees. A further 259 have 200-499.
- No free SCB table gives firms by county AND size class. County data exists only per workplace for all manufacturing (Företagens ekonomi, 2024, no size split). So the Skåne firm count is an estimate: national 5,684 x Skåne share of manufacturing (10.7% of FTE, 12.1% of workplaces) = ~610-685. Assumption: Skåne's size mix equals the national mix.
- Four southern counties (Skåne, Kronoberg, Kalmar, Blekinge) hold 18.8% of manufacturing workplaces and 19.3% of FTE. Same method gives ~1,070-1,100 firms with 10-199 employees.
- County facts, 2024 (workplaces / FTE / net turnover / value added):
  - Skåne: 6,294 / 55,780 / 254.1 bn SEK / 65.3 bn SEK
  - Kronoberg: 1,349 / 17,561 / 77.1 bn / 20.6 bn
  - Kalmar: 1,500 / 16,087 / 61.9 bn / 15.9 bn
  - Blekinge: 698 / 11,454 / 63.1 bn / 16.5 bn
  - Sweden: 52,213 / 522,567 / 2,856 bn / 711 bn
- By main industry, national firms with 10-199 employees (2025): metal products (25) 1,424; food (10) 739; machinery n.e.c. (28) 590; wood (16) 399; repair/installation (33) 348; plastics and rubber (22) 303; electronics (26) 221; electrical equipment (27) 210; furniture (31) 206; chemicals (20) 165; non-metallic minerals (23) 155; beverages (11) 55. Multiply by ~0.11-0.12 for a rough Skåne count (assumption: Skåne has the same sector mix as Sweden; Skåne is over-weight in food).
- Skåne is a food region (regional food strategy says about a third of Swedish food production; I did not open that document, treat as unverified).

### 3.2 Electricity use and cost by sector (Sweden, 2025, workplaces with 10+ employees)
Source: SCB/Energimyndigheten "Industrins energianvändning" (EN0113). Cost shares are my calculation: purchased energy cost (SCB) divided by production value or value added (SCB Företagens ekonomi, 2024 values, all sizes). Mismatch in scope (energy survey covers larger workplaces, economy statistics covers all) means shares are slightly understated. Total purchased energy, not only electricity, because SCB does not split cost by carrier.

| Sector | Electricity GWh 2025 | Purchased energy / production value | Purchased energy / value added | Electricity MWh per FTE (est.) |
|---|---|---|---|---|
| Food, beverage, tobacco (10-12) | 2,330 | 1.7% | 7.5% | 47 |
| Wood (16) | 1,598 | 2.2% | 11.1% | 61 |
| Rubber and plastics (22) | 899 | 1.9% | 5.8% | 49 |
| Non-metallic minerals (23) | 864 | 3.7% | 12.7% | 56 |
| Metal products (25) | 1,379 | 1.2% | 3.4% | 22 |
| Electronics, electrical, machinery (26-28) | 1,706 | 0.5% | 1.6% | 14 |
| Transport equipment (29-30) | 1,845 | 0.5% | 1.9% | 21 |
| Chemicals and pharma (20-21) | 4,164 | 1.3% | 4.2% | 128 |
| Metal works, steel (24) | 6,622 | 4.2% | 27.8% | 250 |
| Pulp and paper (17) | 16,534 | 6.7% | 33.2% | 640 |

- All manufacturing plus mining used 43.6 TWh electricity in 2025 (44.1 TWh in 2024). Pulp/paper, steel and chemicals are 64% of that. The SME-typical sectors above are a small slice of national TWh but are the bulk of the firms.
- Cross-check of the pitch assumption (peak 100/250/800 kW): a 30-FTE plastics firm at ~49 MWh/FTE uses ~1,470 MWh/year, i.e. ~170 kW average. With a peak/average ratio of 1.5-2 that is 250-330 kW. Consistent with the 250 kW assumption. A 30-FTE metal products firm at 22 MWh/FTE is ~75 kW average, so ~110-150 kW peak: lower than the pitch assumes. (Estimate; FTE denominators include small firms, so MWh/FTE for 10+ workplaces is likely a bit higher.)
- Skåne industry used ~2.7 TWh electricity in 2025 of ~12 TWh total Skåne electricity, about 22% (Länsstyrelsen Skåne, Handlingsplan för elektrifiering, scenario figures). Industry electricity in Skåne is expected to be flat to +20% by 2045 (2.6-3.3 TWh).

### 3.3 Movable loads, shifts, and the pilot shortlist
Reasoning, not sourced from a page unless marked. The team's machine_profiles.md already holds power profiles, so this only ranks sectors.

Movable load types and where they sit:
- Heat-up phases and holding heat: plastics (barrel heaters, mould temperature units, dryers), ovens in bakeries and metal surface treatment (curing/powder coat), heat treatment. High power for 30-90 min at shift start, process tolerates a staggered start.
- Compressed air: every sector. Compressors plus air receivers give 5-15 minutes of buffer. Peak is easy to cut by staggering starts.
- Chillers and cold stores: food, plastics (process cooling). Thermal mass lets you pre-cool and coast. This is the one truly storable load.
- Dryers (resin dryers, wood kilns, food dryers): batch, can wait hours.
- Not movable: continuous 24/7 furnaces and glass tanks, line-paced assembly, anything with a fixed shift start and no buffer.
- Shift work: all shortlisted sectors run 1-3 shifts, with a common sharp start at 06:00-07:00. That is exactly when Svk's proposed fee window (07-11, 16-20) and typical grid-company peaks fall.

Proposed pilot sectors in Skåne (ranked):
1. Plastics and rubber (SNI 22). Why: 303 firms nationally (est. 35-40 in Skåne), electricity per FTE is high for an SME sector (~49 MWh), energy is 5.8% of value added, loads are heat-up, chillers, compressors, dryers, 2-shift common. It matches the simulation already built. Risk: orders are the constraint, a machine cannot idle if the mould is due.
2. Food and beverage (SNI 10-11). Why: 794 firms nationally (est. 90-100 in Skåne, over-weight region), 7.5% of value added is energy, cold stores and refrigeration compressors are storable, bakeries and dairies have heat-up and early starts. Risk: food-safety temperature limits and perishable timing; product-specific templates needed.
3. Metal products and surface treatment (SNI 25). Why: biggest firm count (1,424 nationally, est. 150-170 in Skåne), curing ovens, compressors, welding, 1-2 shifts, simple sales logic. Risk: lowest electricity per FTE (22 MWh), so the per-firm saving is smaller; sell as a volume play.
Phase 2: wood (SNI 16, kilns, strong in Småland), non-metallic minerals incl. glass/ceramics (SNI 23, highest energy share, but furnaces are continuous; product.md already puts glass later), electronics/machinery (low energy cost, weak case).

Real companies (public info only; none confirmed as customers or as having movable loads):
- Plastics: Polykemi AB, Ystad, plastic compounding, family owned, "just over 300" employees (Manufacturing Today, May 2022; about 350 in 2024 trade press). At the top edge of the 10-249 range. Nolato (Torekov, HQ) has plants in Torekov, Ängelholm, Hörby, Lomma and Skånes Fagerhult but is far too large (about 5,700 employees group-wide, 12% in Sweden, 2024). Västra Karaby Plast AB, Dösjebro, injection moulding, family firm: directory lists 5 employees, may be outdated, so likely too small.
- Food and beverage: Kiviks Musteri, Kivik, family-owned juice and cider maker, 195 employees and 766 MSEK turnover (2020, Swedish Wikipedia). Fits the size range. Pågen (Malmö bakery, about 1,400 employees in 2014) is too large but shows the sector. Skånemejerier invests in its Kristianstad dairy (large).
- Metal products: no verified mid-size Skåne example found. Build the list from Allabolag / Bolagsverket by SNI 25 and municipality.

---

## BRANCH 4: system side

### 4.1 Skåne / SE4 capacity: what is actually stated
- Svk network development plan 2026-2035 calls Skåne a "deficit area" that must import power and says the grid must grow for Malmö. Its connection queue chart for Skåne and Blekinge (to Sep 2025) shows about 33 MW applied for consumption and about 17 MW for generation (I read these off a bar chart, so approximate). Nationally Svk had applications for 5,537 MW of consumption in Jan-Sep 2025 (25 applications) and 23,501 MW in 2023. National peak hour 2024 was about 25,000 MW.
- Svk, 30 Nov 2026: rebuilt Breared-Söderåsen 400 kV line energised; when the "Skåne syd" package is complete, secure capacity to the region rises by over 1,000 MW, about twice the use of Greater Malmö. Svk's Jan 2025 statement: capacity limits in the transmission grid serving Malmö are "bortbyggda".
- E.ON expects transfer demand in its Skåne grid to rise from 2,250 MW to 2,660 MW (+410 MW) by 2036. It says growth depends on when and where large connections arrive. No queue numbers or waiting times in that release.
- Older statement (Dec 2018, flag as old): E.ON said it could essentially not deliver more power in southern Skåne; Svk had signalled transmission capacity could only increase in 2027; relief expected in "8-10 years".
- Svk, 3 Dec 2026: no new connection decisions for loads of 50 MW or more until 30 Jun 2027 (mostly data centres). Not relevant to 10-249 employee manufacturers (typical peaks 0.1-1 MW).
- Not found: any 2024-2026 case of E.ON or Kraftringen refusing an SME connection in Skåne, or a "years of wait" figure for an SME. I could not open Region Skåne's follow-up report (blocked, HTTP 403).

Pitch implication: say "peaks cost money and use scarce winter capacity", not "factories cannot get connected".

### 4.2 Why grid companies want lower peaks
- Svk charges grid companies a subscription fee per MW per year, and an overuse fee ("överskridandeavgift") if a customer exceeds its annual subscription without a temporary subscription. The overuse fee is meant to cover the cost of using the overload resource and is charged per MW.
- Svk's Feb 2026 proposal for a new transmission tariff: a power fee for grid build-out charged per MW on the average of the 3 highest hours per month, only in the high-load period 1 Dec to 31 Mar at 07:00-10:59 and 16:00-19:59, zero where extra load causes no overload, and zero when the spot price is low. Planned start 1 Jan 2027 for this component. Today's transmission power fee is reduced by about 80% thanks to bottleneck income; Svk plans to start raising the tariff in 2027. Adoption by Ei not checked.
- Ei rule status (verified): EIFS 2022:1 (decided 2022-03-24, in force 2022-07-01) required time-differentiated power fees to apply "senast den 1 januari 2027". Government press release 13 Mar 2026: requirement stopped because fees "hit ordinary households too hard", models hard to understand, fees vary widely; Ei must repeal by 30 Jun 2026 and report on a new design by 12 Apr 2027. lagen.nu shows EIFS 2022:1 as replaced by EIFS 2026:9 (repeal). Meanwhile grid companies choose themselves whether to use power fees, and Ei supervises. Existing company tariffs (Kraftringen, E.ON subscription logic) are covered in tariffs_and_factcheck.md.
- E.ON says it lowered its regional-grid tariff level in 2026 thanks to a repayment of bottleneck income from Svk (secondary, from search; not opened).

### 4.3 SE4 vs SE3 price spread (own data, Rebase/ENTSO-E 15-min day-ahead, 1 Dec 2025 to 12 Dec 2026, 36,188 points)
| Month | SE3 avg | SE4 avg | spread | SE4 std dev | share of quarter-hours SE4 > SE3 |
|---|---|---|---|---|---|
| 2025-12 | 47.4 | 59.5 | 12.1 | 37 | 87% |
| 2026-01 | 101.5 | 105.7 | 4.2 | 41 | 62% |
| 2026-02 | 103.7 | 106.6 | 2.9 | 45 | 68% |
| 2026-03 | 54.5 | 78.8 | 24.3 | 52 | 87% |
| 2026-06 | 71.2 | 94.8 | 23.6 | 57 | 80% |
| 2026-09 | 77.6 | 106.9 | 29.3 | 86 | 92% |
| 2026-10 | 73.7 | 140.6 | 66.9 | 83 | 95% |
| 2026-11 | 166.8 | 238.0 | 71.2 | 90 | 97% |
| 2026-12 (1-12) | 159.9 | 241.4 | 81.5 | 107 | 97% |
| Whole period | 79.6 | 106.7 | 27.1 | 82 (SE3: 60) | |
(EUR/MWh. Highest SE4 quarter-hour: 797 EUR/MWh in Sep 2026, 746 in Dec 2026.)
- E.ON (2 Dec 2026): SE4 average on Fri 4 Dec about 6.80 SEK/kWh incl. VAT, peak quarter-hour about 10.46 SEK/kWh, "not seen since the 2022 crisis"; blamed on nuclear outages and low wind. Svk has a task to analyse changing the price-area split, due 29 Jan 2027.
- Meaning for the product: SE4 high-price hours are now long and sharp, so peak-shaving and price-shifting point the same way more often.

### 4.4 Flexibility markets small firms could join later
- Svk reserve products, minimum bid sizes (Svk overview, 24 Mar 2025): FFR 0.5 MW; FCR-D up, FCR-D down and FCR-N 0.1 MW; aFRR 1 MW; mFRR 1 MW for both capacity and energy (the May 2024 overview had 5 MW for mFRR energy, so rules moved). The overview is a summary: the BSP agreement is binding, check it. FFR 2026 market solution: min 0.5 MW, max 5 MW per bid, small resources may be aggregated into one bid, payment only for hours called.
- Demands on the asset: FCR-D reacts automatically to frequency 49.9-49.5 Hz (up) and 50.1-50.5 Hz (down), 20 min endurance; mFRR full activation in 12.5 min, 15-30 min endurance. Needs submetering and fast control, which this product does not have today.
- Price level: FCR-D averaged under 3 EUR/MW per hour in Feb 2025 (new low; ~5 EUR in Jan 2025; FCR-N ~15 EUR). Svk's 2026 outlook says prices fall due to more supply, especially batteries (+510 MW of BESS in FFR, +340 MW in FCR-N since 2024). My conversion: 3 EUR/MW,h x 8,760 h = ~26 EUR per kW per year = ~290 SEK per kW per year at 11 SEK/EUR, gross, assuming the load is available every hour (a factory is not) and before the aggregator's cut (unknown). Compare with ~400 SEK/kW/year avoidable peak cost in our own tariff simulation. Reserve markets are therefore not obviously better than peak-shaving for an SME, and are a later add-on.
- Local flex markets (secondary source, a wiki that summarises Power Circle, FlexAbility and Svk-adjacent reports; not primary): E.ON runs local markets on its SWITCH platform; E.ON announced on 20 Oct 2026 a budget of 31 MSEK (+6 MSEK), 12 markets in Skåne, Kronoberg, Stockholm, Mälardalen and Örebro, covering 22 of Skåne's 33 municipalities, demand above 70 MW for the winter. Participants named: companies, property owners, energy companies, public organisations. Minimum size and kr/kW payment are not stated in the release. Södra Skåne availability price about 5,800 kr/MWh in 2025/26 (about 3,500 after a 0.6 correction factor, per the wiki). If a firm were awarded 100 hours at 5,800 kr/MWh it would earn ~580 SEK per kW per winter (illustrative, 100 hours is my assumption). Fill rate in Södra Skåne fell from 58.8% (2023/24) to 13.2% (2025/26), so demand for flex exceeds offers. Kraftringen Lund market is planned for 2027. Sthlmflex closed after 2023/24. Effekthandel Väst (Göteborg/Mölndal) is active on NODES. ElnätsFLEX (Eskilstuna) lists as entry rule a fuse of 80 A or 50 kW controllable load or an aggregator.
- Programmes: Elflexibel Industri (Vinnova, 2026-2029, Chalmers Industriteknik, about 148 MSEK Vinnova funding, ~50 partners; SMEs can join consortia). Reported estimates of industrial demand flexibility: Ei ~1,700 MW (mostly forest industry), WSP 1.4-2.4 GW. Steel industry says ~140 MW. These are for large industry, not SMEs.
- Aggregator pay per kW per year: not found on any public page. The sensible placeholder is a revenue share of the gross figures above; ask an aggregator directly.

### 4.5 SE4 peak demand from small/medium industry
No public split found. Estimate: 10-199 employee manufacturers nationally, using the pitch's peak assumptions (100/250/800 kW), sum to about 1.7 GW non-coincident (2,518 x 100 + 1,954 x 250 + 1,212 x 800 kW). Skåne share 10.7-12.1% gives ~180-205 MW. E.ON's Skåne grid demand is 2,250 MW. So SME manufacturing is at most ~8-9% of that peak before coincidence (and E.ON's area is not all of Skåne). The pitch line "freeing 370 MW in Sweden" rests on the same assumptions. Region Skåne has a sector split in its effektprognoser report but I could not open it (HTTP 403).

---

## Evidence table
| # | claim | number | source URL | source date | confidence |
|---|---|---|---|---|---|
| 1 | Swedish manufacturing firms (SNI 10-33) with 10-19 / 20-49 / 50-99 / 100-199 / 200-499 employees | 2,518 / 1,954 / 811 / 401 / 259 | https://api.scb.se/OV0104/v1/doris/sv/ssd/START/NV/NV0101/FDBR07N | 2025 data, read 2026-12-12 | verified |
| 2 | Firms with 10-199 employees, all manufacturing | 5,684 | same as #1 (sum) | 2025 | verified |
| 3 | National firms 10-199 by sector: metal products 1,424; food 739; machinery 590; wood 399; plastics 303; beverages 55 | as stated | same as #1 | 2025 | verified |
| 4 | Skåne manufacturing: workplaces, FTE, turnover, value added | 6,294; 55,780; 254,056 MSEK; 65,315 MSEK | https://statistikdatabasen.scb.se/api/v2/tables/TAB6329 | 2024 data | verified |
| 5 | Kronoberg manufacturing: workplaces / FTE / turnover / VA | 1,349 / 17,561 / 77,093 / 20,619 MSEK | same as #4 | 2024 | verified |
| 6 | Kalmar manufacturing | 1,500 / 16,087 / 61,896 / 15,926 MSEK | same as #4 | 2024 | verified |
| 7 | Blekinge manufacturing | 698 / 11,454 / 63,111 / 16,533 MSEK | same as #4 | 2024 | verified |
| 8 | Sweden manufacturing total | 52,213; 522,567 FTE; 2,855,947 MSEK | same as #4 | 2024 | verified |
| 9 | Skåne has ~600-700 manufacturing firms with 10-199 employees | 610-685 | derived from #2 x Skåne share (10.7% FTE, 12.1% workplaces); assumes national size mix | 2026-12 | estimate |
| 10 | Four southern counties ~1,070-1,100 such firms | 1,071-1,097 | derived from #2 x 18.8%/19.3% share | 2026-12 | estimate |
| 11 | Electricity use, manufacturing + mining | 43,559 GWh (2025); 44,082 (2024) | https://api.scb.se/OV0104/v1/doris/sv/ssd/START/EN/EN0113/EN01131C | 2025 data | verified |
| 12 | Electricity use by sector 2025: food/bev/tobacco 2,330; wood 1,598; plastics 899; metal products 1,379; electronics+machinery 1,706; transport equip 1,845; pulp/paper 16,534; steel/metal works 6,622 | GWh | same as #11 | 2025 | verified |
| 13 | Purchased energy cost, plastics / food / metal products | 1,093 / 4,233 / 2,183 MSEK | https://api.scb.se/OV0104/v1/doris/sv/ssd/START/EN/EN0113/EN01131D | 2025 | verified |
| 14 | Production value and value added, 2-digit SNI (denominators) | e.g. plastics 57,696 / 18,803 MSEK | https://statistikdatabasen.scb.se/api/v2/tables/TAB6790 | 2024 | verified |
| 15 | Purchased energy share of production value / value added: plastics 1.9% / 5.8%; food 1.7% / 7.5%; metal products 1.2% / 3.4%; wood 2.2% / 11.1%; minerals 3.7% / 12.7% | % | derived from #13 and #14; scopes differ (≥10 employee workplaces vs all firms) | 2026-12 | estimate |
| 16 | Electricity per FTE: plastics ~49, food ~47, metal products ~22 MWh | MWh/FTE | derived from #12 and #14 FTE | 2026-12 | estimate |
| 17 | Skåne industry electricity ~2.7 TWh of ~12 TWh total (2025 scenario); 2045 range 2.6-3.3 TWh | TWh | https://www.lansstyrelsen.se/download/18.5e789f8a19e49fa9dce8d9e/1779431950628/Handlingsplan%20f%C3%B6r%20elektrifiering%20i%20Sk%C3%A5ne.pdf | 2026 (inferred from file timestamp) | verified |
| 18 | Industry and construction were 24% (8 TWh) of Skåne's total energy use in 2022 | 24% | same as #17 | 2022 data | verified |
| 19 | Svk connection queue for Skåne + Blekinge, Sep 2025 | ~33 MW consumption, ~17 MW generation (read from bar chart) | https://www.svk.se/4977e3/siteassets/om-oss/rapporter/natutvecklingsplanen-2026-2035/svk_natutveckling_nup_2026-2035.pdf (p. 62, fig 29) | 2025-09 data | verified (chart read, approx) |
| 20 | Svk national applications for consumption | 5,537 MW (Jan-Sep 2025, 25 apps); 23,501 MW (2023, 58 apps) | same as #19 (table 1) | 2025 | verified |
| 21 | Svk: Skåne is a deficit area, grid must grow, Malmö supply to be future-proofed | text | same as #19 | 2025 | verified |
| 22 | Skåne syd package raises secure capacity by over 1,000 MW, about twice Stor-Malmö use | 1,000 MW | https://via.tt.se/pressmeddelande/4661799/nu-ar-strommen-pa-i-rustad-skansk-kraftledning?lang=sv | 2026-11-30 | verified |
| 23 | Svk: capacity limits in transmission grid to Malmö region "bortbyggda"; Svk +1,000 MW 2036-2045 | quote | https://www.energinyheter.se/en/node/32633 | 2025-01-27 | verified |
| 24 | E.ON Skåne grid transfer demand 2,250 MW to 2,660 MW by 2036 | +410 MW | https://via.tt.se/pressmeddelande/4559497/tillvaxten-i-skane-kraver-kraftigt-forstarkt-elnat?lang=sv | 2026-10-01 (as shown on page) | verified |
| 25 | E.ON 2018: cannot deliver more power in southern Skåne; relief 8-10 years | quote | https://branschaktuellt.se/energi/23083-trots-miljardinvesteringar-elnaten-racker-inte-till/ | 2018-12-12 (old) | anecdote |
| 26 | Svk pauses connection decisions for loads of 50 MW or more until 30 Jun 2027 | 50 MW | https://via.tt.se/pressmeddelande/4672000/besked-om-nya-stora-elanslutningar-pausas-for-att-varna-elforsorjningen?lang=sv | 2026-12-03 | verified |
| 27 | EIFS 2022:1 required time-differentiated power fees by 1 Jan 2027; now repealed/replaced by EIFS 2026:9 | date | https://lagen.nu/eifs/2022:1 | read 2026-12-12 | verified |
| 28 | Government stops the power-fee requirement; Ei to repeal by 30 Jun 2026, report by 12 Apr 2027; companies decide themselves meanwhile | dates | https://arkiv.regeringen.se/pressmeddelanden/2026/03/krav-pa-inforande-av-effektavgifter-stoppas/ | 2026-03-13 | verified |
| 29 | Svk proposal: power fee on mean of 3 highest hours per month, 1 Dec-31 Mar, 07-11 and 16-20, zero where no overload | proposal | https://www.svk.se/492b56/siteassets/2.utveckling-av-kraftsystemet/systemansvar-o-elmarknad/tariffoversyn/slutrapport_ny-tariffmodell_v0.pdf | 2026-02-19 | verified (proposal, adoption unchecked) |
| 30 | Svk charges an overuse fee per MW when a customer exceeds its annual subscription | text | same as #29 (sec. 1.1.2, 5.2.3) | 2026-02-19 | verified |
| 31 | Svk's current power fee is reduced ~80% by bottleneck income; Svk plans to start raising tariff in 2027 | ~80% | same as #29 (sec. 1.1.3) | 2026-02-19 | verified |
| 32 | Svk build-out power component planned from 1 Jan 2027; voltage-control component 1 Jan 2028 | dates | same as #29 (4.1.4, 4.2.5) | 2026-02-19 | verified (proposal) |
| 33 | Svk min bid sizes: FFR 0.5 MW; FCR-D/FCR-N 0.1 MW; aFRR 1 MW; mFRR capacity 1 MW, mFRR energy 1 MW | MW | https://svk.se/siteassets/aktorsportalen/bidra-med-reserver/om-olika-reserver/oversiktlig-kravbild-for-reserver-sve-20250324.pdf | 2025-03-24 | verified (summary doc; May 2024 version said 5 MW mFRR energy; confirm in BSP agreement) |
| 34 | FFR 2026 market solution: min 0.5 MW, max 5 MW, aggregated bids allowed, 20 bids per provider, Svk need 111 MW | MW | https://www.svk.se/4af50c/siteassets/aktorsportalen/bidra-med-reserver/om-olika-reserver/ffr/ffr-marknadslosning-2026.pdf | 2026 | verified |
| 35 | FCR-D averaged under 3 EUR/MW in Feb 2025, FCR-N just under 15; lowest ever | EUR/MW | https://www.svk.se/siteassets/aktorsportalen/bidra-med-reserver/handel-och-prissattning/marknadsanalys-balanstjanster/manadsrapport_fcr-februari_2025.pdf | 2025-03 | verified |
| 36 | FCR-D about 5 EUR/MW in Jan 2025, lowest in 3 years | EUR/MW | https://mnimarkets.com/articles/swedish-fcr-january-prices-hit-3-year-low-volatility-rises-1739437952409 | 2025-02-13 | verified (news quoting Svk) |
| 37 | Falling reserve prices due to more supply; BESS added +510 MW in FFR, +340 MW in FCR-N since 2024; pay-as-cleared since Feb 2024 | MW | https://www.svk.se/49db02/siteassets/aktorsportalen/bidra-med-reserver/behov-av-reserver-idag/framtidsrapport-om-balansmarknaderna/balancing-market-outlook-2030-2026-update.pdf | 2026-06-09 | verified |
| 38 | FCR-D at 3 EUR/MW,h is ~290 SEK per kW per year gross at full availability | ~290 SEK/kW/yr | derived: 3 x 8,760 /1000 x 11 SEK/EUR; ignores availability and aggregator share | 2026-12 | estimate |
| 39 | SE3 vs SE4 average day-ahead price, 1 Dec 2025-12 Dec 2026 | 79.6 vs 106.7 EUR/MWh; std dev 60 vs 82 | /Users/johannes/projects/fixathon-2026/data/raw/prices/SE-SE3.json and SE-SE4.json (ENTSO-E via Rebase) | to 2026-12-12 | verified (computed from team file) |
| 40 | SE4 vs SE3 monthly: Oct 2026 140.6 vs 73.7; Nov 238.0 vs 166.8; Dec 1-12 241.4 vs 159.9 | EUR/MWh | same as #39 | 2026 | verified (computed) |
| 41 | E.ON: SE4 average 4 Dec 2026 ~6.80 SEK/kWh incl. VAT, peak quarter-hour ~10.46; Svk price-area review due 29 Jan 2027 | SEK/kWh | https://via.tt.se/pressmeddelande/4670507/eon-kommenterar-hushallen-i-sodra-sverige-behover-besked-om-vinterns-elkostnader?lang=sv | 2026-12-02 | verified |
| 42 | E.ON flex budget 31 MSEK, 12 markets, 22 of 33 Skåne municipalities, >70 MW winter demand, platform SWITCH | 31 MSEK; 70 MW | https://via.tt.se/pressmeddelande/4600068/eon-okar-satsningen-pa-flexibilitetsmarknader-till-31-miljoner-kronor-fler-marknader-och-enklare-att-komma-igang?lang=sv | 2026-10-20 | verified |
| 43 | Södra Skåne SWITCH availability price 5,800 kr/MWh (2025/26), fill rate 13.2%; 67.5 MW prequalified vs 71.5 MW needed; Kraftringen Lund planned 2027 | as stated | https://flex-wiki.pages.dev/wiki/swedish-flexibility-market-landscape | 2026 (secondary wiki) | anecdote |
| 44 | Illustrative flex revenue: 100 awarded hours x 5,800 kr/MWh = ~580 SEK/kW per winter | ~580 SEK/kW | derived from #43; 100 hours is my assumption | 2026-12 | estimate |
| 45 | Kiviks Musteri: 195 employees, 765.7 MSEK turnover (2020), Kivik, Skåne | 195 | https://sv.wikipedia.org/wiki/Kiviks_Musteri | 2020 data | anecdote |
| 46 | Polykemi, Ystad: family owned, just over 300 employees | ~300 | https://manufacturing-today.com/profiles/polykemi | 2022-05-05 | anecdote |
| 47 | Nolato: HQ Torekov, Skåne plants, ~5,700 employees group (12% in Sweden), 9,664 MSEK (2024) | 5,700 | https://sv.wikipedia.org/wiki/Nolato | 2024 data | anecdote |
| 48 | Pågen: bakeries in Malmö and Gothenburg, ~1,400 employees (2014) | 1,400 | https://sv.wikipedia.org/wiki/Pågen | 2014 (old) | anecdote |
| 49 | SME manufacturing peak is ~180-205 MW in Skåne, at most ~8-9% of E.ON Skåne grid peak (2,250 MW) before coincidence | 180-205 MW | derived: 2,518x100 + 1,954x250 + 1,212x800 kW nationally (~1.7 GW) x 10.7-12.1%; pitch's peak assumptions | 2026-12 | estimate |
| 50 | Industrial demand flexibility: Ei ~1,700 MW, WSP 1.4-2.4 GW, steel ~140 MW | MW | search summary of Ei R2023, WSP 2022, Jernkontoret D 870 (documents not opened by me) | 2022-2023 | anecdote |

## Gaps
- No free SCB table with firms by county x SNI x size class. A custom Företagsregistret order (SCB, paid) or Bolagsverket/Allabolag extract would give exact Skåne counts for 10-249.
- 10-249 cannot be cut exactly, because SCB uses 200-499 as one class.
- No verified SME connection refusals or waiting times in Skåne 2024-2026. Region Skåne documents (effektprognoser, uppföljning av färdplan, effektkommission minutes) returned HTTP 403, so Skåne-specific MW queue, flex volumes and sector peak split from them are unread.
- No public SME share of SE4 or Skåne peak demand. #49 is a rough estimate built on the pitch's own assumptions.
- No verified aggregator payout per kW per year, and no confirmed rule on which reserve products accept consumption-side flexibility (Svk 2024 guidance reportedly limits it; not opened).
- Local flex market minimum size and kr/kW payment for E.ON SWITCH not on the press release; the wiki numbers are secondary and partly inconsistent (fill rate 13.2% vs 67.5 of 71.5 MW prequalified).
- Real company list: only 4 named firms, none mid-size metal products. Need Allabolag/Bolagsverket pull by SNI and municipality, then check employees and shift pattern.
- Electricity cost alone (not all purchased energy) per sector is not published by SCB. Grid fee share of electricity cost by sector is also unknown.
- Svk tariff proposal (Feb 2026): whether Ei/Svk adopted it and the final dates were not checked.
- SEK/EUR rate of 11 is an assumption; check before using any SEK conversion.
