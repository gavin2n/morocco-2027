#!/usr/bin/env python3
"""
Build the upgraded, OSM-correlated Morocco 2027 Off-Road Expedition Topo Map HTML dashboard
and export a validated GPX 1.1 master file directly from osm_routes.json.
"""

import json
import html
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
OSM_JSON = BASE_DIR / "osm_routes.json"
HTML_OUT = BASE_DIR / "morocco_2027_osm_expedition_master.html"
GPX_OUT = BASE_DIR / "Morocco_2027_OSM_Master_Expedition.gpx"

# Curated, verified stage metadata paired with fetched OSM tracks (Baseline v2: Low-Snow + Todra Gorge + Chigaga Camp + Laayoune)
STAGE_META = {
    1: {
        "date": "Wed 20 Jan 2027",
        "title": "Tanger Med to Azrou",
        "subtitle": "Autoroute transit & Middle Atlas foothills (north of Col du Zad)",
        "surface": "100% Tarmac (A5 / A2 / N13)",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 2.0,
        "overhead_note": "Tanger Med disembark + TVIP customs/X-ray (1.0–1.5h) + fuel/tolls/lunch (0.5h)",
        "daylight_hr": 10.3,
        "daylight_window": "08:25–18:45 UTC+1",
        "fuel_note": "Full fuel network on A5/A2 and Meknes/Azrou. Carry cash (MAD) for Autoroutes du Maroc tolls.",
        "primary_desc": "Exit Tanger Med onto A5 toll motorway south past Rabat/Kenitra, east on A2 to Meknes, and south on N13 to Azrou (1,250–1,448m). Stopping north of Col du Zad absorbs ferry/TVIP delays and avoids crossing the 2,178m pass in dusk or black ice.",
        "backup_desc": "Early-Ferry / Clear-Pass Push to Midelt via Col du Zad (2,178m). Only run this if you clear Tanger Med port before 10:00 and Col du Zad is confirmed dry/snow-free.",
        "backup_label": "Early Push to Midelt",
        "alerts": [
            "Winter safety fix: Stops in Azrou (~7.6h total incl. customs) so you cross Col du Zad (2,178m) in warm midday sun on Day 2 rather than near dusk.",
            "Expect 1.0–2.0 hrs at Tanger Med for vehicle TVIP entry and X-ray scan.",
            "No drones permitted into Morocco without prior written authorization (strictly enforced at Tanger Med X-ray)."
        ],
        "wikiloc_query": "Tanger+Med+Azrou+N13",
        "live_legs": [
            {"offroad": False, "waypoints": [[35.8795, -5.5136], [34.2610, -6.5802], [33.8935, -5.5473], [33.4342, -5.2213]]}
        ],
        "waypoints": [
            {"name": "Tanger Med Port Exit (TVIP Customs)", "lat": 35.8795, "lon": -5.5136, "type": "start"},
            {"name": "Kenitra A5 Toll Junction", "lat": 34.2610, "lon": -6.5802, "type": "waypoint"},
            {"name": "Meknes A2/N13 Exit (Fuel / Alternative Stop)", "lat": 33.8935, "lon": -5.5473, "type": "fuel"},
            {"name": "Azrou Mountain Gateway Camp / Hotel", "lat": 33.4342, "lon": -5.2213, "type": "camp"},
        ],
    },
    2: {
        "date": "Thu 21 Jan 2027",
        "title": "Azrou to Todra Gorge (Tinghir)",
        "subtitle": "Midday Col du Zad crossing, Ziz Canyon & 300m Todra limestone slot",
        "surface": "100% Tarmac (N13 / N10 / R703)",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.5,
        "overhead_note": "Midelt/Errachidia fuel + Ziz Gorge photo stop + afternoon walk in Todra Gorge narrows",
        "daylight_hr": 10.3,
        "daylight_window": "08:21–18:41 UTC+1",
        "fuel_note": "Refuel in Midelt, Errachidia, or Tinghir. Plenty of stations along N13 and N10.",
        "primary_desc": "Cross Col du Zad (2,178m) in midday sun on cleared N13 highway through Midelt, Tunnel du Légionnaire & Ziz Gorge to Errachidia, west on N10 to Tinghir, and 15 km north on paved R703 into Todra Gorge (~1,350–1,400m, snow-safe).",
        "backup_desc": "Optional Dry-Weather Dadès Gorge (Tisdrine Hairpins) Scenic Spur from Todra/Tinghir (+99 km / ~2.0h round trip to Tisdrine, 1,778m). Only add if you pushed to Midelt on Day 1 or reach Tinghir by 15:00 with dry tarmac. Avoid the R704 M'Semrir/Agoudal mountain loop (snow-prone ~2,900m).",
        "backup_label": "Optional Dadès Tisdrine Spur",
        "alerts": [
            "Skips snowy Jebel Saghro (2,283m Tizi n'Tazazert) while keeping dramatic canyon scenery in snow-safe Todra Gorge (1,350–1,400m).",
            "Watch for shaded black ice and rockfall debris in the Todra narrows early/late in the day.",
            "Do NOT attempt the high R704 Dadès <-> Todra dirt loop via M'Semrir/Agoudal (~2,900m) in January."
        ],
        "wikiloc_query": "Todra+Gorge+Tinghir+Ziz",
        "live_legs": [
            {"offroad": False, "waypoints": [[33.4342, -5.2213], [32.9998, -5.0746], [32.6852, -4.7451], [32.1721, -4.3685], [31.9314, -4.4266], [31.5147, -5.5328], [31.5891, -5.5968]]}
        ],
        "waypoints": [
            {"name": "Azrou Departure", "lat": 33.4342, "lon": -5.2213, "type": "start"},
            {"name": "Col du Zad Pass (2,178m — Midday Crossing)", "lat": 32.9998, "lon": -5.0746, "type": "danger"},
            {"name": "Midelt Fuel & Coffee", "lat": 32.6852, "lon": -4.7451, "type": "fuel"},
            {"name": "Tunnel du Légionnaire (Ziz Gorge)", "lat": 32.1721, "lon": -4.3685, "type": "waypoint"},
            {"name": "Errachidia N13/N10 Junction", "lat": 31.9314, "lon": -4.4266, "type": "waypoint"},
            {"name": "Tinghir N10 Gateway (Fuel)", "lat": 31.5147, "lon": -5.5328, "type": "fuel"},
            {"name": "Todra Gorge Narrows Camp / Auberge", "lat": 31.5891, "lon": -5.5968, "type": "camp"},
        ],
    },
    3: {
        "date": "Fri 22 Jan 2027",
        "title": "Todra Gorge to Erg Chigaga Bivouac",
        "subtitle": "Low-altitude R113/N12 transit + 73 km Sahara sand piste into the dunes",
        "surface": "Low Tarmac (346 km) + Deep Sand & Dunes (73 km)",
        "is_sand": True,
        "sand_share": 0.65,
        "piste_label": "Sand & Dunes",
        "piste_speed": 22.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.5,
        "overhead_note": "Alnif/Zagora transit + M'Hamid full fuel & air-down (0.75h) + dusk dune bivouac arrival (0.75h)",
        "daylight_hr": 10.5,
        "daylight_window": "08:22–18:50 UTC+1",
        "fuel_note": "Top up in Tinghir or Zagora, then fill EVERY tank in M'Hamid (last reliable fuel before 155 km combined Chigaga + Lake Iriki sand/piste burn to Foum Zguid; budget 1.5x–2x fuel consumption in deep sand).",
        "primary_desc": "Drop out of Tinghir onto the newly paved, snow-free R113/N12 corridor via Alnif & Tazarine to Zagora and M'Hamid (346 km low tarmac). Air down in M'Hamid and drive 73 km of sand pistes past Oum Lâalag (Sacred Oasis) straight into a desert bivouac inside the Erg Chigaga dunes.",
        "backup_desc": "Rain / Flooded Lake Iriki Bailout to Zagora (250 km tarmac via Alnif & Tazarine). Stay in Zagora if winter storms flood Lake Iriki clays into impassable mud.",
        "backup_label": "Rain Bypass (Zagora)",
        "alerts": [
            "Tight daylight stage (10.3h / 10.5h): Leave Todra Gorge by 08:15 sharp so you hit M'Hamid sand piste before 14:30 and set up Erg Chigaga camp before 18:50 sunset.",
            "Want MORE sand here? Swap the paved Alnif -> Zagora leg for the Eastern Paris-Dakar sand corridor (Alnif -> Tafraoute Sidi Ali -> Lac Maïder -> Tagounite -> M'Hamid).",
            "Confirm Lake Iriki is dry in M'Hamid before committing into Erg Chigaga."
        ],
        "wikiloc_query": "Mhamid+Oum+Laalag+Chigaga",
        "live_legs": [
            {"offroad": False, "waypoints": [[31.5891, -5.5968], [31.5147, -5.5328], [31.1170, -5.1670], [30.7722, -5.5458], [30.3324, -5.8383], [29.8256, -5.7230]]},
            {"offroad": True, "waypoints": [[29.8256, -5.7230], [29.8827, -6.1186], [29.8414, -6.2930]]}
        ],
        "waypoints": [
            {"name": "Todra Gorge Departure (08:15 Sharp)", "lat": 31.5891, "lon": -5.5968, "type": "start"},
            {"name": "Tinghir R113 Turnoff", "lat": 31.5147, "lon": -5.5328, "type": "waypoint"},
            {"name": "Alnif (Low-Altitude R113)", "lat": 31.1170, "lon": -5.1670, "type": "waypoint"},
            {"name": "Tazarine (N12)", "lat": 30.7722, "lon": -5.5458, "type": "waypoint"},
            {"name": "Zagora Oasis (Fuel)", "lat": 30.3324, "lon": -5.8383, "type": "fuel"},
            {"name": "M'Hamid El Ghizlane (Last Fuel & Air Down)", "lat": 29.8256, "lon": -5.7230, "type": "fuel"},
            {"name": "Oum Lâalag (Sacred Oasis — OSM RR703)", "lat": 29.8827, "lon": -6.1186, "type": "waypoint"},
            {"name": "Erg Chigaga Dune Bivouac", "lat": 29.8414, "lon": -6.2930, "type": "camp"},
        ],
    },
    4: {
        "date": "Sat 23 Jan 2027",
        "title": "Erg Chigaga Bivouac to Assa (via Lake Iriki & N12)",
        "subtitle": "83 km Lake Iriki dry-pan crossing + 360 km fast N12 MW6 staging",
        "surface": "Iriki Pan & Piste (83 km) + Fast N12 Tarmac (360 km)",
        "is_sand": True,
        "sand_share": 0.25,
        "piste_label": "Iriki Pan & Piste",
        "piste_speed": 28.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Foum Zguid air-up & police check (0.5h) + Tata/Assa full refuel & MO4 F6 jerrycan/water staging (0.75h)",
        "daylight_hr": 10.6,
        "daylight_window": "08:26–19:00 UTC+1",
        "fuel_note": "Refuel in Foum Zguid or Tata, then CRITICAL STAGING IN ASSA (Petrom W end, 28.6174, -9.4506): fill ALL tanks + safety reserve for MO4 F6 (393 km Assa -> Smara: 152 km paved + 124 km dirt + 117 km N14 paved).",
        "primary_desc": "Cross the flat Lake Iriki dry pan and desert hamada from Erg Chigaga to Foum Zguid (83 km piste, ~2.9h drive), air up tires, and run fast N12 tarmac via Tissint, Tata, Akka, and Foum El Hisn to Assa (360 km) — arriving with time to refuel and prep printed fiches for MO4 F6.",
        "backup_desc": "Flooded Iriki Tarmac Bypass from Zagora via Agdz (N9) -> Tazenakht (R108) -> Foum Zguid (R111) -> N12 to Assa (585 km — split overnight in Tata/Akka if delayed).",
        "backup_label": "Flooded Iriki Bypass",
        "alerts": [
            "Depart Erg Chigaga by 08:15 sharp (~9.5h total vs 10.6h daylight). Skipping the Anti-Atlas W4 mine detour saves ~45 min and sharp-rock tire risk.",
            "Verify MO4 F6 (Assa -> Labouriat -> Chott Mezwat -> Smara) checkpoint status in Assa and carry 50+ printed French fiches.",
            "Backup overnight option if delayed on Lake Iriki: Tata or Akka, then run N12 to Tan-Tan on Day 5."
        ],
        "wikiloc_query": "Chigaga+Iriki+Foum+Zguid+Assa",
        "live_legs": [
            {"offroad": True, "waypoints": [[29.8414, -6.2930], [29.8127, -6.5047], [30.0764, -6.8778]]},
            {"offroad": False, "waypoints": [[30.0764, -6.8778], [29.9032, -7.3179], [29.7428, -7.9725], [29.3919, -8.2568], [29.0170, -8.8900], [28.6114, -9.4367]]}
        ],
        "waypoints": [
            {"name": "Erg Chigaga Dune Departure (08:15 Sharp)", "lat": 29.8414, "lon": -6.2930, "type": "start"},
            {"name": "Lake Iriki Dry Pan Crossing", "lat": 29.8127, "lon": -6.5047, "type": "waypoint"},
            {"name": "Foum Zguid Checkpoint & Air-Up (Fuel)", "lat": 30.0764, "lon": -6.8778, "type": "fuel"},
            {"name": "Tissint Oasis (N12)", "lat": 29.9032, "lon": -7.3179, "type": "waypoint"},
            {"name": "Tata Fuel & Provisions", "lat": 29.7428, "lon": -7.9725, "type": "fuel"},
            {"name": "Akka Oasis (N12)", "lat": 29.3919, "lon": -8.2568, "type": "waypoint"},
            {"name": "Foum El Hisn Junction", "lat": 29.0170, "lon": -8.8900, "type": "waypoint"},
            {"name": "Assa Critical Refuel & MW6 Staging", "lat": 28.6114, "lon": -9.4367, "type": "camp"},
        ],
    },
    5: {
        "date": "Sun 24 Jan 2027",
        "title": "Assa to Chott Mezwat Bivouac (MO4 F6)",
        "subtitle": "MO4 Nov 2023 survey — 152 km paved past Labouriat + 106 km Dakar/afra/Oued Kara dirt",
        "surface": "Paved R103/Asphalt (152 km) + MO4 F6 Dirt & Chott Approach (106 km)",
        "is_sand": False,
        "sand_share": 0.35,
        "piste_label": "MO4 F6 Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.25,
        "overhead_note": "Assa Petrom fuel + fiches checkpoints + air-down at KM152 + KM249 scouting & Chott Mezwat camp setup",
        "daylight_hr": 10.7,
        "daylight_window": "08:28–19:08 UTC+1",
        "fuel_note": "Top up at Assa Petrom (west end, 28.6174, -9.4506). Total MO4 F6 distance Assa -> Smara is 393 km (only 124 km unpaved + 269 km tarmac; carry spare fuel safety margin).",
        "primary_desc": "Verified against Morocco Overland 4 (Nov 2023 Dacia Duster survey): take R103/asphalt 152 km SW across Oued Draa (do NOT miss the KM39 SW turnoff!) past deserted Labouriat (KM121) to KM152 (Gnifida mesas). Air down onto Dakar mounds (KM171/174), cross Oued Afra (KM194, well nearby), GO STRAIGHT SOUTH at KM218 F7 Crossroads (never SE into military lands!), cross Oued Kara (KM240), clear the KM249 guelta/sand pinch point, and drop onto the north edge of Chott Mezwat (KM258) to wild camp.",
        "backup_desc": "MO4 F5 western bailout from KM152 via Msied (28.0148, -10.8138) to Tan-Tan on the N1 highway (294 km total) if turned back at checkpoints or bad weather.",
        "backup_label": "MO4 F5 Msied Bailout",
        "leg_speed_rules": [
            {"mode": "paved_all", "regional_speed": 58.0},
            {"mode": "piste_all", "piste_speed": 35.0},
        ],
        "alerts": [
            "CRITICAL MO4 F6 MILITARY RULE (KM218): At 27.4837, -10.6481 (F7 Crossroads), continue SOUTH. Going SE leads directly into military lands and probable trouble (fixed in v3).",
            "DON'T MISS KM39 SW TURNOFF: Carrying straight south down N17/R103 toward Zag gets you cordially turned back by military checkpoints.",
            "KM249 PINCH POINT (27.2768, -10.7263): Low cliff with guelta or flood-churned sand — do not tackle solo (hill bypass left; well at 27.2816, -10.7300). Quiet alternative bivouacs near Oued Afra (KM194) or Oued Kara (KM240).",
            "Asphalt crept in from both ends — only 124 km of F6 is now dirt (rest is paved), so MO4 F6 can even be driven in 1 day (~7.2h moving) if pushing straight to Smara."
        ],
        "wikiloc_query": "Assa+Labouriat+Smara",
        "live_legs": [
            {"offroad": False, "allow_unpaved": True, "waypoints": [[28.6174, -9.4506], [28.3515, -9.3934], [28.1684, -9.8462], [27.8760, -10.2504]]},
            {"offroad": True, "waypoints": [[27.8760, -10.2504], [27.7673, -10.3833], [27.6166, -10.5216], [27.4837, -10.6481], [27.4035, -10.6626], [27.2844, -10.6495], [27.2768, -10.7263], [27.2631, -10.7501], [27.2259, -10.7728]]}
        ],
        "waypoints": [
            {"name": "Assa Petrom Fuel (KM0 — Fill Tanks + Fiches)", "lat": 28.6174, "lon": -9.4506, "type": "fuel"},
            {"name": "KM39 SW Turnoff / Draa (Do NOT go S to Zag!)", "lat": 28.3515, "lon": -9.3934, "type": "danger"},
            {"name": "Deserted Labouriat Outpost (KM121)", "lat": 28.1684, "lon": -9.8462, "type": "waypoint"},
            {"name": "KM152 Leave Asphalt / Gnifida Dakar Mounds (Air Down)", "lat": 27.8760, "lon": -10.2504, "type": "danger"},
            {"name": "KM194 Oued Afra & Well (Western Sahara Line)", "lat": 27.6166, "lon": -10.5216, "type": "waypoint"},
            {"name": "KM218 F7 Crossroads — GO SOUTH (Never SE!)", "lat": 27.4837, "lon": -10.6481, "type": "danger"},
            {"name": "KM240 Oued Kara South Bank", "lat": 27.2844, "lon": -10.6495, "type": "waypoint"},
            {"name": "KM249 Guelta / Sand Pinch Point (Not Solo! Well Nearby)", "lat": 27.2768, "lon": -10.7263, "type": "danger"},
            {"name": "KM258 Chott Mezwat North Edge Bivouac", "lat": 27.2259, "lon": -10.7728, "type": "camp"},
        ],
    },
    6: {
        "date": "Mon 25 Jan 2027",
        "title": "Chott Mezwat to Smara & Laâyoune (Foum El Oued)",
        "subtitle": "18 km Chott Mezwat pan crossing + 117 km N14 tarmac to Smara + 239 km to Atlantic",
        "surface": "Chott Mezwat Pan (18 km) + Paved N14 Highway (357 km)",
        "is_sand": False,
        "sand_share": 0.25,
        "piste_label": "Chott Mezwat Pan",
        "piste_speed": 30.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.5,
        "overhead_note": "Air-up at N14 (KM273) + Smara subsidized fuel & checkpoints + N14/Laâyoune police barrages",
        "daylight_hr": 10.8,
        "daylight_window": "08:30–19:16 UTC+1",
        "fuel_note": "Smara (KM390, 3 fuel stations in a row after the roundabout) ends the 393 km gap and begins subsidized tax-free Western Sahara fuel (Hotel Sahariano next door).",
        "primary_desc": "Run the plateau across Chott Mezwat S & W (staying away from the berm pushed up on the eastern edge) to KM269 at the Seguia el Hamra, pop 4 km west onto paved N14 at KM273, air up, and cruise past KM368 (F4 junction) into Smara for cheap fuel before rolling west on N14 through Laâyoune to Atlantic camp at Foum El Oued.",
        "backup_desc": "If F6 was closed on Day 5 and you bailed via F5 to Tan-Tan, run fast N1 coastal highway via Tarfaya & Laâyoune to Foum El Oued (340 km — time for Khenifiss dunes).",
        "backup_label": "Tan-Tan N1 Coastal Bypass",
        "leg_speed_rules": [
            {"mode": "piste_all", "piste_speed": 30.0},
            {"mode": "standard"},
        ],
        "alerts": [
            "CHOTT MEZWAT BERM NOTE (KM258->KM269): Berm pushed up along the east side — string the crossing South & West to 27.1719, -10.8666 where it feeds into Seguia el Hamra, then 4 km W to N14.",
            "KM273->KM390 N14 runs north of military bases with Humvee patrols — stay strictly on tarmac, keep 50+ printed fiches ready, zero off-piste wandering.",
            "KM368 junction (26.9195, -11.7722): turn S 22 km for Smara fuel, or head N 83 km to Tan-Tan (F4 cuts NW toward Akhfenir). Stopping at Foum El Oued keeps Day 6 relaxed (~7.6h total vs 10.8h daylight)."
        ],
        "wikiloc_query": "Smara+Laayoune+Foum+El+Oued",
        "live_legs": [
            {"offroad": True, "waypoints": [[27.2259, -10.7728], [27.1719, -10.8666], [27.1750, -10.9067]]},
            {"offroad": False, "waypoints": [[27.1750, -10.9067], [26.9195, -11.7722], [26.7443, -11.6875], [27.1536, -13.2033], [27.1736, -13.3989]]}
        ],
        "waypoints": [
            {"name": "KM258 Chott Mezwat North Bivouac (Stay S & W)", "lat": 27.2259, "lon": -10.7728, "type": "start"},
            {"name": "KM269 Chott Mezwat SW Exit (Seguia el Hamra)", "lat": 27.1719, "lon": -10.8666, "type": "waypoint"},
            {"name": "KM273 Rejoin Paved N14 & Air Up", "lat": 27.1750, "lon": -10.9067, "type": "waypoint"},
            {"name": "KM368 Smara / Tan-Tan (F4) Junction", "lat": 26.9195, "lon": -11.7722, "type": "waypoint"},
            {"name": "KM390 Smara (3 Fuels + Hotel Sahariano)", "lat": 26.7443, "lon": -11.6875, "type": "fuel"},
            {"name": "Laâyoune N14/N1 Junction", "lat": 27.1536, "lon": -13.2033, "type": "fuel"},
            {"name": "Foum El Oued Atlantic Camp", "lat": 27.1736, "lon": -13.3989, "type": "camp"},
        ],
    },
    7: {
        "date": "Tue 26 Jan 2027",
        "title": "Laâyoune (Foum El Oued) to Dakhla Lagoon (PK25)",
        "subtitle": "531 km N1 Atlantic coastal cruise via Boujdour to link up with rally",
        "surface": "100% Tarmac (N1 / RN3) + Lagoon Sand Entry",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.0,
        "overhead_note": "N1 police checkpoints (fiches) + Boujdour fuel + wind-blown sand watch + PK25 check-in",
        "daylight_hr": 10.9,
        "daylight_window": "08:31–19:22 UTC+1",
        "fuel_note": "Subsidized fuel in Laâyoune, Boujdour, roadside relays (Oued Lakraa), and Dakhla entrance.",
        "primary_desc": "Clean, flat 531 km coastal run south down N1 (TAH 1) through Boujdour and past Atlantic cliffs and shipwrecks at Oued Lakraa, branching onto RN3 down the Dakhla Peninsula to PK25 Lagoon Camp right on schedule for Tuesday evening.",
        "backup_desc": "N/A (Single N1 Coastal Highway).",
        "backup_label": "Backup",
        "alerts": [
            "Comfortable 8.9h total vs 10.9h daylight (+2h buffer) — hits Dakhla PK25 right on Tue 26 Jan as originally scheduled.",
            "Watch for drifting sand tongues blown across N1 tarmac by strong Atlantic trade winds (slow down before crests).",
            "Keep printed fiches accessible for 4–5 Gendarmerie Royale checkpoints along N1."
        ],
        "wikiloc_query": "Laayoune+Boujdour+Dakhla+N1",
        "live_legs": [
            {"offroad": False, "waypoints": [[27.1736, -13.3989], [27.1536, -13.2033], [26.1333, -14.4833], [24.8912, -14.8210], [23.9017, -15.7851]]}
        ],
        "waypoints": [
            {"name": "Foum El Oued Departure", "lat": 27.1736, "lon": -13.3989, "type": "start"},
            {"name": "Laâyoune N1 Southbound (Fuel)", "lat": 27.1536, "lon": -13.2033, "type": "fuel"},
            {"name": "Boujdour Coastal Refuel", "lat": 26.1333, "lon": -14.4833, "type": "fuel"},
            {"name": "Oued Lakraa Coastal Checkpoint", "lat": 24.8912, "lon": -14.8210, "type": "waypoint"},
            {"name": "Dakhla Lagoon PK25 Camp", "lat": 23.9017, "lon": -15.7851, "type": "camp"},
        ],
    },
    8: {
        "date": "Wed 27 Jan 2027",
        "title": "Dakhla Rest, Servicing & Dune Blanche",
        "subtitle": "Mechanical check, air filters, provisioning & lagoon sand loop",
        "surface": "Tarmac + Lagoon Sand Tracks (19 km unpaved)",
        "is_sand": True,
        "sand_share": 0.85,
        "piste_label": "Sand & Dunes",
        "piste_speed": 22.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 0.5,
        "overhead_note": "Mechanical inspection, tire rotation, air filter blow-out & Mauritania provisioning",
        "daylight_hr": 10.9,
        "daylight_window": "08:31–19:23 UTC+1",
        "fuel_note": "Top up ALL tanks & jerrycans in Dakhla (subsidized fuel) and stock cash/water/food before Mauritania.",
        "primary_desc": "Low-mileage prep day: 97 km total loop from PK25 out to Dune Blanche (OSM 'Piste bord lagune') for sand play/photos, into Dakhla town for mechanical servicing, spares, fuel & groceries, and back to PK25.",
        "backup_desc": "N/A (Rest & Mechanical Prep Day).",
        "backup_label": "Backup",
        "alerts": [
            "Check tide timing before driving low beach tracks near Dune Blanche — rising Atlantic tides trap vehicles in soft wet sand.",
            "Last major city for reliable 4x4 mechanics, welding, spare tires, and supermarket provisioning before Mauritania."
        ],
        "wikiloc_query": "Dakhla+Dune+Blanche",
        "live_legs": [
            {"offroad": True, "waypoints": [[23.9017, -15.7851], [23.8220, -15.7448], [23.7170, -15.9500], [23.9017, -15.7851]]}
        ],
        "waypoints": [
            {"name": "Dakhla PK25 Camp", "lat": 23.9017, "lon": -15.7851, "type": "start"},
            {"name": "La Dune Blanche (White Dune)", "lat": 23.8220, "lon": -15.7448, "type": "waypoint"},
            {"name": "Dakhla Town (Fuel / Mechanics / Provisions)", "lat": 23.7170, "lon": -15.9500, "type": "fuel"},
        ],
    },
    9: {
        "date": "Thu 28 Jan 2027",
        "title": "Dakhla (PK25) to Bir Gandouz (Hotel Barbas)",
        "subtitle": "Final N1 southern leg to Mauritania border staging & guide briefing",
        "surface": "100% Tarmac (RN3 / N1 — TAH 1)",
        "is_sand": False,
        "sand_share": 0.0,
        "piste_label": "Desert Piste",
        "piste_speed": 35.0,
        "extra_piste_km": 0.0,
        "overhead_hr": 1.0,
        "overhead_note": "3–4 southern checkpoints (fiches) + final subsidized Moroccan refuel at Bir Gandouz",
        "daylight_hr": 11.0,
        "daylight_window": "08:32–19:30 UTC+1",
        "fuel_note": "Fill EVERY tank and jerrycan at Bir Gandouz / Hotel Barbas (last cheap subsidized Moroccan fuel before crossing Guerguerat into Mauritania!).",
        "primary_desc": "Easy 262 km highway run north off the peninsula to N1, then south past Cintra Bay and the Tropic of Cancer to Hotel Barbas in Bir Gandouz (~75 km north of Guerguerat) for the mandatory briefing with Desert Guide Dahid. *(Optional sand detour: add Sebkhet Imlili & Porto Rico Dunes ~110 km south of Dakhla.)*",
        "backup_desc": "N/A (Single N1 Highway).",
        "backup_label": "Backup",
        "alerts": [
            "Optional Sand Bonus: Turn ~15 km inland off N1 ~110 km south of Dakhla to visit the desert pools & dunes of Sebkhet Imlili + Porto Rico Beach (+1.5–2.0h, fits easily inside 11.0h daylight).",
            "Confirmed coordinates: Hotel Barbas / Bir Gandouz is at 22.0547, -16.7474 (original HTML placed it ~55 km SSE in empty desert).",
            "Confirm Mauritanian e-Visa / passport validity (>6 months), vehicle papers, and border timing during the Hotel Barbas briefing."
        ],
        "wikiloc_query": "Bir+Gandouz+Hotel+Barbas+Imlili",
        "live_legs": [
            {"offroad": False, "waypoints": [[23.9017, -15.7851], [22.0547, -16.7474]]}
        ],
        "waypoints": [
            {"name": "Dakhla PK25 Departure", "lat": 23.9017, "lon": -15.7851, "type": "start"},
            {"name": "Tropic of Cancer Marker (N1)", "lat": 23.4375, "lon": -15.9350, "type": "waypoint"},
            {"name": "Bir Gandouz / Hotel Barbas (Guide Briefing & Fuel)", "lat": 22.0547, "lon": -16.7474, "type": "camp"},
        ],
    },
}


