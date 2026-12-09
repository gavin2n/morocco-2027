#!/usr/bin/env python3
"""
Build the Max-Sand Variant HTML dashboard and validated GPX 1.1 master file
from osm_routes_max_sand.json, reusing shared helpers from build_expedition_app.
"""

from pathlib import Path
from build_expedition_app import STAGE_META as BASE_META, build_dashboard_and_gpx, make_nav_pills

BASE_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
OSM_MAX_SAND_JSON = BASE_DIR / "osm_routes_max_sand.json"
HTML_MAX_SAND_OUT = BASE_DIR / "morocco_2027_osm_max_sand.html"
GPX_MAX_SAND_OUT = BASE_DIR / "Morocco_2027_OSM_Max_Sand.gpx"

STAGE_META_MAX_SAND = {
    1: BASE_META[1],
    2: {
        "date": "Thu 21 Jan 2027",
        "title": "Azrou to Todra Gorge & Tinejdad",
        "subtitle": "Midday Col du Zad crossing, Ziz Canyon, Todra slot & eastern staging",
        "surface": "100% Tarmac (N13 / N10 / R703)",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.5,
        "overhead_note": "Midelt/Errachidia fuel + Ziz Gorge photo stop + Todra Gorge narrows visit before rolling east to Tinejdad",
        "daylight_hr": 10.3,
        "daylight_window": "08:21–18:41 UTC+1",
        "fuel_note": "Refuel in Midelt, Errachidia, or Tinghir/Tinejdad before heading south to the dunes on Day 3.",
        "primary_desc": "Cross Col du Zad (2,178m) in midday sun on N13 through Midelt, Tunnel du Légionnaire & Ziz Gorge to Errachidia, west on N10 to Tinghir, visit the 300m Todra Gorge slot canyon (R703, snow-safe), then drive 68 km east along N10 to overnight in Tinejdad — eliminating morning backtracking before Erg Chebbi & Ouzina.",
        "backup_desc": "Optional Dry-Weather Dadès Gorge (Tisdrine Hairpins) Scenic Spur from Tinghir (+99 km / ~2.0h round trip). Avoid the R704 M'Semrir/Agoudal mountain loop (~2,900m) in January.",
        "backup_label": "Optional Dadès Tisdrine Spur",
        "alerts": [
            "Strategic staging: Overnighting in Tinejdad (instead of Todra) keeps Day 2 at 8.7h / 10.3h while giving Day 3 a clean shot across Erg Chebbi, Erg Ouzina & Ramlia.",
            "Watch for shaded black ice and rockfall debris inside the Todra Gorge narrows.",
            "Do NOT attempt the high R704 Dadès <-> Todra dirt loop via M'Semrir/Agoudal (~2,900m) in January."
        ],
        "wikiloc_query": "Todra+Gorge+Tinejdad+Ziz",
        "live_legs": [
            {"offroad": False, "waypoints": [[33.4342, -5.2213], [32.9998, -5.0746], [32.6852, -4.7451], [32.1721, -4.3685], [31.9314, -4.4266], [31.5147, -5.5328], [31.5891, -5.5968]]},
            {"offroad": False, "waypoints": [[31.5891, -5.5968], [31.5147, -5.5328], [31.5128, -5.0234]]}
        ],
        "waypoints": [
            {"name": "Azrou Departure", "lat": 33.4342, "lon": -5.2213, "type": "start"},
            {"name": "Col du Zad Pass (2,178m — Midday Crossing)", "lat": 32.9998, "lon": -5.0746, "type": "danger"},
            {"name": "Midelt Fuel & Coffee", "lat": 32.6852, "lon": -4.7451, "type": "fuel"},
            {"name": "Tunnel du Légionnaire (Ziz Gorge)", "lat": 32.1721, "lon": -4.3685, "type": "waypoint"},
            {"name": "Tinghir N10 Turnoff", "lat": 31.5147, "lon": -5.5328, "type": "waypoint"},
            {"name": "Todra Gorge Narrows (Sightseeing Stop)", "lat": 31.5891, "lon": -5.5968, "type": "waypoint"},
            {"name": "Tinejdad Overnight & Fuel", "lat": 31.5128, "lon": -5.0234, "type": "camp"},
        ],
    },
    3: {
        "date": "Fri 22 Jan 2027",
        "title": "Tinejdad to Erg Chebbi, Ouzina, Ramlia & Oum Jrane",
        "subtitle": "142 km Dakar sand dunes, Oued Rheris fesh-fesh & Maïder basin (zero snow risk)",
        "surface": "R702/N17 Tarmac (164 km) + Dakar Sand Dunes & Oueds (142 km)",
        "is_sand": True,
        "sand_share": 0.70,
        "piste_label": "Dunes & Oued Sand",
        "piste_speed": 26.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Erfoud/Taouz fuel & air-down (0.5h) + Oued Rheris sand scouting & desert camp setup (0.75h)",
        "daylight_hr": 10.5,
        "daylight_window": "08:22–18:50 UTC+1",
        "fuel_note": "Top up in Tinejdad, Erfoud, and Merzouga/Taouz before airing down. Next reliable pump is Tagounite (~235 km away across sand & Maïder pistes).",
        "primary_desc": "Run east on paved R702 via El Jorf to Erfoud, drop south past Merzouga's towering Erg Chebbi dunes to Taouz (164 km tarmac), air down, and tackle 142 km of legendary Paris-Dakar sand pistes through Erg Ouzina, Ramlia's soft Oued Rheris riverbed, and Tafraoute Sidi Ali to camp in the Maïder desert near Oum Jrane.",
        "backup_desc": "Flooded Oued Rheris tarmac bypass south via Alnif (R113) & Tazarine (N12) to Zagora (242 km) if rare winter rain turns Oued Rheris / Lac Maïder into impassable mud.",
        "backup_label": "Flooded Rheris Bypass",
        "leg_speed_rules": [
            {"mode": "paved_all", "regional_speed": 55.0},
            {"mode": "piste_all", "piste_speed": 26.0},
        ],
        "alerts": [
            "Oued Rheris & Ramlia approaches contain soft dune fields and deep fesh-fesh silt — air down at Taouz, maintain momentum, and carry MaxTrax/kinetic strap.",
            "R702 OSM note: OSM flags ~69 km of R702 (Tinejdad–El Jorf–Erfoud) as rough, though the corridor is confirmed fully paved asphalt (modeled as paved tarmac here).",
            "Stays below 1,000 m all day — zero mountain snow or ice risk."
        ],
        "wikiloc_query": "Merzouga+Taouz+Ouzina+Ramlia+Tafraoute+Sidi+Ali",
        "live_legs": [
            {"offroad": False, "allow_unpaved": True, "waypoints": [[31.5128, -5.0234], [31.4887, -4.4015], [31.4319, -4.2325], [31.0991, -4.0116], [30.9067, -3.9961]]},
            {"offroad": True, "waypoints": [[30.9067, -3.9961], [30.7628, -4.1475], [30.6853, -4.4155], [30.6735, -4.6890], [30.6306, -4.8053], [30.5000, -5.0833]]}
        ],
        "waypoints": [
            {"name": "Tinejdad Departure", "lat": 31.5128, "lon": -5.0234, "type": "start"},
            {"name": "El Jorf (R702 Khettaras)", "lat": 31.4887, "lon": -4.4015, "type": "waypoint"},
            {"name": "Erfoud (Fuel)", "lat": 31.4319, "lon": -4.2325, "type": "fuel"},
            {"name": "Merzouga / Erg Chebbi Dunes", "lat": 31.0991, "lon": -4.0116, "type": "waypoint"},
            {"name": "Taouz Checkpoint (Last Fuel & Air Down)", "lat": 30.9067, "lon": -3.9961, "type": "fuel"},
            {"name": "Erg Ouzina Sand Dunes", "lat": 30.7628, "lon": -4.1475, "type": "danger"},
            {"name": "Ramlia / Oued Rheris Crossing (Fesh-Fesh)", "lat": 30.6853, "lon": -4.4155, "type": "danger"},
            {"name": "Tafraoute Sidi Ali Oasis", "lat": 30.6735, "lon": -4.6890, "type": "waypoint"},
            {"name": "Oum Jrane Desert Bivouac (Maïder)", "lat": 30.5000, "lon": -5.0833, "type": "camp"},
        ],
    },
    4: {
        "date": "Sat 23 Jan 2027",
        "title": "Oum Jrane Bivouac to Erg Chigaga Bivouac",
        "subtitle": "Piste Ktawa & Maïder tracks + M'Hamid + 73 km Erg Chigaga dune crossing",
        "surface": "Ktawa Piste & Chigaga Dunes (132 km) + Draa Tarmac (203 km)",
        "is_sand": True,
        "sand_share": 0.50,
        "piste_label": "Ktawa Piste & Dunes",
        "piste_speed": 26.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Tagounite/M'Hamid full fuel & air-down (0.5h) + Chigaga dune camp setup before sunset (0.75h)",
        "daylight_hr": 10.6,
        "daylight_window": "08:26–19:00 UTC+1",
        "fuel_note": "Refuel in Tagounite AND top up to full in M'Hamid before entering the 155 km Erg Chigaga + Lake Iriki sand/pan crossing to Foum Zguid.",
        "primary_desc": "Leave Oum Jrane southwest on the OSM-mapped 'Piste Ktawa - Sidi Ali Tafraoute' across desert plateaus and sand washes into the Draa Valley near Tagounite, drop down N9 to M'Hamid (fuel + air down), and cross 73 km of sand pistes past Oum Lâalag Sacred Oasis into a dune bivouac at Erg Chigaga.",
        "backup_desc": "Rain / flooded Lake Iriki tarmac bailout from Zagora to M'Hamid (96 km) — stop in M'Hamid/Zagora if winter rains turn Lake Iriki into impassable clay mud.",
        "backup_label": "M'Hamid Rain Bypass",
        "leg_speed_rules": [
            {"mode": "standard", "piste_speed": 30.0},
            {"mode": "standard", "piste_speed": 30.0},
            {"mode": "standard", "piste_speed": 22.0},
        ],
        "alerts": [
            "Tight daylight stage (9.7h / 10.6h): Break camp at Oum Jrane by 08:15 sharp to enter M'Hamid sand pistes before 15:00.",
            "Confirm Lake Iriki dry lakebed status in Tagounite/M'Hamid before entering Erg Chigaga.",
            "Low-elevation desert corridor (473–939 m) — completely snow-free."
        ],
        "wikiloc_query": "Tafraoute+Sidi+Ali+Tagounite+Mhamid+Chigaga",
        "live_legs": [
            {"offroad": True, "waypoints": [[30.5000, -5.0833], [29.9804, -5.5801]]},
            {"offroad": False, "waypoints": [[29.9804, -5.5801], [29.8256, -5.7230]]},
            {"offroad": True, "waypoints": [[29.8256, -5.7230], [29.8827, -6.1186], [29.8414, -6.2930]]}
        ],
        "waypoints": [
            {"name": "Oum Jrane Bivouac (08:15 Sharp)", "lat": 30.5000, "lon": -5.0833, "type": "start"},
            {"name": "Tagounite Oasis (Fuel)", "lat": 29.9804, "lon": -5.5801, "type": "fuel"},
            {"name": "M'Hamid El Ghizlane (Last Fuel & Air Down)", "lat": 29.8256, "lon": -5.7230, "type": "fuel"},
            {"name": "Oum Lâalag (Sacred Oasis — OSM RR703)", "lat": 29.8827, "lon": -6.1186, "type": "waypoint"},
            {"name": "Erg Chigaga Dune Bivouac", "lat": 29.8414, "lon": -6.2930, "type": "camp"},
        ],
    },
    5: {
        **BASE_META[4],
        "date": "Sun 24 Jan 2027",
        "overhead_note": "Foum Zguid air-up & police check (0.5h) + Tata/Assa refuel & western highway staging (0.75h)",
        "primary_desc": "Cross the flat Lake Iriki dry pan and desert hamada from Erg Chigaga to Foum Zguid (83 km piste, ~2.9h drive), air up tires, and run fast N12 tarmac via Tissint, Tata, Akka, and Foum El Hisn to Assa (360 km) — skipping the Assa–Smara F6 frontier piste in favor of N21/N1 west to Khenifiss dunes.",
        "daylight_hr": 10.7,
        "daylight_window": "08:28–19:08 UTC+1",
        "fuel_note": "Refuel in Foum Zguid or Tata, then top up normally in Assa (NO 393 km F6 frontier gap in the Max-Sand Variant!).",
        "alerts": [
            "Zero military piste gamble: Ending at Assa sets up a clean tarmac + coastal dune run west to Tan-Tan & Khenifiss on Day 6, skipping the Assa–Labouriat–Smara F6 sector.",
            "Depart Erg Chigaga by 08:15 sharp (9.5h / 10.7h daylight).",
            "Backup overnight option if delayed on Lake Iriki: Tata or Akka."
        ],
    },
    6: {
        "date": "Mon 25 Jan 2027",
        "title": "Assa to Tarfaya (via Khenifiss Coastal Dunes)",
        "subtitle": "Fast Voie Express transit to Lagune de Naïla's towering Atlantic dunes",
        "surface": "N21 / N1 Voie Express (475 km) + Khenifiss Coastal Dunes (12 km+)",
        "is_sand": True,
        "sand_share": 0.80,
        "piste_label": "Coastal Dunes",
        "piste_speed": 30.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Tan-Tan/Akhfennir fuel + Lagune de Naïla coastal dune stop & Tarfaya arrival",
        "daylight_hr": 10.8,
        "daylight_window": "08:30–19:16 UTC+1",
        "fuel_note": "Full highway fuel network at Assa, Guelmim, Tan-Tan, Akhfennir, and Tarfaya.",
        "primary_desc": "Cruise west on RN21 & the modern N1 Voie Express past Guelmim and Tan-Tan to Akhfennir, then drop off tarmac onto coastal tracks framing Lagune de Naïla (Khenifiss National Park's massive white sand dunes meeting the Atlantic) before finishing at Tarfaya (488 km, ~9.0h total).",
        "backup_desc": "Direct 100% tarmac N1 bypass straight to Tarfaya (447 km, ~7.4h total). Optional add-on only with strict low-tide window + extra time: 40 km Plage Blanche beach west of Guelmim.",
        "backup_label": "Direct N1 Coastal",
        "alerts": [
            "Clean 9.0h / 10.8h daylight margin — leaves ~1.8h afternoon buffer to play in Khenifiss dunes or detour slightly east to Sebkha Tah (-55 m salt depression).",
            "Keep printed French fiches ready for Gendarmerie Royale checkpoints entering Tan-Tan & Tarfaya.",
            "Why not Plage Blanche here? Driving the 40 km tidal beach from Guelmim requires strict low-tide timing and pushes Assa -> Tarfaya over daylight."
        ],
        "wikiloc_query": "Akhfennir+Khenifiss+Naila+Tarfaya",
        "live_legs": [
            {"offroad": False, "waypoints": [[28.6114, -9.4367], [28.9870, -10.0574], [28.4378, -11.1032], [28.0667, -12.0333]]},
            {"offroad": True, "waypoints": [[28.0667, -12.0333], [28.0287, -12.2396], [27.9390, -12.9248]]}
        ],
        "waypoints": [
            {"name": "Assa Departure", "lat": 28.6114, "lon": -9.4367, "type": "start"},
            {"name": "Guelmim Desert Gateway", "lat": 28.9870, "lon": -10.0574, "type": "waypoint"},
            {"name": "Tan-Tan Fuel", "lat": 28.4378, "lon": -11.1032, "type": "fuel"},
            {"name": "Akhfennir Park Gateway", "lat": 28.0667, "lon": -12.0333, "type": "fuel"},
            {"name": "Lagune de Naïla / Khenifiss Coastal Dunes", "lat": 28.0287, "lon": -12.2396, "type": "danger"},
            {"name": "Tarfaya Atlantic Camp (Cape Juby)", "lat": 27.9390, "lon": -12.9248, "type": "camp"},
        ],
    },
    7: {
        "date": "Tue 26 Jan 2027",
        "title": "Tarfaya to Laâyoune, Boujdour & Dakhla PK25",
        "subtitle": "613 km Atlantic N1 transit to rejoin the main rally on schedule",
        "surface": "100% Tarmac (N1 / RN3) + Lagoon Sand Entry",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.0,
        "overhead_note": "N1 police checkpoints (fiches) + Laâyoune/Boujdour fuel + wind-blown sand watch",
        "daylight_hr": 10.9,
        "daylight_window": "08:31–19:22 UTC+1",
        "fuel_note": "Subsidized tax-free Western Sahara fuel at Tarfaya, Laâyoune, Boujdour, Oued Lakraa, and Dakhla.",
        "primary_desc": "Leave Tarfaya at 08:15 for a fast, flat 613 km run down the N1 (TAH 1) past Sebkha Tah, Laâyoune, Boujdour, and Oued Lakraa cliffs onto the Dakhla Peninsula to link up at PK25 Lagoon Camp right on Tuesday evening.",
        "backup_desc": "N/A (Single N1 Coastal Highway).",
        "backup_label": "Backup",
        "alerts": [
            "Tight 10.1h / 10.9h daylight stage (613 km) — depart Tarfaya promptly at 08:15.",
            "Watch for drifting sand tongues blown across N1 tarmac by strong Atlantic trade winds.",
            "Keep printed fiches ready for 5–6 Gendarmerie Royale checkpoints along N1."
        ],
        "wikiloc_query": "Tarfaya+Laayoune+Boujdour+Dakhla",
        "live_legs": [
            {"offroad": False, "waypoints": [[27.9390, -12.9248], [27.1536, -13.2033], [26.1333, -14.4833], [24.8912, -14.8210], [23.9017, -15.7851]]}
        ],
        "waypoints": [
            {"name": "Tarfaya Departure (08:15 Sharp)", "lat": 27.9390, "lon": -12.9248, "type": "start"},
            {"name": "Laâyoune N1 Southbound (Fuel)", "lat": 27.1536, "lon": -13.2033, "type": "fuel"},
            {"name": "Boujdour Coastal Refuel", "lat": 26.1333, "lon": -14.4833, "type": "fuel"},
            {"name": "Oued Lakraa Coastal Checkpoint", "lat": 24.8912, "lon": -14.8210, "type": "waypoint"},
            {"name": "Dakhla Lagoon PK25 Camp", "lat": 23.9017, "lon": -15.7851, "type": "camp"},
        ],
    },
    8: BASE_META[8],
    9: {
        "date": "Thu 28 Jan 2027",
        "title": "Dakhla (PK25) to Bir Gandouz via Porto Rico & Imlili",
        "subtitle": "77 km Sahara salt-pool & coastal dune detour + Hotel Barbas briefing",
        "surface": "N1 Tarmac (243 km) + Desert Sand Tracks (77 km)",
        "is_sand": True,
        "sand_share": 0.70,
        "piste_label": "Imlili Sand Tracks",
        "piste_speed": 25.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.0,
        "overhead_note": "Porto Rico / Sebkhet Imlili sand tracks + southern N1 checkpoints (fiches) + Bir Gandouz fuel",
        "daylight_hr": 11.0,
        "daylight_window": "08:32–19:30 UTC+1",
        "fuel_note": "Fill EVERY tank and jerrycan at Bir Gandouz / Hotel Barbas (last cheap subsidized Moroccan fuel before crossing Guerguerat into Mauritania!).",
        "primary_desc": "Turn that final 262 km highway run into a desert finale: head south on N1 from PK25, branch off near the Tropic of Cancer onto 77 km of sand/desert tracks to Porto Rico Beach's cliff dunes and Sebkhet Imlili's relict fish-filled desert salt pools, then rejoin N1 south to Hotel Barbas for the mandatory briefing with Desert Guide Dahid.",
        "backup_desc": "Direct 100% N1 highway straight to Bir Gandouz (262 km, ~4.9h total) skipping the Imlili sand loop.",
        "backup_label": "Direct N1 Highway",
        "alerts": [
            "Comfortable 7.7h / 11.0h daylight — plenty of time to explore Porto Rico cliffs & Sebkhet Imlili desert pools without rushing.",
            "Confirmed Hotel Barbas / Bir Gandouz coordinates: 22.0547, -16.7474.",
            "Confirm Mauritanian e-Visa / passport validity (>6 months) and vehicle papers during the Hotel Barbas briefing."
        ],
        "wikiloc_query": "Dakhla+Porto+Rico+Imlili+Bir+Gandouz",
        "live_legs": [
            {"offroad": False, "waypoints": [[23.9017, -15.7851], [23.4375, -15.9350]]},
            {"offroad": True, "waypoints": [[23.4375, -15.9350], [23.4000, -15.9500], [23.2459, -15.9206], [23.1600, -16.0350]]},
            {"offroad": False, "waypoints": [[23.1600, -16.0350], [22.0547, -16.7474]]}
        ],
        "waypoints": [
            {"name": "Dakhla PK25 Departure", "lat": 23.9017, "lon": -15.7851, "type": "start"},
            {"name": "Tropic of Cancer / Imlili Turnoff (N1)", "lat": 23.4375, "lon": -15.9350, "type": "waypoint"},
            {"name": "Porto Rico Beach & Cliff Dunes", "lat": 23.4000, "lon": -15.9500, "type": "waypoint"},
            {"name": "Sebkhet Imlili Desert Salt Pools", "lat": 23.2459, "lon": -15.9206, "type": "danger"},
            {"name": "N1 Southern Rejoin", "lat": 23.1600, "lon": -16.0350, "type": "waypoint"},
            {"name": "Bir Gandouz / Hotel Barbas (Guide Briefing & Fuel)", "lat": 22.0547, "lon": -16.7474, "type": "camp"},
        ],
    },
}


