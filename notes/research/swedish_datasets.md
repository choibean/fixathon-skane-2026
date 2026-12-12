# Swedish open datasets: real numbers for the pitch and the twin

Date: 2026-12-12. All numbers were pulled today by API unless marked "web" or "estimate". Raw files are in `data/raw/sweden/{scb,svk,smhi}/`.
Conventions: "SNI" = Swedish industry code (NACE). "Firms" = companies with at least 1 employee unless stated. Size class 10-49 = FDB classes 10-19 plus 20-49. 50-199 = FDB classes 50-99 plus 100-199.

## Summary: the 10 most useful numbers

1. Sweden has 4,472 manufacturing firms with 10-49 employees and 1,212 with 50-199 (SCB FDB, 2025, SNI 10-33). Plus 259 with 200-499.
2. Estimate for our four counties (Skåne, Kronoberg, Kalmar, Blekinge): about 919 firms with 10-49 and about 305 with 50-199. Skåne alone: about 597 and about 201. These are scaled from regional counts (see section 1, method is labelled).
3. Metal goods (SNI 25) is the biggest SME segment: 1,218 firms with 10-49 and 206 with 50-199 nationally. Then machinery (SNI 28): 412 and 178. Food (SNI 10): 620 and 119. Plastics (SNI 22): 213 and 90.
4. Manufacturing used 43.6 TWh of electricity in 2025 (SCB EN0113). Plastics and rubber used 899 GWh, metal goods 1,379 GWh, food and drink 2,330 GWh.
5. Electricity per employee (derived): plastics 54 MWh, food 49 MWh, metal goods 25 MWh, machinery and electronics 15 MWh. So a 30-person plastics shop uses about 1.6 GWh a year (estimate).
6. Skåne industry and construction used 2.87 TWh of electricity in 2024 (SCB KRE). Top municipalities: Bromölla 487 GWh, Malmö 356, Helsingborg 283, Landskrona 220, Perstorp 217, Kristianstad 169.
7. SE4 weekday demand rises about 22 percent from night to the 07:00-09:00 block (winter hourly profile index 0.87 at night, 1.07-1.09 at 07:00-09:00). 24-27 of the 100 highest winter hours each year fall at 06:00-09:00. The second block is 17:00-19:00. So our 06:00-09:00 factory peak lines up with the grid peak (eSett, 2025-2026).
8. SE4 peak demand was 4,620 MW on Mon 12 Jan 2026 at 08:00, 4,329 MW on Mon 13 Jan 2025 at 08:00. Summer average is about 1,800-2,000 MW, winter about 3,100-3,500 MW. SE4 demand falls about 74 MW per degree C on weekdays (r = -0.94, Malmö A temperature).
9. Sweden scrapped the mandatory effect tariff (effektavgift) in March 2026. Ei must repeal EIFS 2022:1 by 30 June 2026 and propose a new model by 12 April 2027. Power fees are now voluntary. Pitch line: "peak fees exist where the grid company chooses them, and the next national model comes in 2027". Do not say "mandatory from 2027".
10. mFRR up capacity in SE4 averaged 22-45 EUR/MW/h in 2026 (Oct 44.6, Nov 34.1), with volumes of 200-240 MW. FCR-D up in SE4 averaged only 3-8 EUR/MW/h in Jan-Apr 2026 (dataset stops 14 Apr 2026). This supports the "pooled flexibility later" story, but the numbers are for MW-scale bids.

## 1. SCB: firms, workplaces and employees in manufacturing

### 1a. Firms by SNI 2-digit and size, whole of Sweden
- What: Företag (FDB) efter näringsgren SNI2007 och storleksklass.
- URL: https://api.scb.se/OV0104/v1/doris/sv/ssd/NV/NV0101/FDBR07N (v2 id TAB5166). Year 2025 (updated 2025-12-02).
- How: one POST to the v1 API with SNI 10-33 and C, all size classes, year 2025.
- Files: `data/raw/sweden/scb/FDBR07N_firms_sni10-33_by_size_2025.json`, `firms_sni_by_size_2025.csv` (all 9 size classes per SNI).
- Note: a 2026 table with SNI 2025 codes exists (FDBSNI2025, 2026-12-01). We used SNI 2007 so it matches the energy tables.

