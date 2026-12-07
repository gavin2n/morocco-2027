#!/usr/bin/env python3
"""
Fetch OpenStreetMap-correlated route geometries and SRTM elevation profiles
for the rebalanced Max-Sand Variant (Morocco 2027 Off-Road Expedition).
Reuses Days 1, 5 (from Baseline Day 4), 8, and Day 2 Leg A / Day 9 backup from osm_routes.json.
"""

import json
import time
from pathlib import Path
from fetch_osm_routes import route_entry, stitch_legs, valhalla_route

OUT_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
BASELINE_JSON = OUT_DIR / "osm_routes.json"
MAX_SAND_JSON = OUT_DIR / "osm_routes_max_sand.json"


def main():
    baseline = {st["day"]: st for st in json.loads(BASELINE_JSON.read_text(encoding="utf-8"))}

    stage_defs = {
        3: {
            "day": 3,
            "name": "Tinejdad to Erg Chebbi, Ouzina, Ramlia & Oum Jrane Bivouac",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "allow_unpaved": True,
                        "waypoints": [
                            (31.5128, -5.0234),  # Tinejdad
                            (31.4887, -4.4015),  # El Jorf (R702)
                            (31.4319, -4.2325),  # Erfoud
                            (31.0991, -4.0116),  # Merzouga / Erg Chebbi
                            (30.9067, -3.9961),  # Taouz (last tarmac & air-down)
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (30.9067, -3.9961),  # Taouz
                            (30.7628, -4.1475),  # Erg Ouzina Dunes
                            (30.6853, -4.4155),  # Ramlia / Oued Rheris Sand
                            (30.6735, -4.6890),  # Tafraoute Sidi Ali
                            (30.6306, -4.8053),  # Maider Piste Marker
                            (30.5000, -5.0833),  # Oum Jrane Desert Bivouac
                        ],
                    },
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (31.5128, -5.0234),  # Tinejdad
                    (31.1170, -5.1670),  # Alnif (R113)
                    (30.7722, -5.5458),  # Tazarine (N12)
                    (30.3324, -5.8383),  # Zagora (flooded Oued Rheris bypass)
                ],
            },
        },
        4: {
            "day": 4,
            "name": "Oum Jrane Bivouac to Erg Chigaga Bivouac (via Piste Ktawa & M'Hamid)",
            "primary": {
                "legs": [
                    {
                        "offroad": True,
                        "waypoints": [
                            (30.5000, -5.0833),  # Oum Jrane Bivouac
                            (29.9804, -5.5801),  # Tagounite (via Piste Ktawa)
                        ],
                    },
                    {
                        "offroad": False,
                        "waypoints": [
                            (29.9804, -5.5801),  # Tagounite
                            (29.8256, -5.7230),  # M'Hamid (fuel + air-down)
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (29.8256, -5.7230),  # M'Hamid
                            (29.8827, -6.1186),  # Oum Laalag (Sacred Oasis)
                            (29.8414, -6.2930),  # Erg Chigaga Dune Bivouac
                        ],
                    },
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (30.3324, -5.8383),  # Zagora
                    (29.8256, -5.7230),  # M'Hamid tarmac
                ],
            },
        },
        6: {
            "day": 6,
            "name": "Assa to Tarfaya (via Guelmim, Tan-Tan & Khenifiss Coastal Dunes)",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "waypoints": [
                            (28.6114, -9.4367),  # Assa
                            (28.9870, -10.0574), # Guelmim
                            (28.4378, -11.1032), # Tan-Tan
                            (28.0667, -12.0333), # Akhfennir
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (28.0667, -12.0333), # Akhfennir
                            (28.0287, -12.2396), # Lagune de Naila / Khenifiss Coastal Dunes
                            (27.9390, -12.9248), # Tarfaya
                        ],
                    },
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (28.6114, -9.4367),  # Assa
                    (28.9870, -10.0574), # Guelmim
                    (28.4378, -11.1032), # Tan-Tan
                    (27.9390, -12.9248), # Tarfaya (direct N1)
                ],
            },
        },
        7: {
            "day": 7,
            "name": "Tarfaya to Laayoune, Boujdour & Dakhla Lagoon (PK25)",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (27.9390, -12.9248), # Tarfaya
                    (27.1536, -13.2033), # Laayoune
                    (26.1333, -14.4833), # Boujdour
                    (24.8912, -14.8210), # Oued Lakraa
                    (23.9017, -15.7851), # Dakhla PK25 Lagoon
                ],
            },
        },
        9: {
            "day": 9,
            "name": "Dakhla (PK25) to Bir Gandouz (Hotel Barbas) via Porto Rico & Sebkhet Imlili",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "waypoints": [
                            (23.9017, -15.7851), # Dakhla PK25
                            (23.4375, -15.9350), # Tropic of Cancer / N1 south
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (23.4375, -15.9350), # N1 Turnoff
                            (23.4000, -15.9500), # Porto Rico Beach Dunes
                            (23.2459, -15.9206), # Sebkhet Imlili Desert Pools
                            (23.1600, -16.0350), # N1 Southern Rejoin
                        ],
                    },
                    {
                        "offroad": False,
                        "waypoints": [
                            (23.1600, -16.0350), # N1 Southern Rejoin
                            (22.0547, -16.7474), # Bir Gandouz / Hotel Barbas
                        ],
                    },
                ],
            },
        },
    }

    out = []
    for day in range(1, 10):
        if day in (1, 8):
            out.append(baseline[day])
            print(f"Day {day}: reused from baseline ({baseline[day]['primary']['total_km']} km)")
            continue

        if day == 2:
            print("Day 2 (stitching Azrou->Todra + Todra->Tinejdad)...", flush=True)
            leg_a = baseline[2]["primary"]
            leg_b = valhalla_route(
                [(31.5891, -5.5968), (31.5147, -5.5328), (31.5128, -5.0234)],
                offroad=False,
            )
            d2_primary = stitch_legs(leg_a, leg_b)
            print(
                f"  OK: {d2_primary['total_km']} km | legA={leg_a['total_km']} + legB={leg_b['total_km']} | "
                f"ele={d2_primary['min_ele_m']}..{d2_primary['max_ele_m']}m"
            )
            out.append({
                "day": 2,
                "name": "Azrou to Todra Gorge & Tinejdad",
                "primary": d2_primary,
                "backup": baseline[2]["backup"],
            })
            time.sleep(0.3)
            continue

        if day == 5:
            d5 = {
                **baseline[4],
                "day": 5,
                "name": "Erg Chigaga Bivouac to Assa (via Lake Iriki & N12)",
            }
            out.append(d5)
            print(f"Day 5: reused Baseline Day 4 ({d5['primary']['total_km']} km)")
            continue

        sd = stage_defs[day]
        entry = {"day": day, "name": sd["name"]}
        for kind in ("primary", "backup"):
            if kind not in sd:
                continue
            print(f"Day {day} ({kind})...", flush=True)
            try:
                r = route_entry(sd[kind])
                print(
                    f"  OK: {r['total_km']} km | Val={r['valhalla_time_hr']}h | "
                    f"pts={r['raw_point_count']}->{r['simplified_point_count']} | "
                    f"ele={r['min_ele_m']}..{r['max_ele_m']}m (+{r['ascent_m']}m) | "
                    f"brk={r['breakdown']}",
                    flush=True,
                )
                if "legs_meta" in r:
                    print(f"    legs={[ (l['total_km'], l['breakdown']) for l in r['legs_meta'] ]}", flush=True)
                entry[kind] = r
            except Exception as e:
                print(f"  ERR Day {day} ({kind}): {e}", flush=True)
                entry[kind] = {"error": str(e)}
            time.sleep(0.3)

        if day == 9:
            entry["backup"] = baseline[9]["primary"]
            print(f"Day 9 (backup): reused direct N1 from baseline ({entry['backup']['total_km']} km)")

        out.append(entry)

    MAX_SAND_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nDONE! Wrote {MAX_SAND_JSON}")


if __name__ == "__main__":
    main()
