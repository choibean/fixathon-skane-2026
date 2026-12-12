# Archive: do not build here

Earlier prototypes, kept for reference and for copying parts into `engine/`, `api/` and `web/`.
All new work follows `IMPLEMENTATION_PLAN.md`.

| Folder | What it was | Worth reusing |
|---|---|---|
| `sim/` | First flat-power plastics factory simulation | Nothing new |
| `twins/` | Python twin engine: 5 sites (plastics, metal, food, bakery, glass) in JSON, minute-level asset physics, wireframe | `twins/assets.py` (asset physics), `twins/config/sites/*.json` (machine lists for templates), `twins/config/tariffs.json` |
| `twin/` | Browser twin: plastics factory, in-browser optimizer, bill per tariff | `twin/engine.js` machine list, `twin/build_data.py` price export |

Paths inside these scripts assume their old location, so they may not run from here without edits.
