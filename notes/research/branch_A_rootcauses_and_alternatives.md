# Branch A: root causes (Branch 2) and what exists (Branch 5)

Research date: 2026-12-12. Written by a research agent. Output language: English.

Confidence labels: **verified** = I read the page (or extracted PDF text) and the number is stated there. **estimate** = derived, assumptions stated. **anecdote** = news quote, vendor claim, single case, or a fact I saw only in a search summary and did not read on the page.

## Summary (10 lines)
1. Big news for the pitch: in March 2026 the government dropped the rule that every grid company must charge a power fee (effektavgift) from 1 Jan 2027. It is now voluntary. Ei must change its rules by 30 Jun 2026 and report on reinstating it by 12 Apr 2027. Skåne grid companies are mixed: Kraftringen paused, Öresundskraft said it would wait (sources conflict, check Ei).
2. Industrial customers already live with capacity fees. What is new is that small and medium firms were about to get a mandatory one (Energiforsk, Jan 2026). Customer grasp of kW versus kWh is low.
3. I found NO survey of how aware Swedish SMEs are of the power fee. Closest proxies: Energiforsk and NEPP interviews, UK and Swedish SME barrier studies.
4. SME barriers are mostly organisational, not money. In a Swedish study of 14 manufacturing SMEs the top four barriers were lack of time, other priorities, slim organisation, lack of expertise. Capital was only fifth.
5. Visibility is poor. UK data (not Nordic): small manufacturers monitor mostly via bill and site meter. Only 13% of small ones monitor both usage and efficiency.
6. Audits and aid do not reach this customer. The 2020 audit aid paid 50% up to 50,000 SEK and closed 30 Apr 2020. The new aid from Oct 2026 needs at least 2.78 GWh a year. Audits are about energy saving, not start-up timing (I found no audit rule that covers timing).
7. Measured Nordic start-up-peak data is missing. What I have: a US DOE/ORNL report (demand ramps up 05:00 to 07:00 as systems switch on) and a German explainer (two 50 kW loads together give 100 kW, one after the other 50 kW).
8. Batteries: small C&I systems cost EUR 400 to 720 per kWh installed (vendor guide, Jun 2026). No independent payback found. Interviewed large grid customers called batteries too expensive.
9. Nordic startups serve other segments: Sympower (MW-scale industry, FCR-D), Flower (batteries), CheckWatt (aggregator, mostly homes and property), Ngenic/Greenely/Tibber (households), Emulate (sells to utilities). ABB/Schneider/Siemens: no public prices, aimed at larger sites.
10. Gap: nobody I found sells "when to start each machine" advice to a 20 to 200 employee factory using only meter data. Elflexibel Industri (SEK 147.5M, 2026 to 2029) is research with about 50 partners, not a product, and its page does not say SMEs are in scope.

## Branch 2: root causes

### Q1. Why do power peaks happen at SME factories?
- Plain mechanism: billing power is the highest average over a short window (15 minutes in US tariffs, one hour in Swedish ones). Anything that adds loads at the same time sets the peak.
- US Department of Energy / Oak Ridge (2022): a typical plant starts around 07:00 or earlier and demand ramps up between 05:00 and 07:00 as process equipment, HVAC and lights switch on. Demand charges can be 30% to 70% of a monthly bill (US rate structures).
- German explainer (optum-eba.de, undated, seen in search summary only): a shift-start 15-minute peak of 210 kW at 08:00. Two 50 kW systems together give 100 kW, one after the other 50 kW. This is the whole coincidence idea.
- Compressors: about 10% of company electricity (Region Örebro energy office rule of thumb; EU-wide 10% claim from a secondary source). Naturvårdsverket notes Sweden has no national key figures for end use such as compressors. Case: TIGG Corp (Arkansas) fixed a start-up peak from one compressor by adding a second on cascade control (no kW number given).
- Forklift charging: a US Clemson assessment estimates $4,184 a year saved by charging off-peak, $2,960 of it demand charges. Assumptions: 2 of 10 trucks charging at any hour, $17/kW summer, $10/kW winter, 20 kW. It is an estimate, not measured.
- Heat-up phases and defrost: I found no measured source. Keep them as engineering assumptions in notes/optimization_catalogue.md.
- Nordic measured SME data: not found. Do not claim a Nordic number in the pitch.

