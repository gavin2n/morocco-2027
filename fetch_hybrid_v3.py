#!/usr/bin/env python3
"""
Fetch OpenStreetMap-correlated route geometries and SRTM elevation profiles
for Option 3: Grand Sahara Hybrid (Max-Sand Dunes + 1-Day MO4 F6 + Imlili).
Reuses Days 1-5 and Day 9 from osm_routes_max_sand.json, and Day 8 servicing/Dune Blanche
loop from osm_routes.json.
"""

import json
import time
from pathlib import Path
from fetch_osm_routes import route_entry, stitch_legs, valhalla_route

OUT_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
BASELINE_JSON = OUT_DIR / "osm_routes.json"
MAX_SAND_JSON = OUT_DIR / "osm_routes_max_sand.json"
HYBRID_JSON = OUT_DIR / "osm_routes_hybrid_v3.json"


def main():
    baseline = {st["day"]: st for st in json.loads(BASELINE_JSON.read_text(encoding="utf-8"))}
    max_sand = {st["day"]: st for st in json.loads(MAX_SAND_JSON.read_text(encoding="utf-8"))}

    stage_defs = {
        6: {
            "day": 6,
            "name": "Assa to Smara via Full MO4 F6 (1-Day Desert Run)",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "allow_unpaved": True,
                        "waypoints": [
                            (28.6174, -9.4506),  # KM0 Assa Petrom
                            (28.3515, -9.3934),  # KM39 SW turnoff (NOT Zag!)
                            (28.1684, -9.8462),  # KM121 Labouriat
                            (27.8760, -10.2504), # KM152 Leave Asphalt
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (27.8760, -10.2504), # KM152 Leave Asphalt
                            (27.7673, -10.3833), # KM171 Dakar Mounds
                            (27.6166, -10.5216), # KM194 Oued Afra
                            (27.4837, -10.6481), # KM218 F7 Xrds -> GO SOUTH
                            (27.4035, -10.6626), # KM227 Dakar OUT
                            (27.2844, -10.6495), # KM240 Oued Kara
                            (27.2768, -10.7263), # KM249 Pinch Point
                            (27.2259, -10.7728), # KM258 Chott Mezwat N
                            (27.1719, -10.8666), # KM269 Chott Mezwat SW
                            (27.1750, -10.9067), # KM273 Rejoin N14
                        ],
                    },
                    {
                        "offroad": False,
                        "waypoints": [
                            (27.1750, -10.9067), # KM273 Rejoin N14
                            (26.9195, -11.7722), # KM368 Smara / Tan-Tan Jct
                            (26.7443, -11.6875), # KM390 Smara
                        ],
                    },
                ],
            },
        },
        7: {
            "day": 7,
            "name": "Smara to Laayoune & Boujdour (Atlantic Recovery)",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (26.7443, -11.6875), # Smara
                    (27.1536, -13.2033), # Laayoune
                    (26.1333, -14.4833), # Boujdour
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (28.4378, -11.1032), # Tan-Tan (if F6 bailed via F5 on Day 6)
                    (27.9390, -12.9248), # Tarfaya
                    (27.1536, -13.2033), # Laayoune
                    (26.1333, -14.4833), # Boujdour
                ],
            },
        },
        8: {
            "day": 8,
            "name": "Boujdour to Dakhla PK25 + Afternoon Servicing & Dune Blanche",
            "backup": {
                "offroad": False,
                "waypoints": [
                    (26.1333, -14.4833), # Boujdour
                    (24.8912, -14.8210), # Oued Lakraa
                    (23.7170, -15.9500), # Dakhla Town (skip Dune Blanche for extra workshop time)
                    (23.9017, -15.7851), # Dakhla PK25
                ],
            },
        },
    }

    out = []
    for day in range(1, 10):
        if day in (1, 2, 3, 4, 5, 9):
            out.append(max_sand[day])
            print(f"Day {day}: reused from max_sand ({max_sand[day]['primary']['total_km']} km)")
            continue

        if day == 8:
            print("Day 8 (stitching Boujdour->PK25 + Dune Blanche/Dakhla Town loop)...", flush=True)
            leg_a = valhalla_route(
                [(26.1333, -14.4833), (24.8912, -14.8210), (23.9017, -15.7851)],
                offroad=False,
            )
            time.sleep(0.25)
            leg_b = baseline[8]["primary"]
            d8_primary = stitch_legs(leg_a, leg_b)
            print(
                f"  OK: {d8_primary['total_km']} km | legA={leg_a['total_km']} + legB={leg_b['total_km']} | "
                f"ele={d8_primary['min_ele_m']}..{d8_primary['max_ele_m']}m"
            )
            d8_backup = route_entry(stage_defs[8]["backup"])
            print(f"  OK backup: {d8_backup['total_km']} km")
            out.append({
                "day": 8,
                "name": stage_defs[8]["name"],
                "primary": d8_primary,
                "backup": d8_backup,
            })
            time.sleep(0.3)
            continue

        sd = stage_defs[day]
        entry = {"day": day, "name": sd["name"]}
        for kind in ("primary", "backup"):
            if kind not in sd:
                continue
            print(f"Day {day} ({kind})...", flush=True)
            r = route_entry(sd[kind])
            print(
                f"  OK: {r['total_km']} km | Val={r['valhalla_time_hr']}h | "
                f"pts={r['raw_point_count']}->{r['simplified_point_count']} | "
                f"ele={r['min_ele_m']}..{r['max_ele_m']}m (+{r['ascent_m']}m) | "
                f"brk={r['breakdown']}",
                flush=True,
            )
            if "legs_meta" in r:
                print(f"    legs={[(l['total_km'], l['breakdown']) for l in r['legs_meta']]}", flush=True)
            entry[kind] = r
            time.sleep(0.3)

        if day == 6:
            entry["backup"] = baseline[5]["backup"]
            print(f"Day 6 (backup): reused Baseline D5 F5 Msied->Tan-Tan ({entry['backup']['total_km']} km)")

        out.append(entry)

    HYBRID_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE! Wrote {HYBRID_JSON}")


if __name__ == "__main__":
    main()
