#!/usr/bin/env python3
"""
Build Option 3: Grand Sahara Hybrid HTML dashboard and validated GPX 1.1 master file
(Max-Sand Eastern/Southern Dunes + 1-Day Verified MO4 F6 + Dune Blanche + Imlili).
"""

from pathlib import Path
from build_expedition_app import STAGE_META as BASE_META, build_dashboard_and_gpx, make_nav_pills
from build_max_sand_app import STAGE_META_MAX_SAND

BASE_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
HYBRID_JSON = BASE_DIR / "osm_routes_hybrid_v3.json"
HTML_HYBRID_OUT = BASE_DIR / "morocco_2027_osm_hybrid_v3.html"
GPX_HYBRID_OUT = BASE_DIR / "Morocco_2027_OSM_Hybrid_v3.gpx"

STAGE_META_HYBRID = {
    1: STAGE_META_MAX_SAND[1],
    2: STAGE_META_MAX_SAND[2],
    3: STAGE_META_MAX_SAND[3],
    4: STAGE_META_MAX_SAND[4],
    5: {
        **STAGE_META_MAX_SAND[5],
        "sand_share": 0.25,
        "subtitle": "83 km Lake Iriki dry-pan crossing + 360 km fast N12 staging for MO4 F6",
        "overhead_note": "Foum Zguid air-up & police check (0.5h) + Tata/Assa full refuel & MO4 F6 jerrycan/fiches staging (0.75h)",
        "fuel_note": "Refuel in Foum Zguid or Tata, then CRITICAL STAGING IN ASSA (Petrom west end, 28.6174, -9.4506): fill ALL tanks + carry spare fuel safety margin for tomorrow's 393 km 1-day MO4 F6 run to Smara.",
        "primary_desc": "Cross Lake Iriki dry pan and desert hamada from Erg Chigaga to Foum Zguid (83 km piste, ~2.9h drive), air up tires, and run fast N12 tarmac via Tissint, Tata, Akka, and Foum El Hisn to Assa (360 km) — staging cleanly for Day 6's 1-day Assa->Smara MO4 F6 desert run.",
        "alerts": [
            "Hybrid v3 sets up the best of both worlds: after Erg Chebbi, Ouzina, Ramlia, Chigaga & Iriki, overnight in Assa ready for tomorrow's 1-day MO4 F6 frontier piste.",
            "Confirm MO4 F6 (Assa -> Labouriat -> Chott Mezwat -> Smara) checkpoint status locally in Assa and keep 50+ printed French fiches handy.",
            "Depart Erg Chigaga by 08:15 sharp (9.5h / 10.7h daylight). Backup overnight if delayed: Tata or Akka."
        ],
    },
    6: {
        "date": "Mon 25 Jan 2027",
        "title": "Assa to Smara via Full MO4 F6 (1-Day Run)",
        "subtitle": "MO4 Nov 2023 survey — 152 km paved + 124 km dirt/Chott Mezwat + 117 km N14 tarmac",
        "surface": "Paved R103/N14 (269 km) + MO4 F6 Dirt & Chott Mezwat (124 km)",
        "is_sand": False,
        "sand_share": 0.33,
        "piste_label": "MO4 F6 Piste & Chott",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Assa Petrom exit + KM152 air-down + KM249 scouting + KM273 air-up & Smara checkpoints",
        "daylight_hr": 10.8,
        "daylight_window": "08:30–19:16 UTC+1",
        "fuel_note": "Fill to brim at Assa Petrom (west end, 28.6174, -9.4506) + carry safety reserve. End-to-end MO4 F6 is 393 km (269 km paved + 124 km dirt) into Smara's 3 fuel stations (subsidized Western Sahara fuel begins here).",
        "primary_desc": "Run Morocco Overland 4's flagship Far West route F6 in a single clean day (393 km total, ~8.5h moving+ops): 152 km paved past deserted Labouriat (don't miss the KM39 SW turnoff!), air down at KM152 Gnifida Dakar mounds, run 124 km of sand/oueds/chott via Oued Afra (KM194), STRAIGHT SOUTH at KM218 F7 Crossroads (never SE into military lands!), Oued Kara (KM240), the KM249 guelta/sand pinch point, and across Chott Mezwat (KM258->KM269, stay S & W away from eastern berm) to pop onto paved N14 at KM273 and roll into Smara (Hotel Sahariano / 3 fuels).",
        "backup_desc": "MO4 F5 western bailout from KM152 via Msied (28.0148, -10.8138) to Tan-Tan on the N1 highway (294 km) if checkpoints turn you back or rains flood Oued Kara.",
        "backup_label": "MO4 F5 Msied Bailout",
        "leg_speed_rules": [
            {"mode": "paved_all", "regional_speed": 58.0},
            {"mode": "piste_all", "piste_speed": 35.0},
            {"mode": "standard"},
        ],
        "alerts": [
            "CRITICAL MO4 F6 MILITARY RULE (KM218): At 27.4837, -10.6481 (F7 Crossroads), continue SOUTH. Going SE leads into military lands and probable trouble.",
            "DON'T MISS KM39 SW TURNOFF (28.3515, -9.3934): Continuing south down N17/R103 toward Zag gets you turned back.",
            "KM249 PINCH POINT (27.2768, -10.7263): Low cliff with guelta or flood-churned sand — do not run solo (bypass hill left; well at 27.2816, -10.7300).",
            "CHOTT MEZWAT BERM (KM258->KM269): Berm pushed up on E side — string it S & W to 27.1719, -10.8666 (Seguia el Hamra), then 4 km W to N14. Stay strictly on tarmac on N14 (Humvee patrols; 50+ fiches)."
        ],
        "wikiloc_query": "Assa+Labouriat+Chott+Mezwat+Smara",
        "live_legs": [
            {"offroad": False, "allow_unpaved": True, "waypoints": [[28.6174, -9.4506], [28.3515, -9.3934], [28.1684, -9.8462], [27.8760, -10.2504]]},
            {"offroad": True, "waypoints": [[27.8760, -10.2504], [27.7673, -10.3833], [27.6166, -10.5216], [27.4837, -10.6481], [27.4035, -10.6626], [27.2844, -10.6495], [27.2768, -10.7263], [27.2259, -10.7728], [27.1719, -10.8666], [27.1750, -10.9067]]},
            {"offroad": False, "waypoints": [[27.1750, -10.9067], [26.9195, -11.7722], [26.7443, -11.6875]]}
        ],
        "waypoints": [
            {"name": "Assa Petrom Fuel (KM0 — 08:15 Sharp + Fiches)", "lat": 28.6174, "lon": -9.4506, "type": "fuel"},
            {"name": "KM39 SW Turnoff (Do NOT go S to Zag!)", "lat": 28.3515, "lon": -9.3934, "type": "danger"},
            {"name": "Deserted Labouriat Outpost (KM121)", "lat": 28.1684, "lon": -9.8462, "type": "waypoint"},
            {"name": "KM152 Leave Asphalt / Gnifida Dakar Mounds (Air Down)", "lat": 27.8760, "lon": -10.2504, "type": "danger"},
            {"name": "KM194 Oued Afra & Well (Western Sahara Line)", "lat": 27.6166, "lon": -10.5216, "type": "waypoint"},
            {"name": "KM218 F7 Crossroads — GO SOUTH (Never SE!)", "lat": 27.4837, "lon": -10.6481, "type": "danger"},
            {"name": "KM249 Guelta / Sand Pinch Point (Not Solo!)", "lat": 27.2768, "lon": -10.7263, "type": "danger"},
            {"name": "KM258 Chott Mezwat North Edge (Stay S & W)", "lat": 27.2259, "lon": -10.7728, "type": "waypoint"},
            {"name": "KM273 Rejoin Paved N14 & Air Up", "lat": 27.1750, "lon": -10.9067, "type": "waypoint"},
            {"name": "KM390 Smara (3 Fuels + Hotel Sahariano)", "lat": 26.7443, "lon": -11.6875, "type": "camp"},
        ],
    },
    7: {
        "date": "Tue 26 Jan 2027",
        "title": "Smara to Laâyoune & Boujdour (Atlantic Recovery)",
        "subtitle": "Easy 405 km Western Sahara tarmac recovery stage via N14 & N1",
        "surface": "100% Tarmac (N14 / N1 Coastal Highway)",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.0,
        "overhead_note": "Smara->Laâyoune police barrages (fiches) + subsidized fuel & tyre/mechanical check in Laâyoune",
        "daylight_hr": 10.9,
        "daylight_window": "08:31–19:22 UTC+1",
        "fuel_note": "Cheap subsidized fuel at Smara, Laâyoune, and Boujdour — zero fuel anxiety all day.",
        "primary_desc": "Enjoy a relaxed recovery day after yesterday's full MO4 F6 run: cruise 217 km NW on paved N14 from Smara to Laâyoune (stop at Foum El Oued Atlantic dunes for lunch if desired), then run 188 km down the flat N1 coastal highway to overnight in Boujdour — splitting the Dakhla transit cleanly instead of a 613 km haul.",
        "backup_desc": "If MO4 F6 was closed yesterday and you bailed to Tan-Tan, run direct coastal N1 via Tarfaya & Laâyoune to Boujdour (505 km, ~8.5h total) to sync right back up.",
        "backup_label": "Tan-Tan -> Boujdour Catch-Up",
        "alerts": [
            "Easy ~7.0h / 10.9h recovery stage — nearly 4 hours of margin for lunch at Foum El Oued beach or tyre/filter checks in Laâyoune.",
            "Keep printed fiches ready for Gendarmerie Royale checkpoints leaving Smara and entering Laâyoune & Boujdour.",
            "Note on rally schedule: lands at Dakhla PK25 tomorrow afternoon (Day 8) with enough daylight to visit Dune Blanche + Dakhla mechanics."
        ],
        "wikiloc_query": "Smara+Laayoune+Boujdour",
        "live_legs": [
            {"offroad": False, "waypoints": [[26.7443, -11.6875], [27.1536, -13.2033], [26.1333, -14.4833]]}
        ],
        "waypoints": [
            {"name": "Smara Departure (Subsidized Fuel)", "lat": 26.7443, "lon": -11.6875, "type": "start"},
            {"name": "Laâyoune N14/N1 Junction (Fuel / Lunch)", "lat": 27.1536, "lon": -13.2033, "type": "fuel"},
            {"name": "Boujdour Coastal Town (26.1333, -14.4833)", "lat": 26.1333, "lon": -14.4833, "type": "camp"},
        ],
    },
    8: {
        "date": "Wed 27 Jan 2027",
        "title": "Boujdour to Dakhla PK25 + Servicing & Dune Blanche",
        "subtitle": "Morning 320 km coastal N1 sprint + afternoon Dakhla town prep & lagoon dune loop",
        "surface": "N1/RN3 Tarmac (398 km) + Dune Blanche Lagoon Sand (19 km)",
        "is_sand": True,
        "sand_share": 0.85,
        "piste_label": "Lagoon Sand & Dunes",
        "piste_speed": 22.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Oued Lakraa police checks + Dakhla town fuel/filters/groceries + PK25 camp check-in",
        "daylight_hr": 10.9,
        "daylight_window": "08:31–19:23 UTC+1",
        "fuel_note": "Top up ALL tanks & jerrycans in Dakhla (subsidized fuel) and stock Mauritanian transit water/food before Bir Gandouz.",
        "primary_desc": "Leave Boujdour at 08:15 for a clean 320 km morning sprint down N1/RN3 past Oued Lakraa cliffs to Dakhla PK25 Lagoon (~4.7h), then use your afternoon ~3h buffer for the 97 km Dune Blanche sand loop (OSM 'Piste bord lagune') plus Dakhla Town tyre rotation, air filter blow-out, and Mauritania grocery provisioning.",
        "backup_desc": "Direct Boujdour -> Dakhla Town servicing -> PK25 (skipping the Dune Blanche loop if a vehicle needs extra workshop hours — 376 km tarmac, ~6.3h total).",
        "backup_label": "Skip Dune Blanche (Workshop Priority)",
        "leg_speed_rules": [
            {"mode": "standard"},
            {"mode": "standard", "piste_speed": 22.0},
        ],
        "alerts": [
            "Reaches Dakhla PK25 comfortably (~8.0h total vs 10.9h daylight) while still fitting Dune Blanche + Dakhla Town mechanical prep.",
            "Check Atlantic tide timing before driving low beach tracks near Dune Blanche — rising tides trap vehicles in soft wet sand.",
            "Watch for wind-blown drifting sand tongues on N1 south of Boujdour."
        ],
        "wikiloc_query": "Boujdour+Dakhla+Dune+Blanche",
        "live_legs": [
            {"offroad": False, "waypoints": [[26.1333, -14.4833], [24.8912, -14.8210], [23.9017, -15.7851]]},
            {"offroad": True, "waypoints": [[23.9017, -15.7851], [23.8220, -15.7448], [23.7170, -15.9500], [23.9017, -15.7851]]}
        ],
        "waypoints": [
            {"name": "Boujdour Departure (08:15 Sharp)", "lat": 26.1333, "lon": -14.4833, "type": "start"},
            {"name": "Oued Lakraa Coastal Checkpoint", "lat": 24.8912, "lon": -14.8210, "type": "waypoint"},
            {"name": "Dakhla Lagoon PK25 Camp (Check-in)", "lat": 23.9017, "lon": -15.7851, "type": "camp"},
            {"name": "La Dune Blanche (Afternoon Tidal Watch)", "lat": 23.8220, "lon": -15.7448, "type": "danger"},
            {"name": "Dakhla Town (Mechanics / Fuel / Mauritania Prep)", "lat": 23.7170, "lon": -15.9500, "type": "fuel"},
        ],
    },
    9: STAGE_META_MAX_SAND[9],
}


