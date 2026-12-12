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
