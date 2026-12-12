"""Download raw, free, no-account data for Fixathon Skåne (Energy track).
Raw collection only: no modelling. Re-runnable: skips files that exist.
"""
import csv, json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
UA = {"User-Agent": "fixathon-data-fetch/0.1"}
LOG = open(os.path.join(ROOT, "_fetch_log.txt"), "a")


def log(msg):
    line = time.strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    LOG.write(line + "\n"); LOG.flush()


def get(url, dest, timeout=120, retries=3):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r, open(dest + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(dest + ".part", dest)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(60); continue
            if e.code == 404:
                return False
            time.sleep(5 * (a + 1))
        except Exception:
            time.sleep(5 * (a + 1))
    log(f"FAIL {url}")
    return False


def p(*parts):
    return os.path.join(ROOT, *parts)


# 1. Fixathon materials
get("https://raw.githubusercontent.com/energy-modelling-toolkit/hydro-power-database/master/data/jrc-hydro-power-plant-database.csv", p("jrc", "jrc-hydro-power-plant-database.csv"))
get("https://drive.google.com/uc?export=download&id=1P_qdsHOsjqeT9L3Cbvoo3uoZ1qTqaRAQ", p("fixathon", "dataset_catalogue.csv"))
get("https://drive.google.com/uc?export=download&id=1TvTiS0nSyaWjeq_St9K62URrEjoA1yya", p("fixathon", "data_source_register.xlsx"))
for n in ["seapattern_screening", "steel_load_profile", "engine_maintenance"]:
    get(f"https://aelia.se/fixathon/fixathon_{n}.html", p("fixathon", f"demo_{n}.html"))
log("fixathon materials done")

# 2. Small ABB-track datasets (cheap insurance if we pivot tracks)
get("https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip", p("abb", "uci_steel_energy.zip"))
get("https://archive.ics.uci.edu/static/public/551/gas+turbine+co+and+nox+emission+data+set.zip", p("abb", "uci_gas_turbine.zip"))
log("abb small datasets done")

# 3. SMHI hydrological observations: station lists for flow, level, ice, water temp
params = {1: "flow_daily", 3: "water_level", 4: "water_temp", 5: "ice_freeze", 6: "ice_breakup", 7: "ice_thickness"}
stations = {}
for k, name in params.items():
    f = p("smhi_hydroobs", f"stations_{name}.json")
    get(f"https://opendata-download-hydroobs.smhi.se/api/version/1.0/parameter/{k}.json", f)
    try:
        stations[k] = json.load(open(f))["station"]
    except Exception:
        stations[k] = []
log("smhi station lists done")
# full daily-flow archive for every station, plus ice series
for k in [1, 5, 6, 7]:
    for s in stations.get(k, []):
        sid = s["key"]
        get(f"https://opendata-download-hydroobs.smhi.se/api/version/1.0/parameter/{k}/station/{sid}/period/corrected-archive/data.csv",
            p("smhi_hydroobs", params[k], f"{sid}.csv"))
    log(f"smhi param {k} series done ({len(stations.get(k, []))} stations)")

# 4. Open-Meteo per Nordic JRC plant: GloFAS river discharge + daily temperature (ice proxy)
rows = [r for r in csv.DictReader(open(p("jrc", "jrc-hydro-power-plant-database.csv"), encoding="utf-8"))
        if r["country_code"] in ("SE", "FI", "NO")]
rows.sort(key=lambda r: {"SE": 0, "FI": 1, "NO": 2}[r["country_code"]])
log(f"open-meteo: {len(rows)} Nordic plants")
for i, r in enumerate(rows):
    lat, lon, pid = r["lat"], r["lon"], r["id"]
    ok1 = get(f"https://flood-api.open-meteo.com/v1/flood?latitude={lat}&longitude={lon}"
              f"&daily=river_discharge&start_date=2000-01-01&end_date=2025-12-31",
              p("openmeteo_flood", f"{pid}.json"))
    ok2 = get(f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
              f"&start_date=2015-01-01&end_date=2025-12-31&daily=temperature_2m_mean,precipitation_sum,snowfall_sum",
              p("openmeteo_weather", f"{pid}.json"))
    time.sleep(1.5)  # stay well under free-tier limits
    if i % 100 == 0:
        log(f"open-meteo {i}/{len(rows)}")
log("open-meteo done")

# 5. OpenStreetMap Sweden extract (to find the ~1,850 Swedish plants JRC misses)
get("https://download.geofabrik.de/europe/sweden-latest.osm.pbf", p("osm", "sweden-latest.osm.pbf"), timeout=1800)
log("osm sweden done")
log("ALL DONE")
