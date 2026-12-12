# Typical machine power profiles and start-up sequence

Typical engineering ranges, not measured data. Use them for the simulation and the machine templates; replace with real submeter data when a customer shares it.

Key point for modelling: grid companies bill on 15-min or hourly AVERAGES. A motor's inrush lasts seconds, so it barely shows. What sets the peak is which loads run TOGETHER for a full quarter or hour, especially heat-up phases at full power.

## Machine profiles
| Machine | Typical size | Start-up behaviour | Running pattern | Flexibility |
|---|---|---|---|---|
| Screw compressor (fixed speed) | 11–75 kW | Inrush 6–8× rated current for 1–3 s (direct start), 2–3× with star-delta, ~1× with VSD | Load/unload cycling; unloaded still draws ~25–40% of rated | Pre-fill the tank 15–30 min before shift; stagger 2 compressors; turn off at night (leaks often waste a large share of compressed air) |
| CNC machine / drill / mill | 5–30 kW spindle + pumps | Warm-up cycle 10–20 min | Idle 20–40% of rated; peaks while cutting; coolant pump and chip conveyor run constantly | Stagger warm-ups 5–10 min apart |
| Injection moulding machine | 10–50 kW (hydraulic higher) | Barrel heaters at full power 20–45 min | Heaters cycle; hydraulic pump or servo drives during cycles | Stagger heat-ups; pre-heat before 07:00 |
| Industrial / curing oven | 50–200 kW | Full power 30–90 min to temperature | Thermostat cycling ~30–60% | Pre-heat in a cheap, off-peak slot; one oven at a time |
| Bakery deck / rack oven | 10–40 kW each | Full power 30–60 min | Cycling 30–50% | Stagger ovens 15–20 min; start early |
| Process chiller | 20–150 kW | Pull-down at high load after start | Modulates 30–100% | Pre-cool a buffer tank in cheap hours |
| Refrigeration / cold store | 5–100 kW | Compressor cycling | Cycling; **electric defrost heaters** give sharp extra peaks | Move defrost cycles out of 07–21; pre-cool, then let it coast 1–3 h |
| Ventilation / HVAC fans | 2–20 kW each | Full speed at start for air change | Steady; VSD can modulate | Ramp in stages; reduce speed briefly at peak |
| Granule dryer (plastics) | 5–30 kW | Heat-up | Steady while drying | Run at night; dried material stored |
| Hot water / immersion heater | 6–30 kW | Full power until tank hot | Thermostat | Heat at night; tank as buffer |
| Forklift / EV charging | 3–10 kW each | Full power at plug-in | Tapers near full | Charge at night or in cheap quarters, never at shift start |
| Lighting | ~5–15 W/m² | Instant | Steady | Zone switching (small effect) |
| Welding | 5–30 kW per station | Instant, intermittent | Short bursts | Hard to move; spread across stations |

## Recommended power-on sequence (06:00 shift, winter weekday)
| Time | What starts | Why |
|---|---|---|
| Night (cheapest quarters) | Granule dryers, hot water, forklift charging, pre-cooling of chillers and cold store | Energy needed later, moved out of shift hours |
| 04:45–05:30 | Ovens / barrel heaters, ONE AT A TIME, 10–15 min apart | Heat-up is the biggest load; staggered it never stacks |
| 05:15 | Compressor 1, fills the tank | Air ready at 06:00 without both compressors running |
| 05:30 | Ventilation, ramped | Air change before staff arrive |
| 05:45 | Lighting | |
| 06:00–06:30 | Production machines, staggered 5–10 min | Warm-ups don't overlap |
| 06:30 | Compressor 2 only if pressure drops | Often not needed at all |
| 07:00–21:00 | No defrost cycles, no dryer or hot-water heating, no charging | Kraftringen's winter power fee counts these hours |
| Lunch / shift change | Restart machines staggered too | Avoid a second surge |
