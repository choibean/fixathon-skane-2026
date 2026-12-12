# Nordic sources of real industrial / SME electricity load data

Researched 2026-12-12. API calls were run live on that date. "Verified" means I fetched data from the endpoint myself. Anything else is marked unverified.

Summary of what exists:
- **No Nordic open source publishes single-site factory load curves.** Every TSO/datahub open dataset is aggregated and anonymised (GDPR).
- **The best open aggregates are:** Denmark hourly by DK36 industry code (manufacturing split into ~10 sub-branches), Finland hourly "Industry (NACE B+C)", and Norway hourly "secondary" sector per price area.
- **Sweden has nothing equivalent yet.** The national datahub was never launched.

## Q1. Denmark: Energinet Energi Data Service datasets by industry branch

### Takeaway
The dataset names in the brief (`ConsumptionDE35Hour`, `ConsumptionIndustry`, `PrivIndustryConsumptionHour`) do not exist; the API returns "dataset not found" for each. The correct dataset is **`ConsumptionDK3619IndustryHour`**. It gives hourly national consumption per DK36/DK19 industry code from 2021-01-01 to now, with manufacturing (DK19 "C", Industri) broken into DK36 sub-branches. It is aggregated and anonymised, never single-site. Relevance 4/5: it is the most granular open, legal "manufacturing load shape" in the Nordics.

