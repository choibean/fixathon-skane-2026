# EU data and API screen for the load-shifting product

Date: 2026-12-12. Scope: EU plus Nordics, UK, Norway, Switzerland.
Tested = one unauthenticated curl on 2026-12-12 (HTTP status shown). "no" = not tested or could not be tested. "200 (page)" means a website responded, not necessarily a data endpoint.
Already in use (not listed as new): ENTSO-E day-ahead via Rebase Grid API, SMHI, Open-Meteo (forecast, archive, flood), JRC hydro DB, OSM (Geofabrik), UCI steel plant. The Fixathon catalogue also already lists OPSD time series, Ember monthly, Eurostat Sankey, UCI appliances and Rebase load/generation/flows. Those are only mentioned below where the live API adds something.
Licence notes are from the provider pages as far as I could confirm. Check before any paid launch.

## Top 10 to use now

1. Energinet Energi Data Service (api.energidataservice.dk). Free, no key, tested 200. Gives day-ahead (15 min), imbalance price, mFRR/aFRR capacity prices, 5-min CO2, and DatahubPricelist (DK grid tariffs). Best single open API for the demo and for DK expansion.
2. Energy-Charts API (api.energy-charts.info). Free, no key, tested 200 for SE4 15-min price and SE generation. Fast second source for prices and generation across EU bidding zones. CC BY 4.0.
3. Eurostat API, nrg_pc_205 (non-household electricity prices by band and tax). Free, tested 200. Gives the energy-cost benchmark per country for the market-size slide and the "savings per kWh" argument in every EU country.
4. Svenska kraftnät Mimer (mimer.svk.se). Free, site tested 200. FCR/aFRR/mFRR volumes and prices for SE1-SE4. Needed for the "pooled flexibility later" story. I could not confirm a documented JSON API URL, so check the page for the export links.
5. eSett open data (api.opendata.esett.com). Free, responds 200 with date params (my SE4 query returned an empty list, so the area code needs checking). Imbalance prices and volumes for the Nordics. Already partly matched by our grid_stress folder.
6. Fingrid open data (data.fingrid.fi). Free key, unauthenticated call returns 401. Finnish load, reserve prices, emissions. Good for a Finland expansion slide and for regulation prices.
7. Eurostat SBS and energy balance (sbs_sc_ovw, nrg_bal_c). Free, tested 200. Number of SMEs by NACE and country, plus industrial final electricity use. Feeds the TAM per country.
8. DWD open data, MET Norway, DMI, FMI. Free, tested 200 each. National weather forecasts and observations for the load forecast model per country. MET Norway needs a User-Agent header.
9. HIPE industrial dataset (KIT, DOI 10.5281/zenodo.14054775). CC BY 4.0, 5-second data from 11 machines of a production plant. Best open per-machine industrial load for the digital twin. Zenodo record found by search, not tested by curl.
10. Copernicus CAMS solar radiation and ERA5 (CDS/ADS). Free account and key, catalogue tested 200. Long weather history for training the forecast anywhere in the EU, and solar for sites with PV.

Honest note: the product is a per-factory forecast. None of the open data replaces one real customer meter export. Most items below are context features (price, weather, CO2) or market-size inputs.

