# Product definition (draft v1)

**One line:** A peak-cost coach for small factories. It reads the factory's power use, predicts tomorrow's costly peaks, and tells the operator which machine to move, so the grid bill drops without buying anything.

## Who it is for
- **Customer:** manufacturers with 10–249 employees and shifts (plastics, metal, food, bakeries, cosmetics, laundries), in southern Sweden first.
- **User:** the production lead or operator who starts the machines in the morning.
- **Buyer:** the owner/CEO who sees the bill.
- **Not for (yet):** heavy industry with energy traders; homes; continuous 24/7 processes like glass furnaces (they get hedge-timing advice later).

## The problem
- The grid bill is set by the factory's worst hours: usually shift start, when compressors, ovens and ventilation switch on together.
- One bad morning raises the fixed fee for a year (subscribed power = average of the 6 worst months).
- Nobody can see which machine causes the peak, so owners say "we looked at it, it wasn't worth it", or switch everything off when prices spike.

## What it does (the job)
1. **See:** shows the factory's peaks and which machines cause them (from meter data; per machine if submeters exist, otherwise estimated).
2. **Predict:** every evening, forecasts tomorrow's load and price and flags peak risk ("07:00–08:00, high risk: compressor 2 + oven 1").
3. **Advise:** sends the operator a plain instruction ("start compressor 2 at 06:30, dryer runs tonight") with the SEK it saves.
4. **Prove:** monthly report: what you paid, what you would have paid, what you saved.

## What it is not
- Not a battery or hardware. No investment.
- Not an automatic control system (that is a later step via existing controls, e.g. ABB drives / PLC).
- Not a price-forecasting service. The forecast is only a means; the product is the decision.

## Inputs → outputs
- **In:** 15-min meter data (from the grid company portal, customer exports it), machine list with typical power and which loads can move, shift times, grid tariff, day-ahead prices (Rebase / ENTSO-E).
- **Out:** peak-risk forecast, per-machine schedule advice, SEK saved, monthly report.

## Where AI is central
- Learning each factory's load pattern and forecasting tomorrow's peak.
- Splitting the total meter curve into machines when there are no submeters.
- Optimizing start times under production constraints (oven hot by 08:00, compressor pressure).
- Writing the advice in plain language for the operator.
- Sector templates so a new bakery or plastics shop gets good advice from day one.

## Business model (to test)
- Pay-from-savings (share of what they save) or a flat subscription (2,000–10,000 SEK/month by size).
- Later: pool many small factories' flexibility and sell it to the grid (Svenska kraftnät / local flexibility markets), so customers earn as well as save.

## Today's demo (MVP)
1. Tomorrow's load curve for a simulated 2-shift plastics factory in SE4, worst hour marked.
2. Bars: which machines cause it.
3. Drag a machine's start time → peak and monthly SEK update live.
4. Phone mockup with the operator's evening message.
5. Monthly bill: before vs after (Kraftringen 2026 tariff, real SE4 prices).

## Success metric
SEK saved per month per factory, and kW of peak removed (which is also grid capacity freed).
