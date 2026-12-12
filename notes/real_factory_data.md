# Real factory load data (open, legal to use)

Checked 12 Dec 2026. Raw files are local only (`data/raw/open_factory/`, gitignored). Re-download with the URLs below.

## Sources and licences
| Dataset | What | Licence | URL |
|---|---|---|---|
| OPSD household_data (CoSSMic project), sites `DE_KN_industrial1-3` | 3 small industrial sites in Konstanz, Germany, 15-min grid import 2015–2017; site 3 also metered per machine (5 machines, compressor, cooling, ventilation, EV, rooms) | CC BY 4.0 | https://data.open-power-system-data.org/household_data/2020-04-15/household_data_15min_singleindex.csv |
| HIPE (KIT) | One electronics production plant, Germany, main meter + 10 machines, 5-s data, Oct–Dec 2017 (we have the 1-week file) | CC BY 4.0 | https://zenodo.org/records/14054775 |

Attribution needed on any slide: "Data: Open Power System Data / CoSSMic project (CC BY 4.0)" and "HIPE, KIT (CC BY 4.0)".

## Findings, CoSSMic industrial site 3 (the useful one)
- 480 days (Feb 2016 – Jun 2017). Average 80 kW, highest hour 222 kW. Similar size to our showcase factory (220 kW subscribed).
- Weekday shape: ~60 kW at night, ramp at 08:00 (62 → 90 → 109 kW), plateau ~120–126 kW 10–15h.
- **Monthly billing peaks fall at 10:00–16:00 on weekdays, not at shift start.** All 15 months.
- Room to shave: the month's highest day is on average **22 kW** above the 5th-highest day (range 5–54 kW), about 10% of the peak.
- What is extra at the peak hours (vs a normal weekday at that hour): machine 1 +19 kW, ventilation +15, room 4 +11, cooling +5, compressor +4.5. → Peaks are overlaps of a few machines, which is exactly what a day-ahead schedule can spread.
- Rough money: 22 kW × ~1,620 kr/kW/yr (Kraftringen) ≈ **35k kr/yr** in peak fees. MW at scale: 800 Skåne firms × 22 kW ≈ 18 MW. Lower than our simulations (24–103 kW).

## Caveats
- German site, 2016–17, has its own solar (grid import is net of PV).
- Industry type of the site is not stated.
- Sites 1 and 2: site 2 is tiny (avg 1.5 kW, battery + PV), not useful. Site 1 averages 31 kW, peaks 43–103 kW, mostly afternoon, also has PV.

## What it means for the pitch
- Real data does NOT back "06:00 sets your bill" for this site. Safer line: "Your bill is set by the few hours when machines overlap." Keep 06:00 only as the simulated example, or confirm with William's customer.
- Money and MW from real data are lower than from our simulations. Use real numbers once William's customer data is in.

