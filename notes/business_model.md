# How we make money, and why E.ON and ABB care (draft, 12 Dec 2026)

Headline: **we convert peaks into income.** The same movable load earns three ways: avoided peak fees, cheaper hours, and flexibility sold to the grid. All figures are our estimates from real company data billed with Swedish 2026 tariffs (`notes/real_factory_data.md`), unless marked otherwise.

## Revenue streams (ours)
| # | Stream | Who pays | How | Rough size per site/yr |
|---|---|---|---|---|
| 1 | **Share of measured savings** (core) | Factory | 30% of savings vs the counterfactual. No savings, no fee | Median Skåne site 5–10k kr; ≥300 kW site ~30k |
| 2 | **Bill check / contract fix** (entry) | Factory | Success fee on money found with no behaviour change: subscribed kW, overuse penalties, tariff/fuse, reactive power | One-off, size TBD (not yet computed) |
| 3 | **Flexibility aggregation** | E.ON local flex markets, later Svk | We pool movable kW across sites and bid; split revenue with the site (e.g. 50/50) | Site gets ~1.5–5k, we get ~1.5–5k (at ~400 kr/kW/winter) |
| 4 | **Energy records / compliance module** | Larger sites | Add-on subscription: the energy records, audit data and action plan. Proposed Swedish law (prop. 2026/27:20, not passed): >10 TJ/yr → audit every 4 yrs + published action plan | Price TBD |
| 5 | **Electricity contract brokerage** | Electricity retailers | Referral fee when a site switches to the contract that fits its load | Small per site |
| 6 | **Partner and installation margin** | Via contractors | Gateway + smart relays; contractors who bring sites get a cut of our share | Small, mainly a channel |
| 7 | **Licence / white label** | Grid companies, ABB | They offer the engine to their own customers | Per site or per MW |

Market (Skåne): avoidable peak fees ≈14–76 MSEK/yr → our 30% ≈4–23 MSEK/yr, + flex. Sweden ≈60–420 MSEK/yr → ≈18–126 MSEK/yr. EU: ~311k SME manufacturers, ~3.4–7.2 GW movable.

## Why it is valuable to E.ON (grid company and flex buyer)
- **Grid capacity without building.** Skåne ≈9–18 MW freed (our estimate). E.ON's Skåne regional grid had requests for 1,000 MW more (start 2025); new grid takes 7–15 years. At 330–451 kr/kW reinforcement cost, 9–18 MW ≈ 3–8 MSEK of avoided build.
- **Flex supply it can count on.** E.ON's local flex markets (22 of 33 Skåne municipalities, 31 MSEK this winter, >70 MW asked for) need many small, reliable, measured resources. Small factories can't bid alone; we pool, automate and verify them.
- **Connect more customers.** Headroom freed in congested areas lets E.ON say yes to new connections (electrification, industry, charging) sooner.
- **Happier business customers.** Companies are angry about bills (Elupproret, ~700 companies). We lower their bill on E.ON's own grid.
- **Visibility.** Day-ahead site forecasts and verified response help grid operation.
- Check before saying: lower peaks should not cut E.ON's allowed revenue, since Ei sets a revenue cap (intäktsram). **Never say E.ON is a partner.**

## Why it is valuable to ABB (track 2A)
- **Hardware pull-through.** Every automated site needs control hardware: variable-speed drives on fans, pumps and compressors, controllers, building automation, meters, chargers. We are the brain; ABB is the hands.
- **Reach the SME segment.** ABB serves big plants with engineers. We open ~5,700 Swedish and ~311k EU SME manufacturers that ABB can't serve one by one.
- **Qualified leads.** The engine sees which motors run flat-out without a drive, which loads would save most if automated → concrete sales leads for ABB partners.
- **Recurring software layer** on ABB hardware, and proof of savings ABB can use to sell.
- Fit: "Reinventing sustainable industry: reinvent industrial processes". **Never say ABB is a partner.** Ask the ABB judge: "Which of your customers should we pilot with first?"

## Why it is valuable to contractors (channel)
Building-automation/HVAC installers, electricians, energy consultants and ABB integrators get recurring revenue, a reason to come back, and installed integrations; we get the larger sites they already serve.

## Order
1 bill check (way in) → 2 automatic peak guard + savings share (core) → 3 pooled flex for E.ON (scale) → 4 licence to grid companies / ABB (reach).