| SNI | Sector | 10-49 | 50-199 | 200+ |
|---|---|---|---|---|
| C | All manufacturing | 4,472 | 1,212 | 391 |
| 10 | Food | 620 | 119 | 37 |
| 11 | Drinks | 47 | 8 | 6 |
| 16 | Wood | 315 | 84 | 20 |
| 17 | Paper | 55 | 33 | 36 |
| 18 | Printing | 106 | 22 | 3 |
| 20 | Chemicals | 113 | 52 | 22 |
| 22 | Rubber and plastics | 213 | 90 | 12 |
| 23 | Non-metal minerals | 121 | 34 | 19 |
| 24 | Basic metals | 74 | 42 | 23 |
| 25 | Metal goods | 1,218 | 206 | 29 |
| 26 | Computers, electronics | 171 | 50 | 20 |
| 27 | Electrical equipment | 149 | 61 | 17 |
| 28 | Machinery | 412 | 178 | 60 |
| 29 | Motor vehicles | 105 | 65 | 30 |
| 31 | Furniture | 176 | 30 | 9 |
| 32 | Other manufacturing | 116 | 23 | 9 |
| 33 | Repair and installation | 296 | 52 | 8 |

Small firms: 9,862 manufacturing firms have 1-4 employees, 3,327 have 5-9, and 36,359 have 0 employees (mostly sole traders).
The 50-249 band cannot be split exactly. FDB has 100-199 and 200-499. Adding about a fifth of the 200-499 class (about 50 firms) gives roughly 1,260 firms with 50-249.

### 1b. By county (regional size split)
- What: Regionala branschnyckeltal, "Antal företag", median quartile row, by county, SNI 2-digit and size class (5-19, 20-49, 50+).
- URL: https://api.scb.se/OV0104/v2beta/api/v2/tables/TAB5693 (v2 API). Year 2024.
- Files: `TAB5693_firms_by_county_sni_size_2024.json`, `firms_county_sni_size_2024.csv`.
- Limits: this table has no 10-19 split and hides small cells. The universe (Företagens ekonomi) is smaller than FDB (it excludes many 0-employee firms). So county counts are lower than FDB.

| County | All firms | 5-19 | 20-49 | 50+ |
|---|---|---|---|---|
| Skåne | 3,022 | 634 | 192 | 220 |
| Kronoberg | 684 | 155 | 54 | 67 |
| Kalmar | 716 | 145 | 36 | 29 |
| Blekinge | 326 | 44 | 12 | 17 |
| Sweden (sum of counties) | 24,641 | 4,847 | 1,340 | 1,326 |

Estimate (my method, labelled): county share of firms with 5-49 employees times the FDB national 10-49 count; county share of 50+ times the FDB national 50-199 count.

| County | Share 5-49 | Est. firms 10-49 | Share 50+ | Est. firms 50-199 |
|---|---|---|---|---|
| Skåne | 13.4% | about 597 | 16.6% | about 201 |
| Kronoberg | 3.4% | about 151 | 5.1% | about 61 |
| Kalmar | 2.9% | about 131 | 2.2% | about 27 |
| Blekinge | 0.9% | about 40 | 1.3% | about 16 |
| Four counties | | about 919 | | about 305 |

Skåne sectors with most firms of 20+ employees (reported cells only): food 66, metal goods 60, machinery 54, chemicals 32, plastics 31, repair 23.
Use: market sizing. Core target (10-49 plus 50-199 in four counties) is about 1,200 firms, about 800 of them in Skåne.