## 1. Electricity prices and markets

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Energy-Charts price API | Fraunhofer ISE (data from SMARD/ENTSO-E) | Day-ahead prices by bidding zone (e.g. SE4) | EU bidding zones | 15 min | free, no key | CC BY 4.0 (Bundesnetzagentur / SMARD.de) | https://api.energy-charts.info/price?bzn=SE4&start=2026-12-10&end=2026-12-11 | yes: 200, returned data | Backup price source, easy EU roll-out |
| Energi Data Service DayAheadPrices | Energinet (DK TSO) | Day-ahead prices for DK1, DK2 and neighbouring zones incl. DE | DK plus neighbours | 15 min | free, no key | Energinet open data terms (free use, credit source; confirm) | https://api.energidataservice.dk/dataset/DayAheadPrices | yes: 200 | DK demo, zone comparison |
| Energi Data Service ImbalancePrice | Energinet | Imbalance prices DK1/DK2 | DK | 1 h (as returned) | free, no key | as above | https://api.energidataservice.dk/dataset/ImbalancePrice | yes: 200 | Grid-stress signal for DK |
| Energi Data Service mFRR / aFRR capacity | Energinet | Reserve capacity prices and volumes | DK, Nordic aFRR | 1 h | free, no key | as above | https://api.energidataservice.dk/dataset/mFRRCapacityMarket and /AfrrReservesNordic | yes: 200 both | Flex-revenue estimates |
| Elering Dashboard API | Elering (EE TSO) | Day-ahead prices for EE, LV, LT, FI | Baltics, FI | 15 min | free, no key | open data, credit Elering (confirm) | https://dashboard.elering.ee/api/nps/price?start=...&end=... | yes: 200, returned data | Baltic/FI prices without a key |
| Nord Pool Data Portal API | Nord Pool | Official day-ahead and intraday prices, volumes | Nordics, Baltics, EU | 15 min / hourly | paid or licensed (market data service) | Commercial licence, no redistribution without agreement | https://data-api.nordpoolgroup.com/ (swagger page) | yes: 200 (docs page only) | Do not build on it. Use ENTSO-E data instead |
| EPEX SPOT market data | EPEX SPOT | Day-ahead and intraday prices | DE, FR, NL, BE, AT, CH, GB, Nordics | 15 min | paid (public site shows delayed charts) | Commercial, redistribution restricted | https://www.epexspot.com/en/market-data | yes: 403 | Dead end for free use. Intraday via Energy-Charts if needed |
| ENTSO-E Transparency REST API (direct) | ENTSO-E | Day-ahead, load, forecast load, generation, flows, unavailability, balancing | All EU TSOs | 15-60 min | free, security token by email request | ENTSO-E terms: free use, source credit, check redistribution | https://web-api.tp.entsoe.eu/api (guide on transparency.entsoe.eu) | no: base URL not reachable from my network; portal 200 (page) | We use it via Rebase. Get own token for intraday/unavailability and cut dependency |
| eSett Open Data | eSett Oy (Nordic imbalance settlement) | Imbalance prices, volumes, balancing energy | SE1-4, NO, FI, DK | 15 min / 1 h | free, no key | open data, credit eSett (confirm) | https://api.opendata.esett.com/EXP14/Prices (params start, end, mba) | yes: 200, empty list for my SE4 test | Imbalance signal. Fix area code (mba) before use |
| Svenska kraftnät Mimer | Svenska kraftnät | FCR-N/D, aFRR, mFRR prices and volumes, SE areas | SE | 1 h | free | SvK open data (confirm licence) | https://mimer.svk.se/ | yes: 200 (page) | Flex-market value in SE4. API URL not confirmed |
| Fingrid Open Data | Fingrid (FI TSO) | Reserve prices, imbalance, load, generation, emissions | FI | 3 min to 1 h | free API key | CC BY 4.0 (stated on Fingrid open data pages, confirm) | https://data.fingrid.fi (API under /api, key in header) | yes: 401 without key | Finland roll-out and regulation prices |
| Statnett driftsdata | Statnett (NO TSO) | Live production, consumption, exchange by area | NO plus neighbours | near real time | free, no key | NLOD or open (confirm) | https://driftsdata.statnett.no/restapi/ProductionConsumption/GetLatestDetailedOverview | yes: 200, returned JSON | NO live grid context. Historical series need Statnett data portal (not checked) |
| Elexon BMRS API | Elexon (GB) | Market index price, imbalance (system) prices, volumes | GB | 30 min | free (key optional) | Elexon open licence (confirm) | https://data.elexon.co.uk/bmrs/api/v1/datasets/MID | yes: 200, returned data | UK expansion price and imbalance |
| OMIE file access | OMIE | Iberian day-ahead and intraday results | ES, PT | 15 min / 1 h | free files | OMIE terms: reuse with credit (confirm) | https://www.omie.es/en/file-access-list | yes: 200 (page) | Iberia roll-out |
| Red Eléctrica apidatos | REE (ES TSO) | Prices, demand, generation | ES | 1 h | free, no key | open (confirm) | https://apidatos.ree.es/en/datos/mercados/precios-mercados-tiempo-real | yes: 200 | ES live data |
| GME (Italy) | Gestore Mercati Energetici | Italian day-ahead (PUN, zonal) | IT | 1 h / 15 min | free files, registration for some | GME terms (confirm) | https://www.mercatoelettrico.org/en/ | yes: 200 (page) | IT roll-out, low priority |
| Regelleistung.net | German TSOs | FCR/aFRR/mFRR tender results (DE, AT, partly CH) | DE, AT | 4 h blocks | free site, API access needs registration | open with credit (confirm) | https://www.regelleistung.net/ | yes: 200 (page) | Flex revenue benchmark for pooled-flex story in DE |

