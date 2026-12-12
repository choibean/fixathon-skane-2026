# The digital twin (one concept, one file)

**The twin is `engine/config/templates/plastics_factory.json`.** Everything builds on it:

- **Engine** (`engine/`): reads the template, simulates the baseline, optimizes, bills it.
- **API** (`api/`): serves results for this template.
- **Web** (`web/`): draws this factory's machines, curve and plan.
- **Pitch/video**: this factory is the story.

What the twin is: one plastics factory in Skåne (SE4), 2 shifts 06:00-22:00, 14 machines, each described by
the same four flexibility classes (shiftable, storable, interruptible, fixed), plus start-order rules.
Real inputs: SE4 15-min prices + imbalance prices (`data/raw/`), 2026 grid tariffs (`notes/tariffs_and_factcheck.md`).
Simulated: the factory itself (typical machine values).

Rules:
1. Change the factory by editing the JSON, never by hardcoding machines in code.
2. Bakery and cold storage come later as copies of this exact schema. No new fields without telling the team.
3. Open questions live in the template's `_open_questions` until the team decides.

Source for the machine values: `IMPLEMENTATION_PLAN.md` 2.4, cross-checked with `archive/twins/config/sites/plastics.json`.
