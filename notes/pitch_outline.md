# Pitch outline (draft) – the energy peak problem

> **Positioning (team decision, 2026-12-12):** The technology exists: ABB and others sell energy management, drives and controllers to large industry. What small and mid-sized businesses lack is **execution**: no energy manager, they don't know their power contract, and nobody connects meter, machines and production plan. **We are the execution layer for small businesses**: we find their contract, find their peaks, and tell the operator exactly what to do tomorrow, on the equipment they already have (ABB drives and controllers included). Complement to ABB, not a competitor. Track 2A (ABB), using Rebase data.

## Positioning
We work at the END of the grid: the users, not the distributors. Making thousands of small users smarter takes pressure off the whole system, and it turns into real money for each company.

## Slides
1. **The news wall.** Printed headlines: A-plast shuts 3 factories with full order books (1.6 MSEK November bill). Nybro Glasbruk sends staff home. Orrefors/Kosta Boda layoffs (VERIFY: "50 people, ~2 months ago"). 700 companies in the electricity revolt. One in three companies hurt (Svenskt Näringsliv, check year).
2. **The real-life voice.** Teammate talks to business owners every day who lay people off because of this. One anonymous customer case (only with permission; check the numbers and which grid company).
3. **The hidden problem.** The grid bill is set by your worst hours, usually shift start when everything switches on. One bad morning raises your fixed fee for a year (Kraftringen: subscribed power = average of the 6 worst months). Nobody sees which machines cause it.
4. **The product.** Reads meter data → predicts tomorrow's peak risk → tells the operator what to move ("start compressor 2 at 06:30") → shows SEK saved. No battery, no investment.
5. **Live demo.** Drag a machine's start time, watch the peak and the bill drop.
6. **Beyond peaks.** Same engine: switch production lines or products to cheap hours (glass, plastics), and a grid-stress layer that tells users when the system is fragile, so they can help (and get paid for flexibility later).
7. **Market and impact** (numbers below, all assumptions labelled).
8. **Path forward.** Pilot with teammate's customers in Skåne → automation via existing controls (ABB drives/PLC) → pooled flexibility sold to the grid. Elflexibel Industri (Chalmers/Vinnova) as a possible partner.
9. **Team.**

## Market and impact (estimate)
Firm counts: Eurostat 2023, manufacturing, 10–249 employees.
Assumptions: typical peak 100 / 250 / 800 kW for 10–19 / 20–49 / 50–249 employees; avoidable peak cost ≈ 400 SEK per kW of peak per year (from our simulation on Kraftringen's 2026 tariff: ~9,700 SEK/month on a 290 kW peak); 26% of the peak removed (simulation); 20% of firms are tech-savvy and do it themselves.

| | Combined peak | Avoidable peak cost / year | Addressable (minus 20% self-optimizers) | Peak freed |
|---|---|---|---|---|
| Sweden | ≈ 1.4 GW | ≈ 560 MSEK | ≈ 450 MSEK | ≈ 370 MW |
| Nordics | ≈ 4.5 GW | ≈ 1.8 BSEK | ≈ 1.4 BSEK | ≈ 1.2 GW |
| EU27 | ≈ 92 GW | ≈ 37 BSEK (≈ €3.4B) | ≈ 30 BSEK | ≈ 24 GW |

Caveats: grid tariffs differ a lot across countries and grid companies; EU figure uses a Swedish tariff level, so treat it as order of magnitude. Peak-per-firm values are assumptions to test with teammate's customer data.

Pitch line: "Swedish small manufacturers lose around half a billion kronor a year to peaks they can't see. Fix it, and you free roughly 370 MW of grid capacity, more than half of a Barsebäck reactor, without building anything."
(Barsebäck reactors were ~600 MW each; check before using.)