## Findings, KIT "Load profile data of 50 industrial plants in Germany" (Zenodo 3899018, CC BY 4.0)
URL: https://zenodo.org/records/3899018 (Braeuer, KIT). 15-min average kW, 20 plants 2016 + 30 plants 2017, one year each. Sectors not named. Local copy: `data/raw/open_factory/kit_50plants/`.
- 24 of 50 plants have peaks in our range (50 kW–2 MW). Median peak 111 kW. (2017 LG 27 and LG 28 are identical columns: count once.)
- **When monthly billing peaks happen (288 plant-months): 70% at 09–15, 19% at 06–09, 8% at 15–21, 2% night. 88% on weekdays.** So the peak is usually mid-morning/midday, not shift start. Same pattern as CoSSMic site 3.
- Conservative room to shave (month's top day minus its 5th-highest day): median 8 kW = 6% of peak (range 3–15%). Median plant ≈ 13k kr/yr at Kraftringen's ~1,620 kr/kW/yr. Bigger plants: 20–120 kW.
- Caveat: this metric only counts "avoid the one bad day". It ignores flattening the peak hour inside every day (staggering, storable loads), which is what the optimizer does, so real potential is likely higher. Needs a per-plant re-schedule estimate, not done yet.

## Findings, SINTEF/CINELDI Norwegian industrial customers (Zenodo 7763891, CC BY 4.0)
URL: https://zenodo.org/records/7763891. 45 anonymised grid customers in an industrial area (Øra, Fredrikstad, Norgesnett), hourly kWh, Mar 2019 – Mar 2022 (3 years). Sectors not named. Local copy: `data/raw/open_factory/sintef_norway/`.
- 18 of 45 in our range (50 kW–2 MW), median peak 141 kW; 15 look like day-shift workplaces (daytime load > 1.5× night).
- **Monthly billing peaks (610 customer-months): 70% at 09–15, 20% at 15–21, only 5% at 06–09.** 94% on weekdays.
- Conservative shave (month's top day minus 5th day): median 7 kW = 5% of peak.
- Nordic, so climate and working hours match Sweden best of all open sets.

## Cross-check: three independent real sources agree
Germany (CoSSMic site 3, KIT 50 plants) and Norway (SINTEF 45 customers): the hour that sets the monthly bill is mostly **09:00–15:00 on weekdays**, not shift start. Pitch line: "Your bill is set by the few hours when your machines overlap."

## Real companies billed with Swedish rules (Kraftringen 2026)
Script: `analysis/bill.py`, results per company: `analysis/real_companies_kraftringen.csv`.
- **38 real companies** with peaks 50 kW–2 MW: 24 German (KIT 50 plants, 2016/2017) + 14 Norwegian (SINTEF, calendar 2021). Median peak 129 kW.
- Billed with Kraftringen's peak rules: subscribed fee 110 kr/kW/month on the average of the 6 highest monthly peaks + power fee 60 kr/kW/month Nov–Mar on the top 3 weekday hours 07–21. Energy and spot not included (peak fees only).
- **Median peak-related grid fees: ≈191k kr/yr** per company.
- Re-schedule model: each day, up to X% of the load in any hour can move to other hours of the same day (energy kept the same). X is the key assumption (= share of storable/shiftable/pausable load: hot water, compressors + tank, charging, dryers, ventilation, chillers).
  - **X = 10%: median saved ≈18k kr/yr (p25 12k, p75 54k), ≈11 kW = 9% of peak.**
  - **X = 20%: median saved ≈36k kr/yr (p25 21k, p75 98k), ≈23 kW = 19% of peak.**
  - Savings scale almost 1:1 with X, so X must come from real machine data (William's customer, Irish per-machine factory).
- Scaled (our estimate): Skåne 800 firms × 11–23 kW ≈ **9–18 MW**; Sweden 5,700 × 18–36k kr ≈ **100–210 MSEK/yr** (before any "addressable" cut). Lower than the earlier 230–410 MSEK / 20–50 MW from simulations.

## Findings, Irish manufacturing plant with 43 sub-meters (MTU, Zenodo 19180972, CC BY 4.0)
Presses, mixers, compressors, HVAC; 15-min, 2025. Site grid import metered from 22 May 2025 → analysed Jun–Dec 2025. Script `analysis/mtu.py`.
- Site: average 234 kW, highest hour 544 kW. Weekday ramp 06→08h: 244 → 304 → 321 → 327 kW.
- **Monthly peaks Jun–Dec: all 08:00–11:00 on weekdays** (start-of-production ramp, then overlap).
- What runs at the peak hour (share of site load, metered part = 70%): presses 39% (main + drives + cell), **compressed air 9%, air extraction 9%, utilities 5%, AHU 2%, press heating 1%**, mixing 3%.
- Movable-type loads (compressed air with tank, extraction/AHU short pause, utilities, press pre-heat) ≈ 20–27% of peak-hour load. If about half of that can move in a given hour → **≈10–13% movable**. So the 10% case in the billing model is realistic; 20% is an upper case.

## Scaling to Europe (Eurostat SBS sbs_sc_ovw, manufacturing NACE C, 2024, CC BY 4.0)
Manufacturers with 10–249 employees: **EU27 ≈ 311,000** (147,349 + 101,839 + 61,752). Germany 61,712 · Italy 66,436 · Poland 26,283 · France 26,507 · Spain 28,711 · Netherlands 8,019 · Denmark 3,377 · Finland 3,353 · Sweden 4,455 · Norway 2,880.
- Note: Eurostat Sweden (4,455, 10–249) ≠ SCB (≈5,700, 10–199). Different registers; pick one per slide and cite it.
- MW, real-data cut 11–23 kW per firm (10–20% movable): **EU27 ≈ 3.4–7.2 GW**; Germany ≈ 0.7–1.4 GW; Nordics (SE+DK+FI+NO) ≈ 0.16–0.32 GW. (Our estimate.)
- Money at Swedish (Kraftringen) tariff level, 18–36k kr per firm: EU27 ≈ 5.6–11 BSEK/yr. Illustrative only: peak charges differ by country; verify a per-country €/kW before using a euro figure.

## Same 38 real companies under 6 Swedish grid companies (2026, 400 V, peak-related fees only)
Script `analysis/bill_six_dsos.py`, results `analysis/real_companies_six_dsos.csv`. Rules from `notes/tariffs_and_factcheck.md`.

| Grid company | Median peak fees/yr | Per kW of peak | Saved, 10% movable | Saved, 20% movable | Saved, ≥300 kW sites, 10% |
|---|---|---|---|---|---|
| Kraftringen | 191k kr | 1,491 | 18k | 36k | 111k |
| Öresundskraft | 178k kr | 1,409 | 17k | 34k | 101k |
| E.ON (rule unconfirmed) | 166k kr | 1,285 | 16k | 31k | 99k |
| Kalmar | 102k kr | 791 | 10k | 19k | 61k |
| Karlshamn | 89k kr | 720 | 9k | 17k | 53k |
| Växjö | 56k kr | 441 | 6k | 11k | 33k |

- Same load, same behaviour: the fee and the saving differ **3.4×** between grid companies. Sell first in Kraftringen / Öresundskraft / E.ON areas, and to sites ≥300 kW.
- Öresundskraft modelled with subscribed kW set exactly right; a wrongly set subscription (overuse = double fee) would make it worse and our saving larger.
- This is why the tariff library + contract finder are part of the product: the rules are data, ~170 grid companies in Sweden.

## Lever test: pre-cool and coast (CoSSMic site 3, real metered cooling, Jun 2016 – May 2017)
Script `analysis/cooling_precool.py`. Cooling (aggregate + pumps) is ~27 kW at the monthly peak hours (~14% of a ~195 kW peak).
- Coast 50% of cooling for the day's peak hour, pre-cool in the 2 hours before, energy unchanged → billing kW −4.9 kW, **≈7k kr/yr at Kraftringen**. Some months drop 15 kW (201→186), most only 0–5 kW.
- Why so little: this site's peaks are **wide plateaus** (several hours almost as high). Cutting one hour just exposes the next one. Cooling can't coast for 3–4 hours.
- Lesson: **one lever alone is small; the whole site has to be scheduled together** (cooling + compressed air + ventilation + process order), which is what the optimizer does. Cooling matters most at cold-heavy sites (food, cold storage) where it is 30–50% of load.
- Simple greedy heuristic, not the optimizer; a real optimizer would plan several hours and levers at once.

## Sweden total, from real-data savings (our estimate, 12 Dec 2026)
Firms: 4,455 (Eurostat 2024, manufacturing 10–249) to 5,684 (SCB 2025, 10–199). Tariff level: median of the 6 grid companies we modelled (13k kr/firm at 10% movable, 25k at 20%); the real-company **mean** is ~2.9× the median because bigger sites save much more.
- **Conservative (median firm): ≈60–145 MSEK/yr** (4,455–5,684 × 13–25k kr).
- **Average firm (incl. bigger sites): ≈170–420 MSEK/yr** (mean 38–74k kr per firm at the mid tariff level).
- MW: 4,455–5,684 × 11–23 kW ≈ **50–130 MW** nationally.
- Not included: bill-check levers (subscription right-sizing, overuse, contract type, reactive power), spot-price shifting, night/weekend waste. So this is the peak-shifting part only.
- Caveat: the 38 real companies are German/Norwegian; their size mix may not match Swedish SMEs.

## Skåne total, from real-data savings (our estimate)
Firms: ≈800 manufacturers 10–199 staff (≈597 + ≈201, SCB 2025 scaled by county share, estimate). Skåne is served by the three high-fee grid companies (Kraftringen, Öresundskraft, E.ON), so use their level: median firm ≈17k kr (10% movable) to ≈34k (20%); average firm ≈48–95k.
- **Conservative (median firm): ≈14–27 MSEK/yr.**
- **Average firm (incl. bigger sites): ≈38–76 MSEK/yr.**
- **MW: ≈9–18 MW** (800 × 11–23 kW). Compare: E.ON's Skåne flex market asks for >70 MW (31 MSEK this winter) → we could cover ~13–26% of it; E.ON queue 1,000 MW.
- Peak shifting only; bill-check levers, spot shifting and night waste not included.
