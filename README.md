# Morocco 2027 Off-Road Expedition — OSM Topo Maps, GPX & Offline MO4 Atlas

Interactive topographic maps, SRTM elevation profiles, realistic late-January daylight models, XML-validated GPX 1.1 tracks, and an offline Chris Scott *Morocco Overland* Contingency Piste Atlas for **Jan 20–28, 2027** (Tanger Med → Bir Gandouz / Hotel Barbas).

## Live Hub & Routes Included

- **Route Hub, Provenance, FX, Fuel & Weather Guide:** [https://gavin2n.github.io/morocco-2027/](https://gavin2n.github.io/morocco-2027/) (`index.html` + `#shopping-appendix` wool cloaks / rural buys / customs / oranges, tea & `#food-guide` + `#currency-rates` live 6-currency UK→Gambia FX matrix + `#fuel-prices` regional petrol/diesel prices in local currency & live GBP + `#weather-temps` drive & campsite weather with Open-Meteo 16-day live forecast)
- **Offline MO4 / TMT / H.A.T Piste Atlas (`morocco_overland_atlas.html` + `Morocco_Overland_Chris_Scott_OSM_Appendix.gpx`):**
  - 100% standalone single-file HTML (`617 KB`, zero external CDN dependencies) with embedded Leaflet 1.9.4, vector coastline/highway basemap, and **112 routes (17,585 km)** spanning **Official Trans Morocco Trail v4.13 (33 tracks, A–Z)**, **High Atlas Traverse v2.27 (6 tracks, H0–H4)**, **66 MO4 8-region OSM corridors**, **7-day Dakhla Challenge 2012 GPS tracklog (811.8 km)**, and **62 danger/fuel POIs**, plus 6 weather/contingency simulators, 3-variant overlays, region filters, and an offline Detour GPX stitcher.
- **Option 3 — Grand Sahara Hybrid (`morocco_2027_osm_hybrid_v3.html` + `Morocco_2027_OSM_Hybrid_v3.gpx`):**
  - **3,583.1 km** total | **575.8 km** sand + MO4 F6 dirt/chott (Erg Chebbi, Ouzina, Ramlia, Maïder/Ktawa, Erg Chigaga, Lake Iriki, **1-day MO4 F6 Assa–Chott Mezwat–Smara**, Dune Blanche, Porto Rico & Sebkhet Imlili).
- **Option 2 — Max-Sand Variant (`morocco_2027_osm_max_sand.html` + `Morocco_2027_OSM_Max_Sand.gpx`):**
  - **3,565.9 km** total | **464.5 km** genuine desert sand/dunes/lagoons (swaps F6 frontier corridor for Khenifiss Coastal Dunes; ~235 km max fuel gap, low checkpoint risk).
- **Option 1 — Baseline v2 (`morocco_2027_osm_expedition_master.html` + `Morocco_2027_OSM_Master_Expedition.gpx`):**
  - **3,276.1 km** total | **298.7 km** unpaved — updated directly from *Morocco Overland 4* pp. 266 & 268 to fix the `KM218` SE military-zone routing error and stage on **Chott Mezwat (KM258)**.
- **Route 4 (Reference Track) — Dakhla Challenge 2012 (`#dakhla-2012-map` + `Dakhla_Challenge_2012.gpx`, 223 KB):**
  - **811.8 km** / **7 days** / **2,733 GPS points** — **partial reference track only** (Midelt → Foum Zguid; stops ~1,200 km north of Dakhla, not a complete Tanger Med → Barbas itinerary). Audited against **2026 OpenStreetMap** via Valhalla `/trace_attributes`: **375.4 km (46%) tarmac** (Day 3 Agoudal–Todra is **100% paved**) / **436.4 km (54%) unpaved** (note: Day 5 flags `Tizi N Ouli Ousir track (abandoned)` on OSM). Enriched with Open-Meteo SRTM elevations, embedded on `index.html`, and integrated offline as the `dakhla2012` layer in `morocco_overland_atlas.html`.
- **Agent / LLM Context:** `llms.txt` — machine-readable provenance, pipeline details, MO4 photo verification notes, and guardrails.

## Offline Field Usage (PWA & Air-Gapped HTML)

1. Open the hub or maps once on phone/tablet before departure — `sw.js` precaches all HTML apps, GPX files, vendored Leaflet assets, and viewed map tiles.
2. For guaranteed air-gapped access in the Sahara (works even opened directly from phone Files app / iOS Safari without internet), click **`💾 Save Offline HTML`** inside `morocco_overland_atlas.html`.

## Regenerating Data & Builds

```bash
python3 fetch_osm_routes.py     # Fetch Baseline v2 (MO4 F6) via Valhalla + SRTM
python3 fetch_max_sand.py       # Fetch Max-Sand via Valhalla + SRTM
python3 fetch_hybrid_v3.py      # Fetch Hybrid v3 via Valhalla + SRTM
python3 fetch_mo_atlas.py       # Fetch 66 8-region MO4 corridors + ingest official TMT v4.13 & HAT v2.27 GPXs
python3 build_expedition_app.py # Build Baseline v2 HTML + GPX
python3 build_max_sand_app.py   # Build Max-Sand HTML + GPX
python3 build_hybrid_v3_app.py  # Build Hybrid v3 HTML + GPX
python3 build_mo_atlas.py       # Build standalone Offline Atlas HTML + Appendix GPX
```
