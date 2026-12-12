# Open factory load data: EU projects and German sources

Scope: measured electricity load from single small or mid-sized industrial sites (about 50 kW to 2 MW peak), preferably 15-min or hourly, 6+ months, open licence. Also standard industrial load profiles, and evidence on when SME peaks happen. Skipped as already known: OPSD/CoSSMic DE_KN_industrial1-3, HIPE (KIT, Zenodo 14054775), UCI Korean steel.

Relevance score (1-5): real SME factory, 15-min/hourly, 6+ months, open licence, Northern Europe.

Researched 2026-12-12. "Verified" means the landing page was fetched and read. Licences are as stated on the landing page.

## Q1: Which EU-funded / German sources publish real single-site industrial load data?

### Takeaway
The best find is **KIT's "Load profile data of 50 industrial plants in Germany for one year"** (Zenodo 3899018, CC BY 4.0). It has 50 anonymised German SME sites at 15-min resolution for a full year, 25 of them between 50 kW and 2 MW peak. I downloaded and analysed it. The next best sources are the Norwegian CINELDI/SINTEF dataset (47 real industrial smart-meter customers, hourly, three years, CC BY 4.0), an Irish single-factory dataset (MTU, 15-min, one year, CC BY 4.0) and the Honda R&D Offenbach site (6 years, 15-min, includes a grid-import total). I found **no open load-data release** from any of the named H2020/Horizon Europe industrial flexibility projects (FLEXIGRID, eDREAM, PLATOON, INTERRFACE, iFLEX, SynErgie and others).

### Cited Findings

**A. Top candidates (measured, single-site, open)**

