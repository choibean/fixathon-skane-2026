# Actual stuff needed from clients

Everything that flows from the customer to us, and where each piece is used.

## A. Every data flow from the customer to us

| # | Data | What it shows | How it reaches us | How often | Customer effort |
|---|---|---|---|---|---|
| **ENERGY** | | | | | |
| 1 | **Electricity use, 15-minute meter data** | kW every 15 minutes, 12 months back and then ongoing | **Power of attorney** → we fetch it from the grid company. Fallback: a CSV export from the grid company's customer portal. | Daily, automatic | Sign once |
| 2 | **Electricity invoice** (supplier) | kWh, price, surcharges, contract type | An **automatic forwarding rule** in their invoice inbox, or a copy of the e-invoice | Monthly | Set up once |
| 3 | **Grid invoice** | Peak kW charged, subscribed capacity, tariff | Same forwarding rule | Monthly | – |
| 4 | **Contracts** (electricity and grid subscription) | Spot or fixed price, surcharge per kWh, subscribed kW | PDF upload | Once | 5 minutes |
| 5 | **Other energy invoices** (district heating, gas, oil, steam) | Total energy, needed for the energy-mapping law | Same forwarding rule | Monthly | – |
| 6 | **Sub-meters** (if they exist, e.g. on the compressor or a furnace line) | Use per machine or line | A scheduled export from their energy system | Weekly, automatic | Set up once |
| **COMPRESSOR** | | | | | |
| 7 | **Compressor data sheet and nameplate** | kW, type, pressure range | Photo | Once | 1 minute |
| 8 | **Compressor controller log** | Load and unload hours, running hours, pressure, number of starts | Read access to the manufacturer's remote monitoring portal, **or** the service partner sends its report directly to us | Continuous, or at every service (2–4 times a year) | Consent once |
| 9 | **Leak survey or service reports** (if they exist) | Known leaks, earlier measurements | PDF | Once | 2 minutes |
| **MACHINES** | | | | | |
| 10 | **Machine list and nameplates** | kW, type, heat source, year | Branch template plus nameplate photos (an AI reads them) | Once, plus changes | ~30 minutes |
| 11 | **Machine logs** (the controllers' own records) | When each machine runs, idles or stops. Batches and recipes (furnaces), shots and mould changes (injection), cycles (CNC), loads and kg (laundry). | A **scheduled export** from their production or monitoring system, or **read-only access** to the data they already collect. No new hardware. | Weekly, automatic | IT or maintenance sets it up once, 1–2 hours |
| 12 | **Maintenance records** | Repairs and replacements (for example a new motor) | Export from their maintenance system | Monthly, or once | Set up once |
| **PRODUCTION** | | | | | |
| 13 | **Production volume** (kg, batches, shots, orders) | Needed for kWh per kg and kWh per batch | Export from the ERP or production system, or from **their own customer invoicing** (laundries bill per kg) | Weekly or monthly, automatic | Set up once |
| 14 | **Shift plan and calendar** | Planned production, holidays, weekend shifts | Export, or a shared calendar | Once, plus changes | 10 minutes |
| **FEEDBACK** | | | | | |
| 15 | **Operator answers** | Followed / not possible / reason for an alert | Buttons in the message | Only when we ask | 2 seconds |

## B. Where each data flow is used

| Calculation | Uses data |
|---|---|
| Peak and timing (the bill twin) | 1, 3, 4, 14 |
| Closed-hours waste (weekends and nights) | 1, 14 (+15 to stop false alarms) |
| Compressed air: leaks and pressure | 1, 6, 7, **8** (+ the Sunday test, if needed) |
| Machine mix → which machine uses what | 1, 6, 10, **11** |
| Retrofits and investment advice | 10, 11, 12 + the result above |
| kWh per kg or per batch (efficiency) | 1, 13, 11 |
| The energy-mapping law | 1, 2, 3, 5, 10, 11 |
| **Saving checked on the invoice** (gain-share) | **2, 3** against the bill twin |

## C. Three levels, so we can start even with little data

| Level | Data | What we can deliver |
|---|---|---|
| **Start** (always) | 1, 2, 3, 4, 10 | Peak and timing, closed-hours waste, a compressor estimate, savings checked on the invoice |
| **Plus** (recommended) | + 5, 7, 8, 13, 14 | Exact compressor figures, kWh per kg, the energy-mapping law, no false alarms |
| **Pro** | + 6, 11, 12 | Use per machine, precise start lists ("press 3"), ranked retrofits |

## D. Why no one has to report anything daily

Every flow above is one of four kinds:
1. **Signed once:** the power of attorney.
2. **An email rule set up once:** invoices.
3. **An automatic export, or the service partner sending directly:** machine logs, compressor, production.
4. **A tap, only when we ask:** about 6–8 times a month.

**Honest point:** level Pro needs their IT or maintenance staff for 1–2 hours to set up the machine-log export. Not every plant has digital machine logs, so the start level must be enough to make the business case. It is: the Plant A and B results from demo 1 use only data flow 1.
