#!/usr/bin/env python3
"""
Fetch real OpenStreetMap-correlated route geometries, surface/road-class breakdowns,
and SRTM elevation profiles for the Morocco 2027 Off-Road Expedition using Valhalla & Overpass.
"""

import json
import math
import time
import urllib.request
import urllib.parse
from pathlib import Path

OUT_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Morocco2027ExpeditionPlanner/1.0 (OSM route verification)"}


def decode_polyline6(encoded: str):
    coords = []
    index = 0
    lat = 0
    lng = 0
    length = len(encoded)
    while index < length:
        shift = 0
        result = 0
        while True:
            b = ord(encoded[index]) - 63
            index += 1
            result |= (b & 0x1F) << shift
            shift += 5
            if b < 0x20:
                break
        lat += ~(result >> 1) if (result & 1) else (result >> 1)

        shift = 0
        result = 0
        while True:
            b = ord(encoded[index]) - 63
            index += 1
            result |= (b & 0x1F) << shift
            shift += 5
            if b < 0x20:
                break
        lng += ~(result >> 1) if (result & 1) else (result >> 1)
        coords.append((round(lat / 1e6, 5), round(lng / 1e6, 5)))
    return coords


def rdp_simplify(points, epsilon_deg=0.0012):
    if len(points) < 3:
        return points

    def perp_dist(pt, a, b):
        if a == b:
            return math.hypot(pt[0] - a[0], pt[1] - a[1])
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / (dx * dx + dy * dy)
        t = max(0.0, min(1.0, t))
        return math.hypot(pt[0] - (a[0] + t * dx), pt[1] - (a[1] + t * dy))

    keep = [False] * len(points)
    keep[0] = True
    keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        start, end = stack.pop()
        max_d = 0.0
        idx = start
        for i in range(start + 1, end):
            d = perp_dist(points[i], points[start], points[end])
            if d > max_d:
                max_d = d
                idx = i
        if max_d > epsilon_deg:
            keep[idx] = True
            stack.append((start, idx))
            stack.append((idx, end))
    return [p for p, k in zip(points, keep) if k]


