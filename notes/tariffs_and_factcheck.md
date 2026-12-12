# Grid tariffs for small manufacturers (Skåne/Småland) and Orrefors fact-check

Researched 12 Dec 2026. All prices are SEK excl. VAT unless stated. "Peak" = the grid company's billed power measure. Items marked UNCONFIRMED could not be read from the company's own page.

## Short version

- Only two of the companies charge a real over-withdrawal penalty on subscribed power: Öresundskraft (double subscription fee) and Karlshamn (+50% on the power fee). Kraftringen's 110 SEK/kW fixed fee is the same type of structure (subscribed power), but we did not re-check its overuttag rule.
- Kalmar Energi and Växjö Energi bill only on the measured monthly peak. No subscribed power, so no overuttag on active power (Växjö and E.ON only charge for excess reactive power).
- E.ON (the likely grid owner around Älghult/Alstermo) blocks automated access (HTTP 403). Numbers below come from an archive.org copy of E.ON's own price page (snapshot 16 Nov 2026). Table labels were stripped, so which block is "2026" is partly inferred.

## Kalmar Energi Elnät (Kalmar)

Source: https://kalmarenergi.se/foretag/el/elnat/effekttariff-n4/ and .../effekttariff-n3/ (read 12 Dec 2026). Prices shown for 1 Jan 2026 and 1 Jan 2027.

| Item | N4 low voltage 2026 | N4 2027 | N3 high voltage 2026 | N3 2027 |
|---|---|---|---|---|
| Fixed fee (SEK/year) | 16 361 | 24 542 | 36 519 | 39 075 |
| Power fee (SEK/kW and month) | 76.5 | 76.5 | 56.0 | 59.9 |
| Reactive power (SEK/kVAr/year) | 207 | 207 | 165 | 165 |
| Transfer fee | 2027: 2.79 öre/kWh + 7.47% of spot | | 2027: 0.46 öre/kWh + 7.24% of spot | |

- Peak measurement: average of the 3 highest hourly values on different weekdays, 06:00-20:00, every month of the year (not only winter).
- Over-withdrawal: none. There is no subscribed power. Reactive power above 50% of peak active power is charged.
- Note: the 2026 N4 fixed fee is about 50% lower than 2027. A planned power fee for 16-63 A fuse customers was paused (page text, 12 Dec 2026).

## Öresundskraft Elnät (Helsingborg, Ängelholm, Bjuv, Åstorp, Svalöv)

Source: https://www.oresundskraft.se/foretag/elnat/elnatsavgifter/effektabonnemang-lokalnat/ (and .../effektabonnemang-regionnat/). Effektabonnemang is for fuses above 250 A. Fuse subscription (up to 250 A) is on a separate page, not read.

| Item | Low voltage N4 (0.4 kV) 2026-01-01 | N4 from 2027-01-01 |
|---|---|---|
| Fixed fee (SEK/year) | 7 600 | 7 600 |
| Subscription fee (SEK/kW and year, on subscribed kW) | 963 | 801 |
| Winter-weekday add-on (SEK/kW and year) | 270 | 333 |
| Power fee | 202 SEK/kW and year, split as 1/5 per month Jan-Mar, Nov-Dec | 53 SEK/kW and month, same 5 months |
| Transfer (öre/kWh) | 4.2 + 5.0% of hourly price | 3.0 + 7.2% of hourly price |
| Reactive over-draw | 125 SEK/kVAr/year | 125 SEK/kVAr/year |

- Peak measurement: highest 1-hour mean per month, Jan-Mar and Nov-Dec. Subscribed kW must be at least the highest 1-hour power during the year (and, for the add-on, the highest winter weekday hour, Mon-Fri 06-22, Jan/Feb/Mar/Nov/Dec). Subscription changes only at year-end, with one month notice.
- **Over-withdrawal: DOUBLE.** Page text: "För överuttag erläggs dubbel abonnemangsavgift enligt ovan." (same wording for the winter add-on).
- Caveat: the page lists 4 tariff columns (N1, T2, N3, N4) but only 3 values for the power fee and 1 for the add-on, so the exact column for those two lines is unclear in the text. Check the live page before quoting them as N4-specific. Subscription 963 and 801 for N4 are clearly the fourth value in their rows.

## Karlshamn Energi (Karlshamn Elnät AB)

Source: https://www.karlshamnenergi.se/el/elnat/priser/ (read 12 Dec 2026, "gäller fr.o.m. 2026-01-01", SEK/year excl. VAT).

| Item | Low voltage 0.4 kV | High voltage 10 kV |
|---|---|---|
| Fixed fee (SEK/year) | 14 800 | 23 650 |
| Subscription fee (SEK/kW and year) | 190 | 172 |
| Power fee (SEK/kW and year) | 594 | 539 |
| Transfer, winter weekday 06-22 (öre/kWh) | 10.8 | 8.0 |
| Transfer, other time (öre/kWh) | 6.2 | 4.6 |
| Reactive power (SEK/kVA) | 200 | 150 |
| Variable loss part | 8.9% of spot (y = x*0.089) | 6.5% of spot |