1. **KIT: Load profile data of 50 industrial plants in Germany for one year.** Relevance **5/5** (the best fit).
   - URL: https://zenodo.org/records/3899018 (DOI 10.5281/zenodo.3899018; concept DOI 10.5281/zenodo.3899017). Verified, and both files downloaded.
   - Author and institution: Fritz Braeuer, Karlsruhe Institute of Technology. Licence CC BY 4.0. Published 2020-06-17, v1.0. — [Zenodo](https://zenodo.org/records/3899018)
   - Content: 50 SMEs in Germany. `LoadProfile_20IPs_2016.csv` (20 plants, 2016, 4.4 MB) and `LoadProfile_30IPs_2017.csv` (30 different plants, 2017, 6.3 MB). Values are kW averaged over 15 minutes, in CSV with a `;` separator. — [Zenodo](https://zenodo.org/records/3899018)
   - Sector is not stated. Sites are labelled only "LG 1..20" and "LG 01..30". The data is single-site, whole-site metering (not machine level). — [Zenodo](https://zenodo.org/records/3899018)
   - Used in Braeuer et al. 2019/2020 and Covic et al. 2020 (industrial participation in electricity markets). — [Zenodo](https://zenodo.org/records/3899018)
   - My own analysis of the downloaded files (scratchpad, not published):
     - 2016 set: peaks range 44 kW to 4.7 MW. 12 of the 20 sites peak between 50 kW and 2 MW. Load factors run 0.06-0.88.
     - 2017 set: mostly very small sites (8-168 kW peak). 11 of the 30 are at 50 kW or more.
     - Overall, 25 of 50 sites fall in the 50 kW-2 MW band.
     - 35,140 rows in 2016 and 34,944 in 2017 (about a full year of 15-min data).
     - Timestamps look interval-ending (the first stamp is 00:15), and DST hours carry " a"/" b" suffixes.
     - Data-quality flag: 2017 columns LG 27 and LG 28 are identical, which is probably a duplicate.
   - Links resolve, and direct download works: `https://zenodo.org/records/3899018/files/LoadProfile_20IPs_2016.csv?download=1`

2. **SINTEF/CINELDI: Dataset for a Norwegian medium and low voltage power distribution system with industrial loads.** Relevance **4/5** (Northern Europe, real smart-meter data, hourly, long period; sector and size not labelled).
   - URL: https://zenodo.org/records/7271521. Verified.
   - Authors: Sandell, Bjerkehagen, Sperstad (SINTEF Energy Research) and Birkeland (Norgesnett AS). Licence CC BY 4.0. — [Zenodo](https://zenodo.org/records/7271521)
   - 47 grid customers with **hourly** smart-meter load, 2019-03-01 to 2022-03-16. The data is anonymised and simplified but measured, not synthetic. Grid model files are included (branch.csv, bus.csv). Total about 46 MB of .txt load files. Sectors and peak sizes are not stated on the page. — [Zenodo](https://zenodo.org/records/7271521); data article: [PMC10139931](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10139931/)
   - Hourly data underestimates 15-min peaks. That matters for Swedish effekttariffs, which are usually billed on hourly peaks, though some DSOs are moving to 15-min.

3. **Munster Technological University: Industrial Asset-Level Electrical Energy Dataset from a Manufacturing Facility (15-Minute Aggregates).** Relevance **4/5**.
   - URL: https://zenodo.org/doi/10.5281/zenodo.19180972. Verified. Data paper: Flynn, Murphy et al., *Data* 2026, doi 10.3390/data11050101. — [Zenodo](https://zenodo.org/doi/10.5281/zenodo.19180972), [MDPI Data](https://doi.org/10.3390/data11050101)
   - A "medium-scale manufacturing facility", sector not named. The country is not stated explicitly; Ireland is implied by MTU Tralee and Research Ireland funding. About one year of 2025 data at **15-min** resolution. 43 assets and 172 asset-phase streams (machine level) from SCADA. Parquet plus CSV in a single 218 MB ZIP. Licence CC BY 4.0. — [Zenodo](https://zenodo.org/doi/10.5281/zenodo.19180972)
   - The authors caution that the load characteristics should not be assumed to represent broader industrial populations. — (search summary of the [MDPI paper](https://doi.org/10.3390/data11050101))
   - Site peak and average power are not stated, so the site total would need to be reconstructed by summing assets. Check that a site-total meter exists before using it.

4. **Honda R&D Europe, Offenbach am Main: Real-world energy management dataset from a smart company building.** Relevance **3/5** (an R&D campus rather than a factory, but a real mid-sized German company site).
   - URL: https://datadryad.org/dataset/doi:10.5061/dryad.73n5tb363. Verified. Paper: Engel et al., *Scientific Data*, May 2025; preprint [arXiv 2503.11469](https://arxiv.org/abs/2503.11469). — [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.73n5tb363)
   - 2018-01-01 to 2023-12-31. 72 electricity meters, 9 heat meters and a weather station in a hierarchical sub-metering tree. Includes PV and CHP. — [search summary of Dryad/arXiv](https://arxiv.org/abs/2503.11469)
   - Resampled to 1 min, 15 min and 1 h. `reduced_data.zip` (320 MB) has a `total` column, "Electricity power drawn from the main grid". Full `data.zip` is 103 GB. — [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.73n5tb363)
   - Licence: not shown on the fetched page. Dryad publishes all data under CC0 as policy, but this is **unverified for this record**. Gaps exist from outages, maintenance and device swaps. — [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.73n5tb363)
   - Caveat: the PV and CHP sit on site, so the grid-import "total" is net of their output, which distorts the peak shape compared with a pure factory.

5. **TU Darmstadt ETA-Fabrik (ETA Research Factory, PTW), on TUdatalib.** Relevance **3/5** (a real model factory with production machines; it is a research factory, not a commercial SME).
   - "Energy consumption time series data sets for different energy carriers" (M. Frank, 2024). Hourly and 15-min electricity active power for 2023. Licence **MIT**. — [B2FIND](https://b2find.eudat.eu/dataset/da5710a4-82e8-5f3e-b001-f2a4bfe7e0e3); TUdatalib handle 4285 (not fetched directly)
   - "Low Voltage Main Distribution Board" data (R. Zink, 2025). **Hourly** kW at the main LV board plus weather, 2024-05-22 to 2025-05-26. Licence CC BY 4.0. — [TUdatalib 4840](https://tudatalib.ulb.tu-darmstadt.de/handle/tudatalib/4840) (from the search summary, not fetched)
   - Supplementary material (B. Ioshchikhes, 2025): a 1-second sample of 5 machines on the production line, CC BY 4.0, machine level. — (search summary; TUdatalib 4396.2)
   - Flag: details come from search snippets. The landing pages were not opened individually.

6. **KIT SPARK: High-resolution energy data from a Sustainable Production Area in Karlsruhe.** Relevance **2/5** (machine level at 5 s, not a site-level SME grid connection; successor to HIPE).
   - More than 74 billion data points at 5-second resolution over up to 7 years. 22 industrial machines plus one PV system, with up to 190 quantities per device. Includes weather, price and emission factor data. Published in *Scientific Data* vol. 13 on 2026-03-03. Dataset DOI 10.35097/bjdg3m3rg5jv3skk, CC BY 4.0, about 76 GB tar. — [KIT publication record](https://publikationen.bibliothek.kit.edu/1000191069), [B2FIND](https://b2find.eudat.eu/dataset/df599b56-16a9-576a-b4b6-a132c12d3c86), [GitHub](https://github.com/JonasSievers/SPARK-High-resolution-energy-data-from-a-Sustainable-Production-Area-in-Karlsruhe)
   - The GitHub README may still say "released upon publication", so check its status there.

**B. Many-site datasets (need checking before use)**

7. **OFFIS: "5359 industrial VEA load profiles".** Relevance **3/5 if measured; unverified**.
   - https://zenodo.org/records/13734730, CC BY 4.0, OFFIS e.V. (P. H. Tiemann), 2024. — [Zenodo](https://zenodo.org/records/13734730)
   - Files: `load_profiles_tabsep.csv` (970 MB), `hlt_profiles_tabsep.csv` (377 MB), and master data with zip code, grid level and grid fee. It supplements Energy Conversion and Management doi 10.1016/j.enconman.2020.112539. — [Zenodo](https://zenodo.org/records/13734730)
   - The landing page does not say whether the profiles are measured, nor the resolution or period. "VEA" (Bundesverband der Energie-Abnehmer, the German industrial energy buyers' association) suggests real customer load curves from German industrial members, but **this is unverified**. Read the Readme.md and the paper. If measured, this could be the largest open German industrial set.

8. **ESTSS (Energy System Time Series Suite), Leibniz Univ. Hannover (S. Günther).** Relevance **1/5**.
   - https://zenodo.org/records/10213145, CC BY-SA 4.0. Contains "declustered" load time series, 1,000 steps each, in sets of 64 to 4,096 series. — [Zenodo](https://zenodo.org/records/10213145)
   - These are processed or synthetic-like series, so not usable as real site curves.

9. **Schneider Electric EMSx.** Load and PV for 70 anonymised industrial and commercial sites, listed in the TUM-EMT Open Energy Data Collection. — [TUM-EMT collection](https://collab.dvb.bayern/spaces/TUMenmantech/pages/557810667/TUM-EMT+Open+Energy+Data+Collection). Licence, country and resolution are **not verified** here.

**C. EU project outputs**

- **MAGNITUDE (H2020):** "Normalized profile of industrial demand response". A normalised profile based on one Austrian industrial facility in 2019, published as a spreadsheet in the EU Open Research Repository. — [Zenodo 5031918](https://zenodo.org/records/5031918). Relevance **1-2/5** (normalised, so no absolute kW).
- Searches for open datasets from **FLEXIGRID, eDREAM, PLATOON, INTERRFACE and iFLEX** found nothing on Zenodo. — [search result summary; no project records surfaced](https://zenodo.org/records/5031918)
- **Kopernikus SynErgie (BMBF):** the project pages describe its aim of up to 20 GW of industrial flexibility and its load-forecasting work. No public load-data release was found. — [Kopernikus SynErgie](https://www.kopernikus-projekte.de/en/projects/synergie), [SynErgie whitepaper](https://www.kopernikus-projekte.de/lw_resource/datapool/systemfiles/cbox/1801/live/lw_datei/synergie-whitepaper-industrial-flexibility-options.pdf)
- A synthetic-load-profile paper states that high-resolution industrial electricity demand data is generally lacking "due to a lack of open-source data". The *Scientific Data* EWELD paper also notes that public industrial load datasets are limited, and cites the KIT 50-plant set as the German SME source. — [OUCI listing](https://ouci.dntb.gov.ua/works/4Oav5xW9), [EWELD, Sci Data](https://www.nature.com/articles/s41597-023-02503-6)

**D. Standard and synthetic industrial profiles (German)**

- **BDEW Standardlastprofile Strom.** In 2025 BDEW published new profiles marked "NEU 2025". They are based on 2018-2023 data, use 12 monthly seasons (previously 3), have 3 day types (weekday, Saturday, Sunday/holiday) and are normalised to 1 million kWh/year. Grid operators may keep using the 1999 profiles (G0-G6, from VDEW M-32/99), switch to the new ones, or mix. — [BDEW SLP page](https://www.bdew.de/energie/standardlastprofile-strom/), [BDEW Anwendungshilfe 2025-03-17](https://bdew.de/media/documents/2025-03-17_AWH_Aktualisierte_SLP_Strom_2025_Ver%C3%B6ffentlichung.pdf)
- Stromnetz Berlin still maps "Gewerbe allgemein" to the 1999 G0 profile for 2026, so adoption varies. — [Stromnetz Berlin 2026](https://www.stromnetz.berlin/files/globalassets/dokumente/netz-nutzen/lastprofile/Informationen-Standardlastprofile-Berlin-2026.pdf)
- G1 is "Gewerbe werktags 8–18 Uhr" (workshops, offices and similar). The 1999 G-profiles can be generated in Python with oemof **demandlib** (`bdew` module). — [demandlib docs](https://demandlib.readthedocs.io/en/latest/bdew.html)
- SLPs are meant for consumers below about 100,000 kWh/year without load metering, so they are aggregate-statistical and smooth. They are unsuitable for testing peak shaving, because they have no 15-min spikes.
- The names of the new 2025 commercial profiles (e.g. "G25") and their shapes were **not verified**. Download the Anwendungshilfe and the profile workbook from bdew.de.
- **FfE DemandRegio:** regression-based electricity load profiles for 32 industrial and commercial sub-sectors in Germany (Seim et al. 2020), derived from metered data. Available via the FfE DemandRegio database (REST API, opendata.ffe.de) or on request. These are sector-average profiles, not single sites. — [Seim et al. 2020 PDF on Zenodo](https://zenodo.org/records/4576494/files/Seim%20et%20al.%20(2020)%20-%20Regression-based%20electricity%20load%20profiles%20of%2032%20industrial%20and%20commercial%20sub-sectors%20in%20Germany.pdf)
- Fraunhofer ISI has a one-year 2018 iron-and-steel load profile on Zenodo. That is heavy industry, out of the SME scope, and the record was not opened. — (search summary, [Zenodo search result](https://zenodo.org/records/15747261); record number unverified)
- IND-E method (dissertation): generates 15-min annual electricity and heat profiles for industrial plants from device categories and normalised weekday/weekend profiles. This is synthetic. — [d-nb.info](https://d-nb.info/1276737696/34)

### Inferences
- For a Swedish SME pitch, the KIT 50-plant set is the strongest "real factory" evidence base. It has 25 sites in the 50 kW-2 MW band, full-year 15-min data, CC BY 4.0, and it is only 10 MB, so it can go straight into the billing engine. Combine it with CINELDI (Nordic, hourly) for a Northern European angle.
- OFFIS/VEA (5,359 profiles) may be a much larger real German set. It is worth one hour of checking the Readme.
- EU H2020 industrial demand-response projects generally did not publish raw site load curves. Pilot data stayed under NDA, and outputs are normalised profiles or reports.

### Gaps
- Sectors of KIT sites: not published. The Braeuer papers might describe them; not checked.
- OFFIS VEA dataset: whether it is measured, plus its resolution and period, are unverified.
- ETA-Fabrik and SPARK landing pages were not fetched individually. Details come from search summaries and repository metadata.
- No open dataset was found on the Open Energy Platform (OEP) or the OEP databus for single industrial sites. This was not checked directly on openenergy-platform.org.
- CORDIS deliverable lists and BRIDGE data-management reports were not reviewed within the tool budget. ODYSSEUS, InterConnect, IndustReWARD, ESPRIT, OPEN ENTRANCE, FlexSUS, DR-BOB, SmartEnCity and DigiPrime were not individually checked. No dataset from them surfaced in the searches.
- Fraunhofer ISE/IPA, HTW Berlin, RWTH and Stadtwerke open data portals were not individually searched.

## Q2: When do SME / industrial site peaks happen (morning start-up vs midday overlap)?

### Takeaway
I found no published German or EU study that directly quantifies the timing of SME factory peaks. My own analysis of the KIT 50-plant data shows that peaks cluster **mid-morning to early afternoon (09:00-13:00)**, not at the 06:00-08:00 start-up. Monthly peaks for the 25 sites between 50 kW and 2 MW have a **median at 11:00**. About 51% fall between 09:00 and 13:00, 18% between 07:00 and 09:00, and only 5% before 07:00. That supports the "midday overlap" hypothesis. A minority of sites (for example 2016 LG 1 at 07:45, and LG 17/18 around 08:00-08:45) do peak at start-up.

### Cited Findings
- Analysis of [KIT Zenodo 3899018](https://zenodo.org/records/3899018). Monthly maxima for 25 sites (50 kW-2 MW peak), 300 site-months, with timestamps shifted to interval start:
  - 00-05: 4
  - 05-07: 11
  - 07-09: 55
  - 09-11: 78
  - 11-13: 76
  - 13-15: 45
  - 15-17: 14
  - 17-19: 10
  - 19-24: 7
  - Median 11:00. Most monthly peaks of the larger 2016 sites fall on weekdays (shares of 0.67-1.0). The smaller 2017 sites have more weekend monthly peaks (0.5-0.9 weekday share). Script: `/private/tmp/claude-501/s/505446389214/scratchpad/kit_an.py` (temporary).
- Per-site median monthly-peak hour, 2016 sites in the band:
  - Around 08:00-10:00: LG 1 (07:45), LG 16, LG 17, LG 18, LG 19
  - Around 10:00-12:30: LG 2, LG 3, LG 5, LG 7, LG 9, LG 14, LG 20
  - Afternoon: LG 8 (15:00), LG 10, LG 12 (15:00)
  - Source: [KIT Zenodo 3899018](https://zenodo.org/records/3899018)
- An illustrative (not measured) manufacturing model day shows the 15-min peak at 08:00 (210 kW) at production start. — [optum-eba "Der Lastgang in der Fabrikation"](https://optum-eba.de/en/der-lastgang-in-der-fabrikation/)
- A German demand-response potential study assumed that industrial cooling is reduced by 50% during morning peak hours. This is a modelling assumption. — [arXiv 2009.05122](https://arxiv.org/pdf/2009.05122)
- German practice guidance: peak management pays off for firms with demand-charge tariffs from roughly 500-1,000 kW. Example: 70 €/kW × 50 kW peak reduction = €3,500/yr. Shifting machine operating times and using soft-start or frequency converters avoid peaks. — [IHK Schleswig-Holstein](https://www.ihk.de/schleswig-holstein/innovation/energie/energieeffizienz/lastmanagement-kmu-betrieblich-4517540), [IHK Bodensee-Oberschwaben](https://www.ihk.de/bodensee-oberschwaben/innovation/energie/energieeffizienz/stromlastspitzen-reduzieren-und-netzentgeltkosten-senken-6363184)
- A FHNW study (Aargau, CH) found that a high peak-to-base-load ratio improves the PV and battery peak-shaving business case. — [FHNW](https://irf.fhnw.ch/bitstreams/dc66899e-ad9d-469f-bd40-da0f915e4d90/download)

### Inferences
- The KIT finding is consistent with the CoSSMic and HIPE analysis already in the repo ("peaks are midday overlaps"). Peaks arise when several loads run together during the core shift (late morning), more than from start-up inrush. 15-min averaging also smooths out short inrush spikes.
- For the pitch: "your peak is usually set between 09:00 and 13:00 on a weekday, when machines overlap" is supported by 25 real German SMEs. "Start-up spikes" applies to a minority of sites (about 20% of monthly peaks fall 07:00-09:00).

### Gaps
- No peer-reviewed German or EU study explicitly measuring SME peak timing was found. The KIT result is my own analysis and should be presented as such.
- KIT data timestamps are assumed interval-ending, so a 15-min offset is possible. The timezone and DST handling look like local time ("a"/"b" suffixes on the DST hours).
- Swedish SE4 sites may peak differently in winter because of electric heating loads, which this German data does not capture.