### 1c. Workplaces and employees in manufacturing by county
- TAB6329 (Företagens ekonomi, lokal verksamhetsenhet), 2024. https://api.scb.se/OV0104/v2beta/api/v2/tables/TAB6329. File `TAB6329_workplaces_fte_C_by_county_2024.json`.
- TAB3157 (Sysselsatta 15-74 år, by workplace), 2025, SNI B+C. File `TAB3157_employed_BC_by_county_2025.json`.

| Area | Manuf. workplaces 2024 | Manuf. FTE 2024 | Value added 2024 (MSEK) | Employed in B+C 2025 | Share of all employed |
|---|---|---|---|---|---|
| Sweden | 52,213 | 522,567 | 711,059 | 560,422 | 10.6% |
| Skåne | 6,294 | 55,780 | 65,315 | 59,338 | 9.0% |
| Kronoberg | 1,349 | 17,561 | 20,619 | 18,492 | 17.7% |
| Kalmar | 1,500 | 16,087 | 15,926 | 18,183 | 15.8% |
| Blekinge | 698 | 11,454 | 16,533 | 12,625 | 17.2% |

Four counties: about 108,000 manufacturing employees. Average workplace has about 9 FTE in Skåne, 13 in Kronoberg, 11 in Kalmar, 16 in Blekinge.

## 2. SCB / Energimyndigheten: industry energy use by sector

- What: Industrins energianvändning (official statistics, SCB for Energimyndigheten). Year 2025, published 2026-10-15.
- URL: https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0113 tables EN01131C (energy carriers, GWh), EN01131B (total energy), EN01131D (energy purchase cost, tkr), EN01131E (MWh per employee). Also on Energimyndigheten's PxWeb: https://pxexternal.energimyndigheten.se/api/v1/sv/Energimyndighetens_statistikdatabas/Officiell_energistatistik/Industrins_energianvandning (tree reachable, same data, not pulled).
- File: `EN0113_industry_energy_2023-2025.json` (2023-2025).
- Derived columns are mine: employees = total energy / (MWh per employee); electricity per employee = electricity / employees.

| SNI | Electricity 2025 (GWh) | Total energy (GWh) | Electricity share | Employees (derived, thousand) | Electricity per employee (MWh) | Energy purchase cost (MSEK) |
|---|---|---|---|---|---|---|
| 05-33 all | 43,559 | 148,589 | 29% | 484 | 90 | 51,226 |
| 10-12 Food, drink, tobacco | 2,330 | 4,910 | 47% | 47.2 | 49 | 4,233 |
| 13-15 Textile, clothing | 189 | 282 | 67% | 4.2 | 45 | 277 |
| 16 Wood | 1,598 | 7,846 | 20% | 22.8 | 70 | 2,719 |
| 17 Paper | 16,534 | 71,270 | 23% | 23.8 | 694 | 13,563 |
| 18 Printing | 85 | 112 | 76% | 4.5 | 19 | 127 |
| 20-21 Chemicals, pharma | 4,164 | 10,997 | 38% | 27.8 | 150 | 4,451 |
| 22 Rubber, plastics | 899 | 1,096 | 82% | 16.6 | 54 | 1,093 |
| 23 Non-metal minerals | 864 | 4,223 | 20% | 12.7 | 68 | 2,126 |
| 24 Basic metals | 6,622 | 21,418 | 31% | 25.6 | 259 | 7,907 |
| 25 Metal goods | 1,379 | 1,950 | 71% | 55.7 | 25 | 2,183 |
| 26-28 Electronics, machinery | 1,706 | 2,416 | 71% | 115.0 | 15 | 2,585 |
| 29-30 Vehicles, transport equip. | 1,845 | 2,745 | 67% | 83.2 | 22 | 2,426 |
| 31-33 Furniture, other, repair | 435 | 804 | 54% | 35.0 | 12 | 899 |

