# Open repositories: real single-site factory / industrial electricity load data

Scope: real measured electricity load of individual small and mid-sized industrial sites (about 50 kW to 2 MW peak), 15-min or hourly, 6+ months, open licence, Northern Europe preferred. Excluded as already known: OPSD CoSSMic DE_KN_industrial1-3, HIPE, and the UCI Korean steel plant. A Zenodo "Steel Industry" record (zenodo.org/records/17699076) and the GitHub "SMARTPLANT" steel-plant repo both look like re-uploads of the excluded Korean steel data, so they are skipped.

Relevance score (1-5) for our use: real SME factory, 15-min or hourly, 6+ months, open licence, Northern Europe.

## Which open datasets contain single-site industrial/manufacturing electricity load, and what are their details?

### Takeaway
Four datasets fit well. The two best are KIT's **50 German SME industrial plants** (Zenodo, CC BY 4.0, 15-min, 1 year, kW) and KIT's **28 German companies** (RADAR, CC BY 4.0, 15-min, kW). Both give many real single-company load curves we can bill directly. The **Irish MTU manufacturing facility** dataset (Zenodo, CC BY 4.0, 15-min, 2025, 43 machine-level assets) is the best for explaining *what drives* peaks. The **Norwegian SINTEF/Norgesnett industrial-grid** dataset (Zenodo, CC BY 4.0, hourly, 3 years, 45 customers) is the only Nordic one I found. I found no open single-factory dataset from Sweden, Denmark or Finland.

### Cited Findings