## If we get funded (plan, 12 Dec 2026)
Draft for the "what next" slide and jury questions. Amounts are our estimates. **No partner below has agreed to anything.** These are the ones we would approach.

### The ask
- **On stage (decided 12 Dec): ask for 3 pilot sites and partner intros, no funding amount.** The amount below is for follow-up conversations only.
- **Pre-seed ~3–5 MSEK** (grants + angel/pre-seed) for 18 months. It takes us from demo → 10 paying sites → first flex income on E.ON's market.
- Non-dilutive first: Vinnova (innovation projects for startups), Energimyndigheten (energy innovation calls), Almi (innovation loan/grant), LU Innovation (verification funds, incubator). Then Norrsken / Nordic pre-seed funds. EU EIC Accelerator later, once pilots prove savings.

### Use of funds (18 months, rough)
| Share | What |
|---|---|
| ~45% | Product: real control connectors (Modbus TCP, BACnet, OPC UA, ABB drives), the live peak guard, security and a pilot-grade app |
| ~25% | Pilots and sales: 3 → 10 sites in Skåne, installation of gateways, the bill-check offer |
| ~15% | Flex: register as an aggregator on E.ON's local flex markets, measurement and verification |
| ~15% | Admin, legal (control liability, data/GDPR, contracts), insurance |

### Milestones
1. **0–3 months:** 3 pilot sites (plastics, cold storage/food, one heat treater) on William's customer list and the AI-suggested leads. Bill check first, then automation on 1–2 loads per site. Measured kr and kW against the counterfactual.
2. **3–9 months:** 10 paying sites on the 30% savings share. First pooled bid on an E.ON local flex market (winter 2027/28).
3. **9–18 months:** 30+ sites, 2–5 MW pooled in Skåne. Channel deals with 2–3 installers/integrators. Ready for seed and the next region (Öresundskraft, Kraftringen areas, then Denmark/Germany).

### Partners we would approach (none confirmed)
| Partner | What we want | What they get |
|---|---|---|
| **E.ON Energidistribution** (and Kraftringen, Öresundskraft) | Access to the local flex market, meter-data access for pilots, co-marketing to business customers | MW of flex in congested Skåne areas, deferred grid build, happier business customers |
| **ABB** (drives, controllers, building automation) | Hardware partner for automated sites, intros to SME customers and ABB integrators, pilot sites | Hardware pull-through, a software layer on ABB kit, SME reach, qualified leads |
| **Installers and integrators** (building automation, electricians, energy consultants) | Install gateways, bring larger sites | Recurring revenue share, a reason to return to the customer |
| **Electricity retailers** | A contract-switch referral path | Customers whose load fits their products |
| **LU Innovation, Norrsken, Almi** | Funding, incubation, mentors | A Skåne energy startup with measured impact |
| **Industry associations** (e.g. plastics, cold chain) | Reach member companies | A members' benefit that lowers bills |
| **Research** (Lund University, RISE) | Validation of the forecast and savings method, student projects | Real industrial data and a test site |

### Team after funding
The founders plus 2–3 hires: a control/OT engineer (PLC, BMS, protocols), a full-stack developer, and a sales person with industrial or energy experience. An advisor from grid operations or flexibility markets.

### Risks we would spend money on first
- Control liability and safety (never touch critical loads, owner rules, insurance).
- Proving savings on the invoice, not only in the model.
- Flex-market rules: what can be paid twice, and the minimum bid size.
- Competition (Skye, encentive, Sympower): move fast on Skåne SMEs and the installer channel.