## 2. Grid and congestion

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Energy-Charts public_power | Fraunhofer ISE | Generation by type, load, per country | EU | 15 min | free, no key | CC BY 4.0 | https://api.energy-charts.info/public_power?country=se | yes: 200, returned data | Grid mix and residual load features |
| Energy-Charts cross-border flows | Fraunhofer ISE | Cross-border electricity trade per country | EU | 15 min | free, no key | CC BY 4.0 | https://api.energy-charts.info/cbet?country=de | yes: 200 | Congestion proxy between zones |
| Energy-Charts signal | Fraunhofer ISE | Traffic-light "grid signal" for renewable share (DE) | DE | 15 min | free, no key | CC BY 4.0 | https://api.energy-charts.info/signal?country=de | yes: 200 | Example of a simple operator signal. DE only |
| Elia Open Data | Elia (BE TSO) | Load, imbalance, congestion, reserve datasets (110 datasets) | BE | 1-15 min | free, no key | CC BY 4.0 style open licence (confirm per dataset) | https://opendata.elia.be/api/explore/v2.1/catalog/datasets | yes: 200, returned catalog | BE roll-out, flex product data |
| RTE ODRE open data | RTE (FR TSO) | eCO2mix, consumption, generation, regional data (184 datasets) | FR | 15-30 min | free, no key | Licence Ouverte / Etalab | https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets | yes: 200, returned catalog | FR load context and CO2 |
| ENTSO-E unavailability and congestion documents | ENTSO-E | Outages, planned outages, congestion income | EU | event based | free token | ENTSO-E terms | https://transparency.entsoe.eu/ (REST docs on same site) | no (token needed) | Stress signal. Low value for a single factory |
| ENTSOG transparency API | ENTSOG | Gas flows and capacities | EU | daily | free, no key | open (confirm) | https://transparency.entsog.eu/api/v1/operators | yes: 200 | Only if we add gas-fired processes. Skip for now |
| GIE AGSI/ALSI | Gas Infrastructure Europe | Gas storage and LNG levels | EU | daily | free key | GIE terms | https://agsi.gie.eu/api | yes: 200 | Gas-price risk context. Low priority |
| NODES | NODES (Nordic flex marketplace) | Local flex market for DSO congestion | NO, SE, DE, FR, UK pilots | n/a | marketplace, no public data API found | Commercial | https://nodesmarket.com/ | yes: 200 (page) | Partner route for selling flex. No data feed |
| Piclo Flex | Piclo (UK) | DSO flexibility procurement platform | UK | n/a | account on platform, no open API found | Commercial | https://picloflex.com/ | yes: 200 (page) | UK later. Partner route |
| GOPACS | TenneT, Alliander, Enexis and others (NL) | Congestion trading platform, connects to intraday | NL | n/a | participant access, no open API found | Commercial | https://www.gopacs.eu/ | yes: 200 (page) | NL later. Partner route |
| EPEX Localflex | EPEX SPOT | Local flex trading platform | DE and pilots | n/a | participants only | Commercial | https://www.epexspot.com/en/localflex | yes: 403 | Not usable as data. Partner route |
| TenneT market data | TenneT NL/DE | Imbalance, grid data | NL, DE | 1-15 min | public site blocked for me; API needs key | TenneT terms | https://api.tennet.eu/ , https://www.tennet.eu/market-and-system-data | yes: 403 both | Unconfirmed. Use ENTSO-E and Netztransparenz instead |
| Netztransparenz | German TSOs | Balancing energy prices, redispatch, grid data for DE | DE | 15 min | free site, API needs registration | DE TSO terms (confirm) | https://www.netztransparenz.de/ | yes: 200 (page) | DE expansion, imbalance prices |
| Ellevio / E.ON / Netze BW (DSO) | DSOs | Own tariff pages, no open grid data feed found | SE, DE | n/a | web pages | n/a | https://www.ellevio.se/ , https://www.netze-bw.de/ | Ellevio 200, Netze BW 200, E.ON SE 403 (all pages) | Tariff source only (see section 3). No API found |