Reading:
- Our target sectors (22, 25, 26-28, 10-12, 31-33) are electricity-heavy (47-82% of their energy is electricity) but not energy-intensive per head. The big users (paper, steel, chemicals) are not our customer.
- Average purchase cost of energy is about 1.0-1.1 SEK/kWh in plastics, metal goods and machinery (cost divided by total energy; unclear whether grid fees are included, so treat as order of magnitude).
- Typical firm (estimate, mid-point employees times MWh per employee): plastics 30 employees about 1.6 GWh/yr; metal goods 30 employees about 0.75 GWh/yr; machinery 40 employees about 0.6 GWh/yr; food 30 employees about 1.5 GWh/yr.
- Electricity 2024 for the whole sector was 44,082 GWh (2025: 43,559), so use is flat to falling.
- Twin use: sector MWh per employee gives the base load scale for sector templates (plastics 54 MWh/employee/yr means about 6 kW average per employee).
- Other Ei/SCB table pulled via listing only: EN0105 UttagspSNI2007Ar and ElAnvSNI2007ArN (electricity use and number of connection points by industry and price zone SE1-SE4, 2015-2025). Not pulled. It could give electricity use per price zone and connection point counts. Next step if we need SE4-only numbers.

## 3. KRE: industrial electricity per municipality in Skåne

- What: Kommunal och regional energistatistik, final use (MWh) by municipality, consumer category and fuel. Category 921 = "industri, byggverksamhet" (industry plus construction). Fuel 16 = electricity.
- URL: https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0203/EN0203A/SlutAnvSektor. Years 2022-2024 (updated 2026-03-06).
- File: `kre_skane_industry_el_2022-2024.csv` and the raw json `EN0203A_SlutAnvSektor_skane_industry_el_2022-2024.json`.
- Totals 2024 (MWh, industry and construction electricity): Sweden 47.74 million, Skåne 2.872 million, Kronoberg 557,494, Kalmar 1,471,558, Blekinge 886,072. Skåne is 6.0% of the national figure but 9.0% of manufacturing jobs, so Skåne industry is light on electricity.
- Missing cells are confidential (one or two big plants). The 33 Skåne municipalities sum to 2.67 TWh of reported values.

Ranking, Skåne municipalities, industry and construction electricity 2024:

| # | Municipality | Electricity (MWh) | All fuels (MWh) |
|---|---|---|---|
| 1 | Bromölla | 487,095 | 2,274,012 |
| 2 | Malmö | 355,582 | 854,171 |
| 3 | Helsingborg | 283,340 | 556,595 |
| 4 | Landskrona | 219,861 | 455,498 |
| 5 | Perstorp | 216,996 | 516,950 |
| 6 | Kristianstad | 169,147 | 376,547 |
| 7 | Hässleholm | 133,675 | 219,383 |
| 8 | Bjuv | 129,386 | 242,572 |
| 9 | Eslöv | 120,234 | 535,115 |
| 10 | Klippan | 109,191 | n/a |
| 11 | Höganäs | 93,326 | 650,212 |
| 12 | Lund | 82,332 | 150,110 |
| 13 | Simrishamn | 40,619 | 58,654 |
| 14 | Åstorp | 39,616 | 73,255 |
| 15 | Trelleborg | 36,817 | 50,484 |

Caution: the top places are driven by single large plants (paper in Bromölla, chemicals in Perstorp). For SME targeting, use workplace counts, not MWh. Malmö, Helsingborg, Landskrona, Kristianstad, Hässleholm, Eslöv and Bjuv are the industrial-mix municipalities. Ranks 16-26 are the long tail with 7-25 GWh each.
Bad news for a pitch: no municipality-by-SNI table exists in KRE, so we cannot say how much of this is SMEs.

## 4. Ei: tariffs, grid companies, effect-tariff status

