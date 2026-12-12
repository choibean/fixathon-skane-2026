# Engine check results

**Real open data (DE/NO), billed with Swedish 2026 tariffs; not Swedish customers.**

Run: `.venv/bin/python scripts/engine_check.py` (10 real sites, models: naive, gbm, 622 s).

What it does, per real site: load the meter data. Backtest the prediction (forecast made by 17:00 the evening before). Bill the last 12 full months under 6 Swedish tariffs, before and after moving 10% or 20% of each day's peak to other hours of the same day. Measure kr, kW, our 30% fee and flex kW. Pool the sites per Skåne grid company. Grid companies are assigned round-robin for the demo.

## Headline

- Median real site (10% movable, its assigned grid company): **15 481 kr/yr** saved, **10.6 kW** cut at the billing peak, our fee **4 644 kr/yr**, flex 1.5 kW in stress hours.
- With 20% movable: 30 961 kr/yr, 21.2 kW, fee 9 288 kr/yr.
- Pool of 10 real sites: 0.31 MW cut, 0.05 MW flex, 0.45 MSEK/yr saved, 0.13 MSEK/yr fees.
- Pool with the 3 templates: 13 sites, 0.40 MW cut, 0.10 MW flex, 0.68 MSEK/yr saved.
- Template plastics_factory, Kraftringen, 2026-12-09: peak **263 to 170 kW**, 160 579 kr/yr: peak part 130 596 (subscription 122 496, power fee 8 100) plus energy 29 983 (estimate at average 2026 spreads), fee 48 174 kr/yr, flex 46 kW.

- Prediction, naive: caught 2.5 of 12 billing peaks the evening before, median daily-peak error 44%, median 6.5 false alarms a month.
- Prediction, gbm: caught 3.2 of 12 billing peaks the evening before, median daily-peak error 29%, median 3.3 false alarms a month.

## Per site (10% movable)

| site | grid company | peak kW | day/night | naive caught | gbm caught | kW cut | flex kW | kr/yr | fee kr/yr |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| sintef:r1v0.23b2 | kraftringen | 103 | 4.0 | 3/12 | 3/12 | 10.2 | 2.4 | 15 513 | 4 654 |
| sintef:r1v0.23b3 | oresundskraft | 214 | 2.7 | 3/12 | 9/12 | 21.4 | 0.0 | 30 352 | 9 106 |
| sintef:r1v0.415b10 | eon | 84 | 3.8 | 1/12 | 1/12 | 6.1 | 0.6 | 8 090 | 2 427 |
| sintef:r1v0.415b13 | kraftringen | 51 | 2.6 | 5/12 | 8/12 | 4.8 | 1.5 | 7 231 | 2 169 |
| sintef:r1v0.415b16 | oresundskraft | 58 | 4.0 | 3/12 | 2/12 | 5.2 | 0.0 | 7 022 | 2 106 |
| kit:2016_LG1 | eon | 359 | 5.3 | 1/10 | 0/10 | 35.9 | 6.7 | 40 876 | 12 263 |
| kit:2016_LG2 | kraftringen | 1732 | 3.3 | 2/10 | 2/10 | 173.2 | 29.3 | 264 402 | 79 321 |
| kit:2016_LG3 | oresundskraft | 343 | 6.1 | 0/10 | 2/10 | 34.3 | 0.3 | 47 159 | 14 148 |
| kit:2016_LG5 | eon | 110 | 4.4 | 3/10 | 1/10 | 11.0 | 3.1 | 15 448 | 4 634 |
| kit:2016_LG6 | kraftringen | 90 | 3.5 | 2/10 | 1/10 | 9.0 | 1.6 | 13 292 | 3 988 |

## Median kr/yr saved per site, by tariff

| tariff | 10% movable | 20% movable |
|---|--:|--:|
| Kraftringen | 16 525 | 33 050 |
| Öresundskraft | 15 001 | 30 003 |
| E.ON (rule unconfirmed) | 13 711 | 27 421 |
| Kalmar | 8 424 | 16 848 |
| Karlshamn | 7 634 | 15 269 |
| Växjö | 4 698 | 9 397 |

## Pool per grid company (real sites + templates)

| grid company | sites | MW cut | MW flex | MSEK/yr saved | MSEK/yr fees |
|---|--:|--:|--:|--:|--:|
| kraftringen | 6 | 0.28 | 0.08 | 0.51 | 0.15 |
| oresundskraft | 4 | 0.06 | 0.01 | 0.11 | 0.03 |
| eon | 3 | 0.05 | 0.01 | 0.06 | 0.02 |

Other templates (one day, 2026-12-09, annualised):

- cold_storage, kraftringen: peak 98 to 106 kW, 53 484 kr/yr (peak part 12 686, energy 40 798).
- commercial_bakery, oresundskraft: peak 126 to 124 kW, 21 203 kr/yr (peak part 7 213, energy 13 990).

## How to read this

- Real sites: kr/yr counts only peak-related grid fees (subscription and power fee). Energy is not counted.
- The shift is a site-level reschedule. It keeps each day's energy and moves the top of the peak to other hours.
- Templates: one simulated day, optimizer against the old routine, then scaled to a year. Energy saving counts 250 weekdays, scaled by min(0.5, average 2026 daily SE4 spread / that day's spread). It is an estimate.
- Our fee is 30% of the measured annual saving. Zero saving means zero fee.
- Flex kW is the cut in SE4 stress hours 06 to 09 and 16 to 20. We value it at 400 kr/kW per winter. That is our estimate.
- MW cut adds each site's own peak cut. Sites peak at different hours, so the cut at the grid at one moment is lower.
- E.ON's measurement rule is not confirmed. For the E.ON template day we use its power fee only.
- Real open data (DE/NO), billed with Swedish 2026 tariffs; not Swedish customers.
## Problems found

- The 20% result is exactly twice the 10% result. The site-level shift cuts each day's peak by exactly the movable share, so the saving is linear by design. It is a cap, not a plan.
- The shift barely lowers load in the SE4 stress hours (median 1.5 kW). It moves load into the night and morning, so flex from real sites is small. Only a stress-aware plan would raise it.
- The cold storage template plan raises the peak from 98 to 106 kW. The optimizer lets it rise because it stays under the 170 kW subscription. Its saving is mostly energy, which is an estimate.
- Prediction catches only about 3 of 12 billing peaks the evening before on these sites. The billing numbers above assume the shift happens every day, not only on flagged days.
- The full run took about 10 minutes on a busy machine. Use `--fast` to skip the GBM model.