def main():
    config = {
        "page_title": "Morocco 2027 Off-Road Expedition — OSM Max-Sand Variant Topo & GPX",
        "badge": "Dakar 2027 • Max-Sand Variant",
        "badge_cls": "bg-orange-500 text-slate-950",
        "header_title": "MOROCCO EXPEDITION — MAX-SAND VARIANT (OUZINA + RAMLIA + MAÏDER + CHIGAGA + IMLILI)",
        "header_sub": "Real OpenStreetMap Trail Geometry + SRTM Elevation &rarr; Tanger Med &rarr; Todra &rarr; Erg Chebbi/Ouzina/Ramlia &rarr; Erg Chigaga/Iriki &rarr; Khenifiss &rarr; Imlili &rarr; Bir Gandouz",
        "nav_pills_html": make_nav_pills("maxsand"),
        "gpx_name": "Morocco 2027 Off-Road Expedition — OSM Max-Sand Variant",
        "gpx_desc": "Max-Sand OSM-correlated tracks (Erg Chebbi, Ouzina, Ramlia, Maider, Erg Chigaga, Lake Iriki, Khenifiss, Dune Blanche, Porto Rico & Sebkhet Imlili) with SRTM elevation.",
        "gpx_prefix": "Morocco_2027_Max_Sand",
        "master_gpx_filename": "Morocco_2027_OSM_Max_Sand.gpx",
    }
    build_dashboard_and_gpx(
        OSM_MAX_SAND_JSON, STAGE_META_MAX_SAND, HTML_MAX_SAND_OUT, GPX_MAX_SAND_OUT, config
    )


if __name__ == "__main__":
    main()
