# Morocco 2027 Off-Road Expedition — OSM-Correlated Topo Maps & GPX

Interactive Leaflet topographic maps, SRTM elevation profiles, realistic 4x4 stage timing models, and XML-validated GPX 1.1 tracks for **Jan 20–28, 2027** (Tanger Med → Bir Gandouz / Hotel Barbas).

## Route Variants Included

1. **Route Hub:** `index.html` — side-by-side comparison, launch links, direct GPX downloads, and [LLM/Agent Provenance](https://gavin2n.github.io/morocco-2027/#llm-provenance).
2. **Agent / LLM Context:** `llms.txt` — machine-readable breakdown of audit fixes, Valhalla/SRTM pipeline, speed tiers, and explicit OSM tag overrides (`MW6` & `R702`).
3. **Max-Sand Variant (Recommended):** `morocco_2027_osm_max_sand.html` + `Morocco_2027_OSM_Max_Sand.gpx`
   - **3,565.9 km** total | **464.5 km** genuine desert sand/dunes/lagoons (Erg Chebbi, Erg Ouzina, Ramlia / Oued Rheris, Maïder / Piste Ktawa, Erg Chigaga, Lake Iriki, Khenifiss Coastal Dunes, Dune Blanche, Porto Rico & Sebkhet Imlili).
   - Skips snowy mountain off-roading and skips the high-risk Assa–Smara MW6 military checkpoint corridor.
4. **Baseline v2 (Classic MW6):** `morocco_2027_osm_expedition_master.html` + `Morocco_2027_OSM_Master_Expedition.gpx`
   - **3,341.4 km** total | **550.4 km** unpaved (174.9 km dunes/Iriki/lagoon + 375.5 km Assa–Smara MW6 desert hamada).

---

## Publish Live in 60 Seconds via GitHub Pages (Recommended)

> **Why GitHub Pages instead of Google Drive?**  
> Google Drive works great for sharing raw `.gpx` files to import into OsmAnd or Gaia GPS, **but Drive refuses to execute HTML/JavaScript**, so opening an HTML map in Drive only shows source code or a blank preview. **GitHub Pages** serves `index.html` and both interactive Leaflet maps live on phones and laptops for free.

```bash
# 1. Create a new empty repository on GitHub (e.g., morocco-2027-expedition)
# 2. Push this local Git repo:
git remote add origin https://github.com/<YOUR_USERNAME>/morocco-2027-expedition.git
git push -u origin main

# 3. In GitHub: Settings -> Pages -> Deploy from a branch -> main / (root) -> Save
# Live URL: https://<YOUR_USERNAME>.github.io/morocco-2027-expedition/
```

## Local Browser Preview

```bash
python3 -m http.server 8080
# Open http://localhost:8080/index.html
```

## Regenerating OSM Data & Maps

```bash
python3 fetch_osm_routes.py     # Fetch Baseline v2 tracks via Valhalla + SRTM
python3 fetch_max_sand.py       # Fetch Max-Sand tracks via Valhalla + SRTM
python3 build_expedition_app.py # Build Baseline v2 HTML + GPX
python3 build_max_sand_app.py   # Build Max-Sand HTML + GPX
```