def calc_terrain_mix(tarmac_km: float, unp_km: float, sand_share: float = 0.0) -> dict:
    """Split distance into rough 3-tier Tarmac / Trail-Pan / Sand km & percentages."""
    tarmac = round(max(0.0, tarmac_km), 1)
    sand = round(max(0.0, unp_km * sand_share), 1)
    trail = round(max(0.0, unp_km - sand), 1)
    tot = tarmac + trail + sand
    if tot <= 0.01:
        return {"tarmac_km": 0.0, "trail_km": 0.0, "sand_km": 0.0, "tarmac_pct": 100, "trail_pct": 0, "sand_pct": 0}
    p_tar = int(round(100.0 * tarmac / tot))
    p_snd = int(round(100.0 * sand / tot))
    p_trl = max(0, 100 - p_tar - p_snd)
    if p_tar + p_trl + p_snd != 100:
        p_tar = max(0, 100 - p_trl - p_snd)
    return {
        "tarmac_km": tarmac,
        "trail_km": trail,
        "sand_km": sand,
        "tarmac_pct": p_tar,
        "trail_pct": p_trl,
        "sand_pct": p_snd,
    }


def compute_realistic_time(
    brk, is_sand, extra_piste_km, overhead_hr, piste_speed=35.0, is_primary=True, leg_rules=None, legs_meta=None, sand_share=0.0
):
    """Compute realistic 4x4 overland driving & total times from OSM road breakdown."""
    if is_primary and leg_rules and legs_meta and len(leg_rules) == len(legs_meta):
        mot = nat = reg = unp = 0.0
        drive_hr = 0.0
        for lm, rule in zip(legs_meta, leg_rules):
            lb = lm["breakdown"]
            l_mot = lb["motorway_km"]
            l_nat = lb["national_km"]
            l_reg = lb["regional_local_km"]
            l_unp = lb["unpaved_track_km"]
            mode = rule.get("mode", "standard")
            if mode == "paved_all":
                # Reclassify false rough-surface tags (e.g. paved R702) into regional tarmac
                l_reg += l_unp
                l_unp = 0.0
            elif mode == "piste_all":
                # Reclassify graded rural approach roads into desert piste
                l_unp += l_reg + l_nat
                l_reg = l_nat = 0.0
            reg_spd = rule.get("regional_speed", 46.0)
            p_spd = rule.get("piste_speed", piste_speed)
            drive_hr += l_mot / 95.0 + l_nat / 68.0 + l_reg / reg_spd + l_unp / p_spd
            mot += l_mot
            nat += l_nat
            reg += l_reg
            unp += l_unp
        oh = overhead_hr
        return {
            "drive_hr": round(drive_hr, 1),
            "total_hr": round(drive_hr + oh, 1),
            "overhead_hr": round(oh, 1),
            "terrain_mix": calc_terrain_mix(mot + nat + reg, unp, sand_share),
            "effective_breakdown": {
                "motorway_km": round(mot, 1),
                "national_km": round(nat, 1),
                "regional_km": round(reg, 1),
                "piste_sand_km": round(unp, 1),
            },
        }

    mot = brk["motorway_km"]
    nat = brk["national_km"]
    reg = brk["regional_local_km"]
    unp = brk["unpaved_track_km"]

    if is_primary and extra_piste_km > 0:
        # Reclassify remote desert RN/RP kilometers into piste bucket for accurate speed modeling
        take_reg = min(reg, extra_piste_km)
        reg -= take_reg
        rem = extra_piste_km - take_reg
        take_nat = min(nat, rem)
        nat -= take_nat
        unp += take_reg + take_nat

    eff_piste_speed = piste_speed if is_primary else 35.0
    drive_hr = mot / 95.0 + nat / 68.0 + reg / 46.0 + unp / eff_piste_speed
    oh = overhead_hr if is_primary else max(0.75, overhead_hr - 0.5)
    return {
        "drive_hr": round(drive_hr, 1),
        "total_hr": round(drive_hr + oh, 1),
        "overhead_hr": round(oh, 1),
        "terrain_mix": calc_terrain_mix(mot + nat + reg, unp, sand_share if is_primary else 0.0),
        "effective_breakdown": {
            "motorway_km": round(mot, 1),
            "national_km": round(nat, 1),
            "regional_km": round(reg, 1),
            "piste_sand_km": round(unp, 1),
        },
    }


