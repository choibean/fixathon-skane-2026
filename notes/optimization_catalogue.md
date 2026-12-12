# What we can optimize: from a bakery to heavy industry

Levers: **S** = stagger start-up, **P** = move to cheap price hours, **T** = store as heat/cold/pressure (thermal or buffer "battery"), **C** = curtail/pause briefly, **H** = hedge/contract timing, **F** = sell flexibility to grid (mFRR/FCR/local flex markets).
Typical figures are general engineering knowledge, not measured data: verify per customer.

## Cross-industry loads (found almost everywhere)
| Load | Levers | What the tool says | Constraint |
|---|---|---|---|
| Compressed air (compressors) | S, P, T | Pre-fill the tank before shift start; stagger compressor 1 and 2; fix leaks flagged by night-time base load | Pressure must stay above minimum |
| Ventilation / fans | S, C | Ramp up in stages; reduce speed 15 min during price spikes (with VSD) | Air quality, regulation |
| Space heating / hot water | P, T | Heat buffer tanks at night or in cheap quarters | Comfort, hygiene temperatures |
| Cooling / chillers / cold stores | P, T, C | Pre-cool in cheap hours; let it coast through spikes | Food-safety and process temperatures |
| Lighting | C | Small, but zone-based switch-off | Safety |
| EV / forklift charging | P, S | Charge at night or cheap quarters; never at 07:00 | Fleet ready for shift |
| Motors with variable-speed drives | C, F | Short speed reductions; can be sold as grid flexibility | Process quality |

## By sector
| Sector | Big loads | Main levers | Fit |
|---|---|---|---|
| Bakery | Ovens, proofers, mixers, cold storage | S (staggered oven heat-up), T (cold storage), P | High |
| Plastics (injection moulding, extrusion) | Moulders, barrel heaters, granule dryers, chillers, granulators | S, P (dryers and regrind at night), T (chiller buffer) | Very high |
| Metalworking / machine shops | Compressors, CNC, welding, paint ovens, induction heating | S, P (batch painting), T (compressed air) | Very high |
| Food processing | Freezers, boilers, cookers, washing (CIP) | T (cold store as thermal battery), P (cleaning cycles) | Very high |
| Cosmetics / chemicals (batch) | Heated mixing tanks, filling lines, cleanroom ventilation | S, P (batch timing), T (tank heating) | High |
| Industrial laundries | Washers, dryers, ironers, hot water | P (hot water at night), S (dryers) | Very high |
| Printing / packaging | Presses, dryers, compressors | S, P | Medium |
| Woodworking / sawmills | Dust extraction, saws, drying kilns | P, T (kilns very flexible), S | High |
| Greenhouses | Grow lights, heating | P, C (lighting hours follow price) | High |
| Cold storage / logistics | Freezer warehouses, charging | T, P, F | Very high |
| Commercial kitchens / restaurants | Ovens, dishwashers, cooling | S, T | Medium |
| Ice rinks / swimming pools | Refrigeration, pool heating | T, P | High (municipal) |
| Glassworks | Furnaces (24/7), annealing lehrs | H, heat recovery; P only on secondary loads | Low for shifting, high for hedging |
| Foundries | Induction furnaces | P (melt schedule), C, F | Medium-high |
| Pulp & paper | Refiners, grinders, drying | P (mechanical pulping can follow price), F | High (large scale) |
| Steel (electric arc furnaces) | EAF, ladle furnaces, rolling mills | P (melt timing), F | High (large scale) |
| Mining / minerals | Crushers, mills, pumps, hoists | P, F | Medium |
| Data centres | Servers, cooling | P (batch compute), T (cooling), F, heat to district heating | Medium |
| Electrolysers (hydrogen) | Electrolysis | P (run when cheap), F | Very high |

## Large electricity users in Sweden (benchmark, not our first customers)
Company-level electricity use is not public; order is indicative only. They already have traders, hedging desks and energy engineers.
- Mining & metals: LKAB, Boliden, SSAB, Stegra (H2 green steel), Ovako, Outokumpu (Avesta), Alleima, Sandvik
- Pulp & paper: Stora Enso, Holmen, SCA, Billerud, Södra, Hylte Paper (paused production Nov 2026)
- Chemicals & refining: Nouryon, Perstorp, Inovyn, Preem, St1
- Data centres: Microsoft, Meta (Luleå), Google, Ecodatacenter
- What they need from us is different: flexibility monetisation (F) and supplier-network tools, not basic peak shaving.

## Small/medium companies hit right now (from news, verify each)
- A-plast (plastics, Älghult/Alstermo/Fröseke): shut 3 sites, ~95 staff, 1.6 MSEK November bill, full order books
- Nybro Glasbruk: paused, staff sent home
- Bergdala glassworks: furnaces stopped several days (secondary source)
- A Skåne bakery: staff cut (Arbetet)
- Svenskt Näringsliv: ~10 more companies considering pausing
