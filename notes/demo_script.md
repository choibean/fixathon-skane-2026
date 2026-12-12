# Demo script (60 seconds) – draft 12 Dec, 15:15

Check the clicks against the final web panel before 16:30. Numbers are from /api/automate on 9 Dec 2026, Kraftringen tariff.

**Before going on stage:** start the app (`scripts/dev.sh` or `.venv/bin/uvicorn api.main:app --port 8000`), open http://127.0.0.1:8000 in Firefox, select plastics + Kraftringen + 9 Dec. It runs offline.

| Time | Click | Say |
|---|---|---|
| 0–10 s | Panel open on the plastics factory | "This is a plastics factory in Skåne. Every morning its machines, dryers and hot water start in the same hour. That one hour sets its peak fee for the month." |
| 10–20 s | Press **Plan tomorrow**. Point at the risk hours | "At 17:00 the engine forecasts tomorrow's load from the meter history. It sees the peak coming at 08:00." |
| 20–35 s | Point at the chart: routine vs plan | "It plans the whole site. Production line 3 and the lighting are critical, so they are never touched. Everything that can move, moves. Peak: 217 kW down to 170." |
| 35–45 s | Point at **Auto-approved** and the action timeline | "Approval is automatic. The owner set the rules once: what must never stop, when the cold room must be ready. Anything outside those rules is simply dropped. Then the plan is written to the site's own controls: timers, drives, setpoints. Here simulated." |
| 45–55 s | Point at the money box | "About 121,000 kronor a year for this site. Half is the subscription, 62,000, because the peak sets what you pay all year. Then 14,000 in power fees and about 45,000 from cheaper hours. We take 30 percent of what we measurably save. No saving, no fee." |
| 55–60 s | Point at pooled Skåne MW | "Pooled across many factories, that is megawatts of flexibility for E.ON's local market. We turn peaks into income." |

**If there's time (rules, 15 s):** switch to cold storage. "Here the cheapest plan would move the defrost by more than two hours. That breaks the owner's rule, so the engine drops that change by itself and still approves the rest: peak 98 to 86 kW. Nobody has to answer anything."

**If asked "is this real data?":** "The forecast and savings are tested on 44 real factories from Norway and Germany, billed with real Swedish 2026 tariffs and SE4 prices. Control is simulated today. A pilot connects to a real site's controls."

**If the app fails:** use the screenshots in the deck (take them at 16:15) and tell the same story.

**Don't say:** that E.ON or ABB is a partner; any funding amount; "all companies must" about the energy-audit law.