### Q2. Why don't SMEs fix it already?
- **Time and priorities (strongest evidence).** Jalo et al., Energies 2021: 14 Swedish manufacturing SMEs. Ranked barriers: lack of time/other priorities, non-energy tasks prioritised, slim organisation, lack of internal expertise, then capital. 6 of 14 had no energy policy, 11 gave no energy training. Sample is tiny (about 5% response), not generalisable.
- **Owner short of time / bounded rationality.** A 2017 Energies study of micro and small non-energy-intensive firms (seen in search summary only) names lack of time, other capital priorities and thin organisation.
- **Awareness and information.** Trianni, Cagno, Farné (Applied Energy 2016), 222 manufacturing SMEs in N. Italy: awareness and behavioural barriers plus economic ones are the most critical. UK 2021 survey: 34% of manufacturers and SMEs say they lack information on how to improve; 34% say it is a low priority; 51% cannot afford or finance it.
- **No visibility / submeters.** UK 2021: 51% use a basic electricity meter, 29% a smart meter, 16% automatic meter reading. Monitoring is mostly bills and the site meter. 8% of micro and 13% of small manufacturers monitor both usage and efficiency. UK data, but the pattern (bill plus one meter) matches the Swedish case where the grid portal gives hourly data.
- **Nobody owns energy / no reward for operators.** Supported indirectly by the slim-organisation and no-energy-policy findings above. I found no direct study on operator incentives. Gap.
- **Energy audits do not cover peak timing.** I found no source saying audits exclude it. What I found: audit support is about saving energy; the 2020 aid paid 50% up to 50,000 SEK for firms over 300 MWh a year; Swedish audit programme implementation rates reported at roughly 40% to 53% in secondary sources (not read on page). A US NYSERDA text says energy efficiency does not by itself guarantee a lower peak (seen in summary only).
- **Tariffs too complex.** Energiforsk (Jan 2026): complex tariffs, low kW/kWh understanding and fairness worries weaken power fees. Ei's own consultation (Nov 2025) says information from grid companies needs improving and harmonising. Roughly 170 grid companies design their own tariffs (Företagarna).
- **Large customers' view (NEPP 2024, six large grid customers).** They have worked on energy efficiency, not power efficiency; many have long-term price hedges and no hourly contracts, so only the grid power component pushes peak cutting; batteries seen as too expensive; flexibility limited by the operation. These are large users, so SMEs are probably less equipped (my inference).

### Q3. How aware are Swedish SMEs of power tariffs?
- No survey found. Proxies only.
- Energiforsk (Jan 2026): understanding of kWh versus kW is low (mostly households); large users are used to capacity fees; SMEs are the new group. Grid companies interviewed said first reaction to the fee is reluctance and understanding grows with explanation.
- A study of a mandatory power component for small business customers in Sweden (Öhrlund et al., cited in the Energiforsk report) found about 7.4% lower use on average, growing over time. Link between size of incentive and response was weak.
- Företagarna member surveys in 2026 ask about electricity tax, not tariffs. Svenskt Näringsliv's 2022 report is about prices, not tariffs.
- Pitch implication: say "we found no survey" instead of inventing an awareness percentage.

## Branch 5: what exists and why it has not solved it

| Option | What it does | Price level | Target | Why a 20 to 200 employee manufacturer usually does not use it |
|---|---|---|---|---|
| Energy audit (energikartläggning) | One-off site review with measure list | Energy Agency guidance (older): about 40,000 SEK for 300 to 499 MWh/yr, 60,000 for 500 to 1,999 MWh. 2020 aid 50% up to 50,000 SEK, closed. New 2026 aid only at 2.78 GWh/yr or more | Large and energy-intensive firms | One-off, kWh focus, no daily advice, aid threshold excludes most SMEs. Free regional energy and climate advisers exist (Företagarna) but give general advice |
| C&I battery | Cuts peak by discharging | Installed EUR 460 to 720/kWh (241 kWh) and 400 to 610 (422 kWh), vendor guide Jun 2026 | Sites with large peaks and capital | Capex, fire-code rules (Boverket: over 20 kWh in own fire cell since 1 Jul 2025, per a Swedish consumer site), payback unclear. Interviewed large customers said too expensive |
| ABB, Schneider, Siemens EMS | Metering plus energy software | No public prices ("contact vendor") | Large and critical sites | Needs submeter hardware and integrator project; positioned for big sites |
| Sympower | Industrial demand response in balancing markets | Revenue share, no stated minimum size | Industry with MW flexibility (Uddeholm 13 MW, Boliden 8 MW, Hasopor 2.3 MW) | Sells to the grid, not peak-fee savings; needs MW-scale controllable load |
| Flower | Optimises batteries and DERs for TSO markets | Not found | Battery owners, C&I batteries next | Needs an asset to optimise |
| CheckWatt | Aggregator, virtual power plant | Not found | Homes, property, batteries | Needs a battery |
| Emulate Energy | Platform for EV chargers, heat pumps, batteries | Not found | Utilities, retailers, grid companies (secondary profile) | Sold to utilities, not factories |
| Ngenic | Home heating control; GridTuner for grid companies | Consumer subscription 99 to 159 SEK/month (search summary) | Households, grid companies | Not for machines |
| Greenely, Tibber | Household price apps | 49 to 69 SEK/month (search summary) | Households | Not for machines |
| Grid company tools in Skåne | E.ON SWITCH marketplace pays customers to cut power in congested areas (31 MSEK set aside, demand over 70 MW in winter) | Compensation, availability fee | Customers in affected grid areas | Only in selected grid areas, mostly for larger loads. Kraftringen, Öresundskraft: no business tool found |
| Research: Elflexibel Industri | Demos of flexible electrified industry | Vinnova SEK 147.5M, May 2026 to Apr 2029 | About 50 partners | Research, not a product, SME scope not stated |

