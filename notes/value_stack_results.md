# Value stack results: 5 real day-shift sites

Real open data from Norway (SINTEF), billed with Swedish 2026 tariffs. These are not Swedish customers.
Run: `.venv/bin/python scripts/value_check.py` (Kraftringen, 10% of each day's peak movable, last 12 full months).
Code: `engine/automation/value.py` (value stack) and `engine/automation/record.py` (energy record).

## How to read the labels

- **Measured**: computed from the site's own metered year.
- **Half measured**: the share of kWh is measured, the avoidable part and the price are our estimate.
- **Estimate**: our assumption, with the basis written next to it.

## Per site (kr per year, mid case, Kraftringen)

| site | peak kW | MWh/yr | closed share | power fee | subscription | cheaper hours | closed hours | heating | flex | low | mid | high | our fee |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| sintef:r1v0.23b2 | 103 | 301 | 29% | 2 444 | 13 069 | 6 026 | 17 286 | 16 947 | 489 | 42 500 | 52 871 | 65 954 | 15 861 |
| sintef:r1v0.23b3 | 214 | 500 | 26% | 5 605 | 25 690 | 10 000 | 25 656 | 28 126 | 0 | 74 058 | 89 946 | 109 345 | 26 984 |
| sintef:r1v0.415b10 | 84 | 170 | 31% | 1 681 | 7 679 | 3 397 | 10 391 | 9 554 | 120 | 24 676 | 30 911 | 38 674 | 9 273 |
| sintef:r1v0.415b13 | 51 | 147 | 33% | 1 301 | 5 930 | 2 933 | 9 755 | 8 248 | 297 | 20 961 | 26 814 | 33 986 | 8 044 |
| sintef:r1v0.415b16 | 58 | 52 | 27% | 921 | 4 495 | 1 049 | 2 806 | 2 951 | 0 | 9 949 | 11 662 | 13 789 | 3 499 |

## Median across the 5 sites (kr per year)

| line | label | median, Kraftringen | median, Öresundskraft |
|---|---|--:|--:|
| Power fee (peak_fees) | measured | 1 681 | 1 154 |
| Subscription follows the peak | measured | 7 679 | 7 419 |
| Subscription right-size (bill check) | estimate | 0 (not applicable) | 7 446 |
| Cheaper hours | estimate | 3 397 | 3 397 |
| Waste while closed | half measured | 10 391 | 10 391 |
| Heating setback and pre-heat | estimate | 9 554 | 9 554 |
| Flex | estimate | 120 | 120 |
| Energy audit and advisor | estimate | 0 | 0 |
| **Total low / mid / high** | | **24 676 / 30 911 / 38 674** | **23 889 / 37 570 / 45 333** |
| Our fee (30% of mid) | | 9 273 | 11 271 |
| Saving as share of energy spend (mid) | estimate | 9.9% | 12.6% |

Other medians: 170 MWh electricity a year, 29% of kWh used while closed (measured), 0.6 kW flex in stress hours, none of the 5 sites above 10 TJ.

## What the numbers say

- The measured part is the peak fees. The subscription is the larger piece. It falls when the billed peak falls.
- The biggest estimated lines are waste while closed and heating. Together they are larger than the peak fees on these small sites.
- About 29% of the kWh on these day-shift sites is used while they are closed. That share is measured.
- Flex is small here. The site-level shift moves load inside the day and barely changes the stress hours 06 to 09 and 16 to 20.
- None of these sites reaches 10 TJ (2.78 GWh) a year. So the audit line is zero for them. Larger plants will cross it.

## Assumptions (all lines)

- Peak fees: Kraftringen 2026 rules from `annual_billing`. The subscription is the mean of the 6 highest monthly peaks x 110 kr/kW/month. The power fee is 60 kr/kW/month in Nov to Mar.
- Subscription right-size: only for tariffs where the customer picks the subscribed kW (Öresundskraft, Karlshamn). A typical over-sized level is 1.2 x the actual max. The needed level is the max after the plan plus 5%. Low assumes the site is already right-sized. The part already in "subscription follows the peak" is not counted twice.
- Cheaper hours: 10% of the kWh moved x 0.20 kr/kWh.
- Waste while closed: closed = weekends and weekdays 22 to 05. Avoidable share 10%, 25% or 40% (low, mid, high) x 0.80 kr/kWh all-in SE4.
- Heating: district heat = 50% of electricity kWh (no heat data). Saving 10%, 12.5% or 15% x 0.90 kr/kWh. Basis: about 5% per degree of setback.
- Flex: kW cut in stress hours x 400 kr/kW per winter. The site keeps 50%.
- Audit: 100k kr per audit every 4 years = 25k kr a year. Only above 2.78 GWh a year of electricity plus heat (10 TJ). This is the proposed rule prop. 2026/27:20, not yet passed.
- Overlap: heating setback and closed-hours ventilation are partly the same action. Mid and high subtract 20% of the smaller of the two lines.
- Energy spend: electricity kWh x 0.80 + heat kWh x 0.90 + today's peak fees.
- Our fee: 30% of the mid total.
