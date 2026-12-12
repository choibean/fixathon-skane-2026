# Peakwise frontend

The React and TypeScript dashboard talks to the FastAPI server through Vite's `/api` proxy. From the repository root, run `scripts/dev.sh`, or start the backend and run `npm install && npm run dev` in this directory. `npm run build` type-checks and builds the frontend; FastAPI serves `dist/` when it is present.

The site-meter CSV upload accepts 96 non-negative quarter-hour readings, one per line in the last comma-separated column, with an optional header. Uploaded site data are estimated without locked submeters because individual measured curves are not supplied by that control. Equipment, forecasts and annual savings are illustrative; market data are sourced from ENTSO-E via the Rebase Grid API.