def xml_esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def build_master_gpx(
    compiled_stages,
    gpx_name="Morocco 2027 Off-Road Expedition — OSM-Correlated Master GPX",
    gpx_desc="Verified OpenStreetMap trail geometries with SRTM elevation profiles, realistic 4x4 timing, and backup bypasses (Tanger Med to Bir Gandouz).",
):
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<gpx version="1.1" creator="Morocco 2027 OSM Expedition Planner" '
        'xmlns="http://www.topografix.com/GPX/1/1">',
        "  <metadata>",
        f"    <name>{xml_esc(gpx_name)}</name>",
        f"    <desc>{xml_esc(gpx_desc)}</desc>",
        "  </metadata>",
    ]
    for st in compiled_stages:
        day = st["day"]
        for wp in st["waypoints"]:
            sym = {"camp": "Campground", "fuel": "Gas Station", "danger": "Skull and Crossbones"}.get(
                wp["type"], "Flag, Blue"
            )
            lines.append(
                f'  <wpt lat="{wp["lat"]:.5f}" lon="{wp["lon"]:.5f}">\n'
                f'    <name>{xml_esc(f"D{day}: {wp["name"]}")}</name>\n'
                f'    <sym>{sym}</sym>\n'
                f"  </wpt>"
            )
        # Primary Track
        lines.append(
            f"  <trk>\n    <name>{xml_esc(f'Day {day}: {st["title"]} (Primary OSM Track - {st["primary"]["total_km"]} km)')}</name>\n    <trkseg>"
        )
        for lat, lon, ele in st["primary"]["coords_ele"]:
            lines.append(f'      <trkpt lat="{lat:.5f}" lon="{lon:.5f}"><ele>{ele}</ele></trkpt>')
        lines.append("    </trkseg>\n  </trk>")

        # Backup Track
        if st.get("backup") and st["backup"].get("coords_ele"):
            lines.append(
                f"  <trk>\n    <name>{xml_esc(f'Day {day}: {st["title"]} (Backup Bypass - {st["backup"]["total_km"]} km)')}</name>\n    <trkseg>"
            )
            for lat, lon, ele in st["backup"]["coords_ele"]:
                lines.append(f'      <trkpt lat="{lat:.5f}" lon="{lon:.5f}"><ele>{ele}</ele></trkpt>')
            lines.append("    </trkseg>\n  </trk>")

    lines.append("</gpx>")
    gpx_str = "\n".join(lines)
    # Validate strict XML well-formedness!
    ET.fromstring(gpx_str)
    return gpx_str


