# Inputs: how the data gets into our structure

Most of it isn't collected separately. We calculate it from the one data stream we already get: **the main electricity meter**. Only the machine list and some production data come from the customer, and those are small inputs.

## What we collect, and how

| Data | Where from | How we get it | How often | Customer effort |
|---|---|---|---|---|
| **15-minute load data** (main meter) | Grid company | The customer signs a **power of attorney**, and we fetch the meter data from the grid company or its customer portal. Later this could come from Svenska kraftnät's central data hub (planned, not yet live). | Daily, and 12 months back at the start | 5 minutes, once |
| **Invoices** (electricity, grid, gas/steam) | Customer | Forwarded PDFs, or read access to the supplier portal | Monthly | Forward an email |
| **Tariff rules** | Grid company's published price lists | We keep them updated ourselves | When they change | None |
| **Machine list** | Customer | A one-page form: machine, kW, type (compressors: kW, pressure setpoint) | Once, plus changes | ~30 minutes, once |
| **Production data** (kg of linen, batches, mould changes) | Customer | An Excel or ERP export, or **one number typed in each evening** in the message reply | Daily or weekly | 1 minute a day, optional |
| **Prices and weather** | Energy-Charts / Nord Pool, SMHI | Automatic | Daily | None |
| **Did they follow the advice?** | The operator | The "Will do / Not possible" buttons in the message | Every message | One tap |

## What we calculate, without collecting anything extra

**Weekend and night waste**
- We cut the main meter data into time slots (Saturday–Sunday, weeknights 22–05).
- The data itself shows whether the factory was closed: the load stays under 60% of a normal weekday.
- We compare each closed period with the factory's own best ones.
- **No extra data is needed.** This is the REAL part of demo 2.

**Base load and always-on equipment:** we read it from the same data, as the kW the plant uses on its best closed nights and weekends.

## Compressed air, three levels

1. **From the main meter (default, no extra effort).**
   - When everything is off, the remaining load includes the compressor. If that load cycles in a steady rhythm, it's a sign of leaks.
   - Combined with the compressor's kW from the machine list, this gives an estimate.
2. **A Sunday leak test (one hour, no equipment).**
   - We send a message: *"Sunday 10:00: all tools off, leave the compressor running for 30 minutes."*
   - We read the result directly in the 15-minute data. The compressor load during that test is the leak rate in kW, an exact figure from data we already have.
3. **The compressor's own controller (if available).**
   - Most modern compressors log load hours, running hours and pressure.
   - The customer sends a photo or export of the display once a quarter, or we connect to the manufacturer's portal with their consent.

For exact compressor figures, an energy auditor or compressor service partner can put a temporary clamp meter on it for a week. We sell no sensors; it's the partner's tool.

## The flow in one line

**Power of attorney → we fetch 12 months of meter data → we clean it → replay and analyses → evening message → the operator taps "Will do" → the next invoice confirms the saving → the model learns.**

**Sales point:** the customer does three things once (sign the power of attorney, forward invoices, fill in the machine list). After that, everything except the optional evening number is automatic.

## Not yet verified

- How quickly each grid company delivers data under a power of attorney.
- Whether they deliver 15-minute or hourly values.

Check both with E.ON and Skånska Energi before promising "daily" in the pitch.