**1. Load profile data of 50 industrial plants in Germany for one year. Relevance 5/5**
- URL: https://zenodo.org/records/3899018 (DOI 10.5281/zenodo.3899018). Page resolves (verified). Author: Fritz Braeuer, KIT. Published 17 Jun 2020, v1.0 — [Zenodo](https://zenodo.org/records/3899018)
- Licence: CC BY 4.0 — [Zenodo](https://zenodo.org/records/3899018)
- Germany. Described as "small and mid-size enterprises". Sectors are **not** named; the keywords are only "load profile, industry, SME, electricity demand" — [Zenodo](https://zenodo.org/records/3899018)
- 50 plants in two files that do not overlap: `LoadProfile_20IPs_2016.csv` (20 plants, 2016, 4.4 MB) and `LoadProfile_30IPs_2017.csv` (30 plants, 2017, 6.3 MB). 15-min resolution, "load in kW as an average over 15 minutes". Download is direct CSV — [Zenodo](https://zenodo.org/records/3899018)
- Absolute kW per plant, so each column is one company's load curve. The page does not say whether a plant is one site, and does not mention peak sizes — [Zenodo](https://zenodo.org/records/3899018)
- Used in Braeuer et al. 2019 (*Applied Energy*) and 2020 (*J. Cleaner Production*) on battery peak shaving and market participation for SMEs — [Zenodo](https://zenodo.org/records/3899018)
- Mirrored on Kaggle as "Load profile data of 50 industrial plants", where the licence is shown as CC0 — [Kaggle](https://www.kaggle.com/datasets/pythonafroz/load-profile-data-of-50-industrial-plants). This conflicts with the original's CC BY 4.0, so use and cite the Zenodo original.

**2. Electricity consumption of 28 German companies in 15-min resolution. Relevance 5/5**
- URL: https://radar.kit.edu/radar/en/dataset/sAUaDGthjCeSYlHO (DOI 10.35097/1192). Page resolves (verified). Authors: Huber, Klempp, Becker, Weinhardt (KIT), 2023 — [KIT RADAR](https://radar.kit.edu/radar/en/dataset/sAUaDGthjCeSYlHO)
- Licence: CC BY 4.0. Germany. 28 companies. 15-min. Years 2014 and 2018. 11.9 MB archive, CSV, direct download button — [KIT RADAR](https://radar.kit.edu/radar/en/dataset/sAUaDGthjCeSYlHO)
- "All values are mean power values in kW in the 15 minute intervals." The data came from utility billing meters (RLM). Daylight-saving errors were fixed, but other errors were **not** removed. Sectors are not specified beyond the keyword "Industry" — [KIT RADAR](https://radar.kit.edu/radar/en/dataset/sAUaDGthjCeSYlHO)

**3. Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates), Ireland. Relevance 4/5 (machine-level bonus)**
- Zenodo: https://zenodo.org/records/19180972 (DOI 10.5281/zenodo.19180972). Record resolves (verified). Licence CC BY 4.0. One ZIP of 218.4 MB — [Zenodo](https://zenodo.org/records/19180972)
- Paper: Flynn, Murphy, Walsh, Riordan (IMaR, Munster Technological University), *Data* (MDPI) 11(5):101 — [MDPI](https://www.mdpi.com/2306-5729/11/5/101)
- Site: a medium-scale manufacturing facility in Ireland with about 150 staff and continuous production. Monitored loads include hydraulic presses, mixers, compressors, AHUs, heat pumps and utilities. Annual demand before the study was about 1.6–1.8 GWh, which suggests a mean of roughly 200 kW and so fits our size range — [MDPI](https://www.mdpi.com/2306-5729/11/5/101)
- 43 assets, 172 asset-phase streams. Logged as raw SCADA at about 3 s; the public release is 15-min aggregates, Parquet plus CSV. Period: 31 Dec 2024 to 31 Dec 2025. Assets were brought online in stages through 2025 — [MDPI](https://www.mdpi.com/2306-5729/11/5/101)
- Caveats: the paper reports no site peak. The 2.96 GWh total counts across the monitoring hierarchy and is not net site use. Parent and child meters do not always add up (no closed energy balance). Known faults include CT polarity and ratio errors. It is unclear whether there is a clean main-incomer total — [MDPI](https://www.mdpi.com/2306-5729/11/5/101); [Zenodo](https://zenodo.org/records/19180972)

**4. Dataset for a Norwegian MV/LV distribution system with industrial loads (SINTEF / Norgesnett). Relevance 3/5 (only Nordic find)**
- URL: https://zenodo.org/records/7763891 (DOI 10.5281/zenodo.7763891). Resolves (verified). v2.2; a newer version exists. Licence CC BY 4.0 — [Zenodo](https://zenodo.org/records/7763891)
- Location: the Øra industrial area near Fredrikstad, Norway — [PMC search result / Data in Brief](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10139931/)
- Hourly smart-meter load for 45 grid customers, 2019-03-01 to 2022-03-16. File `load_data.7z` is 3.7 MB; temperature data is included — [Zenodo](https://zenodo.org/records/7763891)
- "The data was anonymized and simplified." The page does not say which customers are industrial, nor their sizes, nor whether values are scaled — [Zenodo](https://zenodo.org/records/7763891)
- Nordic climate. Northern European winter heating may show in the load. Hourly only, while Swedish tariffs are moving to 15-min.

**5. EMSx: PV and load scenarios for 70 industrial sites (Schneider Electric). Relevance 3/5**
- URL: https://zenodo.org/record/5510400. Licence: Open Database License (ODbL). About 6.2 GB. 15-min load and PV history plus Schneider forecasts, and battery metadata per site — [Zenodo via search](https://zenodo.org/record/5510400)
- The 70 sites are "mainly located in Europe and in the United States", with locations anonymised. Sector and site type are not given, so some may be commercial rather than manufacturing — [Zenodo via search](https://zenodo.org/record/5510400); paper [arXiv 2001.00450](https://arxiv.org/pdf/2001.00450); code https://github.com/adrien-le-franc/EMSx.jl
- I did not fetch the Zenodo page directly. The licence and size come from the search snippet; flag as **partly unverified**.

**6. IMDELD: Industrial Machines Dataset for Electrical Load Disaggregation (Brazil). Relevance 2/5**
- URL: https://ieee-dataport.org/open-access/industrial-machines-dataset-electrical-load-disaggregation (verified). CC BY 4.0. Download needs a free IEEE account — [IEEE DataPort](https://ieee-dataport.org/open-access/industrial-machines-dataset-electrical-load-disaggregation)
- Site: a poultry feed factory in Minas Gerais. Meters on the main MV/LV transformer (13.4 kV/380 V), a pelletizer sub-circuit and a milling sub-circuit, covering 8 machines. 1 Hz. Period 11 Dec 2017 to 1 Apr 2018 (about 111 days); milling was measured only for the last 12 days. **Only one of three phases was recorded** — [IEEE DataPort](https://ieee-dataport.org/open-access/industrial-machines-dataset-electrical-load-disaggregation)
- The factory avoids the expensive evening hours, mostly running Monday to Friday. That is a real tariff-driven load-shifting example. Files: transformer 247 MB, full NILMTK HDF5 2.7 GB — [IEEE DataPort](https://ieee-dataport.org/open-access/industrial-machines-dataset-electrical-load-disaggregation)

**7. EWELD: industrial and commercial load during extreme weather (China). Relevance 2/5**
- *Scientific Data* 2023. 386 industrial and commercial users in 17 industries, 15-min smart-meter data, three cities in southern China, more than 50 million records — [Nature](https://www.nature.com/articles/s41597-023-02503-6); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10495315/)
- Licence and download location (probably figshare) **not verified**.

**8. ELMAS: hourly load profiles from 424 French industrial and tertiary sectors. Relevance 1–2/5**
- *Scientific Data* 2023. One year, hourly. The search snippet describes 18 load profiles built from consumption series, which suggests sector **aggregates** rather than single sites — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10562465/). The PMC page was blocked by a captcha, so licence and aggregation level are **unverified**.

**9. SPARK: high-resolution energy data from a sustainable production area in Karlsruhe. Relevance 2/5 (probably overlaps HIPE)**
- Sievers, Bischof, Blank, Simon (KIT), *Scientific Data* 2026. 22 industrial machines plus a PV system, up to 190 quantities per device, 5-s intervals, 2018–2024. CC BY 4.0. About 76 GB on KIT's repository. Code at https://github.com/JonasSievers/SPARK-High-resolution-energy-data-from-a-Sustainable-Production-Area-in-Karlsruhe. A raw, unfiltered companion "SPARK-Raw" also exists — [B2FIND](https://b2find.eudat.eu/dataset/df599b56-16a9-576a-b4b6-a132c12d3c86); [KIT](https://publikationen.bibliothek.kit.edu/1000191069)
- Measured at KIT Campus North, the same environment as HIPE (the predecessor, an electronics production site), so it is likely the same site extended — [search results](https://publikationen.bibliothek.kit.edu/1000191069/176128394). The nature.com page redirected to login, so this was not fetched directly.

**Not useful or out of scope (listed so others do not repeat the search)**
- FASTory assembly-line power data (Tampere, Finland): conveyor motors on a lab assembly line, not a factory site load — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10164762/)
- PECAT, Latvian consumer category profiles: averaged category profiles, not measured single sites — [Zenodo](https://zenodo.org/records/24782845)
- Electricity Hourly Dataset (Zenodo 4656140): 370 clients, mostly not industrial and without labels — [Zenodo](https://zenodo.org/records/4656140)
- Nordic system data from Energi Data Service (Danish consumption by industry sector), Fingrid open data (by customer type) and Nord Pool are sector or national aggregates only — [Fingrid](https://data.fingrid.fi/en/datasets)
- German "Lastgang" search: no open company-level RLM data found. Sites such as Ökovolt offer **synthetic** sample files only — [Ökovolt](https://www.oekovolt.com/lastgang-analyse)

### Inferences
- For billing real curves against a Swedish grid tariff and SE4 prices, datasets 1 and 2 give about 78 real company load curves in absolute kW at 15-min resolution, all under CC BY 4.0. We can screen them for the 50 kW–2 MW peak band ourselves, since the metadata do not give sizes.
- Dataset 3 (Ireland) is the best for the story of "what drives the peak", because it has presses, compressors, mixers and HVAC metered separately. It is roughly the right size, and Ireland's climate is closer to Sweden's than Germany's in some respects. Check first that a usable site-total stream exists.
- German profiles from 2014–2018 come from before the energy crisis. Load shapes are still valid, but price exposure must come from SE4 data, not from these datasets.
- Datasets 1 and 2 are both from KIT and both cite utility billing meters. There may be overlap between them; not checked.

### Gaps
- No open single-factory load dataset from Sweden, Denmark or Finland turned up. The Norwegian Øra data is the closest, and its industrial customers are not labelled.
- The industry sectors of the 50-plant and 28-company KIT datasets are not given on their landing pages. The linked papers (Braeuer et al. 2019/2020; Huber et al.) may describe them. Not checked.
- Peak kW per plant has not been measured yet. Download the CSVs and compute it.
- The Irish CER smart-metering trial (about 30-min data that includes SMEs, held by ISSDA at UCD) was not verified: the ISSDA page returned HTTP 403. Access is believed to need an application and a signed agreement, so it is not openly licensed. Treat as unverified.
- Licences for EWELD and ELMAS were not verified (pages blocked or redirected).
- No sector-specific open datasets (bakery, cold storage, injection moulding, food processing) were found in this search round. The only food-related one is the IMDELD feed mill (Brazil).