### Gap analysis: what nobody does for small manufacturers
1. Nobody sells timing advice (which machine starts when) as a software-only service built on the hourly or 15-minute meter data the customer can already export.
2. Existing tools need hardware (submeters, batteries, controllers) or MW-scale flexibility. A 20 to 200 employee plant has neither budget nor spare time (top SME barriers).
3. Audits and aid are one-off and kWh focused, and the new aid starts at 2.78 GWh a year.
4. Grid companies explain the fee but I found no business-side coaching tool in Skåne.
5. Risk to name in the pitch: with the fee now voluntary, the saving depends on whether the customer's grid company charges one. Check Kraftringen, Öresundskraft and E.ON Elnät status before demo day.

## Evidence table

| # | claim | number | source URL | source date | confidence |
|---|---|---|---|---|---|
| 1 | Government drops mandatory power fee from 1 Jan 2027, now voluntary | 1 Jan 2027; Ei rule change by 30 Jun 2026; inquiry due 12 Apr 2027 | https://www.foretagarna.se/nyheter/riks/2026/mars/regeringen-skrotar-krav-pa-effektavgifter/ | 2026-03-13 | verified |
| 2 | About 170 grid companies design own tariffs | 170 | same as #1 | 2026-03-13 | verified |
| 3 | Grid fees rose most where power fees were introduced | +26% over period (Nils Holgersson group) | https://www.foretagarna.se/nyheter/riks/2026/maj/hoga-elnatsavgifter-ar-symtom-pa-ett-systemfel/ | 2026-05 | verified |
| 4 | Kraftringen paused its new price model; Öresundskraft said it waits but would introduce by 1 Jan 2027; sources conflict | n/a | https://www.byggahus.se/da-infor-de-12-storsta-elnatsbolagen-effektavgift-och-sa-funkar-den | 2026 | anecdote (search summary only) |
| 5 | Industrial customers long used to capacity fees; SMEs newly get a mandatory one | n/a | https://energiforsk.se/media/k4snz5mz/2026-1152-rekommendationer-till-elna-tsfo-retag-och-myndigheter-om-effektavgifter.pdf | 2026-01 | verified |
| 6 | Customer understanding of kW vs kWh is low | qualitative | same as #5 | 2026-01 | verified |
| 7 | Mandatory power component for small business customers cut use | about 7.4% average (Öhrlund et al., via Energiforsk) | same as #5 | 2026-01 | verified (as cited in report) |
| 8 | Large grid customers: only grid power component gives peak incentive; no hourly contracts; batteries too expensive | 6 interviews | https://energiforsk.se/media/33805/kundernas-perspektiv-pa-elnatens-prismodeller.pdf | 2024 | verified |
| 9 | Top SME barriers in Sweden are organisational | 14 firms, 5% response; capital ranked 5th | https://mdpi.com/1996-1073/14/21/6925 | 2021-10-21 | verified |
| 10 | 6 of 14 SMEs had no energy policy; 11 no energy training | 6/14; 11/14 | same as #9 | 2021-10-21 | verified |
| 11 | N. Italian SMEs: awareness/behavioural and economic barriers most critical | 222 firms | https://econpapers.repec.org/RePEc:eee:appene:v:162:y:2016:i:c:p:1537-1551 | 2016 | verified (older source) |
| 12 | UK manufacturers: 34% lack info, 34% low priority, 51% cannot afford | 34% / 34% / 51% | https://assets.publishing.service.gov.uk/media/657f754783ba380013e1b6a5/energy-efficiency-in-the-manufacturing-sector-2021.pdf | 2023 pub (2021 data) | verified (UK) |
| 13 | UK monitoring: bill and site meter typical; 8% micro, 13% small monitor usage and efficiency | 8%; 13% | same as #12 | 2023 | verified (UK) |
| 14 | UK meters: 51% basic, 29% smart, 16% AMR | 51/29/16% | same as #12 | 2023 | verified (UK) |
| 15 | Swedish audit programme studied 241 firms (rate not on page) | 241 | https://ideas.repec.org/a/eee/energy/v82y2015icp54-60.html | 2015 | verified (count only) |
| 16 | Swedish audit implementation rate roughly 40% to 53% | 40%; 53% | https://proceedings.eceee.org/docs/2016/1-097-16_Carlen_presentation.pdf | 2016 | anecdote (search summary only; older) |
| 17 | 2020 SME audit aid: 50% up to 50,000 SEK, call closed 30 Apr 2020 | 50%; 50,000 SEK | https://www.energimyndigheten.se/globalassets/utlysningar/energikartlaggningsstod-smf/fullstandig-utlysningstext-energikartlaggningsstod-till-sma-och-medelstora-foretag.pdf | 2020 | anecdote (search summary only; old) |
| 18 | Audit price guidance by energy use | about 40,000 SEK (300 to 499 MWh), 60,000 (500 to 1,999) | https://utveckling.regionorebrolan.se/siteassets/regional-utveckling/dokument-regional-utveckling/dokument-energikontoret/lathund-energikartlaggning.pdf | undated (older) | anecdote (search summary only) |
| 19 | New state efficiency aid from 1 Oct 2026 needs 2.78 GWh/yr average | 2.78 GWh | https://www.foretagarna.se/nyheter/riks/2026/oktober/nytt-foretagsstod-pa-gang-for-energieffektivisering/ | 2026-10 | verified |
| 20 | Elflexibel Industri funding and period | SEK 147,512,573; May 2026 to Apr 2029 | https://www.vinnova.se/en/p/electrified-flexible-industry/ | 2026 | verified |
| 21 | Elflexibel: about 50 collaborators; SME scope not stated; goals include lower peaks, real-time insight | about 50 | https://research.chalmers.se/en/project/13062 | 2026 | verified |
| 22 | Phase 1 budget over SEK 320M | 320M | https://www.kau.se/en/news/karlstad-university-part-electrified-flexible-industry | 2026-06-09 | anecdote (search summary only) |
| 23 | US plants: demand ramps 05:00 to 07:00; demand charges 30% to 70% of bill | 30% to 70% | https://info.ornl.gov/sites/publications/Files/Pub168707.pdf | 2022 | verified (US) |
| 24 | Two loads at once add; one after the other do not; shift-start 15-min peak example | 210 kW; 100 kW vs 50 kW | https://optum-eba.de/en/der-lastgang-in-der-fabrikation/ | undated | anecdote (search summary only) |
| 25 | Compressed air about a tenth of company electricity; leaks up to 50% of air | about 10%; up to 50% | https://utveckling.regionorebrolan.se/siteassets/regional-utveckling/dokument-regional-utveckling/dokument-energikontoret/tryckluft.pdf | undated | anecdote (search summary only) |
| 26 | Sweden has no national end-use key figures for processes such as compressors | n/a | https://www.naturvardsverket.se/en/publications/6900/978-91-620-6972-8/ | undated | anecdote (search summary only) |
| 27 | Forklift charging off-peak saves (assumptions: 2 of 10 trucks, 20 kW, $17 summer / $10 winter) | $4,184/yr, of which $2,960 demand | https://cecas.clemson.edu/iac/wp-content/uploads/2020/07/Recharge-Batteries-on-during-Off-peak-Demand-Period.pdf | undated | estimate (US, third-party arithmetic) |
| 28 | C&I battery installed cost, 241 kWh and 422 kWh | EUR 460 to 720; EUR 400 to 610 per kWh | https://www.pvb.com/blog/how-much-does-a-ci-bess-really-cost-in-2026-europe-total-installed-cost-guide-for-cfos-updated-march-2026/ | 2026-06 | verified (vendor, no payback given) |
| 29 | Europe C&I batteries 2024 small versus C&I solar; SME adoption lags | about 1 GW / 2 GWh vs 20 GW solar | https://www.ess-news.com/2026/02/06/the-business-case-for-ci-storage/ | 2026-02-06 | verified |
| 30 | Pv.de dairy farm example: 559,000 SEK, payback under 6 years, tariff 81 kr/kW/month | 559,000 SEK; <6 yrs | https://www.pv.de/media/spitzenlastkappung_a4_swe.pdf | undated | anecdote (vendor brochure, search summary only) |
| 31 | Battery over 20 kWh needs own fire cell since 1 Jul 2025 | 20 kWh | https://www.borskollen.se/solcellsbatteri/hembatteri | 2026 | anecdote (consumer site, search summary only) |
| 32 | Sympower: 200+ C&I firms; examples 13 MW, 8 MW, 2.3 MW; no minimum stated; revenue share | 200+ | https://sympower.net/frequently-ask-questions (FAQ read); customer sizes from https://www.nordicenergy.org/app/uploads/2026/03/Sympower-Nordic-Energy-Research-presentation_251205.pdf | 2025-12 / 2026 | verified (FAQ) / anecdote (sizes, summary only) |
| 33 | Flower: Stockholm battery and DER optimiser, BRP in Sweden since 2024, C&I batteries next | n/a | https://www.energy-storage.news/startup-flower-on-long-term-optimisation-and-the-swedish-bess-market | 2025-26 | anecdote (summary only) |
| 34 | CheckWatt: aggregator, residential and property focus; reportedly acquired by Emaldo Apr 2025 | n/a | https://checkwatt.se/pdf/BatteriRapporten2024.pdf | 2024 | anecdote (acquisition from third party) |
| 35 | Emulate sells to utilities, retailers, DSOs, aggregators | n/a | https://yespress.io/emulate.md | undated | anecdote (profile site) |
| 36 | Ngenic Tune subscription 99 / 159 SEK a month; GridTuner is for grid companies | 99; 159 SEK | https://en.support.ngenic.se/article/201-vanliga-fragor-om-inforandet-av-abonnemang | undated | anecdote (summary only) |
| 37 | Greenely 49 to 69 SEK/month, Tibber 49 SEK | 49 to 69 SEK | https://netzerocompare.com/software/greenely | undated | anecdote |
| 38 | Schneider PME: price not public | n/a | https://www.g2.com/products/ecostruxure/pricing | undated | anecdote (summary only) |
| 39 | E.ON SWITCH: customers paid to cut power in congested grids; 31 MSEK; over 70 MW winter demand | 31 MSEK; 70 MW | https://via.tt.se/pressmeddelande/4600068/eon-okar-satsningen-pa-flexibilitetsmarknader-till-31-miljoner-kronor-fler-marknader-och-enklare-att-komma-igang | 2025-26 | anecdote (summary only) |
| 40 | Free independent energy and climate advice exists for companies in Skåne (via municipalities) | free | https://www.foretagarna.se/nyheter/skane/2026/mars/elmotekristianstad/ | 2026-03-11 | verified (adviser named at Kristianstad municipality) |
| 41 | Power-fee average of three highest hourly peaks per month is the common model, about 40% of the grid fee | about 40% | https://www.tv4.se/artikel/tt-251109-elpris1-17629fd3/byt-morgonrutiner-och-sank-din-elnota | 2025-11-09 | anecdote (summary only; mostly households) |

## Gaps
- No survey of Swedish SME awareness of power fees (searched Svenskt Näringsliv, Företagarna, Energiforsk, Ei).
- No measured Nordic SME load data showing start-up coincidence. Heat-up phases and defrost have no source at all.
- No direct evidence on "nobody owns energy" or "operators not rewarded" in Swedish SMEs.
- No source saying audits exclude peak timing; only indirect.
- No current consultant prices (only older Energy Agency guidance), and the current status of any SME audit aid is unclear.
- No prices for ABB Ability, Siemens, Emulate, Flower, CheckWatt industrial offers. No independent C&I battery payback.
- No business-side tool found at Kraftringen, Öresundskraft or E.ON Elnät in Skåne (their sites were not read; searches only).
- Regulatory status of the power fee is conflicting across sources. Confirm with Ei before the pitch.
- Many rows marked "search summary only": the page was not fetched or could not be read. Upgrade them before quoting a number on stage.