- No downloadable Excel or CSV of grid tariffs or grid areas was found on ei.se. The ei.se pages for statistics returned HTTP 404 or bot-shell pages for the paths tried, and web search found no direct file. Nothing was saved under `data/raw/sweden/ei/` (folder removed). This repeats the finding in `eu_data_apis.md`.
- Per-company tariffs we do have are in `notes/tariffs_and_factcheck.md` (Kalmar Energi, Öresundskraft, Kraftringen and others, read from company pages).
- Status of the effect-tariff requirement (web, official press release and Regelrådet):
  - 13 Mar 2026: the Government (Minister Ebba Busch) stopped the requirement that all grid companies introduce effect fees. Source: https://arkiv.regeringen.se/pressmeddelanden/2026/03/krav-pa-inforande-av-effektavgifter-stoppas/ and the Ei assignment https://regeringen.se/regeringsuppdrag/2026/03/uppdrag-till-energimarknadsinspektionen-att-upphava-foreskrifter-och-lamna-forslag-om-en-ny-utformning-av-effektavgifterna/
  - Ei must repeal EIFS 2022:1 by 30 June 2026. The old deadline (1 Jan 2027) no longer applies.
  - Ei must report a proposal for a new, more uniform model by 12 April 2027. Until then grid companies choose freely, and Ei supervises. Ei opened supervision of five grid companies in April 2026 (web search summary, not verified on ei.se).
  - A committee directive (dir. 2026:83, 23 July 2026) covers "framtidens elnätsavgifter". Found by search, not read.
  - Regelrådet (27 May 2026, RR 2026:115) confirms that the repeal covers all grid companies and is not a ban on power fees.
  - Some grid companies are going back: Mälarenergi Elnät returned to a price model without effect fee (press release, via TT, web).
  - I could not verify from Ei's own site that the repeal was completed on 30 June. Check ei.se författningssamling.
- Consequence for the product: demand for peak coaching rests on companies that already have power fees (large and business customers almost always do) plus the 2027 model. The pitch should say "voluntary today, new model proposed April 2027", not "mandatory".
- Grid companies serving Skåne (web search, partial): E.ON Energidistribution (Malmö region and most of rural Skåne, area concession for 82-145 kV in Malmö region), Kraftringen (Lund area), Öresundskraft Elnät (about 90,000 customers, 1,895 GWh delivered; Helsingborg, Ängelholm, Bjuv, Åstorp, and small parts of Laholm, Svalöv, Båstad, Landskrona; its 2025-2034 grid plan), Landskrona and other local utilities. Sweden has about 180 grid companies (SVT, via search). Region Skåne grid plans: https://utveckling.skane.se/siteassets/publikationer/natutvecklingsplaner-i-skane-2025-2034.pdf and the effect commission report https://utveckling.skane.se/siteassets/publikationer/skane-rustar-for-framtiden-skanes-effektkommission-net.pdf. Not read in detail. They look useful for a "grid capacity shortage in Skåne" slide.
- Energy Markets Inspectorate also publishes: grid company revenue caps (intäktsramar) and "Sveriges el- och naturgasmarknad 2024" (Ei R2025:12) https://ei.se/download/18.3f4d315019a0f5489b07296/1761916461843/Sveriges-el-och-naturgasmarknad-2024-Ei-R2025-12.pdf. Not read. Search snippet says grid fees rose about 10.6% 2024 to 2025 (source: Nils Holgersson group, web).

## 5. Svenska kraftnät and eSett: reserve prices and SE4 demand

### 5a. Open data portal (CKAN, works, no key)
- Portal: https://data.svk.se. API: `https://data.svk.se/api/3/action/package_list` and `datastore_search?resource_id=...&filters=...`. SQL endpoint is disabled. Licence CC BY 4.0 (web).
- Datasets: mfrr_capacity_market, afrr_capacity_market, fcr_capacity_market (discontinued, last SE4 hour 14 Apr 2026), fcr_capacity_market_aggregated, fcr_accepted_aggregated_offers, fcr_activated_energy, afrr_activated_balancing_energy, market_data_day_ahead_area_prices (not updating), net_cross_border_physical_flows.
- mimer.svk.se has no documented JSON API (checked, only a web UI). Use data.svk.se instead.