## 3. Grid tariffs

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Energinet DatahubPricelist | Energinet | DK grid and system tariffs by network company (incl. time-of-day charges) | DK | per tariff period | free, no key | Energinet open data | https://api.energidataservice.dk/dataset/DatahubPricelist | yes: 200, returned records | Only machine-readable DSO tariff API I found. Great for DK demo |
| Swiss ElCom tariff portal | ElCom (CH regulator) | Electricity tariffs per municipality and category, with open linked data | CH | yearly | free, no key | Swiss open government data | https://www.strompreis.elcom.admin.ch/ and SPARQL at https://lindas.admin.ch/sparql | yes: 200 both (pages) | CH roll-out. Query format not tested |
| Ei (Sweden) grid tariff data | Energimarknadsinspektionen | Revenue caps and network fees reports. No machine-readable per-DSO tariff API found | SE | yearly | free reports | Swedish public information | https://www.ei.se/en | yes: 200 (page) | Dead end for API. Keep hand-collected tariffs from notes/tariffs_and_factcheck.md |
| ACER market monitoring (network tariffs) | ACER | Reports on network tariff design across EU | EU | yearly reports | free PDFs | EU reuse (CC BY 4.0 policy) | https://www.acer.europa.eu/ | yes: 200 (page) | Evidence for pitch only. Not machine-readable |
| German DSO price sheets (Preisblätter) | Each Verteilnetzbetreiber (e.g. Netze BW) | Capacity and energy price sheets per DSO. Collected in commercial tools (e.g. Verivox/ene't), no open EU dataset found | DE | yearly | web or PDF | per DSO | https://www.netze-bw.de/ | yes: 200 (page) | Manual or scraped. Treat as gap |
| Eurostat nrg_pc_205 (price components) | Eurostat | Price split: energy, network, taxes | EU | half-yearly | free | CC BY 4.0 | see category 8 | yes: 200 | Network share of the bill per country |

Regulation risk to check: a Regelrådet note says Ei proposed removing the requirement for power-based fees (effektavgifter) planned for 2027. This is from a search snippet, not read in full. It changes the SE pitch, so confirm.

## 4. CO2 and grid carbon intensity

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Electricity Maps API | Electricity Maps | Carbon intensity, mix, forecast per zone | 200+ zones | 1 h (15 min on paid) | free tier key, paid for commercial | Free tier non-commercial; commercial needs paid plan | https://api.electricitymap.org/v3/carbon-intensity/latest?zone=SE-SE4 (docs at portal.electricitymaps.com) | yes: 401 without key; docs page 403 | CO2 label on advice. Check licence before commercial use |
| Electricity Maps open data portal | Electricity Maps | Yearly hourly CO2 per zone, free download | many zones | 1 h | free download, CC BY 4.0 (as I recall, not confirmed) | CC BY 4.0 (confirm) | https://app.electricitymaps.com/ data portal; the direct CSV URL I guessed did not respond | no: guessed URL failed | Possible static history. Locate real link first |
| Energinet CO2Emis | Energinet | 5-min CO2 intensity DK1/DK2 | DK | 5 min | free, no key | Energinet open data | https://api.energidataservice.dk/dataset/CO2Emis | yes: 200 | CO2 for DK |
| Energinet DeclarationGridmix | Energinet | Hourly grid mix declaration for CO2 reporting | DK | 1 h | free, no key | Energinet open data | https://api.energidataservice.dk/meta/dataset/DeclarationGridmix | yes: 200 (metadata) | Scope 2 reporting feature |
| GB Carbon Intensity API | NESO | Actual and forecast CO2 intensity, regional | GB | 30 min, 48 h forecast | free, no key | CC BY 4.0 | https://api.carbonintensity.org.uk/intensity | yes: 200, returned data | UK CO2. Good example of forecast API |
| Fingrid emissions datasets | Fingrid | Production and consumption emission factors | FI | 3 min to 1 h | free key | see Fingrid | https://data.fingrid.fi | yes: 401 without key | FI CO2 |
| Energy-Charts generation mix | Fraunhofer ISE | Generation by source, usable to compute our own CO2 | EU | 15 min | free | CC BY 4.0 | https://api.energy-charts.info/public_power | yes: 200 | Build own intensity for any country without a key |
| Ember data API | Ember | Monthly and yearly generation and carbon intensity | EU, world | monthly | free key | CC BY 4.0 | https://ember-energy.org/data/api/ | yes: 200 (page); API call with test key 403 | Already in catalogue as monthly CSV. Use CSV, skip API |

## 5. Weather and forecasting inputs

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Open-Meteo ensemble API | Open-Meteo | Ensemble forecasts (ICON, ECMWF) for uncertainty bands | global | 1 h | free non-commercial, paid for commercial | CC BY 4.0, commercial use needs paid plan | https://ensemble-api.open-meteo.com/v1/ensemble | yes: 200 | Confidence band on peak risk. Already have base API |
| DWD open data | Deutscher Wetterdienst | Forecasts (ICON), observations, radar | DE, Europe grid | 1 h | free, no key | DWD open data (GeoNutzV, credit) | https://opendata.dwd.de/weather/ | yes: 200 | DE weather |
| Bright Sky | Open-source wrapper of DWD | JSON weather API from DWD | DE | 1 h | free, no key | DWD terms | https://api.brightsky.dev/current_weather?lat=52&lon=7.6 | yes: 200 | DE quick access |
| DMI open data | Danish Met Institute | Observations, forecasts (metObs, EDR) | DK | 10 min / 1 h | free, key needed for some | CC BY 4.0 | https://opendataapi.dmi.dk/v2/metObs/collections | yes: 200 | DK weather |
| FMI open data | Finnish Meteorological Institute | WFS observations and forecasts | FI | 10 min / 1 h | free, no key | CC BY 4.0 | https://opendata.fmi.fi/wfs?service=WFS&version=2.0.0&request=getFeature&storedquery_id=fmi::observations::weather::simple | yes: 200 | FI weather |
| MET Norway Locationforecast | MET Norway | Point forecasts | NO, Nordics, Europe | 1 h | free, User-Agent required | CC BY 4.0 / NLOD | https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=55.6&lon=13.0 | yes: 200 | Second forecast model for SE4 |
| ECMWF open data | ECMWF | IFS/AIFS open forecasts (GRIB) | global | 6 h steps, 0.25 deg | free, no key | CC BY 4.0 | https://data.ecmwf.int/forecasts/ | yes: 200 (listing) | Only if we run our own weather pipeline. Open-Meteo covers it |
| Copernicus CDS (ERA5, ERA5-Land) | ECMWF / Copernicus | Reanalysis history since 1940 | global | 1 h, 0.25 deg (9 km Land) | free account and key | Copernicus licence, commercial use allowed with credit | https://cds.climate.copernicus.eu/ (catalogue API tested) | yes: 200 | Long training history. Open-Meteo archive already wraps ERA5 |
| Copernicus ADS (CAMS solar radiation) | ECMWF / Copernicus | Clear-sky and all-sky irradiance time series | Europe, Africa | 1 min to 1 h | free account and key | Copernicus licence | https://ads.atmosphere.copernicus.eu/datasets/cams-solar-radiation-timeseries | yes: 200 (page) | Solar for factories with PV later |
| PVGIS API | EU JRC | Hourly irradiance and PV output | Europe, Africa, Asia | 1 h | free, no key | EU reuse, credit JRC | https://re.jrc.ec.europa.eu/api/v5_3/seriescalc | yes: 200 | JRC already used. Add PV output for solar sizing |

## 6. Industry and firm data

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Eurostat SBS (sbs_sc_ovw) | Eurostat | Enterprise counts, employment, turnover by NACE and size class | EU, EFTA | yearly | free, no key | CC BY 4.0 | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_sc_ovw | yes: 200 | SME manufacturer counts per country for TAM |
| Eurostat energy balance (nrg_bal_c) | Eurostat | Final electricity use by sector and sub-sector | EU | yearly | free, no key | CC BY 4.0 | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_bal_c | yes: 200 | Industrial electricity GWh per country |
| Eurostat greenhouse gas (env_air_gge) | Eurostat | Emissions by NACE | EU | yearly | free | CC BY 4.0 | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/env_air_gge | yes: 200 | Optional CO2 impact slide |
| SCB PxWeb API | Statistics Sweden | Industry, energy use, firm counts by region and SNI | SE | yearly / monthly | free, no key | CC0 (SCB open data policy, confirm) | https://api.scb.se/OV0104/v1/doris/en/ssd/ and https://statistikdatabasen.scb.se/api/v2/config | yes: 200 both | Count SE4 manufacturers by size. Energy use by SNI |
| Statistics Norway (SSB) API | SSB | Industry and energy tables | NO | yearly | free | NLOD | https://data.ssb.no/api/v0/en/table/ | yes: 200 | NO TAM |
| Statistics Denmark API | DST | Industry and energy tables | DK | yearly | free | open, credit DST | https://api.statbank.dk/v1/subjects?lang=en&format=JSON | yes: 200 | DK TAM |
| Statistics Finland PxWeb | Statistics Finland | Industry and energy tables | FI | yearly | free | CC BY 4.0 | https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/ | yes: 200 | FI TAM |
| EU Industrial Emissions Portal (E-PRTR) | EEA | Large industrial sites, location, activity, emissions | EU | yearly | free download | EEA reuse (CC BY 4.0 policy) | https://industry.eea.europa.eu/ (EEA data hub https://www.eea.europa.eu/en/datahub) | yes: 503 for industry portal; datahub 200 | Only large plants (not SME). Useful for later big-industry segment. Portal was down on test |
| Brønnøysund Enhetsregisteret | Brreg (NO) | Public company register incl. NACE, employees | NO | live | free, no key | NLOD | https://data.brreg.no/enhetsregisteret/api/enheter | yes: 200, returned data | Lead lists by NACE in NO. Public business data only |
| PRH / YTJ open data | Finnish Patent and Registration Office | Company register with industry codes | FI | live | free, no key | CC BY 4.0 | https://avoindata.prh.fi/opendata-ytj-api/v3/companies | yes: 200 | FI lead lists |
| OpenCorporates API | OpenCorporates | Cross-country company search | global | live | key, paid for commercial | share-alike open licence, commercial paid | https://api.opencorporates.com/v0.4/companies/search | yes: 401 without key | Skip for demo. Paid |
| GLEIF LEI API | GLEIF | Legal entity records for firms with an LEI | global | live | free, no key | CC0 | https://api.gleif.org/api/v1/lei-records | no: returned no status in my test | Few SMEs have an LEI. Low value |
| Sweden Bolagsverket open data | Bolagsverket | Company data (value-added API) | SE | live | agreement needed | n/a | https://data.bolagsverket.se/ | yes: unreachable | Unconfirmed. SE lead lists need a different route |
| Danish CVR, UK Companies House | Erhvervsstyrelsen / UK | Company registers | DK, GB | live | CVR API blocked (403), Companies House needs free key (401) | open data with terms | https://cvrapi.dk/ , https://api.company-information.service.gov.uk/ | yes: 403 and 401 | Possible lead lists. Needs key or registration |

## 7. Load profile and consumption datasets

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| HIPE (High-resolution Industrial Production Energy) | KIT (Germany) | Smart meter data from 11 machines and main terminal of a production plant, 3 months in 2017-18 | one DE plant | 5 s | free download (1.4 GB) | CC BY 4.0 | https://www.energystatusdata.kit.edu/hipe.php , DOI 10.5281/zenodo.14054775 | no: found by search, not curled | Best open per-machine industrial profile for the twin and disaggregation tests |
| KIT 22-machine industrial dataset | KIT | 22 industrial machines and a PV system, multi-year | DE | 5 s | free download | CC BY 4.0 (stated in search result, confirm) | via https://www.energystatusdata.kit.edu/ (exact link not confirmed) | no | Longer history for forecasting. Locate record first |
| Open Power System Data time series | OPSD | Hourly load, generation, prices for EU countries | EU | 15-60 min | free | CC BY 4.0 | https://data.open-power-system-data.org/time_series/latest/ | yes: 200, CSV range request OK | In catalogue already. Country-level load for training the shape model |
| OPSD household data | OPSD | Household and small business load | DE | 1 min to 15 min | free | CC BY 4.0 | https://data.open-power-system-data.org/household_data/ | yes: 200 | Small-commercial shape only. Low value |
| Building Data Genome 2 (BDG2) | Miller et al. (Singapore/US) | 3,053 building meters, 2 years, many sites | US and EU sites | 1 h | free | CC BY 4.0 (check repo) | https://github.com/buds-lab/building-data-genome-project-2 | yes: 200 | Commercial buildings, not factories. Pre-train forecast models |
| UK smart meter data (London households) | UK Power Networks via London Datastore | Half-hourly household smart meter data | London | 30 min | free | UK Open Government Licence | https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households | yes: 200 (page) | Household, not industrial. Skip |
| BDEW standard load profiles | BDEW (DE) | Standard load profiles incl. G (commercial), H, L | DE | 15 min | free download | BDEW, check reuse terms | https://www.bdew.de/energie/standardlastprofile-strom/ | yes: 200 (page, zip link 200) | Shape prior for sites with no meter data. Weak for shift-based plants |
| Odyssee-MURE | ADEME / EU | Energy efficiency indicators by sector and country | EU | yearly | free, some via registration | check site | https://www.odyssee-mure.eu/ | yes: 200 (page) | Benchmarks for kWh per output by sub-sector |
| UCI steel plant (in use) | UCI | 15-min load, one steel plant, 1 year | KR | 15 min | free | CC BY 4.0 | already fetched | yes (existing) | Already used |

## 8. Energy policy and regulation

| name | provider | what it gives | coverage | resolution | access | licence | endpoint/docs URL | tested? | use for us |
|---|---|---|---|---|---|---|---|---|---|
| Eurostat nrg_pc_205 | Eurostat | Electricity prices for non-household users by consumption band, with and without taxes and levies | EU, EFTA | half-yearly | free, no key | CC BY 4.0 | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_pc_205?format=JSON&geo=SE | yes: 200, updated 2026-10-19 | Benchmark price per kWh and tax share in every country. Use dimension filters (my filtered call returned 400, so check codes) |
| Eurostat nrg_pc_205_c (price components) | Eurostat | Price split by component, if available under this code | EU | half-yearly | free | CC BY 4.0 | same API, dataset code not confirmed | no | Verify code in Eurostat database before use |
| Eurostat SDMX dataflow | Eurostat | Structure of nrg_pc_205 for building queries | EU | n/a | free | CC BY 4.0 | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/dataflow/ESTAT/nrg_pc_205/latest | yes: 200 | Needed for correct filters |
| National energy tax rates | Skatteverket (SE), national tax offices | Energy tax per kWh for industry | per country | yearly | web pages | public | not found as an API | no | Gap. Hand-collect rates per country |
| EU energy taxation directive tables | European Commission | Minimum tax rates, national exemptions | EU | yearly | PDF/Excel | EU reuse | not confirmed | no | Pitch evidence only |

## Not useful / dead ends

- Nord Pool and EPEX direct market data: licensed, redistribution limited. Use ENTSO-E and Energy-Charts.
- NODES, Piclo, GOPACS, EPEX Localflex: marketplaces for DSO congestion. No open data API found. Only partner routes for later.
- Ei (Sweden) tariff data: no machine-readable per-DSO tariff dataset found. Pages gave 404 for the paths I tried.
- Electricity Maps API for commercial use: free tier is non-commercial. Needs a paid plan before launch.
- OpenCorporates: paid for commercial use. GLEIF: too few SMEs.
- E-PRTR / Industrial Emissions Portal: only large plants and the portal returned 503.
- BDG2, London smart meters, OPSD household: buildings and homes, not factories.
- eSett SE4 query returned an empty list. Not dead, but my area code was wrong or the window had no data.
- Unconfirmed or failed on my network: ENTSO-E base API URL, Bolagsverket data portal, National Grid ESO developer site, HIPE KIT page (old path 404), guessed Electricity Maps CSV link.

## Gaps

- A real factory meter export. No open dataset has 15-min total load for an SME plant with shift patterns. HIPE is the closest but is one plant at 5 s.
- Machine-readable DSO tariffs for SE and DE. Only Energinet (DK) and ElCom (CH) have usable sources. We keep hand-collected tariffs for SE.
- Sweden tariff reform: Ei proposal to drop mandatory power fees from 2027 (from Regelrådet snippet, not read in full). Verify before pitching peak fees as permanent.
- Per-country energy tax and grid-fee rules in one dataset. None found.
- Flex market access and prices for small loads: Mimer/Regelleistung show reserve prices, but minimum bid sizes and aggregator rules per country are in rulebooks, not data.
- Production schedule and machine state data. No public source. Comes from the customer.
- Email-free SME lead lists in Sweden (Bolagsverket access unclear).
