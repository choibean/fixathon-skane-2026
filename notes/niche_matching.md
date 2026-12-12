# Niche matching: real factory meters vs Danish industry profiles

Industry profile: Energinet ConsumptionDK3619IndustryHour (hourly Danish consumption per DK36 industry, Dec 2025-Nov 2026). Shape = mean hourly load on winter (Nov-Feb) weekdays / its mean. Score = Pearson r of the 24-h shapes, among the KIT 50 German industrial plants (Zenodo 3899018, CC BY 4.0, 15-min, one full year each) in the niche's size band; LG27/LG28 2017 are identical and counted once. Written by scripts/match_niches.py.

## Injection moulding ← DK36 CG Plast-, glas- og betonindustri (plastics, glass, concrete)

Matched against: OUR REFERENCE weekday shape (assumption; Energinet check pending)

Size band 80-600 kW · 7 candidates · sector weekend/weekday = nan

| Rank | Source | Site | Typical weekday peak kW | Year peak kW | r | Weekend/weekday |
|---|---|---|---|---|---|---|
| 1 | kit | 2016_LG14 | 290 | 346 | 0.95 | 0.5 |
| 2 | kit | 2016_LG10 | 107 | 124 | 0.85 | 1.03 |
| 3 | kit | 2016_LG18 | 404 | 496 | 0.83 | 0.19 |

## Heat treatment ← DK36 CH Metalindustri (metal industry)

Matched against: OUR REFERENCE weekday shape (assumption; Energinet check pending)

Size band 300-1500 kW · 6 candidates · sector weekend/weekday = nan

| Rank | Source | Site | Typical weekday peak kW | Year peak kW | r | Weekend/weekday |
|---|---|---|---|---|---|---|
| 1 | kit | 2016_LG18 | 404 | 496 | 0.83 | 0.19 |
| 2 | kit | 2016_LG2 | 1437 | 1732 | 0.75 | 0.48 |
| 3 | kit | 2016_LG9 | 932 | 1106 | 0.73 | 0.2 |

## Industrial laundry ← DK36 S Andre serviceydelser (other services, incl. laundries)

Matched against: OUR REFERENCE weekday shape (assumption; Energinet check pending)

Size band 80-600 kW · 7 candidates · sector weekend/weekday = nan

| Rank | Source | Site | Typical weekday peak kW | Year peak kW | r | Weekend/weekday |
|---|---|---|---|---|---|---|
| 1 | kit | 2017_LG29 | 105 | 111 | 0.93 | 0.76 |
| 2 | kit | 2016_LG5 | 100 | 110 | 0.84 | 0.36 |
| 3 | kit | 2016_LG18 | 404 | 496 | 0.82 | 0.19 |

## Chosen (each niche a different plant)

| Niche | KIT plant | Typical weekday peak kW | r |
|---|---|---|---|
| injection_moulding | 2016_LG14 | 290 | 0.95 |
| heat_treatment | 2016_LG18 | 404 | 0.83 |
| industrial_laundry | 2017_LG29 | 105 | 0.93 |