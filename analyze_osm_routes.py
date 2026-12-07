#!/usr/bin/env python3
"""
Analyze fetched OpenStreetMap route geometries (osm_routes.json) to compute
realistic 4x4 overland time estimates, January daylight checks, and fuel-range audits.
"""

import json
from pathlib import Path

DATA_PATH = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition/osm_routes.json")

# Realistic 4x4 overland moving-speed model (km/h) for loaded expedition vehicles
SPEEDS = {
    "motorway_km": 95.0,        # A5 / A2 toll motorways (loaded 4x4 w/ roof rack)
    "national_km": 68.0,        # N1 / N10 / N12 / N13 / N14 Moroccan national roads
    "regional_local_km": 46.0,  # R-roads, mountain hairpins (Saghro, Anti-Atlas)
    "unpaved_gravel_km": 32.0,  # Hard-pack gravel / hamada / reg pistes (MW6, W4)
    "unpaved_sand_km": 22.0,    # Deep sand, dunes, fesh-fesh (Erg Chigaga / Oued Laatache)
}

# Non-driving operational overhead per day (hours): stops, checkpoints, air-down/up, fuel, lunch
OVERHEAD = {
    1: (2.0, "Tanger Med ferry disembark + TVIP customs/X-ray (1.0–1.5h) + fuel/lunch (0.5h)"),
    2: (1.5, "Ziz Gorge + Tizi n'Tazazert photo/pass checks + N'Kob fuel/lunch"),
    3: (1.75, "M'Hamid fuel + air-down (0.5h) + dune spotting/recovery buffer (0.75h) + Foum Zguid air-up/checkpoint (0.5h)"),
    4: (1.25, "Tissint stop + Tata/Assa fuel & MW6 staging supplies (extra jerrycans/water)"),
    5: (1.5, "Assa exit + Lebouirat military post (fiches) + escarpment scouting + camp setup before dark"),
    6: (1.75, "Smara military perimeter + subsidized fuel queue + Laayoune/N1 checkpoints (4-5 barrages)"),
    7: (1.0, "N1 coastal police checkpoints + Boujdour/Dakhla fuel + PK25 sand turnoff"),
    8: (0.5, "Local lagoon excursion + town servicing/groceries"),
    9: (1.0, "N1 southern checkpoints (3-4 barrages) + Bir Gandouz fuel before Hotel Barbas"),
}

# Approximate late-January daylight window (UTC+1, Morocco permanent time)
DAYLIGHT_HRS = {
    1: (10.3, "08:25–18:45"),
    2: (10.3, "08:21–18:41"),
    3: (10.5, "08:22–18:50"),
    4: (10.6, "08:26–19:00"),
    5: (10.7, "08:28–19:08"),
    6: (10.8, "08:30–19:16"),
    7: (10.9, "08:31–19:22"),
    8: (10.9, "08:31–19:23"),
    9: (11.0, "08:32–19:30"),
}


def estimate_time(day, brk, is_primary=True):
    # Day 3 primary unpaved is heavy sand/dunes + Lake Iriki; other unpaved is gravel/hamada
    unpaved_speed = SPEEDS["unpaved_sand_km"] if (day == 3 and is_primary) else SPEEDS["unpaved_gravel_km"]
    drive_hr = (
        brk["motorway_km"] / SPEEDS["motorway_km"]
        + brk["national_km"] / SPEEDS["national_km"]
        + brk["regional_local_km"] / SPEEDS["regional_local_km"]
        + brk["unpaved_track_km"] / unpaved_speed
    )
    oh_hr, oh_note = OVERHEAD[day]
    if not is_primary:
        oh_hr = max(0.75, oh_hr - 0.5)
    return round(drive_hr, 2), round(drive_hr + oh_hr, 2), oh_hr, oh_note


def main():
    stages = json.loads(DATA_PATH.read_text())
    total_km = 0.0
    total_unpaved = 0.0
    print(f"{'Day':<4} {'Kind':<8} {'OSM km':>7} {'Unpvd':>6} {'Drive':>6} {'+Ops':>6} {'Daylt':>6} {'Status':<10} {'MaxEle':>7}")
    print("-" * 80)
    for st in stages:
        day = st["day"]
        dl_hrs, dl_str = DAYLIGHT_HRS[day]
        for kind in ("primary", "backup"):
            if kind not in st:
                continue
            r = st[kind]
            if "error" in r:
                print(f"D{day:<3} {kind:<8} ERROR: {r['error']}")
                continue
            brk = r["breakdown"]
            drv, tot, oh, _ = estimate_time(day, brk, is_primary=(kind == "primary"))
            flag = "OVER-DAY!" if tot > dl_hrs else ("TIGHT" if tot > dl_hrs - 1.0 else "OK")
            if kind == "primary":
                total_km += r["total_km"]
                total_unpaved += brk["unpaved_track_km"]
            print(
                f"D{day:<3} {kind:<8} {r['total_km']:>7.1f} {brk['unpaved_track_km']:>6.1f} "
                f"{drv:>5.1f}h {tot:>5.1f}h {dl_hrs:>5.1f}h {flag:<10} {r['max_ele_m']:>6}m"
            )
    print("-" * 80)
    print(f"TOTAL PRIMARY OSM DISTANCE: {total_km:.1f} km (of which {total_unpaved:.1f} km unpaved OSM tracks)")


if __name__ == "__main__":
    main()