### 5b. mFRR capacity market, SE4 (resource 0c56e30d-8fce-4c27-afc8-621c230ae34d)
- File: `data/raw/sweden/svk/mfrr_capacity_SE4_2026.csv` (16,484 hourly rows, Jan to 12 Dec 2026). Price in EUR/MW per hour, volume in MW.
- Monthly averages, SE4:

| Month | Up price | Up volume (MW) | Down price |
|---|---|---|---|
| 2026-01 | 22.7 | 130 | 1.9 |
| 2026-03 | 25.8 | 166 | 2.5 |
| 2026-05 | 19.8 | 186 | 5.6 |
| 2026-07 | 27.9 | 218 | 3.1 |
| 2026-08 | 16.4 | 191 | 3.2 |
| 2026-09 | 27.5 | 207 | 1.8 |
| 2026-10 | 44.6 | 243 | 1.4 |
| 2026-11 | 34.1 | 229 | 1.0 |
| 2026-12 (to 12th) | 32.1 | 243 | 0.9 |

Highest hourly up price in 2026: 268.96 EUR/MW (Nov). Up prices rise as volumes grow, so the market is paying more for upward flexibility (reducing consumption).
Rough size: 1 MW of availability at 30 EUR/MW/h for a full year would be about 263,000 EUR. A single SME with 100 kW can not bid directly (minimum bid size is a rulebook item I did not verify), so the value only appears through pooling. Do not present this as a promised revenue.

### 5c. FCR (resource 72ef5ec0-d0d7-4d22-95e9-4f22b3048af4, discontinued after 14 Apr 2026)
- File: `fcr_capacity_SE4_2026_monthly_summary.json` (count, mean, max price per month and product).
- SE4 monthly mean price EUR/MW/h, Jan-Apr 2026: FCR-D up 6.9, 7.8, 4.3, 2.8. FCR-D down 1.1, 2.1, 4.8, 2.6. FCR-N 18.5, 28.3, 19.0, 14.3 (several auction rounds per hour are averaged together).
- The FCR dataset notice says "discontinued, please read description". The replacement is fcr_accepted_aggregated_offers (not pulled).

### 5d. SE4 hourly consumption (eSett open data, not Svenska kraftnät)
- Svenska kraftnät publishes no hourly consumption per price zone in open data that I could find (kraftbalans is a monthly PDF, web). eSett does.
- API: `https://api.opendata.esett.com/EXP15/Consumption?mba=10Y1001A1001A47J&start=2026-12-01T00:00:00.000Z&end=2026-12-02T00:00:00.000Z`. Date format must include `.000Z`. The area code is the ENTSO-E EIC code for SE4 (the plain "SE4" returns an empty list).
- File: `data/raw/sweden/svk/esett_SE4_consumption_hourly_MWh.csv`: 17,039 hours, 1 Jan 2025 to 11 Dec 2026, summed from 15-minute rows. Column "total" = metered plus profiled consumption (sign flipped). MWh per hour equals average MW. It covers the whole SE4 area (homes, services, industry), settled volumes, so grid losses are not included. Verify the unit once against Svenska kraftnät's monthly figures before quoting.

Monthly mean and peak, SE4 (MW):

| Month | Mean | Peak | Peak hour (local) |
|---|---|---|---|
| 2025-01 | 3,106 | 4,329 | Mon 13 Jan 08:00 |
| 2025-02 | 3,150 | 3,998 | Tue 18 Feb 07:00 |
| 2025-07 | 1,805 | 2,292 | Wed 2 Jul 12:00 |
| 2025-11 | 2,827 | 3,848 | Thu 20 Nov 17:00 |
| 2025-12 | 2,843 | 3,615 | Tue 30 Dec 17:00 |
| 2026-01 | 3,445 | 4,620 | Mon 12 Jan 08:00 |
| 2026-02 | 3,485 | 4,387 | Fri 20 Feb 07:00 |
| 2026-03 | 2,687 | 3,487 | Thu 5 Mar 07:00 |
| 2026-07 | 1,794 | 2,380 | Thu 2 Jul 17:00 |
| 2026-10 | 2,302 | 2,963 | Mon 19 Oct 08:00 |
| 2026-11 | 2,837 | 3,726 | Thu 26 Nov 08:00 |
| 2026-12 (to 11th) | 2,970 | 3,668 | Fri 11 Dec 08:00 |

