# Real SME / industrial electricity load data: Ireland, UK, Netherlands, Belgium, Baltics

Scope: measured, legally usable load data from individual SME or industrial sites (ideally manufacturing, about 50 kW to 2 MW peak), 15-min to hourly, 6+ months, for billing with Swedish grid tariffs and SE4 prices in a hackathon pitch. Researched 2026-12-12. Links were checked with curl or WebFetch unless marked UNVERIFIED.

Bottom line: only **one** source in these countries is a real single-site manufacturing dataset with an open, commercial-friendly licence: the **MTU Irish factory asset-level dataset on Zenodo (CC BY 4.0)**. The CER/ISSDA SME data is single-site and real, but it is **non-commercial research and teaching only**, so it does not fit a commercial pitch. Everything else is either aggregated or normalised (Liander SBI profiles, UKPN standard profiles), not manufacturing (UKPN data centres), or residential (Fluvius, Low Carbon London).

## Summary table

| # | Name | Country | Licence / access | Sector | Sites | Resolution | Period | Single-site? | Download | Relevance (1-5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates), MTU/IMaR | IE | CC BY 4.0, open download | Manufacturing | 1 factory, 43 assets (172 asset-phase streams) | 15 min | 31 Dec 2024 to 31 Dec 2025 | Yes (one site, sub-metered per asset) | Zenodo zip, 218 MB, Parquet and CSV | **5** |
| 2 | CER Smart Metering Project: Electricity Customer Behaviour Trial 2009-2010 (SME part) | IE | Non-commercial research/teaching only; request form by email; EEA/adequacy countries only | Mixed SMEs | ~650 businesses recruited (see below) | 30 min | Jul 2009 to Dec 2010 | Yes (pseudonymised meter IDs) | ISSDA Dataverse after approval | 2 (data fits, licence does not) |
| 3 | Liander "verbruiksprofielen GV elektriciteit 2023" (SBI profiles) | NL | Liander open data (licence not stated in doc; see gaps) | 203 SBI business segments, including manufacturing codes | Aggregated, >=10 connections per segment | 15 min | Calendar year 2023 | No (aggregated, peak-normalised) | Direct xlsx/zip from liander.nl | 3 |
| 4 | UKPN "Standard Profiles UK Power Networks Uses for Electricity Demand" | UK | CC BY 4.0 | Commercial, industrial, data centres, etc. | >=10 sites per type, aggregated | 30 min | One year (17,520 rows) | No (load-factor %, aggregated) | Opendatasoft API/CSV | 3 |
| 5 | UKPN "Data Centre Demand Profiles" | UK | CC BY 4.0 | Data centres (not manufacturing) | ~100 sites | 30 min | 1 Jan 2023 onward, updated 2026-12 | Yes (anonymised, as utilisation ratio) | Opendatasoft API/CSV | 2 |
| 6 | Liander "Historische 15-minuten bedrijfsmetingen" | NL | Liander open data | Substations, MV feeders, transformers, solar and wind parks | Network assets, not customers | 15 min | 2024 | No (network level) | Direct zip from liander.nl | 1 |
| 7 | Elexon Profile Classes 3-8 | UK | Elexon/BSC | Non-domestic synthetic settlement profiles | n/a | 30 min | Historic | No (synthetic) | Not found as a direct download | 1 |
| 8 | Fluvius "Verbruiksprofielen digitale elektriciteitsmeters: kwartierwaarden" | BE | Fluvius open data licence | **Residential only** | 2,400 meters | 15 min | One full year | Yes | Fluvius Opendatasoft | 0 (out of scope) |
| 9 | Elering dashboard API | EE | Licence not found | System-level only | n/a | Hourly | Ongoing | No | REST/CSV | 1 |

## Ireland: CER/ISSDA SME data, and other Irish industrial datasets

### Takeaway
The CER Smart Metering Electricity Customer Behaviour Trial does include real, single-site, half-hourly SME meter data. ISSDA's terms are explicit that it is "for non-commercial research and teaching purposes" only, so it is not legally usable for a commercial startup pitch. The "industrial assets" Irish factory dataset is the **Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates)** from Munster Technological University (IMaR). It is CC BY 4.0, covers about one year at 15-minute resolution, and is the best fit in this whole region.