## Market and MW at full penetration (12 Dec, ~15:45; estimates, assumes the operator follows the plan)
Peaks + cheaper hours = from real data billed with Swedish tariffs. Full package adds closed-hours waste, compressed air and heating (estimate). EU uses Swedish-level tariffs (Germany higher). MW = each site's own peak cut; at the grid's busiest hours expect ~30–60%. At 50% follow-through, kronor and MW roughly halve. Niche site counts are AI-model estimates (Johan's analysis), not yet checked against Eurostat.

### Three first niches
| Niche | Sites SE / EU | kW cut per site | Per site per yr (peaks / full) | Customer savings SE / EU (peaks) | Full package SE / EU | Our 30% SE / EU (peaks) | MW SE / EU |
|---|---|---|---|---|---|---|---|
| Injection moulding | 90–300 / 6,000–12,000 | 50–70 | 120–140k / 180–260k kr | 11–42 MSEK / €64–149M | 16–78 MSEK / €96–277M | 3–13 MSEK / €19–45M | 4.5–21 / 300–840 |
| Heat treatment | 40 / 600 | 70–100 | 165–205k / 215–300k kr | 7–8 MSEK / €9–11M | 9–12 MSEK / €11–16M | 2–2.5 MSEK / €2.6–3.3M | 2.8–4 / 42–60 |
| Industrial laundries | 45 / 1,200 | 30–50 | 70–100k / 100–160k kr | 3–4.5 MSEK / €7.5–11M | 4.5–7 MSEK / €11–17M | 1–1.4 MSEK / €2.2–3.2M | 1.4–2.3 / 36–60 |
| **All three** | 175–385 / 7,800–13,800 | | | **21–55 MSEK / €80–171M** | **29–97 MSEK / €118–310M** | **6–16 MSEK / €24–51M** | **9–27 / 380–960** |

### Full penetration by scope
| Scope | Sites SE / EU | MW SE / EU | Customer savings SE / EU (peaks) |
|---|---|---|---|
| Three niches | 175–385 / 7,800–13,800 | 9–27 / 380–960 | 21–55 MSEK / €80–171M |
| All qualified manufacturers (≥300 kW, day shift, kW tariff) | 400–700 / 8,000–15,000 | 20–50 / 400–1,050 | 40–70 MSEK / €72–255M |
| All SME manufacturers (Eurostat 2024, 10–249 employees) | 4,455 / 311,000 | 50–130 / 3,400–7,200 | 60–420 MSEK / ~€0.4–2.6 bn |
Skåne (~18% of Swedish manufacturers): ~2–5 MW (niches), 4–9 MW (qualified), 9–18 MW (all). At 20% adoption, EU niches ≈ 76–190 MW (Johan's analysis: 80–120 MW).

### Per year: energy columns (estimate; ~10% of kWh moved, ~7% saved per site)
| Scope | Peak lowered (all year) SE / EU | Energy moved per yr SE / EU | Energy saved per yr SE / EU |
|---|---|---|---|
| Three niches | 9–27 MW / 380–960 MW | 33–75 GWh / 1.5–2.7 TWh | 19–52 GWh / 0.8–1.9 TWh |
| All qualified | 20–50 MW / 400–1,050 MW | 80–200 GWh / 1.6–3 TWh | 55–140 GWh / 1.1–2.1 TWh |
| All SME manufacturers | 50–130 MW / 3.4–7.2 GW | 0.3–0.6 TWh / 20–40 TWh | 0.2–0.4 TWh / 14–28 TWh |
MW = how much lower the peak is, every month. Money in the tables above is per year.

### Energy per year by niche, full penetration (estimate: ~7% of kWh saved, ~10% moved)
| Niche | Saved per yr SE / EU | Moved per yr SE / EU | Peak lowered SE / EU |
|---|---|---|---|
| Injection moulding | 9–42 GWh / 0.6–1.7 TWh | 13–60 GWh / 0.8–2.4 TWh | 4.5–21 / 300–840 MW |
| Heat treatment | ~7 GWh / ~0.1 TWh | ~10 GWh / ~0.15 TWh | 3–4 / 42–60 MW |
| Industrial laundries | ~3 GWh / ~0.08 TWh | ~4.5 GWh / ~0.12 TWh | 1.4–2.3 / 36–60 MW |
| **Total** | **19–52 GWh / 0.8–1.9 TWh** | **27–75 GWh / 1.1–2.7 TWh** | **9–27 / 380–960 MW** |
MW is capacity (held all year); GWh/TWh is energy per year. Only "saved" replaces generation; "moved" compares to peak capacity.

### Power plant comparison (working estimates, being verified)
Producing 0.8–1.9 TWh/yr: gas CCGT ~200–450 MW, build €0.2–0.5bn, run €70–160M/yr; onshore wind ~300–720 MW, €0.4–1.1bn, €12–30M/yr; solar ~0.8–1.8 GW, €0.4–1.3bn, €10–25M/yr. Covering 380–960 MW of peak with gas peakers: ~€0.6–0.9M/MW → €0.2–0.9bn. Pitch: "as much electricity as a mid-sized power plant, and nearly 1 GW of peak, with software and the factory's own staff."