Weekday hour-of-day profile, ratio to the day's mean (local time, hour starting):

| Hour | 00-04 | 05 | 06 | 07 | 08 | 09 | 10-14 | 15-16 | 17 | 18 | 19-20 | 21-23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Winter (Dec-Feb), mean 3,251 MW | 0.87-0.89 | 0.91 | 0.99 | 1.07 | 1.09 | 1.08 | 1.04-1.07 | 1.04-1.07 | 1.09 | 1.08 | 1.05-1.02 | 0.98-0.91 |
| Summer (Jun-Aug), mean 1,980 MW | 0.82-0.88 | 0.84 | 0.92 | 1.02 | 1.07 | 1.08 | 1.10-1.12 | 1.09-1.07 | 1.08 | 1.07 | 1.05-1.03 | 1.01-0.93 |

- Of the 100 highest hours in Jan, Feb, Mar, Nov, Dec: 27 (2025) and 24 (2026) fall in 06:00-08:59. The rest are spread 10:00-19:00 with a second cluster at 17:00-18:00 (11 and 10 hours at 17:00).
- Honest reading: the 06-09 ramp is real and is a grid peak, but it is not the only one. Daytime and the 17-18 block are almost as high. A factory that moves its start from 06:00 to 05:00 helps the grid and loses nothing. A factory that moves load to 17:00-18:00 does not help.
- The factory's own billing peak depends on its grid company's measure (for example Kalmar Energi: three highest hours, 06-20, per month). That is independent of the SE4 peak.
- Twin use: use the winter weekday profile as the grid-stress curve in the simulation. Combined with price data (already in `data/raw/prices`), this gives a "grid stress hours" flag for the 06-09 block.

## 6. Fixathon dataset catalogue and source register

Files: `data/raw/fixathon/dataset_catalogue.csv` (47 datasets) and `data_source_register.xlsx` (9 sheets, 37 sources). Parsed today.
Swedish or Nordic energy and industry items found:

| ID | What | Useful for us? |
|---|---|---|
| DS-SMHI-SHYPE-FLOW, DS-SMHI-SHYPE-STATS | SMHI S-HYPE modelled river discharge per catchment, 1991-2025 | No. Hydropower challenge (C1). Not for load shifting. |
| DS-E-HYPE | SMHI Europe-HYPE, order form, quote needed | No. |
| DS-REBASE-PRICE / LOAD / LOAD-FORECAST / GENERATION / FLOWS | Rebase Grid API over ENTSO-E, covers SE zones (example FI-SE3 flows). Needs provider=entsoe parameter. | Yes, already used for SE4 prices. Load and load forecast for SE4 are worth testing as a cross-check of eSett. Not tested today. |
| DS-OPSD-TIME-SERIES | Open Power System Data, country and zone series | Low. Historic only. |
| DS-EMBER-MONTHLY | Ember monthly electricity data incl. Sweden | Low. Context. |
| DS-UCI-STEEL, DS-INDUSTRIAL-ASSETS | Steel plant (Korea) and asset-level load of one Irish factory | Yes for the twin (not Swedish). DS-INDUSTRIAL-ASSETS is the closest to a per-machine SME profile. |
| DS-JRC-HYDRO, DS-JRC-PPDB, DS-GDW, DS-EXIOBASE3 | Hydro, power plants, dams, input-output tables | No. |