def http_post_json(url, payload, timeout=45):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={**HEADERS, "Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def valhalla_route(locations, offroad=False, allow_unpaved=False):
    locs = []
    for i, (lat, lon) in enumerate(locations):
        loc = {"lat": lat, "lon": lon}
        if 0 < i < len(locations) - 1:
            loc["type"] = "through"
        if offroad:
            loc["radius"] = 3000
            loc["search_cutoff"] = 35000
        else:
            loc["radius"] = 1200
        locs.append(loc)

    costing_opts = {
        "auto": {
            "use_tracks": 1.0 if offroad else (0.15 if allow_unpaved else 0.05),
            "exclude_unpaved": False if (offroad or allow_unpaved) else True,
            "use_highways": 0.25 if offroad else 1.0,
            "use_tolls": 0.8,
            "top_speed": 115,
        }
    }
    payload = {
        "locations": locs,
        "costing": "auto",
        "costing_options": costing_opts,
        "units": "kilometers",
        "alternates": 0,
    }
    res = http_post_json("https://valhalla1.openstreetmap.de/route", payload)
    trip = res["trip"]

    full_coords = []
    for leg in trip["legs"]:
        pts = decode_polyline6(leg["shape"])
        if full_coords and pts and full_coords[-1] == pts[0]:
            full_coords.extend(pts[1:])
        else:
            full_coords.extend(pts)

    total_km = round(trip["summary"]["length"], 1)
    valhalla_time_hr = round(trip["summary"]["time"] / 3600.0, 2)

    # Classify distance from Valhalla maneuvers (motorway/toll vs national vs secondary/local vs rough/unpaved)
    cats = {"motorway_km": 0.0, "national_km": 0.0, "regional_local_km": 0.0, "unpaved_track_km": 0.0}
    streets_seen = []
    for leg in trip["legs"]:
        for m in leg.get("maneuvers", []):
            ln = m.get("length", 0.0)
            if ln <= 0:
                continue
            names = m.get("street_names", [])
            for nm in names:
                if nm not in streets_seen:
                    streets_seen.append(nm)
            is_rough = m.get("rough", False)
            is_toll = m.get("toll", False)
            is_highway = m.get("highway", False)
            if is_rough:
                cats["unpaved_track_km"] += ln
            elif is_toll or is_highway or any(n.startswith("A") and len(n) <= 4 for n in names):
                cats["motorway_km"] += ln
            elif any(n.startswith(("N", "RN")) and len(n) <= 6 for n in names):
                cats["national_km"] += ln
            else:
                cats["regional_local_km"] += ln

    cats = {k: round(v, 1) for k, v in cats.items()}

    # Simplify geometry cleanly (~150-320 pts)
    eps = 0.0014 if total_km > 250 else 0.0007
    simp = rdp_simplify(full_coords, epsilon_deg=eps)
    if len(simp) > 360:
        simp = rdp_simplify(full_coords, epsilon_deg=eps * 1.8)

    # Fetch SRTM elevation via Valhalla /height
    elevs = []
    for i in range(0, len(simp), 250):
        chunk = simp[i : i + 250]
        hres = http_post_json(
            "https://valhalla1.openstreetmap.de/height",
            {"shape": [{"lat": p[0], "lon": p[1]} for p in chunk], "range": False},
            timeout=30,
        )
        elevs.extend(hres.get("height", [0] * len(chunk)))
        time.sleep(0.15)

    valid_e = [e for e in elevs if e is not None]
    ascent = sum(
        max(0, elevs[i] - elevs[i - 1])
        for i in range(1, len(elevs))
        if elevs[i] is not None and elevs[i - 1] is not None
    )
    descent = sum(
        max(0, elevs[i - 1] - elevs[i])
        for i in range(1, len(elevs))
        if elevs[i] is not None and elevs[i - 1] is not None
    )

    return {
        "total_km": total_km,
        "valhalla_time_hr": valhalla_time_hr,
        "raw_point_count": len(full_coords),
        "simplified_point_count": len(simp),
        "breakdown": cats,
        "key_roads": streets_seen[:15],
        "min_ele_m": min(valid_e) if valid_e else 0,
        "max_ele_m": max(valid_e) if valid_e else 0,
        "ascent_m": round(ascent),
        "descent_m": round(descent),
        "coords_ele": [[p[0], p[1], int(round(e)) if e is not None else 0] for p, e in zip(simp, elevs)],
    }


def stitch_legs(leg_a, leg_b):
    """Stitch two separately routed Valhalla legs (e.g., tarmac + desert piste) seamlessly."""
    coords = leg_a["coords_ele"] + (
        leg_b["coords_ele"][1:] if leg_a["coords_ele"][-1][:2] == leg_b["coords_ele"][0][:2] else leg_b["coords_ele"]
    )
    brk = {k: round(leg_a["breakdown"][k] + leg_b["breakdown"][k], 1) for k in leg_a["breakdown"]}
    roads = list(dict.fromkeys(leg_a["key_roads"] + leg_b["key_roads"]))
    prev_legs = leg_a.get("legs_meta") or [{"total_km": leg_a["total_km"], "breakdown": leg_a["breakdown"]}]
    legs_meta = prev_legs + [{"total_km": leg_b["total_km"], "breakdown": leg_b["breakdown"]}]
    return {
        "total_km": round(leg_a["total_km"] + leg_b["total_km"], 1),
        "valhalla_time_hr": round(leg_a["valhalla_time_hr"] + leg_b["valhalla_time_hr"], 2),
        "raw_point_count": leg_a["raw_point_count"] + leg_b["raw_point_count"],
        "simplified_point_count": len(coords),
        "breakdown": brk,
        "leg_a_km": legs_meta[0]["total_km"],
        "leg_b_km": leg_b["total_km"],
        "legs_meta": legs_meta,
        "key_roads": roads[:15],
        "min_ele_m": min(leg_a["min_ele_m"], leg_b["min_ele_m"]),
        "max_ele_m": max(leg_a["max_ele_m"], leg_b["max_ele_m"]),
        "ascent_m": leg_a["ascent_m"] + leg_b["ascent_m"],
        "descent_m": leg_a["descent_m"] + leg_b["descent_m"],
        "coords_ele": coords,
    }


def route_entry(cfg):
    """Route either a single leg or a stitched multi-leg configuration."""
    if "legs" in cfg:
        legs = []
        for leg in cfg["legs"]:
            legs.append(valhalla_route(leg["waypoints"], offroad=leg["offroad"], allow_unpaved=leg.get("allow_unpaved", False)))
            time.sleep(0.25)
        res = legs[0]
        for nxt in legs[1:]:
            res = stitch_legs(res, nxt)
        return res
    return valhalla_route(cfg["waypoints"], offroad=cfg["offroad"], allow_unpaved=cfg.get("allow_unpaved", False))


def main():
    stage_defs = [
        {
            "day": 1,
            "name": "Tanger Med to Azrou",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (35.8795, -5.5136),  # Tanger Med Port Exit
                    (34.2610, -6.5802),  # Kenitra A5
                    (33.8935, -5.5473),  # Meknes A2/N13
                    (33.4342, -5.2213),  # Azrou N13
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (35.8795, -5.5136),  # Tanger Med
                    (34.2610, -6.5802),  # Kenitra A5
                    (33.8935, -5.5473),  # Meknes
                    (33.4342, -5.2213),  # Azrou
                    (32.9998, -5.0746),  # Col du Zad (2178m)
                    (32.6852, -4.7451),  # Midelt (early-ferry / dry-pass push)
                ],
            },
        },
        {
            "day": 2,
            "name": "Azrou to Todra Gorge (Tinghir)",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (33.4342, -5.2213),  # Azrou
                    (32.9998, -5.0746),  # Col du Zad (2178m)
                    (32.6852, -4.7451),  # Midelt
                    (32.1721, -4.3685),  # Tunnel du Legionnaire (Ziz)
                    (31.9314, -4.4266),  # Errachidia
                    (31.5147, -5.5328),  # Tinghir
                    (31.5891, -5.5968),  # Todra Gorge Narrows
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (31.5891, -5.5968),  # Todra Gorge
                    (31.5147, -5.5328),  # Tinghir
                    (31.3728, -5.9840),  # Boumalne Dades
                    (31.5290, -5.9250),  # Dades Gorge Tisdrine Hairpins (dry-weather scenic spur)
                ],
            },
        },
        {
            "day": 3,
            "name": "Todra Gorge to Erg Chigaga Bivouac",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "waypoints": [
                            (31.5891, -5.5968),  # Todra Gorge
                            (31.5147, -5.5328),  # Tinghir
                            (31.1170, -5.1670),  # Alnif (R113)
                            (30.7722, -5.5458),  # Tazarine (N12)
                            (30.3324, -5.8383),  # Zagora
                            (29.8256, -5.7230),  # M'Hamid (last fuel + air down)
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
                    (31.5891, -5.5968),  # Todra Gorge
                    (31.5147, -5.5328),  # Tinghir
                    (31.1170, -5.1670),  # Alnif (R113)
                    (30.7722, -5.5458),  # Tazarine (N12)
                    (30.3324, -5.8383),  # Zagora (rain/mud bypass camp)
                ],
            },
        },
        {
            "day": 4,
            "name": "Erg Chigaga Bivouac to Assa (via Lake Iriki & N12)",
            "primary": {
                "legs": [
                    {
                        "offroad": True,
                        "waypoints": [
                            (29.8414, -6.2930),  # Erg Chigaga Dune Bivouac
                            (29.8127, -6.5047),  # Lake Iriki dry lakebed
                            (30.0764, -6.8778),  # Foum Zguid
                        ],
                    },
                    {
                        "offroad": False,
                        "waypoints": [
                            (30.0764, -6.8778),  # Foum Zguid
                            (29.9032, -7.3179),  # Tissint
                            (29.7428, -7.9725),  # Tata (N12)
                            (29.3919, -8.2568),  # Akka (N12)
                            (29.0170, -8.8900),  # Foum El Hisn (N12)
                            (28.6114, -9.4367),  # Assa (MW6 staging)
                        ],
                    },
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (30.3324, -5.8383),  # Zagora
                    (30.0764, -6.8778),  # Foum Zguid (via Agdz N9 / Tazenakht R108 / R111)
                    (29.7428, -7.9725),  # Tata
                    (28.6114, -9.4367),  # Assa
                ],
            },
        },
        {
            "day": 5,
            "name": "Assa to Chott Mezwat Bivouac (MO4 F6 via Labouriat)",
            "primary": {
                "legs": [
                    {
                        "offroad": False,
                        "allow_unpaved": True,
                        "waypoints": [
                            (28.6174, -9.4506),  # KM0 Assa Petrom (west end)
                            (28.3515, -9.3934),  # Oued Draa / KM39 SW turnoff (NOT Zag!)
                            (28.1684, -9.8462),  # KM121 Deserted Labouriat
                            (27.8760, -10.2504), # KM152 Leave Asphalt (Gnifida mesas / Dakar mounds)
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (27.8760, -10.2504), # KM152 Leave Asphalt
                            (27.7673, -10.3833), # KM171 Gnifida flat-topped cone / Dakar mounds
                            (27.6166, -10.5216), # KM194 Oued Afra (well nearby)
                            (27.4837, -10.6481), # KM218 F7 Crossroads -> CONTINUE S (No SE military!)
                            (27.4035, -10.6626), # KM227 Dakar OUT joins
                            (27.2844, -10.6495), # KM240 Oued Kara S bank
                            (27.2768, -10.7263), # KM249 Guelta / flood-churned sand pinch point
                            (27.2631, -10.7501), # KM253 Plateau edge overlooking Chott Mezwat
                            (27.2259, -10.7728), # KM258 Chott Mezwat North Edge Bivouac
                        ],
                    },
                ],
            },
            "backup": {
                "legs": [
                    {
                        "offroad": False,
                        "allow_unpaved": True,
                        "waypoints": [
                            (28.6174, -9.4506),  # KM0 Assa
                            (28.3515, -9.3934),  # KM39 SW turnoff
                            (28.1684, -9.8462),  # Labouriat
                            (27.8760, -10.2504), # KM152 Junction
                        ],
                    },
                    {
                        "offroad": True,
                        "waypoints": [
                            (27.8760, -10.2504), # KM152 Junction
                            (28.0148, -10.8138), # Msied (MO4 F5 bailout)
                            (28.4378, -11.1032), # Tan-Tan (N1 coastal bypass)
                        ],
                    },
                ],
            },
        },
        {
            "day": 6,
            "name": "Chott Mezwat to Smara & Laayoune (Foum El Oued)",
            "primary": {
                "legs": [
                    {
                        "offroad": True,
                        "waypoints": [
                            (27.2259, -10.7728), # KM258 Chott Mezwat North Edge Bivouac
                            (27.1719, -10.8666), # KM269 Chott Mezwat SW edge -> Seguia el Hamra
                            (27.1750, -10.9067), # KM273 Rejoin paved N14
                        ],
                    },
                    {
                        "offroad": False,
                        "waypoints": [
                            (27.1750, -10.9067), # KM273 Rejoin N14 tarmac
                            (26.9195, -11.7722), # KM368 Smara / Tan-Tan (F4) Junction
                            (26.7443, -11.6875), # KM390 Smara (3 fuels + Hotel Sahariano)
                            (27.1536, -13.2033), # Laayoune (N14)
                            (27.1736, -13.3989), # Foum El Oued Atlantic Beach Camp
                        ],
                    },
                ],
            },
            "backup": {
                "offroad": False,
                "waypoints": [
                    (28.4378, -11.1032), # Tan-Tan (N1 full coastal bypass if F6 closed)
                    (27.9390, -12.9260), # Tarfaya
                    (27.1536, -13.2033), # Laayoune
                    (27.1736, -13.3989), # Foum El Oued
                ],
            },
        },
        {
            "day": 7,
            "name": "Laayoune (Foum El Oued) to Boujdour & Dakhla Lagoon (PK25)",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (27.1736, -13.3989), # Foum El Oued
                    (27.1536, -13.2033), # Laayoune
                    (26.1333, -14.4833), # Boujdour
                    (24.8912, -14.8210), # Oued Lakraa
                    (23.9017, -15.7851), # Dakhla PK25 Lagoon
                ],
            },
        },
        {
            "day": 8,
            "name": "Dakhla Rest, Servicing & Dune Blanche",
            "primary": {
                "offroad": True,
                "waypoints": [
                    (23.9017, -15.7851), # Dakhla PK25
                    (23.8220, -15.7448), # Dune Blanche
                    (23.7170, -15.9500), # Dakhla Town (fuel/parts/groceries)
                    (23.9017, -15.7851), # Return PK25
                ],
            },
        },
        {
            "day": 9,
            "name": "Dakhla (PK25) to Bir Gandouz (Hotel Barbas)",
            "primary": {
                "offroad": False,
                "waypoints": [
                    (23.9017, -15.7851), # Dakhla PK25
                    (22.0547, -16.7474), # Hotel Barbas, Bir Gandouz
                ],
            },
        },
    ]

    import sys
    only_days = {int(a) for a in sys.argv[1:] if a.isdigit()}
    out_path = OUT_DIR / "osm_routes.json"
    existing = {}
    if only_days and out_path.exists():
        existing = {st["day"]: st for st in json.loads(out_path.read_text(encoding="utf-8"))}

    out = []
    for sd in stage_defs:
        day = sd["day"]
        if only_days and day not in only_days and day in existing:
            out.append(existing[day])
            print(f"Day {day}: preserved existing ({existing[day]['primary']['total_km']} km)", flush=True)
            continue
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
                    print(f"    legs={[(l['total_km'], l['breakdown']) for l in r['legs_meta']]}", flush=True)
                entry[kind] = r
            except Exception as e:
                print(f"  ERR Day {day} ({kind}): {e}", flush=True)
                entry[kind] = {"error": str(e)}
            time.sleep(0.3)
        out.append(entry)

    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nDONE! Wrote {out_path}")


if __name__ == "__main__":
    main()