- Peak measurement: power fee is on the average of the 2 highest monthly values on winter weekdays (Mon-Fri 06-22, Jan-Mar and Nov-Dec). Subscribed power must be at least the highest hourly power during the year.
- **Over-withdrawal:** "Om effektmedelvärdet överstiger abonnerad effekt debiteras överuttaget med ett tillägg på effektavgiften med 50%." So exceeding subscribed power adds +50% on the power fee (not a doubling).

## Växjö Energi Elnät (Växjö)

Source: https://www.veab.se/foretag/elnat/natavgift/ (prices valid from 1 Aug 2026, page produced 2026-12-01). Press release on the winter-only model: https://www.veab.se/om-oss/press/pressmeddelanden/2026/vaxjo-energi-forandrar-elnatsavgiften---ingen-effektavgift-pa-sommaren/ (title seen in search; body not read). There is a separate 2027 price PDF linked on the page, not opened.

| Fuse size | Fixed fee (SEK/month) | Power fee winter (SEK/kW and month) | Power fee summer |
|---|---|---|---|
| 80-200 A | 1 887 to 4 600 | 100 | 0 |
| 250-320 A | 5 981 | 100 | 0 |
| 400-630 A | 10 462 | 100 | 0 |
| 750-945 A | 15 418 | 100 | 0 |
| 1000 A and above | 23 686 | 100 | 0 |
| Medium voltage to 1 499 kW | 29 011 | 61 | 0 |

- Transfer: 18.48 öre/kWh (low voltage), 13.7 öre/kWh (medium voltage). Smaller fuses (16-63 A) pay 72 SEK/kW and month in winter.
- Peak measurement: winter only, Nov-Mar, weekdays 07-20; average of the 3 highest peaks of the month (from the page and press release title; exact averaging wording taken from search summary of the press release, UNCONFIRMED against the full text).
- Over-withdrawal: none on active power (no subscribed power). Only reactive power: free up to 50% of peak kW Oct-Mar, above that 30 SEK/kVAr and month (low voltage) / 20 (medium voltage).
- Not found: whether the 100 SEK/kW also applies to the "uttag" at exactly 07-20 on only weekdays without holidays.

## E.ON Energidistribution (Syd; also the likely owner around Älghult / Alstermo)

Source: https://www.eon.se/foeretag/elnaet/elnaetsavgiften/prislista via archive copy http://web.archive.org/web/20261116084933/https://www.eon.se/foeretag/elnaet/elnaetsavgiften/prislista (E.ON itself returns 403 to scripts). Page text says the prices apply to Skåne, Blekinge, Halland, Småland, Östra Götaland and Örebro. "Effekt, lokalnät" tariff, SE4 (Skåne/Småland) columns.

| Item | 0.4 kV (E4N04L) block A | 0.4 kV block B | 10-20 kV block A | 10-20 kV block B |
|---|---|---|---|---|
| Subscription fee (SEK/month) | 712 | 721 | 2 861 | 3 374 |
| Power fee (SEK/kW) | 123.70 flat all months | 120.80 | 88.50-100.90, varies by month | 92.00 |
| Reactive over-draw | 50% free, then 30 SEK/kVAr and month | same | 50% free, then 20 | same |
| Energy fee (öre/kWh) | 6.40 + 12.1% of spot | 13.48 + 5.1% of spot | 4.88 + 9.4% of spot | 8.84 + 5.1% of spot |

(A third table with subscription 709 / 2 690 and the same 120.80 / 92.00 also exists. The page text lost the date labels, so I cannot say with certainty which block is 2026 and which is 2027. By comparison with the fuse tables on the same page, block B (and the third table) look like 2026 and block A like the newer version from 1 Jan 2027 with monthly-varying kW prices. Verify on eon.se in a browser before quoting.)