Result: the register contains no Swedish industry statistics or Swedish grid tariff data. All Swedish energy-and-industry numbers in this note come from sources outside the register.

## 7. Other Swedish sources

### 7a. SMHI temperature and effect on peaks
- Station Malmö A (52350), daily mean air temperature. API: https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/2/station/52350/period/corrected-archive/data.csv and `.../latest-months/data.csv`.
- File: `data/raw/sweden/smhi/malmo_A_daily_mean_temp_2018-2026.csv` (3,254 days, to 11 Dec 2026).
- Regression on 507 weekdays from 2025-01 to 2026-12 (SE4 demand vs Malmö temperature):
  - Daily mean demand: -73.5 MW per degree C, r = -0.94. Intercept 3,270 MW at 0 C.
  - 06:00-09:00 mean: -83.3 MW per degree C, r = -0.94.
  - Weekday mean demand by temperature band: below -5 C 4,029 MW (2 days); -5 to 0 C 3,555; 0 to 5 C 3,106; 5 to 10 C 2,637; 10 to 15 C 2,252; above 15 C 2,008.
- Winter 2026 was colder than 2025: Jan mean -0.8 C in 2026 vs 2.7 C in 2025; Feb -0.7 vs 1.5. The coldest days were -6.5 C (11 Jan 2026) and -6.0 C (15 Feb 2026). The 2026 SE4 peak (4,620 MW) came on 12 Jan, the day after the coldest day.
- Heating degree days (base 17 C, Malmö A), July to June seasons: 2018/19 2,632; 2019/20 2,545; 2020/21 2,819; 2021/22 2,701; 2022/23 2,668; 2023/24 2,691; 2024/25 2,597; 2025/26 2,814. The 2026/27 season stands at 779 on 11 Dec, partial.
- Use: temperature is the strongest predictor for the grid-level peak and the forecast model should have it as an input (a cold Monday morning is the highest-risk slot). For a single factory, temperature will matter through space heating and ventilation only.
- Already in the project: `data/raw/openmeteo_weather` (forecast and archive). SMHI adds a long observed history for Skåne.

### 7b. Energimyndigheten statistics database (PxWeb)
- API root: https://pxexternal.energimyndigheten.se/api/v1/sv/Energimyndighetens_statistikdatabas/Officiell_energistatistik (works, lists folders). Folders include Industrins_energianvandning, Bostader_och_lokaler, Vindkraftsstatistik, Natanslutna_solcellsanlaggningar, Arlig_energibalans.
- Industry numbers are the same as SCB EN0113 (SCB produces them), so we used SCB. Not pulled separately.

### 7c. Not reachable or not useful today
- Bolagsverket open data (https://data.bolagsverket.se): no connection (curl exit 000). Firm counts come from SCB instead.
- Tillväxtverket: site not reachable by the address tried (curl exit 000). Not pursued.
- Ei grid tariff data: see section 4.

## Gaps

- Regional split of firms by 10-19 employees is not in SCB open tables. The 919 and 305 county counts are estimates from shares.
- No data on electricity use per firm size or per SNI inside Skåne. KRE has only sector level (industry and construction together).
- SE4 demand includes households. A pure industry load curve per price zone is not public. Ei-based tables EN0105 (ElAnvSNI2007ArN) give only annual totals per zone.
- Ei tariff and grid-area data: no machine-readable source found. Per-company tariffs must be read from company pages. Whether the repeal of EIFS 2022:1 was done on time is unconfirmed.
- Reserve markets: minimum bid sizes, prequalification and aggregator rules for small loads are not in the data. mFRR energy activation prices (Mimer) are not pulled.
- Svenska kraftnät's own capacity-shortage statements for SE4 (kraftbalans) were not found as data. Only eSett consumption was used.
- The eSett unit (MWh per 15 min, sign flipped) should be sanity checked against another source before it appears in the pitch.
- The derived employees and per-employee numbers in section 2 are my arithmetic on SCB tables, not published SCB figures.
