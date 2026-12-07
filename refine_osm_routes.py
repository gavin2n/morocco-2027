#!/usr/bin/env python3
"""
Refine Day 4, Day 5, and Day 6 OSM routes to eliminate dead-end spurs and highway detours:
- Day 4 primary: Clean Akka goldmine haul road (W4) junction without 3 km dead-end jog.
- Day 5 primary: Continuous OSM 'Assa to Smara (M/FW6)' down to Escarpment Base Bivouac (27.0908, -10.4095).
- Day 5 backup: True emergency bailout from Lebouirat -> Msied -> Tan-Tan (N1).
- Day 6 primary: Stitched Leg A (Escarpment Base -> Smara on M/FW6 offroad) + Leg B (Smara -> N14 -> Laayoune -> N1 -> Boujdour tarmac).
"""

import json
import time
from pathlib import Path
from fetch_osm_routes import valhalla_route

OUT_PATH = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition/osm_routes.json")


def stitch_legs(leg_a, leg_b):
    coords = leg_a["coords_ele"] + leg_b["coords_ele"][1:]
    brk = {}
    for k in leg_a["breakdown"]:
        brk[k] = round(leg_a["breakdown"][k] + leg_b["breakdown"][k], 1)
    roads = list(dict.fromkeys(leg_a["key_roads"] + leg_b["key_roads"]))
    return {
        "total_km": round(leg_a["total_km"] + leg_b["total_km"], 1),
        "valhalla_time_hr": round(leg_a["valhalla_time_hr"] + leg_b["valhalla_time_hr"], 2),
        "raw_point_count": leg_a["raw_point_count"] + leg_b["raw_point_count"],
        "simplified_point_count": len(coords),
        "breakdown": brk,
        "key_roads": roads[:15],
        "min_ele_m": min(leg_a["min_ele_m"], leg_b["min_ele_m"]),
        "max_ele_m": max(leg_a["max_ele_m"], leg_b["max_ele_m"]),
        "ascent_m": leg_a["ascent_m"] + leg_b["ascent_m"],
        "descent_m": leg_a["descent_m"] + leg_b["descent_m"],
        "coords_ele": coords,
    }


def main():
    data = json.loads(OUT_PATH.read_text())
    by_day = {st["day"]: st for st in data}

    print("Refining Day 4 (primary - clean Akka goldmine haul road W4)...")
    d4p = valhalla_route(
        [
            (30.0764, -6.8778),  # Foum Zguid
            (29.9032, -7.3179),  # Tissint Waterfalls
            (29.7428, -7.9725),  # Tata
            (29.6515, -8.3168),  # Anti-Atlas W4 Mine Junction
            (29.5860, -8.2565),  # Akka Goldmine Haul Road
            (29.3919, -8.2568),  # Akka
            (29.0170, -8.8900),  # Foum El Hisn
            (28.6114, -9.4367),  # Assa
        ],
        offroad=True,
    )
    print(f"  Day 4 primary: {d4p['total_km']} km | brk={d4p['breakdown']} | roads={d4p['key_roads'][:8]}")
    by_day[4]["primary"] = d4p
    time.sleep(0.3)

    print("Refining Day 5 (primary - Assa -> Lebouirat -> MW6 Escarpment Base Bivouac)...")
    d5p = valhalla_route(
        [
            (28.6114, -9.4367),  # Assa
            (28.3515, -9.3934),  # Oued Draa / R103 turnoff
            (28.1684, -9.8462),  # Lebouirat Outpost
            (27.7738, -10.3711), # Msied Bailout Junction
            (27.1796, -10.3858), # Escarpment Rim (539m)
            (27.0908, -10.4095), # Escarpment Base Bivouac (291m, on OSM M/FW6)
        ],
        offroad=True,
    )
    print(f"  Day 5 primary: {d5p['total_km']} km | brk={d5p['breakdown']} | roads={d5p['key_roads'][:8]}")
    by_day[5]["primary"] = d5p
    time.sleep(0.3)

    print("Refining Day 5 (backup - Lebouirat/Msied emergency bailout to Tan-Tan N1)...")
    d5b = valhalla_route(
        [
            (28.6114, -9.4367),  # Assa
            (28.3515, -9.3934),  # Oued Draa
            (28.1684, -9.8462),  # Lebouirat
            (28.0148, -10.8138), # Msied
            (28.4378, -11.1032), # Tan-Tan (N1)
        ],
        offroad=True,
    )
    print(f"  Day 5 backup: {d5b['total_km']} km | brk={d5b['breakdown']} | roads={d5b['key_roads'][:8]}")
    by_day[5]["backup"] = d5b
    time.sleep(0.3)

    print("Refining Day 6 (primary - stitched MW6 piste to Smara + N14/N1 tarmac to Boujdour)...")
    d6_legA = valhalla_route(
        [
            (27.0908, -10.4095), # Escarpment Base Bivouac (291m)
            (27.1258, -10.8173), # OSM M/FW6 Westbound
            (26.7394, -11.6702), # Smara Garrison & Fuel
        ],
        offroad=True,
    )
    time.sleep(0.3)
    d6_legB = valhalla_route(
        [
            (26.7394, -11.6702), # Smara
            (27.1536, -13.2033), # Laayoune (via N14 highway)
            (26.1333, -14.4833), # Boujdour (via N1 coastal highway)
        ],
        offroad=False,
    )
    d6p = stitch_legs(d6_legA, d6_legB)
    print(
        f"  Day 6 LegA (MW6 piste): {d6_legA['total_km']} km | LegB (N14/N1 tarmac): {d6_legB['total_km']} km -> Total: {d6p['total_km']} km"
    )
    print(f"  Day 6 primary brk={d6p['breakdown']} | roads={d6p['key_roads'][:10]}")
    by_day[6]["primary"] = d6p

    OUT_PATH.write_text(json.dumps(data, indent=2))
    print("\nUpdated osm_routes.json cleanly!")


if __name__ == "__main__":
    main()
