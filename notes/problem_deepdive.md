# Problem deep dive (Team 4, 12 Dec 2026)

Status: DRAFT. Branch 1 and the real load-curve check are done. Branches 2–5 are being researched (`notes/research/`), and branch 6 comes last.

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

## 2–5. Pending research (merged here when ready)
- Root causes and existing solutions → `notes/research/branch_A_rootcauses_and_alternatives.md`
- Segments and system side → `notes/research/branch_B_segments_and_system.md`
- EU data APIs → `notes/research/eu_data_apis.md`

## 6. Customer voice
Comes last: hypotheses and `notes/interview_guide.md`.