def build_dashboard_and_gpx(osm_json_path, stage_meta, html_out, gpx_out, config):
    osm_data = json.loads(Path(osm_json_path).read_text(encoding="utf-8"))
    compiled = []

    for st in osm_data:
        day = st["day"]
        meta = stage_meta[day]
        p = st["primary"]
        p_time = compute_realistic_time(
            p["breakdown"],
            meta["is_sand"],
            meta["extra_piste_km"],
            meta["overhead_hr"],
            piste_speed=meta["piste_speed"],
            is_primary=True,
            leg_rules=meta.get("leg_speed_rules"),
            legs_meta=p.get("legs_meta"),
            sand_share=meta.get("sand_share", 0.0),
        )
        stage_obj = {
            "day": day,
            "date": meta["date"],
            "title": meta["title"],
            "subtitle": meta["subtitle"],
            "surface": meta["surface"],
            "isSand": meta["is_sand"],
            "pisteLabel": meta["piste_label"],
            "backupLabel": meta["backup_label"],
            "primaryDesc": meta["primary_desc"],
            "backupDesc": meta["backup_desc"],
            "fuelNote": meta["fuel_note"],
            "overheadNote": meta["overhead_note"],
            "daylightHr": meta["daylight_hr"],
            "daylightWindow": meta["daylight_window"],
            "alerts": meta["alerts"],
            "wikilocQuery": meta["wikiloc_query"],
            "liveLegs": meta["live_legs"],
            "waypoints": meta["waypoints"],
            "primary": {
                "total_km": p["total_km"],
                "raw_osm_pts": p["raw_point_count"],
                "min_ele_m": p["min_ele_m"],
                "max_ele_m": p["max_ele_m"],
                "ascent_m": p["ascent_m"],
                "descent_m": p["descent_m"],
                "key_roads": p["key_roads"][:8],
                "timing": p_time,
                "coords_ele": p["coords_ele"],
            },
        }
        if "backup" in st and "coords_ele" in st["backup"]:
            b = st["backup"]
            b_time = compute_realistic_time(
                b["breakdown"], False, 0.0, meta["overhead_hr"], piste_speed=35.0, is_primary=False
            )
            stage_obj["backup"] = {
                "total_km": b["total_km"],
                "raw_osm_pts": b["raw_point_count"],
                "min_ele_m": b["min_ele_m"],
                "max_ele_m": b["max_ele_m"],
                "ascent_m": b["ascent_m"],
                "descent_m": b["descent_m"],
                "timing": b_time,
                "coords_ele": b["coords_ele"],
            }
        compiled.append(stage_obj)

    gpx_xml = build_master_gpx(compiled, gpx_name=config["gpx_name"], gpx_desc=config["gpx_desc"])
    Path(gpx_out).write_text(gpx_xml, encoding="utf-8")
    print(f"Validated & wrote Master GPX: {gpx_out} ({len(gpx_xml)//1024} KB)")

    stages_json_js = json.dumps(compiled, separators=(",", ":"))
    page_title = config["page_title"]
    badge = config["badge"]
    badge_cls = config.get("badge_cls", "bg-amber-600 text-amber-950")
    header_title = config["header_title"]
    header_sub = config["header_sub"]
    nav_pills_html = config["nav_pills_html"]
    gpx_prefix = config["gpx_prefix"]
    master_gpx_filename = config["master_gpx_filename"]
    master_gpx_title = config["gpx_name"]

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{page_title}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="manifest" href="./manifest.json">
    <link rel="stylesheet" href="./assets/leaflet.css"/>
    <script src="./assets/leaflet.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Inter', sans-serif; }}
        .font-mono {{ font-family: 'JetBrains Mono', monospace; }}
        #map {{ min-height: 480px; height: 100%; width: 100%; border-radius: 0.75rem; }}
        .custom-div-icon {{ background: transparent; border: none; }}
        .marker-pin {{
            width: 30px; height: 30px; border-radius: 50% 50% 50% 0;
            position: absolute; transform: rotate(-45deg);
            left: 50%; top: 50%; margin: -20px 0 0 -15px;
            display: flex; align-items: center; justify-content: center;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.55);
            border: 1.5px solid rgba(255,255,255,0.85);
        }}
        .marker-text {{ transform: rotate(45deg); font-size: 13px; line-height: 1; z-index: 10; }}
        ::-webkit-scrollbar {{ width: 6px; }}
        ::-webkit-scrollbar-track {{ background: #0f172a; }}
        ::-webkit-scrollbar-thumb {{ background: #334155; border-radius: 3px; }}
        ::-webkit-scrollbar-thumb:hover {{ background: #475569; }}
    </style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col">

    <!-- Top Navigation Bar -->
    <header class="bg-slate-900 border-b border-slate-800 sticky top-0 z-50 px-4 py-3 shadow-lg">
        <div class="max-w-[1440px] mx-auto flex flex-col xl:flex-row items-center justify-between gap-3">
            <div class="flex flex-wrap items-center gap-3">
                {nav_pills_html}
                <span class="{badge_cls} font-extrabold px-2.5 py-1 rounded text-xs tracking-wider uppercase">{badge}</span>
                <div>
                    <h1 class="text-base md:text-lg font-bold text-slate-100 leading-tight">{header_title}</h1>
                    <p class="text-xs text-slate-400">{header_sub} (<span id="header-total-km" class="text-amber-400 font-mono font-semibold">-</span>)</p>
                </div>
            </div>

            <!-- Global Controls -->
            <div class="flex flex-wrap items-center gap-2">
                <select id="pace-select" onchange="onPaceChange()" title="Adjust 4x4 Overland Pace Model" class="bg-slate-950 border border-slate-700 text-xs rounded px-2 py-1.5 text-amber-300 font-semibold focus:outline-none focus:border-amber-500">
                    <option value="0.9">🐢 Heavy Convoy (-10%)</option>
                    <option value="1.0" selected>🚙 Standard Loaded 4x4</option>
                    <option value="1.15">💨 Light/Fast Solo (+15%)</option>
                </select>
                <button onclick="downloadFullExpeditionGPX()" class="px-3 py-1.5 rounded text-xs font-bold bg-emerald-600 text-white hover:bg-emerald-500 transition shadow flex items-center gap-1.5">
                    <span>💾 Export Master GPX (XML-Valid + Ele)</span>
                </button>
                <button id="btn-toggle-primary" onclick="toggleRoute('primary')" class="px-2.5 py-1.5 rounded text-xs font-semibold bg-orange-600 text-white hover:bg-orange-500 transition shadow flex items-center gap-1.5">
                    <span class="inline-block w-2 h-2 rounded-full bg-orange-200"></span> Primary
                </button>
                <button id="btn-toggle-backup" onclick="toggleRoute('backup')" class="px-2.5 py-1.5 rounded text-xs font-semibold bg-sky-700 text-white hover:bg-sky-600 transition shadow flex items-center gap-1.5">
                    <span class="inline-block w-2 h-2 rounded-full bg-sky-300"></span> Backups
                </button>
                <select id="map-layer-select" onchange="changeMapLayer(this.value)" class="bg-slate-950 border border-slate-700 text-xs rounded px-2 py-1.5 text-slate-200 focus:outline-none focus:border-amber-500">
                    <option value="topo" selected>🏔️ OpenTopoMap (Contours)</option>
                    <option value="sat">🛰️ ESRI World Satellite</option>
                    <option value="osm">🗺️ Standard OpenStreetMap</option>
                    <option value="cyclosm">🧭 CyclOSM (Tracks &amp; Surface)</option>
                </select>
            </div>
        </div>
    </header>

    <!-- Main Workspace -->
    <main class="flex-1 max-w-[1440px] w-full mx-auto p-4 grid grid-cols-1 lg:grid-cols-12 gap-4">

        <!-- Left Column: Stage Selector & Detailed OSM Inspector (5 cols) -->
        <section class="lg:col-span-5 flex flex-col gap-3 max-h-[88vh] overflow-y-auto pr-1">

            <!-- Stage Grid -->
            <div class="bg-slate-900 rounded-xl p-3 border border-slate-800 shadow-md">
                <div class="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2 flex justify-between items-center">
                    <span>Expedition Stages (9 Days • Jan 20–28, 2027)</span>
                    <button onclick="resetMapView()" class="text-amber-400 hover:text-amber-300 underline font-normal text-[11px]">Overview Map</button>
                </div>
                <div class="grid grid-cols-3 gap-1.5" id="stage-buttons-container"></div>
            </div>

            <!-- Stage Details Card -->
            <div class="bg-slate-900 rounded-xl p-4 border border-slate-800 shadow-md space-y-3">
                <div class="flex items-center justify-between border-b border-slate-800 pb-2">
                    <div class="flex items-center gap-2">
                        <span id="detail-day-tag" class="text-xs font-extrabold px-2 py-0.5 rounded bg-orange-950 text-orange-400 border border-orange-800">DAY 1</span>
                        <span id="detail-daylight-badge" class="text-[10px] font-bold px-2 py-0.5 rounded border">TIGHT</span>
                    </div>
                    <span id="detail-date" class="text-xs font-mono text-slate-400">Wed 20 Jan 2027</span>
                </div>

                <div>
                    <h2 id="detail-title" class="text-base font-bold text-white"></h2>
                    <p id="detail-subtitle" class="text-xs text-slate-300 mt-0.5"></p>
                </div>

                <!-- Metrics Row -->
                <div class="grid grid-cols-4 gap-1.5">
                    <div class="bg-slate-950 p-2 rounded border border-slate-800 text-center">
                        <span class="block text-[9px] text-slate-400 uppercase font-semibold">OSM Dist</span>
                        <span id="detail-dist" class="text-xs font-bold font-mono text-amber-400">-</span>
                    </div>
                    <div class="bg-slate-950 p-2 rounded border border-slate-800 text-center">
                        <span class="block text-[9px] text-slate-400 uppercase font-semibold">Drive / Total</span>
                        <span id="detail-time" class="text-xs font-bold font-mono text-emerald-400">-</span>
                    </div>
                    <div class="bg-slate-950 p-2 rounded border border-slate-800 text-center">
                        <span class="block text-[9px] text-slate-400 uppercase font-semibold">Max Alt / Gain</span>
                        <span id="detail-ele" class="text-[11px] font-bold font-mono text-sky-300">-</span>
                    </div>
                    <div class="bg-slate-950 p-2 rounded border border-slate-800 text-center">
                        <span class="block text-[9px] text-slate-400 uppercase font-semibold">OSM Nodes</span>
                        <span id="detail-pts-count" class="text-[11px] font-bold font-mono text-slate-200">-</span>
                    </div>
                </div>

                <!-- Daylight Budget Bar & Surface Breakdown -->
                <div class="bg-slate-950 border border-slate-800 rounded-lg p-2.5 space-y-2">
                    <div class="flex justify-between items-center text-[11px]">
                        <span class="text-slate-400 font-semibold">☀️ January Daylight Budget (<span id="detail-dl-win" class="font-mono text-slate-300"></span>)</span>
                        <span id="detail-dl-ratio" class="font-mono font-bold"></span>
                    </div>
                    <div class="w-full bg-slate-800 h-2 rounded-full overflow-hidden">
                        <div id="detail-dl-bar" class="h-full rounded-full transition-all duration-300" style="width: 50%"></div>
                    </div>
                    <div id="detail-overhead-note" class="text-[10px] text-slate-400 leading-snug"></div>
                    <!-- Visual 3-Way Terrain Mix Guide -->
                    <div class="pt-1.5 border-t border-slate-800/80 space-y-1">
                        <div class="flex justify-between items-center text-[10px]">
                            <span class="text-slate-400 font-semibold">Terrain Mix (Rough Est.)</span>
                            <span id="detail-terrain-text" class="font-mono text-slate-300">-</span>
                        </div>
                        <div id="detail-terrain-bar" class="w-full h-2.5 rounded-full overflow-hidden flex bg-slate-800"></div>
                        <div class="flex flex-wrap gap-3 text-[10px] text-slate-400">
                            <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-sm inline-block" style="background:#64748b"></span>🛣️ Tarmac</span>
                            <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-sm inline-block" style="background:#c2410c"></span>🪨 Trail / Pan</span>
                            <span class="flex items-center gap-1"><span class="w-2 h-2 rounded-sm inline-block" style="background:#fbbf24"></span>🏜️ Sand / Dunes</span>
                        </div>
                    </div>
                    <!-- Surface Breakdown Pills -->
                    <div id="detail-surface-pills" class="flex flex-wrap gap-1.5 pt-1 border-t border-slate-800/80 text-[10px] font-mono"></div>
                </div>

                <!-- Critical Route Audit Alerts -->
                <div id="detail-alerts-box" class="bg-amber-950/30 border border-amber-800/60 rounded-lg p-2.5 space-y-1.5">
                    <div class="text-[11px] font-bold text-amber-400 uppercase tracking-wide">⚠️ Expedition Audit &amp; Risk Notes</div>
                    <ul id="detail-alerts-list" class="list-disc list-inside space-y-1 text-[11px] text-amber-100/90 leading-relaxed"></ul>
                </div>

                <!-- Primary, Backup & Fuel Descriptions -->
                <div class="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-2 text-xs">
                    <div class="flex items-start gap-2">
                        <span class="text-orange-400 font-bold shrink-0">🏁 Primary:</span>
                        <span id="detail-primary-desc" class="text-slate-300 leading-relaxed"></span>
                    </div>
                    <div id="backup-box" class="flex items-start gap-2 pt-2 border-t border-slate-800">
                        <span class="text-sky-400 font-bold shrink-0">🔄 Backup:</span>
                        <span id="detail-backup-desc" class="text-slate-300 leading-relaxed"></span>
                    </div>
                    <div class="flex items-start gap-2 pt-2 border-t border-slate-800">
                        <span class="text-rose-400 font-bold shrink-0">⛽ Fuel:</span>
                        <span id="detail-fuel-note" class="text-slate-300 leading-relaxed"></span>
                    </div>
                </div>

                <!-- Waypoints List -->
                <div>
                    <span class="text-xs font-bold text-slate-400 uppercase tracking-wider block mb-1.5">Verified OSM Waypoints (Click to Pan)</span>
                    <div id="detail-waypoints-list" class="space-y-1 max-h-40 overflow-y-auto pr-1"></div>
                </div>

                <!-- Export & External Nav Actions -->
                <div class="space-y-2 pt-2 border-t border-slate-800">
                    <div class="grid grid-cols-2 gap-2">
                        <button onclick="downloadCurrentStageGPX()" class="bg-emerald-700 hover:bg-emerald-600 text-white font-bold py-2 px-2.5 rounded text-xs transition flex items-center justify-center gap-1 shadow">
                            <span>📥 Download Stage GPX</span>
                        </button>
                        <button id="btn-live-osm" onclick="liveResyncCurrentStage()" class="bg-indigo-700 hover:bg-indigo-600 text-white font-semibold py-2 px-2.5 rounded text-xs transition flex items-center justify-center gap-1 shadow">
                            <span>🔄 Live Valhalla OSM Check</span>
                        </button>
                    </div>
                    <div class="grid grid-cols-3 gap-1.5">
                        <a id="link-gmap-primary" href="#" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-amber-400 border border-slate-700 font-semibold py-1.5 px-2 rounded text-[11px] text-center transition">
                            🗺️ Google Maps
                        </a>
                        <a id="link-gaia-gps" href="#" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 py-1.5 px-2 rounded text-[11px] text-center transition">
                            ⛰️ Gaia Topo
                        </a>
                        <a id="link-wikiloc-search" href="#" target="_blank" class="bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 py-1.5 px-2 rounded text-[11px] text-center transition">
                            🔍 Wikiloc
                        </a>
                    </div>
                    <div id="live-sync-status" class="hidden text-[11px] font-mono px-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-emerald-300"></div>
                </div>
            </div>
        </section>

        <!-- Right Column: Interactive Map + SRTM Elevation Profile (7 cols) -->
        <section class="lg:col-span-7 flex flex-col gap-3 min-h-[600px]">
            <div class="flex-1 relative rounded-xl overflow-hidden border border-slate-800 shadow-xl bg-slate-950 min-h-[460px]">
                <div id="map"></div>

                <!-- Map Legend Overlay -->
                <div class="absolute bottom-3 left-3 z-[1000] bg-slate-900/92 backdrop-blur border border-slate-700 p-2.5 rounded-lg shadow-lg text-[11px] text-slate-300 space-y-1 max-w-xs pointer-events-auto">
                    <div class="font-bold text-slate-100 border-b border-slate-700 pb-1 flex justify-between gap-3">
                        <span>OSM Route Legend</span>
                        <span class="text-[10px] text-emerald-400 font-mono">Valhalla + SRTM</span>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="w-5 h-1.5 bg-amber-400 rounded inline-block"></span>
                        <span>Selected Stage (Active Highlight)</span>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="w-5 h-1 bg-orange-600/80 rounded inline-block"></span>
                        <span>Other Stages (Tarmac / Solid)</span>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="w-5 h-0 inline-block" style="border-top: 2.5px dashed #fb923c;"></span>
                        <span>Off-Road Piste / Sand Track</span>
                    </div>
                    <div class="flex items-center gap-2">
                        <span class="w-5 h-0 inline-block" style="border-top: 2px dashed #38bdf8;"></span>
                        <span>Weather / Military Backup Bypass</span>
                    </div>
                </div>
            </div>

            <!-- Elevation Profile Panel -->
            <div class="bg-slate-900 rounded-xl p-3 border border-slate-800 shadow-md">
                <div class="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                    <div class="flex items-center gap-2">
                        <span class="text-xs font-bold text-slate-200">📈 SRTM Elevation Profile</span>
                        <span id="ele-stats-summary" class="text-[11px] font-mono text-slate-400"></span>
                    </div>
                    <span id="ele-snow-warn" class="hidden text-[10px] font-bold px-2 py-0.5 rounded bg-sky-950 text-sky-300 border border-sky-700">❄️ Above 1,800m Jan Snowline</span>
                </div>
                <canvas id="elevation-canvas" height="105" class="w-full rounded bg-slate-950 border border-slate-800"></canvas>
            </div>
        </section>
    </main>

    <footer class="max-w-[1440px] w-full mx-auto px-4 pb-3 pt-1 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
        <span>Provenance: Valhalla OpenStreetMap + SRTM Elevation + Jan Daylight Audit (<a href="./index.html#llm-provenance" class="text-indigo-400 hover:underline">Methodology</a>)</span>
        <div class="flex items-center gap-3 font-mono">
            <a href="./llms.txt" class="text-indigo-300 hover:underline">llms.txt (Agent Context)</a>
            <a href="https://github.com/gavin2n/morocco-2027" target="_blank" class="text-slate-400 hover:underline">GitHub Repo</a>
        </div>
    </footer>

    <script>
        // Embedded OSM-Correlated Expedition Data (Routed via Valhalla OpenStreetMap + SRTM Elevation)
        const expeditionStages = {stages_json_js};

        let map;
        let activeStageIndex = 0;
        let showPrimary = true;
        let showBackup = true;
        let paceMultiplier = 1.0;

        const mapLayers = {{
            topo: L.tileLayer('https://{{s}}.tile.opentopomap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 17,
                attribution: 'Map data: &copy; OpenStreetMap contributors, SRTM | Style: &copy; OpenTopoMap'
            }}),
            sat: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                maxZoom: 18,
                attribution: 'Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics'
            }}),
            osm: L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 19,
                attribution: '&copy; OpenStreetMap contributors'
            }}),
            cyclosm: L.tileLayer('https://{{s}}.tile-cyclosm.openstreetmap.fr/cyclosm/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 19,
                attribution: '&copy; OpenStreetMap contributors | Style: CyclOSM (tracks &amp; surface)'
            }})
        }};

        let currentTileLayer = mapLayers.topo;
        let primaryPolylineGroup = L.layerGroup();
        let backupPolylineGroup = L.layerGroup();
        let waypointsMarkerGroup = L.layerGroup();

        document.addEventListener("DOMContentLoaded", () => {{
            const totalKm = expeditionStages.reduce((s, st) => s + st.primary.total_km, 0);
            document.getElementById("header-total-km").innerText = `${{Math.round(totalKm).toLocaleString()}} km`;
            initMap();
            renderStageButtons();
            selectStage(0);
            window.addEventListener("resize", () => drawElevationProfile(expeditionStages[activeStageIndex]));
            if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {{
                navigator.serviceWorker.register('./sw.js').catch(() => {{}});
            }}
        }});

        function initMap() {{
            map = L.map('map', {{
                center: [28.5, -9.5],
                zoom: 6,
                layers: [currentTileLayer, backupPolylineGroup, primaryPolylineGroup, waypointsMarkerGroup]
            }});
        }}

        function changeMapLayer(layerKey) {{
            map.removeLayer(currentTileLayer);
            currentTileLayer = mapLayers[layerKey];
            map.addLayer(currentTileLayer);
            currentTileLayer.bringToBack();
        }}

        function onPaceChange() {{
            paceMultiplier = parseFloat(document.getElementById("pace-select").value) || 1.0;
            renderStageButtons();
            selectStage(activeStageIndex, false);
        }}

        function getAdjustedTiming(stage) {{
            const t = stage.primary.timing;
            const drive = +(t.drive_hr / paceMultiplier).toFixed(1);
            const total = +(drive + t.overhead_hr).toFixed(1);
            return {{ drive, total, overhead: t.overhead_hr }};
        }}

        function renderStageButtons() {{
            const container = document.getElementById("stage-buttons-container");
            container.innerHTML = "";

            expeditionStages.forEach((stage, idx) => {{
                const adj = getAdjustedTiming(stage);
                const over = adj.total > stage.daylightHr;
                const tight = !over && adj.total > stage.daylightHr - 1.0;
                const dot = over ? "bg-rose-500" : (tight ? "bg-amber-400" : "bg-emerald-400");

                const btn = document.createElement("button");
                btn.id = `stage-btn-${{idx}}`;
                btn.onclick = () => selectStage(idx);
                btn.className = `p-2 rounded border text-left transition flex flex-col justify-between ${{
                    idx === activeStageIndex
                    ? "bg-amber-600/30 border-amber-400 text-amber-100 font-bold shadow"
                    : "bg-slate-950 border-slate-800 text-slate-300 hover:bg-slate-800"
                }}`;
                const shortDest = stage.title.includes(' to ') ? stage.title.split(' to ')[1] : stage.title;
                const tm = stage.primary.timing.terrain_mix || {{tarmac_pct:100, trail_pct:0, sand_pct:0}};
                btn.innerHTML = `
                    <div class="flex items-center justify-between text-[10px]">
                        <span class="font-extrabold text-amber-400 flex items-center gap-1">
                            <span class="w-1.5 h-1.5 rounded-full ${{dot}}"></span>D${{stage.day}}
                        </span>
                        <span class="text-slate-400 font-mono">${{Math.round(stage.primary.total_km)}}km</span>
                    </div>
                    <div class="text-[11px] font-semibold truncate mt-0.5">${{shortDest}}</div>
                    <div class="w-full h-1 rounded-full overflow-hidden flex bg-slate-800 mt-1" title="Tarmac ${{tm.tarmac_pct}}% | Trail ${{tm.trail_pct}}% | Sand ${{tm.sand_pct}}%">
                        ${{tm.tarmac_pct > 0 ? `<div style="width:${{tm.tarmac_pct}}%;background:#64748b"></div>` : ''}}
                        ${{tm.trail_pct > 0 ? `<div style="width:${{tm.trail_pct}}%;background:#c2410c"></div>` : ''}}
                        ${{tm.sand_pct > 0 ? `<div style="width:${{tm.sand_pct}}%;background:#fbbf24"></div>` : ''}}
                    </div>
                `;
                container.appendChild(btn);
            }});
        }}

        function selectStage(index, doZoom = true) {{
            activeStageIndex = index;
            const stage = expeditionStages[index];
            const adj = getAdjustedTiming(stage);

            renderStageButtons();
            drawAllRoutes();

            document.getElementById("detail-day-tag").innerText = `DAY ${{stage.day}}`;
            document.getElementById("detail-date").innerText = stage.date;
            document.getElementById("detail-title").innerText = stage.title;
            document.getElementById("detail-subtitle").innerText = `${{stage.subtitle}} • ${{stage.surface}}`;
            document.getElementById("detail-dist").innerText = `${{stage.primary.total_km}} km`;
            document.getElementById("detail-time").innerText = `${{adj.drive}}h / ${{adj.total}}h`;
            document.getElementById("detail-ele").innerText = `${{stage.primary.max_ele_m}}m / +${{stage.primary.ascent_m}}m`;
            document.getElementById("detail-pts-count").innerText = `${{stage.primary.coords_ele.length}} / ${{stage.primary.raw_osm_pts.toLocaleString()}}`;

            // Daylight budget status
            const pct = Math.min(100, Math.round((adj.total / stage.daylightHr) * 100));
            const over = adj.total > stage.daylightHr;
            const tight = !over && adj.total > stage.daylightHr - 1.0;

            const badge = document.getElementById("detail-daylight-badge");
            const bar = document.getElementById("detail-dl-bar");
            const ratio = document.getElementById("detail-dl-ratio");
            document.getElementById("detail-dl-win").innerText = stage.daylightWindow;
            ratio.innerText = `${{adj.total}}h / ${{stage.daylightHr}}h`;

            if (over) {{
                badge.innerText = "⚠️ OVER DAYLIGHT";
                badge.className = "text-[10px] font-bold px-2 py-0.5 rounded border bg-rose-950 text-rose-300 border-rose-700";
                bar.className = "h-full rounded-full bg-rose-500 transition-all duration-300";
                ratio.className = "font-mono font-bold text-rose-400";
            }} else if (tight) {{
                badge.innerText = "⏱️ TIGHT DAYLIGHT";
                badge.className = "text-[10px] font-bold px-2 py-0.5 rounded border bg-amber-950 text-amber-300 border-amber-700";
                bar.className = "h-full rounded-full bg-amber-400 transition-all duration-300";
                ratio.className = "font-mono font-bold text-amber-300";
            }} else {{
                badge.innerText = "✅ COMFORTABLE";
                badge.className = "text-[10px] font-bold px-2 py-0.5 rounded border bg-emerald-950 text-emerald-300 border-emerald-700";
                bar.className = "h-full rounded-full bg-emerald-500 transition-all duration-300";
                ratio.className = "font-mono font-bold text-emerald-400";
            }}
            bar.style.width = `${{pct}}%`;
            document.getElementById("detail-overhead-note").innerText = `Includes +${{adj.overhead}}h ops overhead: ${{stage.overheadNote}}`;

            // Terrain Mix Visual Guide
            const tm = stage.primary.timing.terrain_mix || {{tarmac_km: stage.primary.total_km, trail_km: 0, sand_km: 0, tarmac_pct: 100, trail_pct: 0, sand_pct: 0}};
            document.getElementById("detail-terrain-text").innerText =
                `${{tm.tarmac_pct}}% tarmac (${{tm.tarmac_km}}km) • ${{tm.trail_pct}}% trail (${{tm.trail_km}}km) • ${{tm.sand_pct}}% sand (${{tm.sand_km}}km)`;
            document.getElementById("detail-terrain-bar").innerHTML =
                (tm.tarmac_pct > 0 ? `<div style="width:${{tm.tarmac_pct}}%;background:#64748b" title="Tarmac: ${{tm.tarmac_km}} km"></div>` : '') +
                (tm.trail_pct > 0 ? `<div style="width:${{tm.trail_pct}}%;background:#c2410c" title="Trail/Pan: ${{tm.trail_km}} km"></div>` : '') +
                (tm.sand_pct > 0 ? `<div style="width:${{tm.sand_pct}}%;background:#fbbf24" title="Sand/Dunes: ${{tm.sand_km}} km"></div>` : '');

            // Surface Breakdown Pills
            const brk = stage.primary.timing.effective_breakdown;
            const pills = [];
            if (brk.motorway_km > 0) pills.push(`<span class="px-1.5 py-0.5 rounded bg-slate-800 text-slate-200">Motorway: ${{brk.motorway_km}} km</span>`);
            if (brk.national_km > 0) pills.push(`<span class="px-1.5 py-0.5 rounded bg-slate-800 text-slate-200">National: ${{brk.national_km}} km</span>`);
            if (brk.regional_km > 0) pills.push(`<span class="px-1.5 py-0.5 rounded bg-slate-800 text-sky-300">Mtn/Reg: ${{brk.regional_km}} km</span>`);
            if (brk.piste_sand_km > 0) pills.push(`<span class="px-1.5 py-0.5 rounded bg-orange-950 text-orange-300 border border-orange-800">${{stage.pisteLabel || 'Desert Piste'}}: ${{brk.piste_sand_km}} km</span>`);
            document.getElementById("detail-surface-pills").innerHTML = pills.join("");

            // Alerts
            const alertsList = document.getElementById("detail-alerts-list");
            alertsList.innerHTML = stage.alerts.map(a => `<li>${{a}}</li>`).join("");

            // Descriptions
            document.getElementById("detail-primary-desc").innerText = stage.primaryDesc;
            document.getElementById("detail-fuel-note").innerText = stage.fuelNote;
            const backupBox = document.getElementById("backup-box");
            if (stage.backupDesc && !stage.backupDesc.startsWith("N/A")) {{
                backupBox.classList.remove("hidden");
                const bInfo = stage.backup ? ` (${{stage.backup.total_km}} km / ~${{stage.backup.timing.total_hr}}h total)` : "";
                document.getElementById("detail-backup-desc").innerText = stage.backupDesc + bInfo;
            }} else {{
                backupBox.classList.add("hidden");
            }}

            // External Nav Links (Google Maps safely capped to <= 8 anchor waypoints!)
            const gmapPts = stage.waypoints.slice(0, 8).map(w => `${{w.lat}},${{w.lon}}`).join('/');
            document.getElementById("link-gmap-primary").href = `https://www.google.com/maps/dir/${{gmapPts}}`;
            const midPt = stage.primary.coords_ele[Math.floor(stage.primary.coords_ele.length / 2)];
            document.getElementById("link-gaia-gps").href = `https://www.gaiagps.com/map/?loc=10/${{midPt[1]}}/${{midPt[0]}}`;
            document.getElementById("link-wikiloc-search").href = `https://www.wikiloc.com/wikiloc/find.do?q=${{stage.wikilocQuery}}`;

            // Waypoints List
            const wpList = document.getElementById("detail-waypoints-list");
            wpList.innerHTML = "";
            stage.waypoints.forEach(wp => {{
                const icon = wp.type === "camp" ? "🏕️" : (wp.type === "fuel" ? "⛽" : (wp.type === "danger" ? "⚠️" : "📍"));
                const row = document.createElement("div");
                row.className = "flex items-center justify-between p-1.5 bg-slate-950 hover:bg-slate-800/70 rounded border border-slate-800 text-[11px] cursor-pointer transition";
                row.onclick = () => map.flyTo([wp.lat, wp.lon], 12, {{ duration: 0.8 }});
                row.innerHTML = `
                    <span class="text-slate-200 font-medium truncate pr-2">${{icon}} ${{wp.name}}</span>
                    <a href="https://www.openstreetmap.org/?mlat=${{wp.lat}}&mlon=${{wp.lon}}#map=13/${{wp.lat}}/${{wp.lon}}" target="_blank" onclick="event.stopPropagation()" class="font-mono text-amber-400 hover:underline text-[10px] bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800 shrink-0">
                        ${{wp.lat.toFixed(4)}}, ${{wp.lon.toFixed(4)}} ↗
                    </a>
                `;
                wpList.appendChild(row);
            }});

            document.getElementById("live-sync-status").classList.add("hidden");
            updateStageMarkers(stage);
            drawElevationProfile(stage);
            if (doZoom) zoomToCurrentStage();
        }}

        function drawAllRoutes() {{
            primaryPolylineGroup.clearLayers();
            backupPolylineGroup.clearLayers();

            expeditionStages.forEach((stage, idx) => {{
                const isActive = idx === activeStageIndex;
                const isOffroad = stage.primary.timing.effective_breakdown.piste_sand_km > 20;

                if (stage.backup && stage.backup.coords_ele && stage.backup.coords_ele.length > 0) {{
                    const bLatLngs = stage.backup.coords_ele.map(c => [c[0], c[1]]);
                    const bLine = L.polyline(bLatLngs, {{
                        color: '#38bdf8',
                        weight: isActive ? 3.5 : 2,
                        opacity: isActive ? 0.9 : 0.35,
                        dashArray: '6, 6'
                    }});
                    bLine.on('click', () => selectStage(idx));
                    bLine.bindTooltip(`${{stage.backupLabel || 'Backup'}} Day ${{stage.day}}: ${{stage.backup.total_km}} km (~${{stage.backup.timing.total_hr}}h)`, {{ sticky: true }});
                    backupPolylineGroup.addLayer(bLine);
                }}

                const pLatLngs = stage.primary.coords_ele.map(c => [c[0], c[1]]);
                if (isActive) {{
                    // Dark casing under active highlight for strong map contrast
                    const casing = L.polyline(pLatLngs, {{
                        color: '#0f172a',
                        weight: 7,
                        opacity: 0.75
                    }});
                    primaryPolylineGroup.addLayer(casing);
                }}
                const pLine = L.polyline(pLatLngs, {{
                    color: isActive ? '#fbbf24' : '#ea580c',
                    weight: isActive ? 4.5 : 2.8,
                    opacity: isActive ? 1.0 : 0.55,
                    dashArray: isOffroad ? '8, 6' : null
                }});
                pLine.on('click', () => selectStage(idx));
                pLine.bindTooltip(`Day ${{stage.day}}: ${{stage.title}} (${{stage.primary.total_km}} km OSM)`, {{ sticky: true }});
                primaryPolylineGroup.addLayer(pLine);
            }});
        }}

        function updateStageMarkers(stage) {{
            waypointsMarkerGroup.clearLayers();
            stage.waypoints.forEach(wp => {{
                let pinColor = "#ea580c", label = "📍";
                if (wp.type === "start") {{ pinColor = "#10b981"; label = "🏁"; }}
                if (wp.type === "camp") {{ pinColor = "#f59e0b"; label = "🏕️"; }}
                if (wp.type === "fuel") {{ pinColor = "#dc2626"; label = "⛽"; }}
                if (wp.type === "danger") {{ pinColor = "#7c3aed"; label = "⚠️"; }}

                const customIcon = L.divIcon({{
                    className: 'custom-div-icon',
                    html: `<div class="marker-pin" style="background: ${{pinColor}};"><span class="marker-text">${{label}}</span></div>`,
                    iconSize: [30, 42],
                    iconAnchor: [15, 38]
                }});
                const marker = L.marker([wp.lat, wp.lon], {{ icon: customIcon }});
                marker.bindPopup(`
                    <div class="text-slate-900 font-sans p-1">
                        <strong class="block text-xs font-bold">${{wp.name}}</strong>
                        <div class="text-[11px] font-mono text-slate-600 mt-1">${{wp.lat.toFixed(5)}}, ${{wp.lon.toFixed(5)}}</div>
                        <div class="text-[10px] text-amber-700 font-bold mt-1">Day ${{stage.day}} Verified Waypoint</div>
                    </div>
                `);
                waypointsMarkerGroup.addLayer(marker);
            }});
        }}

        function drawElevationProfile(stage) {{
            const canvas = document.getElementById("elevation-canvas");
            const ctx = canvas.getContext("2d");
            const dpr = window.devicePixelRatio || 1;
            const width = canvas.clientWidth || 600;
            const height = 105;
            canvas.width = width * dpr;
            canvas.height = height * dpr;
            ctx.scale(dpr, dpr);

            const pts = stage.primary.coords_ele;
            const eles = pts.map(p => p[2]);
            const minE = Math.min(0, ...eles);
            const maxE = Math.max(200, ...eles) * 1.08;

            document.getElementById("ele-stats-summary").innerText =
                `Min: ${{stage.primary.min_ele_m}}m | Max: ${{stage.primary.max_ele_m}}m | Gain: +${{stage.primary.ascent_m}}m / -${{stage.primary.descent_m}}m`;

            const snowWarn = document.getElementById("ele-snow-warn");
            if (stage.primary.max_ele_m >= 1800) snowWarn.classList.remove("hidden");
            else snowWarn.classList.add("hidden");

            ctx.clearRect(0, 0, width, height);
            const padL = 42, padR = 12, padT = 10, padB = 18;
            const plotW = width - padL - padR;
            const plotH = height - padT - padB;

            // Grid lines
            ctx.strokeStyle = "#1e293b";
            ctx.lineWidth = 1;
            ctx.fillStyle = "#64748b";
            ctx.font = "10px 'JetBrains Mono', monospace";
            for (let g = 0; g <= 3; g++) {{
                const val = Math.round(minE + (maxE - minE) * (g / 3));
                const y = padT + plotH - (g / 3) * plotH;
                ctx.beginPath();
                ctx.moveTo(padL, y);
                ctx.lineTo(padL + plotW, y);
                ctx.stroke();
                ctx.fillText(`${{val}}m`, 4, y + 3);
            }}

            // 1800m January snowline reference
            if (maxE > 1800) {{
                const ySnow = padT + plotH - ((1800 - minE) / (maxE - minE)) * plotH;
                ctx.save();
                ctx.strokeStyle = "rgba(56, 189, 248, 0.55)";
                ctx.setLineDash([4, 4]);
                ctx.beginPath();
                ctx.moveTo(padL, ySnow);
                ctx.lineTo(padL + plotW, ySnow);
                ctx.stroke();
                ctx.restore();
            }}

            // Area fill
            const grad = ctx.createLinearGradient(0, padT, 0, padT + plotH);
            grad.addColorStop(0, "rgba(251, 191, 36, 0.45)");
            grad.addColorStop(1, "rgba(234, 88, 12, 0.04)");

            ctx.beginPath();
            pts.forEach((p, i) => {{
                const x = padL + (i / Math.max(1, pts.length - 1)) * plotW;
                const y = padT + plotH - ((p[2] - minE) / (maxE - minE)) * plotH;
                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }});
            ctx.lineTo(padL + plotW, padT + plotH);
            ctx.lineTo(padL, padT + plotH);
            ctx.closePath();
            ctx.fillStyle = grad;
            ctx.fill();

            // Stroke line
            ctx.beginPath();
            pts.forEach((p, i) => {{
                const x = padL + (i / Math.max(1, pts.length - 1)) * plotW;
                const y = padT + plotH - ((p[2] - minE) / (maxE - minE)) * plotH;
                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }});
            ctx.strokeStyle = "#fbbf24";
            ctx.lineWidth = 2;
            ctx.stroke();

            // Start / End km labels
            ctx.fillStyle = "#94a3b8";
            ctx.fillText("0 km", padL, height - 4);
            const endLbl = `${{stage.primary.total_km}} km`;
            ctx.fillText(endLbl, padL + plotW - ctx.measureText(endLbl).width, height - 4);
        }}

        function zoomToCurrentStage() {{
            const stage = expeditionStages[activeStageIndex];
            const pts = stage.primary.coords_ele.map(c => [c[0], c[1]]);
            if (stage.backup && stage.backup.coords_ele && showBackup) {{
                // Keep primary tightly framed; include waypoints
            }}
            map.flyToBounds(L.latLngBounds(pts), {{ padding: [36, 36], duration: 1.0 }});
        }}

        function resetMapView() {{
            const allPts = expeditionStages.flatMap(s => s.primary.coords_ele.map(c => [c[0], c[1]]));
            map.flyToBounds(L.latLngBounds(allPts), {{ padding: [25, 25], duration: 1.2 }});
        }}

        function toggleRoute(type) {{
            if (type === 'primary') {{
                showPrimary = !showPrimary;
                const btn = document.getElementById('btn-toggle-primary');
                if (showPrimary) {{ map.addLayer(primaryPolylineGroup); btn.classList.replace('bg-slate-700', 'bg-orange-600'); }}
                else {{ map.removeLayer(primaryPolylineGroup); btn.classList.replace('bg-orange-600', 'bg-slate-700'); }}
            }} else {{
                showBackup = !showBackup;
                const btn = document.getElementById('btn-toggle-backup');
                if (showBackup) {{ map.addLayer(backupPolylineGroup); btn.classList.replace('bg-slate-700', 'bg-sky-700'); }}
                else {{ map.removeLayer(backupPolylineGroup); btn.classList.replace('bg-sky-700', 'bg-slate-700'); }}
            }}
        }}

        // Optional Live Browser Re-check against Valhalla OSM Public API (supports stitched multi-leg stages)
        async function liveResyncCurrentStage() {{
            const stage = expeditionStages[activeStageIndex];
            const status = document.getElementById("live-sync-status");
            status.classList.remove("hidden");
            status.className = "text-[11px] font-mono px-2.5 py-1.5 rounded bg-slate-950 border border-indigo-700 text-indigo-300";
            status.innerText = `Querying live Valhalla OSM router for Day ${{stage.day}}...`;
            try {{
                const legs = stage.liveLegs || [{{
                    offroad: stage.primary.timing.effective_breakdown.piste_sand_km > 15,
                    waypoints: stage.waypoints.map(w => [w.lat, w.lon])
                }}];
                let totalKm = 0;
                let totalSec = 0;
                for (const leg of legs) {{
                    const locs = leg.waypoints.map((pt, i) => ({{
                        lat: pt[0], lon: pt[1],
                        type: (i > 0 && i < leg.waypoints.length - 1) ? "through" : "break",
                        radius: leg.offroad ? 3000 : 1200,
                        ...(leg.offroad ? {{ search_cutoff: 35000 }} : {{}})
                    }}));
                    const resp = await fetch("https://valhalla1.openstreetmap.de/route", {{
                        method: "POST",
                        headers: {{ "Content-Type": "application/json" }},
                        body: JSON.stringify({{
                            locations: locs,
                            costing: "auto",
                            costing_options: {{
                                auto: {{
                                    use_tracks: leg.offroad ? 1.0 : (leg.allow_unpaved ? 0.15 : 0.05),
                                    exclude_unpaved: !(leg.offroad || leg.allow_unpaved),
                                    use_highways: leg.offroad ? 0.25 : 1.0,
                                    use_tolls: 0.8,
                                    top_speed: 115
                                }}
                            }},
                            units: "kilometers"
                        }})
                    }});
                    if (!resp.ok) throw new Error(`HTTP ${{resp.status}}`);
                    const data = await resp.json();
                    totalKm += data.trip.summary.length;
                    totalSec += data.trip.summary.time;
                }}
                const km = totalKm.toFixed(1);
                const hrs = (totalSec / 3600).toFixed(1);
                status.className = "text-[11px] font-mono px-2.5 py-1.5 rounded bg-slate-950 border border-emerald-700 text-emerald-300";
                status.innerText = `✅ Live OSM Verified: ${{km}} km (embedded: ${{stage.primary.total_km}} km) | Raw Valhalla drive: ${{hrs}}h`;
            }} catch (err) {{
                status.className = "text-[11px] font-mono px-2.5 py-1.5 rounded bg-slate-950 border border-amber-700 text-amber-300";
                status.innerText = `Offline/CORS fallback: Using baked-in OSM track (${{stage.primary.total_km}} km). (${{err.message}})`;
            }}
        }}

        // Strict XML-Escaped GPX 1.1 Exporter (Includes SRTM <ele> Tags!)
        function xmlEscape(str) {{
            return String(str)
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/"/g, "&quot;")
                .replace(/'/g, "&apos;");
        }}

        function downloadCurrentStageGPX() {{
            const stage = expeditionStages[activeStageIndex];
            const gpx = buildGPXXML([stage], `{gpx_prefix} - Day ${{stage.day}} (${{stage.title}})`);
            triggerDownload(gpx, `{gpx_prefix}_Day_${{stage.day}}_${{stage.title.replace(/[^a-zA-Z0-9]/g, '_')}}.gpx`);
        }}

        function downloadFullExpeditionGPX() {{
            const gpx = buildGPXXML(expeditionStages, "{master_gpx_title}");
            triggerDownload(gpx, "{master_gpx_filename}");
        }}

        function buildGPXXML(stagesArr, routeTitle) {{
            let xml = `<?xml version="1.0" encoding="UTF-8"?>\\n`;
            xml += `<gpx version="1.1" creator="Morocco 2027 OSM Topo GPX Engine" xmlns="http://www.topografix.com/GPX/1/1">\\n`;
            xml += `  <metadata>\\n    <name>${{xmlEscape(routeTitle)}}</name>\\n    <desc>OSM-correlated trail geometries with SRTM elevation profiles for OsmAnd, Gaia GPS, and Garmin.</desc>\\n  </metadata>\\n`;

            stagesArr.forEach(stage => {{
                stage.waypoints.forEach(wp => {{
                    const sym = wp.type === "camp" ? "Campground" : (wp.type === "fuel" ? "Gas Station" : (wp.type === "danger" ? "Skull and Crossbones" : "Flag, Blue"));
                    xml += `  <wpt lat="${{wp.lat.toFixed(5)}}" lon="${{wp.lon.toFixed(5)}}">\\n    <name>${{xmlEscape(`D${{stage.day}}: ${{wp.name}}`)}}</name>\\n    <sym>${{sym}}</sym>\\n  </wpt>\\n`;
                }});

                xml += `  <trk>\\n    <name>${{xmlEscape(`Day ${{stage.day}}: ${{stage.title}} (Primary OSM - ${{stage.primary.total_km}} km)`)}}</name>\\n    <trkseg>\\n`;
                stage.primary.coords_ele.forEach(c => {{
                    xml += `      <trkpt lat="${{c[0].toFixed(5)}}" lon="${{c[1].toFixed(5)}}"><ele>${{c[2]}}</ele></trkpt>\\n`;
                }});
                xml += `    </trkseg>\\n  </trk>\\n`;

                if (stage.backup && stage.backup.coords_ele && stage.backup.coords_ele.length > 0) {{
                    xml += `  <trk>\\n    <name>${{xmlEscape(`Day ${{stage.day}}: ${{stage.title}} (Backup Bypass - ${{stage.backup.total_km}} km)`)}}</name>\\n    <trkseg>\\n`;
                    stage.backup.coords_ele.forEach(c => {{
                        xml += `      <trkpt lat="${{c[0].toFixed(5)}}" lon="${{c[1].toFixed(5)}}"><ele>${{c[2]}}</ele></trkpt>\\n`;
                    }});
                    xml += `    </trkseg>\\n  </trk>\\n`;
                }}
            }});
            xml += `</gpx>`;
            return xml;
        }}

        function triggerDownload(content, fileName) {{
            const blob = new Blob([content], {{ type: 'application/gpx+xml' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = fileName;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
    </script>
</body>
</html>
"""
    Path(html_out).write_text(html_doc, encoding="utf-8")
    print(f"Wrote upgraded HTML dashboard: {html_out} ({len(html_doc)//1024} KB)")

    print(f"\n=== VERIFIED SUMMARY ({badge}) ===")
    tot_km = tot_tar = tot_trl = tot_snd = 0.0
    for st in compiled:
        p = st["primary"]
        t = p["timing"]
        tm = t["terrain_mix"]
        tot_km += p["total_km"]
        tot_tar += tm["tarmac_km"]
        tot_trl += tm["trail_km"]
        tot_snd += tm["sand_km"]
        flag = "OVER-DAY" if t["total_hr"] > st["daylightHr"] else ("TIGHT" if t["total_hr"] > st["daylightHr"] - 1.0 else "OK")
        print(
            f"Day {st['day']}: {p['total_km']:5.1f} km | Drive {t['drive_hr']:4.1f}h + Ops {t['overhead_hr']:3.1f}h = "
            f"{t['total_hr']:4.1f}h / {st['daylightHr']}h dl [{flag:8s}] | "
            f"Mix {tm['tarmac_pct']:3d}%T/{tm['trail_pct']:2d}%Tr/{tm['sand_pct']:2d}%S ({tm['tarmac_km']:.0f}/{tm['trail_km']:.0f}/{tm['sand_km']:.0f}km)"
        )
    all_mix = calc_terrain_mix(tot_tar, tot_trl + tot_snd, tot_snd / max(0.01, tot_trl + tot_snd) if (tot_trl + tot_snd) > 0 else 0.0)
    print(f"TOTAL PRIMARY OSM DISTANCE: {tot_km:.1f} km | TERRAIN: Tarmac {tot_tar:.1f}km ({all_mix['tarmac_pct']}%) | Trail {tot_trl:.1f}km ({all_mix['trail_pct']}%) | Sand {tot_snd:.1f}km ({all_mix['sand_pct']}%)")
    return compiled


def make_nav_pills(active_key: str) -> str:
    """Render shared top navigation pills across all expedition and atlas views."""
    links = [
        ("hub", "./index.html", "&larr; Route Hub"),
        ("baseline", "./morocco_2027_osm_expedition_master.html", "Baseline v2 (F6)"),
        ("maxsand", "./morocco_2027_osm_max_sand.html", "Max-Sand"),
        ("hybrid", "./morocco_2027_osm_hybrid_v3.html", "Hybrid v3"),
        ("atlas", "./morocco_overland_atlas.html", "🗺️ MO4 Piste Atlas"),
    ]
    parts = ['<div class="flex flex-wrap items-center gap-1.5">']
    for key, href, label in links:
        if key == active_key:
            cls = "px-2 py-1 rounded text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/60"
        else:
            cls = "px-2 py-1 rounded text-[11px] font-bold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
        parts.append(f'<a href="{href}" class="{cls}">{label}</a>')
    parts.append("</div>")
    return "".join(parts)


def main():
    config = {
        "page_title": "Morocco 2027 Off-Road Expedition — OSM Baseline v2 (MO4 F6) Topo & GPX",
        "badge": "Dakar 2027 • Baseline v2 (MO4 F6)",
        "badge_cls": "bg-amber-600 text-amber-950",
        "header_title": "MOROCCO EXPEDITION — BASELINE v2 (TODRA + CHIGAGA + MO4 F6)",
        "header_sub": "Real OpenStreetMap Trail Geometry + SRTM Elevation &rarr; Tanger Med &rarr; Todra Gorge &rarr; Erg Chigaga &rarr; MO4 F6 (Chott Mezwat) &rarr; La&acirc;youne &rarr; Bir Gandouz",
        "nav_pills_html": make_nav_pills("baseline"),
        "gpx_name": "Morocco 2027 Off-Road Expedition — OSM Baseline v2 (MO4 F6)",
        "gpx_desc": "Verified OpenStreetMap trail geometries with SRTM elevation profiles, corrected MO4 F6 Assa-Chott Mezwat-Smara track, and backup bypasses.",
        "gpx_prefix": "Morocco_2027_Baseline_v2",
        "master_gpx_filename": "Morocco_2027_OSM_Master_Expedition.gpx",
    }
    build_dashboard_and_gpx(OSM_JSON, STAGE_META, HTML_OUT, GPX_OUT, config)


if __name__ == "__main__":
    main()