- Peak measurement: UNCONFIRMED. The page footnote defining the power fee was not in the archived text. Do not state "hourly" or "15-min" for E.ON without checking.
- Over-withdrawal: none seen for active power. Only reactive power over 50%.
- E.ON also paused its planned power fee for 16-63 A fuse customers (from sources in search results, not read in full).
- Uppvidinge (Älghult/Alstermo): no source names the grid owner for those two towns. Evidence points to E.ON Energidistribution: grid development plans for Karskruv Nät in Uppvidinge name E.ON Energidistribution as the local-grid company in the area (https://www.ox2.com/files/Sweden_documents/Natbolag/Slutlig_Natutvecklingsplan_Karskruv_Nat.pdf). Small private grids exist there too (Karskruv Nät AB). Confirm via Ei's concession map or the factory's own invoice.

## Ellevio

Not researched in detail. From general knowledge, not verified here: Ellevio's networks are in Stockholm/Mälardalen/central Sweden, not in Skåne or Småland. Probably not relevant.

## What this means for our simulation

1. Biggest peak penalty per kW and year at 400 V (rough, 2026 numbers, ignoring transfer fees): Kraftringen about 1 620 (110 x 12 fixed on subscribed power + 60 x 5 winter months); Öresundskraft about 1 165 plus 270 winter add-on (if that applies to N4), so up to ~1 435; Kalmar 918 (76.5 x 12, all months); Karlshamn 784 (190 + 594); Växjö 500 (100 x 5 winter months); E.ON about 1 450 if 120.80 is charged per kW and month for 12 months (UNCONFIRMED unit).
2. Subscribed-power tariffs (Kraftringen, Öresundskraft, Karlshamn) punish one single high hour for a whole year, because subscribed kW is set from the highest hour (Öresundskraft) or averages the 6 highest monthly peaks (Kraftringen). One bad hour can raise the year's bill. Overuttag makes it worse: double fixed fee at Öresundskraft, +50% on the power fee at Karlshamn.
3. Pure measured-peak tariffs (Kalmar, Växjö, E.ON) reset every month, so a peak cost only hits that month. For these, shaving the 3 highest weekday hours in each billing month is what matters, and Växjö's peak only counts Nov-Mar 07-20.
4. Simulate subscribed-power tariffs as: yearly kW = max(or average of 6 highest monthly) hourly demand; penalty if hourly demand > subscribed kW (x2 at Öresundskraft; +50% of power fee at Karlshamn).
5. Everyone uses hourly values in the sources read. Nobody states 15-minute peaks, although spot-based fees use quarter-hour prices (Öresundskraft, Kalmar, E.ON).
6. The government dropped the mandatory power-tariff requirement; Kalmar, Växjö and E.ON all say they are waiting for Ei's new model in April 2027. Prices for 2027 are already published at Kalmar, Öresundskraft, E.ON, so model both years if the jury asks.

## Fact-check: "Orrefors and Kosta Boda let about 50 people go around October 2026"

Verdict: partly right, but the dates and numbers need correcting. Not in October, no separate Orrefors site notice found, and no source ties it to electricity prices.

Confirmed:
- 22 Sep 2026: Kosta glasbruk notice (varsel) reported for 55 positions, per Smålandsposten. Glassblowers in the hot shop and grinding shop, plus office staff. Owner Orrefors Kosta Boda (owned by New Wave Group) had not commented yet. Sources: https://www.svt.se/nyheter/lokalt/smaland/stort-varsel-pa-kosta-glasbruk (published 22 Sep 2026) and https://efn.se/new-wave-agda-kosta-varslar (22 Sep 2026) and https://www.placera.se/nyheter/new-wave-agda-glasbruket-varslar-55-tjanster-2026-09-22 (Finwire, 22 Sep 2026). Placera says profitability has been a challenge and parts of production were moved abroad earlier.
- 25 Nov 2026: negotiations ended; 38 people leave (SVT: notice covered 15 office staff and 40 workers at head office and the Kosta glassworks; 163 employees before the cuts including extra staff). 30 of them are IF Metall members. CEO Isabella Jansson: changes are needed "för att stärka lönsamheten". Sources: https://www.svt.se/nyheter/lokalt/smaland/orrefors-kosta-boda-avslutar-forhandlingarna-38-far-lamna-bolaget (25 Nov 2026), https://da.se/2026/11/slaget-mot-glasbruket-38-blir-av-med-jobbet (25 Nov 2026), Smålandsposten "Därför varslar Orrefors Kosta Boda" https://www.smp.se/lessebo/darfor-varslar-orrefors-kosta-boda/ (paywalled, only the lead paragraph was readable).

Not confirmed / wrong:
- "October 2026": no October event found. The notice was in September and the outcome in November.
- "About 50": the notice was 55; the final result was 38.
- "Orrefors": the notice concerns Kosta glasbruk and the Orrefors Kosta Boda head office. No separate notice for the Orrefors site found. Glass production in Orrefors itself was closed years ago.
- Electricity prices as the cause: not found. The company and the press say weak profitability. We found nothing naming power prices for 2026. A search for "elpriser" only turned up spring 2026 reports of low prices (not opened).

Traps to avoid (old stories that look like 2026 in search results):
- "130 anställda förlorar jobbet", Orrefors glasbruk closing, 212 MSEK: that is 2 Oct 2012 (Realtid page says "Publicerad 02 okt. 2012").
- "Orrefors Kosta Boda i djup kris": 19 Dec 2008.
- "Glasbruket i Målerås fick elräkning på 500 000": SVT, 26 Sep 2022 (energy crisis). Not 2026. A SVT sidebar headline "Glasbruk skickar hem personal - på grund av höga elpriser" appears on SVT pages in Dec 2026 but we did not find or date that article. Treat as unverified.
- Other glassworks (Målerås, New Wave Group group-level, other Småland): no 2026 layoff or electricity-driven notice found in a single search each. Absence of evidence only.