### Cited Findings
**CER Smart Metering Project: Electricity Customer Behaviour Trial, 2009-2010 (ISSDA study 0012-00, DOI 10.7929/ISSDA/BX59EU)**
- Dataverse landing page: https://doi.org/10.7929/ISSDA/BX59EU. Host https://issda.ucd.ie/ returns HTTP 200. The older www.ucd.ie/issda pages returned 403 to automated fetch, so they may still work in a normal browser. — [ISSDA Dataverse API record](https://issda.ucd.ie/api/datasets/:persistentId/?persistentId=doi:10.7929/ISSDA/BX59EU)
- Terms of use (exact): "Data is available to request for non-commercial research and teaching purposes. For non-commercial research use please fill in the ISSDA Data Request Form for Research Purposes - Pseudonymised Datasets ... and email it to: issda@ucd.ie". A separate form exists for teaching use. — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Terms of access (exact): "Data is available for non-commercial research and teaching purposes. Data can only be downloaded by registered users who accept the terms of the ISSDA End User Licence. The ISSDA End User Licence is in Section 2 of the ISSDA Data Request form." — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Restriction (exact): "ISSDA may only supply data for use in the EEA and adequacy decision countries." Sweden is in the EEA, so this clause is met. — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Citation requirement: "The data and its creators shall be cited in all publications and presentations for which the data have been used." — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Request form URL (docx): https://www.ucd.ie/issda/t4media/ISSDA_Data_Request_Form_for_Research_Purposes_Pseudonymised_Datasets.docx. Not opened, because ucd.ie returned 403 to automated requests. — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Sample: "A representative sample of over 5,000 residential consumers and 650 businesses throughout Ireland participated in the electricity customer behaviour trials." Universe: Electric Ireland residential and business customers, and Bord Gáis Energy business customers. Collection 2009-07 to 2010-12. Unit of analysis: Organization, Household, Time Unit. — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Files: the meter reads are File1-6.txt.zip (restricted). Also restricted are "Smart meters SME pre-trial survey data.tab", "Smart meters SME post-trial survey data.tab" and "SME and Residential allocations.tab". Public: "SME PRE TRIAL SURVEY.pdf", "SME POST TRIAL SURVEY.pdf", the File Manifest and the CER findings reports. Note: "Smart meter read data files must each be downloaded separately so as not to exceed the download limit of 100MB." — [ISSDA record](https://doi.org/10.7929/ISSDA/BX59EU)
- Official findings report: CER/11/080, Smart Metering Information Paper 4. — [CER 11/080 PDF](https://cruie-live-96ca64acab2247eca8a850a7e54b-5b34f62.divio-media.com/documents/cer11080.pdf)

**Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates)**
- Zenodo record 19180972, DOI 10.5281/zenodo.19180972, published 2026-03-23, **licence cc-by-4.0**. One file of 218,425,056 bytes: "Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates).zip". — [Zenodo](https://zenodo.org/records/19180972)
- Description: "asset-level electrical energy measurements collected from a medium-scale manufacturing facility over an approximately one-year observation period in 2025 ... derived from SCADA-based monitoring ... fixed 15-minute aggregated energy and power metrics (Gold layer) ... 43 monitored assets and 172 asset-phase streams, with explicit data coverage and reliability indicators ... Apache Parquet format, with mirrored CSV exports". It "reflects real-world industrial monitoring conditions, including irregular sampling, staged commissioning, and documented instrumentation issues." — [Zenodo](https://zenodo.org/records/19180972)
- Companion paper: "An Open Industrial Energy Dataset with Asset-Level Measurements and High-Coverage 15-Minute Aggregates from a Manufacturing Facility", *Data* (MDPI) 11(5):101, 2026. Authors are from the IMaR Research Centre, Munster Technological University (Flynn, Murphy, Walsh, Riordan). Time span (UTC) 31 Dec 2024 07:30 to 31 Dec 2025 23:45, about 1.04 M 15-min windows, about 2.96 GWh measured. — [MDPI](https://www.mdpi.com/2306-5729/11/5/101) (HTTP 200); details via [search summary of paper](https://www.synapsesocial.com/papers/69fd7f4fbfa21ec5bbf07c48) and [ResearchGate](https://www.researchgate.net/publication/404544584_An_Open_Industrial_Energy_Dataset_with_Asset-Level_Measurements_and_High-Coverage_15-Minute_Aggregates_from_a_Manufacturing_Facility)
- Other Irish results were residential, data-centre or grid-model datasets, plus annual (not time-series) demand for Dublin ETS industrial buildings. — [Zenodo 4048377](https://zenodo.org/records/4048377)

### Inferences
- 2.96 GWh over about one year averages roughly 340 kW. That puts the site total plausibly in the 50 kW to 2 MW target band, but the peak has not been computed. The asset streams have staged commissioning, so the summed site load is incomplete early in the period. Sum only assets with full coverage, or use the months after commissioning finished.
- Asset-level sub-metering is a bonus for the pitch: it shows which machines make up the peak.
- CER SME data: a hackathon pitch for a commercial product is very likely outside "non-commercial research and teaching", whatever form is filed. Applying would also misstate the purpose. Treat it as unusable for this project unless ISSDA confirms otherwise in writing. It is also 2009-2010 data from mostly small Irish SMEs (shops, offices), not typical manufacturers.

### Gaps
- Exact SME meter count in the CER read files: 650 businesses were recruited. The often-quoted "~485 SME meters" figure could not be verified from a primary source in this session (the File Manifest PDF was not opened).
- The sector breakdown of the CER SMEs is in the restricted SME survey; not verified.
- ISSDA turnaround time is not stated on the dataset record. No primary source found. Anecdotally it takes days to weeks; UNVERIFIED.
- Peak kW and the manufacturing sub-sector of the MTU factory have not been checked yet: download the zip and inspect it.

## UK: non-domestic smart meter and DNO data

### Takeaway
No openly licensed, single-site, half-hourly **manufacturing/SME** load data was found in UK DNO portals. The best UK options are UKPN's CC BY 4.0 **standard demand profiles** (aggregated "commercial" and "industrial" half-hourly load-factor curves built from at least 10 real sites each) and UKPN's **Data Centre Demand Profiles** (real anonymised single sites, but data centres). Low Carbon London is households only. CLNR (Northern Powergrid) had about 2,000 SME/I&C participants, but no open download or licence was found.

### Cited Findings
- **UKPN Standard Profiles UK Power Networks Uses for Electricity Demand** (dataset id `ukpn-standard-profiles-electricity-demand`). CC BY 4.0, 17,520 half-hourly records (one year). Columns include `commercial`, `industrial`, `domestic`, `datacentre`, `ev_charging`, `network_rail`. "The profiles have been developed using actual demand data from connected sites ... A minimum of ten connected demand sites for each of the demand types ... values are expressed as load factors (percentages) ... 0% to 100% of the maximum import capacity." The data came from RTUs or smart meters, "annual half-hourly meter readings in the last calendar year." Last modified 2024-12-03. — [UKPN Open Data API](https://ukpowernetworks.opendatasoft.com/api/explore/v2.1/catalog/datasets/ukpn-standard-profiles-electricity-demand); also listed at [Open Net Zero](https://opennetzero.org/uk-power-networks/standard-profiles-uk-power-networks-uses-for-electricity-demand)
- **UKPN Data Centre Demand Profiles** (`ukpn-data-centre-demand-profiles`). CC BY 4.0, 6.17 M rows, half-hourly from 1 Jan 2023, updated 2026-12-01. "Nearly 100 operational data centre sites" use half-hourly smart meter import data, expressed as a utilisation ratio of maximum import capacity (kVA) and anonymised. — [UKPN Open Data API](https://ukpowernetworks.opendatasoft.com/api/explore/v2.1/catalog/datasets/ukpn-data-centre-demand-profiles)
- The UKPN portal also lists `ukpn-large-demand-list` and a "Large Demand Dashboard" (site lists, not load curves). Some portal pages require a login to view. — [UKPN portal](https://ukpowernetworks.opendatasoft.com/)
- UKPN and Northern Powergrid smart meter consumption is published only aggregated per LV feeder or secondary substation, with at least 5 meters. — [UKPN LV feeder dataset](https://ukpowernetworks.opendatasoft.com/explore/dataset/ukpn-smart-meter-consumption-lv-feeder); [SDRUK](https://data.sdruk.ukri.org/browser/dataset/768266496937123132/4)
- Low Carbon London smart meter data covers 4,443 to 5,567 **households**, CC BY 4.0. Not SME. — [4TU refactored LCL](https://data.4tu.nl/datasets/fbbe775b-48d8-469f-a39b-b64488bfd6fd); [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households)
- CLNR (Northern Powergrid) trials covered about 11,000 domestic and about 2,000 SME, I&C and DG customers. No public download or licence was found for the SME data. — [CLNR proforma (UKERC)](https://ukerc8.dl.ac.uk/TOOLS/EnergyDemonstrators/Documents/Phase1/CLNR_PF.pdf)
- Elexon Profile Classes 3-8 are non-domestic: PC3 and PC4 are non-domestic below 100 kW MD; PC5-8 are maximum-demand customers by load factor band. Elexon now updates profiles only for PC1-4. These are synthetic settlement profiles, not measured site data. — [Elexon profiling](https://www.elexon.co.uk/bsc/settlement/profiling/) (HTTP 200); [Load Profiles guidance](https://bscdocs.elexon.co.uk/guidance-notes/load-profiles-and-their-use-in-electricity-settlement)
- DESNZ's "Maximising non-domestic smart meter data" government response concerns policy, not a dataset. — [GOV.UK PDF](https://assets.publishing.service.gov.uk/media/629dd485d3bf7f0371a9b09f/maximising-non-domestic-smart-meter-data-offer-government-response.pdf)

### Inferences
- The UKPN `industrial` column can be rescaled to a Swedish site's peak, for example a 500 kW connection, to make a "typical UK industrial" curve. It is a real-data-derived aggregate, so peaks are smoothed; label it as such in the pitch.

### Gaps
- Not checked: SSEN, Electricity North West, NGED and SPEN portals for I&C single-site data. SSEN publishes half-hourly smart meter data, likely at feeder level ([Enlit](https://www.enlit.world/library/gb-s-ssen-gives-access-to-smart-meter-half-hourly-consumption-datasets)).
- NEED (Non-Domestic National Energy Efficiency Data-Framework) was not researched. It holds annual consumption, not interval data, as far as known; UNVERIFIED.
- No direct download link was found for the Elexon PC3-8 profile coefficients.

## Netherlands and Belgium: Liander, Enexis, Stedin, Fluvius, NEDU

### Takeaway
Liander publishes the most useful NL business data: **203 aggregated 15-minute electricity profiles per SBI (industry) code** from 2023 large-consumer (grootverbruik) telemetry, plus its own K&O standard profiles. They are peak-normalised to 1 and built from at least 10 connections per segment, so they are not single-site. NEDU's E3A-E3D business profiles were merged into a single E3 from 1 Jan 2020 and the E3 segment was later phased out. Fluvius' 15-minute individual-meter dataset is residential only.

### Cited Findings
- Liander's open-data page (https://www.liander.nl/over-ons/open-data, HTTP 200) links directly to:
  - `verbruiksprofielen-gv-elektriciteit-2023/overzicht-met-per-sbi-code-een-aanbevolen-profiel.xlsx`
  - `sbi-correlatie-resultaten-gemiddeld-inclusief-super.xlsx`
  - `toelichting-externe-documentatie-sbi-profielen-liander.pdf`

  All are under https://www.liander.nl/-/media/files/open-data/. — [Liander open data](https://www.liander.nl/over-ons/open-data)
- From the Liander SBI documentation: published 19 Sep 2024 with "203 geaggregeerde elektraprofielen en 199 geaggregeerde gasprofielen" by SBI code, "op basis van historische telemetrie data van grootverbruikers". Year profiles at 15-minute resolution (electricity) using 2023 customer data. A profile is published only if the segment has "ten minste 10 profielen" (at least 10), for confidentiality. Each raw series is normalised to its own peak, and 'renorm' profiles have a maximum of 1, intended to be multiplied by a customer's peak quarter-hour kWh. Series with any net feed-in were excluded entirely. The documentation states that peaks in the aggregated profile are smoothed out. Liander's broad K&O standard profiles (Industrie, Agrariërs, Kantoren and so on) are included too. — [Liander SBI doc (PDF)](https://www.liander.nl/-/media/files/open-data/verbruiksprofielen-gv-elektriciteit-2023/toelichting-externe-documentatie-sbi-profielen-liander.pdf)
- Liander "Historische 15-minuten bedrijfsmetingen" (2024, 15-min) covers substation installations, transformers, outgoing MV cables, and normalised solar and wind parks. These are network measurements, not customer sites. Verified by downloading the zip (10.5 MB; folders mv_feeder, station_installation, transformer, solar_park, wind_park; columns `datetime,load`). — [Liander zip](https://www.liander.nl/-/media/files/open-data/historische-15-minuten-bedrijfsmetingen/historische-15-minuten-bedrijfsmetingen.zip)
- Business customers can download their own 15-minute data from MijnLiander. That is first-party access, not open data. — [Partners in Energy](https://www.partnersinenergie.nl/en-GB/services/open-data-and-data-requests)
- VNG reports that aggregated quarter-hour large-consumer data is offered via the "Energie Dataportaal" (page updated 15 June 2026); not inspected. — [VNG](https://vng.nl/artikelen/energiedata-grootverbruikers-helpen-om-energienet-slimmer-te-gebruiken)
- NEDU: a 2019 code change replaced E3A-E3D with a single E3 from 1 Jan 2020, and ACM decided on phasing out the E3 profile segment (ACM/15/022654, 23-09-2019). — [Staatscourant 2019-51888](https://zoek.officielebekendmakingen.nl/stcrt-2019-51888.pdf); [ACM Codebesluit uitfasering E3](https://www.acm.nl/nl/node/18554)
- Fluvius (BE) "Verbruiksprofielen digitale elektriciteitsmeters: kwartierwaarden voor een volledig jaar": 2,400 individual anonymised digital meters, 15-min, full year, Fluvius open data licence. Only EANs that were "residentieel" all year, in 8 categories of 300 (PV, heat pump, EV combinations). Not business. — [Fluvius API metadata](https://opendata.fluvius.be/api/explore/v2.1/catalog/datasets/1_50-verbruiksprofielen-dm-elek-kwartierwaarden-voor-een-volledig-jaar); [licence](https://opendata.fluvius.be/p/licentieopendatafluvius)
- Other Fluvius datasets are annual consumption by NACE sector or statistical sector, not interval data. — [Fluvius catalogue](https://opendata.fluvius.be/)
- Synergrid publishes Belgian SLP/SPP/RLP synthetic profiles (page HTTP 200). — [Synergrid](https://www.synergrid.be/nl/documentencentrum/statistieken-gegevens/profielen-slp-spp-rlp)

### Inferences
- The Liander SBI profiles for manufacturing codes (SBI 10-33) are a credible "real-data-derived Dutch factory shape". Scale them by a chosen peak kW and they can be billed with Swedish tariffs. Because they are averaged over 10+ sites, coincident peaks are understated, which undersells peak-shaving value. Use them for the energy component and shape; do not use them for peak claims.

### Gaps
- The licence of the Liander SBI profile files was not stated in the PDF. Liander's small-consumer (kleinverbruik) data is CC BY 4.0 per search results, and the open-data page has a disclaimer page that was not read. Confirm via https://www.liander.nl/over-ons/open-data/disclaimer.
- The download URL of the zip "Geaggregeerde SBI-profielen" was not found in the scraped links. Only the two xlsx files and the PDF were linked; the zip may sit behind a JS accordion. Not verified.
- Enexis and Stedin open-data pages were not checked; time ran out. No single-site business data is expected there.

## Baltics: Elering (EE), Latvia, Lithuania

### Takeaway
No open business or industrial site-level load data was found. Elering's public dashboard API serves system-level data only (system load and production, gas, prices). Elering's anonymised consumption database (2018) covered **private consumers** by postal code, hourly. Individual metering-point data in Estonia (Elering datahub) and Lithuania (ESO datahub) is available only to the customer or authorised third parties.

### Cited Findings
- Elering dashboard API (OpenAPI at https://dashboard.elering.ee/v3/api-docs) exposes `/api/system`, `/api/system/csv`, `/api/gas-system` and similar. No consumer-segment endpoints. No licence field in the API spec. — [Elering API docs](https://dashboard.elering.ee/v3/api-docs)
- A 2018 Elering notice describes an aggregated, anonymised database of total consumption by **private consumers** per postal code, at one-hour resolution. The original page (elering.ee/en/node/3286) now returns 404. — [search result summary of Elering notice](https://elering.ee/en/node/3286) (dead link)
- Elering's smart grid platform offers per-usage-point hourly data to authorised parties only. — [Elering: connecting to the smart grid platform](https://elering.ee/en/node/954)
- Lithuania ESO datahub (https://datahub.eso.lt/, HTTP 200) is a market datahub for authorised users. — [ESO DataHub instructions](https://datahub.eso.lt/sites/default/files/2023-04/Instructions%20for%20Connecting%20and%20Using%20DataHub%20v3.4.pdf)
- For comparison: Finland's Fingrid publishes open hourly consumption split by customer type (company AB01 versus consumer AB02), aggregated, via REST API. — [Fingrid news](https://www.fingrid.fi/en/news/news/2024/fingrids-open-data-service-now-provides-data-on-electricity-consumption-and-small-scale-electricity-production-from-accounting-points-in-finland)

### Inferences
- The Baltics are a dead end for single-site factory curves. At best the Fingrid-style "company" aggregate (Finland, outside this scope) gives a national business shape.

### Gaps
- Latvia (AST / Sadales tīkls datahub) was not researched. Lithuania ESO open-data licence terms were not found.

## Recommendation for the pitch (synthesis of the above)
1. **Use the MTU Irish factory dataset (Zenodo 19180972, CC BY 4.0)** as the primary "real factory" curve. Cite: Flynn et al., *Data* 2026, 11(5):101; DOI 10.5281/zenodo.19180972.
2. Use the **Liander SBI manufacturing profiles** (15-min, 2023) and/or the **UKPN `industrial` standard profile** (30-min, CC BY 4.0) as secondary, aggregated shapes. State clearly that they are peak-normalised averages.
3. **Do not use CER/ISSDA SME data** for this commercial pitch: its licence is non-commercial research and teaching only.