### Cited Findings
- **Live catalogue check.** The catalogue at `https://api.energidataservice.dk/meta/dataset` lists these consumption datasets: `ConsumptionDK3619IndustryHour`, `ConsumptionConsumerCategoryHour`, `ConsumptionConsumerCategoryMonth`, `ConsumptionDK10IndustryYear`, `ConsumptionGridAreaHour`, `PrivateConsumptionHeatingHour/Month/NationalHour`, `ConsumptionCoverage*`, `DatahubMeasuringPointStatisticsMunicipality`, `ProductionConsumptionSettlement` — [EDS meta API](https://api.energidataservice.dk/meta/dataset) (verified live)
- **`ConsumptionDK3619IndustryHour` (verified live):** "Consumption per DK36/DK19 Industry Code per Hour". Covers customers with a CVR (company) number only. Resolution is 1 hour (PT1H), updated daily with a 9–15 day delay. Data runs from 2021-01-01T00:00 to 2026-12-02T23:00 (dataTo on 2026-12-12). It is national, with no region or municipality split. Columns: `TimeUTC, TimeDK, DK36Code, DK36Title, DK19Code, DK19Title, Consumption_MWh` — [meta](https://api.energidataservice.dk/meta/dataset/ConsumptionDK3619IndustryHour), [sample](https://api.energidataservice.dk/dataset/ConsumptionDK3619IndustryHour?limit=5)
  - Sample rows (2026-12-02 23:00 DK): A Landbrug 191.97 MWh; B_E Råstofindvinding & Vandforsyning 96.52 MWh; **CA Føde-, drikke- og tobaksvareindustri (DK19 C "Industri") 253.07 MWh**; CC Træ- og papirindustri… — same sample
  - Manufacturing is **DK19 code `C` ("Industri")**. Sub-codes I verified live (Sep–Nov 2025):
    - CA Føde-/drikke-/tobak
    - CC Træ/papir/trykkerier
    - CE_CF_CD Kemi/raffinaderier/medicinal (merged)
    - CG Plast/glas/beton
    - **CH Metalindustri**
    - CI Elektronik
    - CJ Elektrisk udstyr
    - **CK Maskinindustri**
    - CL Transportmidler
    - CM_CB Tekstil/læder + møbler/anden (merged)
    - Nomenclature reference — [DST nomenclature](https://www.dst.dk/da/Statistik/dokumentation/nomenklaturer/db)
  - **Anonymisation:** a series is suppressed or merged when fewer than 20 customers fall in a cell, or when one customer exceeds 60% of it for 3 hours running. In that case DK36 codes are merged or aggregated upward. "Data may be omitted due to anonymization." — [meta comment](https://api.energidataservice.dk/meta/dataset/ConsumptionDK3619IndustryHour)
  - Caution: the dataset was migrated to DataHub 3.0 on 10 November and has been updating again since — same
  - Energinet's catalogue says hourly consumption per DK36 code "presents challenges in relation to the GDPR", which explains the aggregation — [Energinet data catalog](https://en.energinet.dk/energy-data/data-catalog)
- **`ConsumptionConsumerCategoryHour` (verified live):** hourly consumption per region (5 Danish regions) with categories Erhverv (business), Offentlig (public) and Privat. Same anonymisation rules. Runs 2021-01-01 to now. Example: Region Hovedstaden, Erhverv, 2026-12-02 23:00 = 584,262 kWh. It does not split manufacturing out — [meta](https://api.energidataservice.dk/meta/dataset/ConsumptionConsumerCategoryHour)
- **`ConsumptionDK10IndustryYear` (verified live):** yearly only. Per region (despite the description saying municipality code) and DK10 code. DK10 code 2 = "Industri, råstofindvinding og forsyningsvirksomhed". Region Hovedstaden 2025 = 1,760 GWh — [sample](https://api.energidataservice.dk/dataset/ConsumptionDK10IndustryYear?limit=5)
- **How to download:** `GET https://api.energidataservice.dk/dataset/ConsumptionDK3619IndustryHour?start=2025-09-01T00:00&end=2025-12-01T00:00&filter={"DK19Code":["C"]}&limit=0`. No key is needed. **Rate limit:** I got HTTP 429 "Try again in 288 seconds" after about 10 rapid calls, so cache locally — verified live
- **Licence:** Energi Data Service data is published by Energinet under its open-data terms, generally cited as CC BY 4.0. **Unverified:** I did not open the licence page this session.

### Inferences
- `ConsumptionDK3619IndustryHour` filtered to DK19 = C gives a real, measured hourly shape for Danish manufacturing (thousands of CVR customers). It is a legitimate "typical manufacturing day" curve that can be scaled to a Skåne SME's annual kWh. DK2 (Zealand) borders SE4, with similar climate and work patterns. Aggregation smooths away the coincident machine-start spikes that drive an individual SME's monthly kW peak, so it **understates** site-level peakiness.
- Hourly only (no 15-min), so it cannot show sub-hour peaks. Swedish DSO effektavgift is mostly billed on hourly peaks (Kraftringen/Öresundskraft), so hourly is adequate for billing.

### Gaps
- Licence wording not confirmed on the EDS terms page.
- No municipality/region × industry × hour dataset exists. I found no 15-min industry dataset, though the DK datahub moved to 15-min settlement in 2025 (not verified here).

## Q2. Finland: Fingrid Datahub open data

### Takeaway
Fingrid publishes Datahub-derived **hourly** consumption aggregates under CC BY 4.0 from 2023-08-01. Dataset 360 includes user group **BE07 "Industry (NACE B and C)"**, with the count of metering points. These are national aggregates, not single sites. The API needs a free API key. Relevance 3/5.

### Cited Findings
- **Dataset 360**, "Electricity consumption by user group in Finnish distribution networks": hourly (PT1H) kWh plus a Count of accounting points. Starts 1.8.2023 and is submitted daily, about 4 days behind. Estimates are corrected within about 11 days. Licence CC BY 4.0. User groups BE01–BE14 include **BE07 Industry (NACE B and C)**, BE08 Infrastructure/energy & water (D, E), BE10 Services, and BE06 Agriculture — [Fingrid dataset 360](https://data.fingrid.fi/en/datasets/360)
- **Dataset 358**, consumption by customer type: AB01 Company / AB02 Consumer, hourly, from 1.8.2023, CC BY 4.0. Small-scale production is netted out — [Fingrid dataset 358](https://data.fingrid.fi/en/datasets/358)
- **Dataset 361** is consumption grouped by estimated yearly consumption range. This could isolate SME-size sites (e.g. 100 MWh – 2 GWh/yr) if the bands fit. **I did not check the bands** — [Fingrid dataset 361](https://data.fingrid.fi/en/datasets/361)
- "All data is aggregated… individual-level data, such as figures from a single accounting point… is not available" — [Fingrid news 2024](https://www.fingrid.fi/en/news/news/2024/fingrids-open-data-service-now-provides-data-on-electricity-consumption-and-small-scale-electricity-production-from-accounting-points-in-finland)
- **API:** `https://data.fingrid.fi/api/datasets/360/data?...` returned **HTTP 401 without a key** (verified live). A free key comes from registering at [developer-data.fingrid.fi](https://developer-data.fingrid.fi/apis).
- Statistics Finland: I did not research it (out of budget).

### Inferences
- BE07 mixes mining (B) with manufacturing (C), and Finnish heavy industry (pulp/paper, steel) dominates it. Expect a flat, baseload-dominated curve that is less representative of a Skåne machine shop than the Danish sub-branches.
- Dataset 361 (by yearly-consumption band) may be the only Nordic open series that approximates "SMEs" by size. Worth checking.

### Gaps
- I did not pull BE07 data (no key), so no Finnish profile shape was computed.
- Dataset 361 band definitions not checked.

## Q3. Norway: Elhub open data

### Takeaway
Elhub's open **Energy Data API** (no auth) provides `CONSUMPTION_PER_GROUP_MBA_HOUR`: **hourly** consumption per price area (NO1–NO5) for groups `household`, `cabin`, `primary`, `secondary`, `tertiary`, with the metering-point count. "Secondary" is the industry sector. There is no NACE sub-branch and no single site. Relevance 3/5.

### Cited Findings
- **Live call (verified):** `GET https://api.elhub.no/energy-data/v0/price-areas?dataset=CONSUMPTION_PER_GROUP_MBA_HOUR&startDate=2025-10-01T00:00:00%2B02:00&endDate=2025-10-02T00:00:00%2B02:00`. It returns per-area records with `startTime, endTime, priceArea, consumptionGroup, quantityKwh, meteringPointCount, lastUpdatedTime`. Groups returned: cabin, household, primary, secondary, tertiary. The "*" (all-areas) entry was empty; per-area entries NO1–NO5 were populated — [Elhub API](https://api.elhub.no)
- Secondary-group metering points in Oct 2025: NO1 15,439; NO2 12,710; NO3 9,396; NO4 6,200; NO5 5,096 (from the same live response).
- Related open datasets "Forbruk per nettområde, gruppe og time" (`CONSUMPTION_PER_GROUP_MGA_HOUR`) and "Forbruk per kommune, gruppe og time" have been published since April 2024. Elhub notes that data is "live" and can be corrected up to 3 years back — [Elhub åpne datasett](https://elhub.no/?p=25560)
- Protected APIs (metering values per metering point) require Maskinporten and a legal basis, so they are not usable for a hackathon — [apis.io Elhub listing](https://apis.io/providers/elhub/), [Elhub: Tilgang til data](https://elhub.no/?p=28818)
- **Licence: unverified.** A third-party aggregator states CC BY 4.0 for the Energy Data API ([apis.io](https://apis.io/providers/elhub/index.md)). I did not find Elhub's own licence statement, and it may be NLOD.
- SSB publishes consumption by price area and consumer group, but **monthly** only — [SSB elektrisitet](https://www.ssb.no/en/energi-og-industri/statistikker/elektrisitet)

### Inferences
- **My own computation from the live data:** I averaged Oct 2025 weekday hours for the `secondary` group (kWh/h ÷ 1000 = MWh/h).
  - **NO1** (Oslo area, many small and medium firms): ramps from ~600 MWh/h at night to **peak at 08:00 (769)**, holds a plateau of 755–766 from 09:00 to 13:00, then declines from 14:00 (734) to 17:00 (664). Peak/night-min = 1.30.
  - **NO2–NO5**: almost flat (peak/min 1.03–1.06), because 24/7 smelters and process industry dominate.
  - So where light manufacturing is the bulk of the load (NO1), the aggregate peak is the **morning ramp at 07–09 plus the morning plateau**, not the afternoon.

### Gaps
- The exact definition of "secondary" (likely NACE B–F, i.e. including construction and utilities) was not confirmed in Elhub docs.
- Licence not confirmed from a primary source.

## Q4. Sweden: open sources and measured SME curves

### Takeaway
Sweden has **no open hourly consumption-by-industry dataset**. The national datahub (elmarknadshubb) was never launched. It has been replaced by a new Ei/Svk assignment for a "centralt datahanteringsverktyg", which was in proposal/remiss stage in October 2026. SCB is piloting smart-meter-based statistics with a single DSO (Ljusdal Energi), and that data is not public. No public Swedish SME factory load curves were found. Swedish relevance 1–2/5 for data; the best route to real Skåne curves remains customer data via Kraftringen/Öresundskraft "Mina sidor" exports, with consent.

### Cited Findings
- The government commissioned Ei and Svenska kraftnät (Sept 2025) to propose a central data-management tool for the electricity market — [Regeringen uppdrag 2025](https://www.regeringen.se/regeringsuppdrag/2025/09/uppdrag-till-energimarknadsinspektionen-och-svenska-kraftnat-att-ta-fram-forslag-till-ett-centralt-datahanteringsverktyg-for-elmarknaden/). Their report "Förslag om ett centralt datahanteringsverktyg för elmarknaden" went to remiss in October 2026 — [Regeringen remiss 2026](https://www.regeringen.se/remisser/2026/10/remiss-av-energimarknadsinspektionens-och-affarsverket-svenska-kraftnats-rapport-forslag-om-ett-centralt-datahanteringsverktyg-for-elmarknaden/)
- **SCB + Energimyndigheten case study "Statistik från ett framtida elregister" (SCB2025/225):**
  - It used smart-meter data from DSO Ljusdal Energi (~7,000 metering points, mostly households and services, a few larger industrial customers) at 15-min resolution, covering February to June 2026.
  - Enterprise data can be linked to the Business Register by org.nr to get NACE codes. Smart-meter data "are expected to replace… survey-based data collection" by usage type.
  - This is a pilot, not a public dataset — [SCB paper "Smart meter data into Swedish official statistics"](https://www.dst.dk/ext/2257216640570/0/direktion/1-5-Smart-meter-data-into-Swedish-official-statistics-(pdf)--pdf)
- **SCB "Energy use in small businesses in manufacturing industry" (EN0121):** this is annual energy-use statistics, not load curves — [SCB EN0121](https://www.scb.se/EN0121-en?menu=open)
- **Svenska kraftnät:** data.svk.se (CC BY 4.0, attribution "Svenska kraftnät (data.svk.se)") is gradually replacing Mimer. It has consumption per bidding area but no industry breakdown. The day-ahead price dataset there notes it is "not updated as of 1 July 2026" — [data.svk.se about](https://data.svk.se/about), [SVK day-ahead dataset](https://data.svk.se/dataset/market_data_day_ahead_area_prices). I found no industry-split dataset (searched, not exhaustively browsed).
- **Energiforsk 2026:1197** simulates different effektavgift designs on **quarter-hour metering data from a local grid with ~20,000 metering points**. The data itself is not published — [Energiforsk 2026:1197](https://energiforsk.se/media/ekidwqbp/2026-1197-konkurrensen-om-efterfra-geflexibilitet-delrapport-simuleringsstudie-olika-effektavgifter.pdf). Energiforsk 2026:1152 gives recommendations on effektavgifter — [Energiforsk 2026:1152](https://energiforsk.se/media/k4snz5mz/2026-1152-rekommendationer-till-elna-tsfo-retag-och-myndigheter-om-effektavgifter.pdf)
- **DAZOQ AB (Linköping):** sells real-time machine-level energy metering (current transformers) to manufacturing industry. It posted a student project on "Industriella effekttoppsanalyser", simulating moving production in time against effekttopp costs. The data is under NDA — [LiU TDP017 project description](https://www.ida.liu.se/~TDP017/info/projekt/2024/DAZOQ%20-%20Industriella%20effekttoppsanalyser.pdf). This is a potential partner or competitor; their data is not open.
- **Other Swedish work found:**
  - A Chalmers thesis on demand-side management in Swedish (heavy) industry: "possibilities for DSM relatively large but incentives small" — [Chalmers ODR](https://odr.chalmers.se/bitstreams/162de2ec-6027-4bae-9cbb-5d952a4f4683/download)
  - A Lund 2025 thesis on locally designed effektavgift and peak reduction (DSO focus) — [LUP 9203675](https://lup.lub.lu.se/student-papers/record/9203675)
  - Hourly load profile of Sofiero Castle, Helsingborg (SE4) on Mendeley Data — a single real Skåne site, but **not a factory** — [Mendeley cds225snpr](https://data.mendeley.com/datasets/cds225snpr/1)
- I found nothing public on Energiföretagen "typprofiler" for industry. Searches returned only German VDEW/BDEW profiles — [BDEW 1999 VDEW Lastprofile](https://bdew.de/media/documents/1999_Repraesentative-VDEW-Lastprofile.pdf)

### Inferences
- Legally usable, real Swedish factory curves will in practice come from (a) the team's own consented customer data (already planned under `data/customer/`), or (b) customers' own DSO portal exports (Kraftringen/Öresundskraft hourly or 15-min). No open dataset substitutes for that.
- DAZOQ shows that Swedish manufacturers already buy machine-level metering for effekttopp analysis. This validates the problem, and they may be a data partner.

### Gaps
- Not checked within budget: Elflexibel Industri (Chalmers Industriteknik/Vinnova), RISE peak-power story (blocked by a bot check), Energimyndigheten reports, Vattenfall/E.ON/Ellevio open data, and DiVA theses that publish raw data. None confirmed to have open factory curves.
- Energiföretagen industry type profiles: not found and possibly non-existent.

## Q5. Nordic evidence on WHEN SME / industrial peaks occur

### Takeaway
The measured Nordic aggregate data puts the weekday peak of light/mixed manufacturing in the **morning ramp and morning plateau (07:00–13:00)**, with the steepest rise at **06:00–08:00** shift start:
- Danish manufacturing and its metal and machinery sub-branches peak at **10:00**, with 08:00 almost equal.
- Norway's NO1 secondary sector peaks at 08:00.
- Load falls steadily after 13:00–14:00. Heavy-process regions are flat. Swedish commentary also points to **morning** as the grid-critical time when "both households and industry" draw power. No Nordic study quantifying *individual SME* peak timing was found.

### Cited Findings
- **Norway NO1 secondary sector, Oct 2025 weekdays** (my computation from live Elhub data, see Q3): night ~600 MWh/h. 06:00 683 → 07:00 744 → **08:00 769 (peak)** → 09:00–13:00 755–766 → 14:00 734 → 17:00 664 — [Elhub Energy Data API](https://api.elhub.no)
- **Denmark manufacturing (DK19 C, all sub-branches), Sep–Nov 2025** (my computation from 21,850 live API rows; average MWh/h, Danish local time):
  - **Weekdays:** night 786–795 → 05:00 862 → 06:00 986 → 07:00 1,101 → 08:00 1,124 → 09:00 1,116 → **10:00 1,133 (peak)** → 11:00 1,114 → 12:00 1,077 → 13:00 1,075 → 14:00 1,026 → 15:00 957 → 17:00 873. Peak/min = 1.44.
  - **Weekends:** flat at 622–659, i.e. the weekday daytime load is a pure production signal.
  - **DK36 CH Metalindustri:** weekday peak at 10:00 (163, tied with 08:00), peak/min **1.70**. Steepest ramp is 06:00→07:00 (134→160).
  - **DK36 CK Maskinindustri:** weekday peak at 10:00 (84), peak/min **2.19**. Night 38–39 → 06:00 66 → 07:00 80 → 08:00 83, then falls from 12:00 (75) to 16:00 (53).
  - **DK36 CG Plast/glas/beton:** peak at 10:00, peak/min 1.36.
  - Source — [EDS ConsumptionDK3619IndustryHour](https://api.energidataservice.dk/dataset/ConsumptionDK3619IndustryHour)
  - Sub-codes actually present in the data: CA, CC, CE_CF_CD (chemicals/refining/pharma merged by anonymisation), CG, CH, CI, CJ, CK, CL, CM_CB (textile/leather + furniture/other merged).
- SVT reports that the Swedish grid struggles with high peaks "särskilt på morgonen när både hushåll och industrier förbrukar mycket el samtidigt" — [SVT Jönköping](https://www.svt.se/nyheter/lokalt/jonkoping/jonkopings-energi-infor-nya-elavgifter-sa-kan-du-paverka-elrakningen) (journalistic, not a study)
- Effektavgift becomes mandatory for all Swedish DSOs from 1 Jan 2027 per Ei regulation. Some sources report political wavering, so the current status is unclear — [Fastighetstidningen](https://fastighetstidningen.se/?p=142670); [Karlskoga Energi Q&A Apr 2026](https://karlskogaenergi.se/contentassets/91d25faa57734b48babf83e46df36296/fragor-och-svar---effekttariff---vad-hander-nu--20260416.pdf)

### Inferences
- Aggregate curves show *when the sector's load is high*. A single SME's billed monthly peak is set by coincident equipment (start-up of compressors, furnaces, HVAC, or several machines at once), which aggregates average away. The earlier CoSSMic/HIPE finding in this repo (peaks are midday overlaps) fits the aggregate plateau running from morning through midday. The Nordic aggregates do not show a sharp isolated start-up spike, but they could not show one at hourly, multi-site resolution anyway.
- For the pitch, "peaks sit between 07 and 13 on weekdays" is supported by real Nordic data. "Peaks are caused by start-up" is **not** proven by anything open found here.

### Gaps
- No open Nordic study of individual SME manufacturing peak timing (search terms "effekttoppar småindustri", "effekttopp industri morgon" returned nothing specific).
- The RISE "solution that monitors peak power" story could not be read (bot wall).

## Source table

| Source | URL | Licence | Granularity | Period | Single-site? | Download | Relevance (1–5) |
|---|---|---|---|---|---|---|---|
| EDS `ConsumptionDK3619IndustryHour` | https://api.energidataservice.dk/dataset/ConsumptionDK3619IndustryHour | Energinet open data (CC BY 4.0 per common citation, unverified) | Hourly, national, DK36/DK19 industry | 2021-01 → now (9–15 d lag) | No, anonymised aggregate | REST, no key, rate-limited | 4 |
| EDS `ConsumptionConsumerCategoryHour` | https://api.energidataservice.dk/dataset/ConsumptionConsumerCategoryHour | same | Hourly, per region, Erhverv/Offentlig/Privat | 2021-01 → now | No | REST | 2 |
| EDS `ConsumptionDK10IndustryYear` | https://api.energidataservice.dk/dataset/ConsumptionDK10IndustryYear | same | Yearly, region × DK10 | 2021 → 2025 | No | REST | 1 |
| Fingrid dataset 360 (BE07 Industry NACE B+C) | https://data.fingrid.fi/en/datasets/360 | CC BY 4.0 (verified on page) | Hourly, national, user group | 2023-08 → now | No | REST, free API key required | 3 |
| Fingrid dataset 358 / 361 | https://data.fingrid.fi/en/datasets/358 , /361 | CC BY 4.0 | Hourly | 2023-08 → now | No | REST + key | 2 |
| Elhub `CONSUMPTION_PER_GROUP_MBA_HOUR` (+ MGA, municipality variants) | https://api.elhub.no/energy-data/v0/price-areas?dataset=CONSUMPTION_PER_GROUP_MBA_HOUR | Unverified (CC BY 4.0 per apis.io; possibly NLOD) | Hourly, price area × {household, cabin, primary, secondary, tertiary} | ≥2024 (exact start not checked) → now | No | REST, no key | 3 |
| Svenska kraftnät data.svk.se | https://data.svk.se | CC BY 4.0 | Hourly per bidding area, no industry split | varies | No | Web/API | 1 |
| SCB/Energimyndigheten Ljusdal smart-meter pilot | (paper) dst.dk link above | Not public | 15-min, per metering point, NACE-linkable | Feb–Jun 2026 | Yes, but closed | n/a | 1 (watch) |
| Energiforsk 2026:1197 | energiforsk.se link above | Report only | 15-min, ~20k points | n/a | Data closed | n/a | 2 (method) |
| DAZOQ AB machine-level metering | LiU project PDF above | Proprietary/NDA | Machine-level | n/a | Yes, closed | Partnership only | 2 (partner) |
| Sofiero Castle Helsingborg hourly | https://data.mendeley.com/datasets/cds225snpr/1 | Mendeley (licence not checked) | Hourly | not checked | Yes, but not a factory | Download | 1 |