def main():
    config = {
        "page_title": "Morocco 2027 Off-Road Expedition — Option 3: Grand Sahara Hybrid Topo & GPX",
        "badge": "Dakar 2027 • Hybrid v3 (Best of Both)",
        "badge_cls": "bg-teal-500 text-slate-950",
        "header_title": "MOROCCO EXPEDITION — OPTION 3: GRAND SAHARA HYBRID (OUZINA + CHIGAGA + MO4 F6 + IMLILI)",
        "header_sub": "Real OSM Trail Geometry + SRTM &rarr; Todra &rarr; Erg Chebbi/Ouzina/Ramlia &rarr; Chigaga/Iriki &rarr; 1-Day MO4 F6 (Chott Mezwat/Smara) &rarr; Imlili &rarr; Bir Gandouz",
        "nav_pills_html": make_nav_pills("hybrid"),
        "gpx_name": "Morocco 2027 Off-Road Expedition — Option 3: Grand Sahara Hybrid",
        "gpx_desc": "Grand Sahara Hybrid OSM tracks combining Erg Chebbi, Ouzina, Ramlia, Maider, Erg Chigaga, Lake Iriki, 1-day MO4 F6 Assa-Smara, Dune Blanche, and Sebkhet Imlili.",
        "gpx_prefix": "Morocco_2027_Hybrid_v3",
        "master_gpx_filename": "Morocco_2027_OSM_Hybrid_v3.gpx",
    }
    build_dashboard_and_gpx(
        HYBRID_JSON, STAGE_META_HYBRID, HTML_HYBRID_OUT, GPX_HYBRID_OUT, config
    )


if __name__ == "__main__":
    main()
