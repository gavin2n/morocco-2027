#!/usr/bin/env python3
"""
Fetch OSM-correlated geometries and SRTM elevation profiles for the 30-route
Chris Scott Morocco Overland OSM Piste Atlas & Offline Contingency Planner.
Also builds lightweight offline vector basemap layers, hubs, and 3-variant
expedition overlays for 100% offline usage.
"""

import json
import time
import urllib.request
from pathlib import Path
from fetch_osm_routes import route_entry, rdp_simplify

OUT_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
ATLAS_JSON = OUT_DIR / "mo_atlas_data.json"


ROUTES_SPEC = [
    # ================= ZONE 1: HIGH ATLAS & GORGES =================
    {
        "id": "H-JAFFAR",
        "code": "H-JAFFAR",
        "mo_ref": "High Atlas • Cirque de Jaffar (MO4 H-series)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges",
        "name": "Midelt to Imilchil via Cirque de Jaffar",
        "role": "primary_piste",
        "surface_tags": ["rock", "mud"],
        "hazards": ["snow", "flood"],
        "piste_speed": 26.0,
        "fuel_gap_km": 140,
        "off_ramps": ["H-AMELLAGO"],
        "re_entries": ["H-R704"],
        "summary": "Classic 2,300m–2,634m High Atlas limestone shelf piste from Midelt across the Cirque de Jaffar canyon to Imilchil.",
        "field_notes": "UNSUITABLE IN WINTER STORMS: Crosses 2,634m where January snow and freeze-thaw mud shut the eastern canyon climb. Dry weather 4x4 classic; if closed in Midelt stay on N13 -> Ziz Gorge.",
        "route": {"offroad": True, "waypoints": [(32.6852, -4.7451), (32.5480, -4.9180), (32.3930, -5.0600), (32.1560, -5.6350)]},
    },
    {
        "id": "H-R704",
        "code": "H-R704",
        "mo_ref": "High Atlas • R704 Agoudal – M'Semrir (MO4 H-series)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges",
        "name": "Todra Gorge to Boumalne Dadès via Agoudal & M'Semrir",
        "role": "primary_piste",
        "surface_tags": ["rock", "tarmac"],
        "hazards": ["snow", "flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 150,
        "off_ramps": ["H-DADES-SPUR", "A-ALNIF-N12"],
        "re_entries": ["A-SAGHRO-N"],
        "summary": "High mountain link climbing from Todra through Tamtattouchte & 2,905m Tizi Tirherhouzine pass down to M'Semrir and Dadès.",
        "field_notes": "JANUARY SNOW BAN: Tops out near 2,905m and routinely packs deep drifts and black ice in January. Only consider with verified clear weather and shovel/chains; otherwise use N10 south or H-DADES-SPUR.",
        "route": {"offroad": True, "waypoints": [(31.5891, -5.5968), (31.6930, -5.5350), (32.0080, -5.4950), (31.7320, -5.8250), (31.5290, -5.9250), (31.3728, -5.9840)]},
    },
    {
        "id": "H-DADES-SPUR",
        "code": "H-DADES-SPUR",
        "mo_ref": "High Atlas • Dadès Gorge & Tisdrine Spur",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges",
        "name": "Boumalne Dadès to Tisdrine Hairpins & M'Semrir",
        "role": "bonus_loop",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow"],
        "piste_speed": 42.0,
        "fuel_gap_km": 75,
        "off_ramps": ["A-SAGHRO-N"],
        "re_entries": ["A-ALNIF-N12"],
        "summary": "Paved canyon scenic spur climbing past the iconic Tisdrine switchbacks (1,778m) toward M'Semrir without committing to the snowy 2,905m pass.",
        "field_notes": "Clean dry-weather scenic alternative to H-R704 when time is tight or Agoudal is snowed in. Easy turnaround at M'Semrir back down to N10.",
        "route": {"offroad": False, "waypoints": [(31.3728, -5.9840), (31.5290, -5.9250), (31.7320, -5.8250)]},
    },
    {
        "id": "H-AMELLAGO",
        "code": "H-AMELLAGO",
        "mo_ref": "High Atlas • Gorges d'Amellago",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges",
        "name": "Rich to Amellago Gorge & Tinejdad",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["flood"],
        "piste_speed": 38.0,
        "fuel_gap_km": 110,
        "off_ramps": ["A-ALNIF-N12"],
        "re_entries": ["E-ERG-CHEBBI"],
        "summary": "Lower-altitude gorge bypass (986m–1,565m) parallel to Ziz Canyon, mostly newly paved with stunning limestone cliffs.",
        "field_notes": "Stays well below the 1,800m snowline! Great eastern backdoor to Tinejdad/Erfoud if Cirque de Jaffar is snowed shut, though watch flash-flood crossings during winter rain.",
        "route": {"offroad": True, "waypoints": [(32.2660, -4.4960), (31.9830, -4.9600), (31.6900, -5.0250), (31.5128, -5.0234)]},
    },

    # ================= ZONE 2: JEBEL SAGHRO & DRAA-TAFILALET =================
    {
        "id": "A-SAGHRO-N",
        "code": "A-SAGHRO-N",
        "mo_ref": "Anti-Atlas / Saghro • Boumalne – Tagdilt – N'Kob (MO4 A-series)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Draa-Tafilalet",
        "name": "Boumalne Dadès to N'Kob via Tizi n'Tazazert & Bab n'Ali",
        "role": "primary_piste",
        "surface_tags": ["rock"],
        "hazards": ["snow", "flood"],
        "piste_speed": 26.0,
        "fuel_gap_km": 135,
        "off_ramps": ["A-SAGHRO-IKN", "A-ALNIF-N12"],
        "re_entries": ["A-TAZARINE-MHARECH"],
        "summary": "Legendary volcanic traverse across Jebel Saghro passing Tagdilt, 2,283m Tizi n'Tazazert pass, and Bab n'Ali rock needles to N'Kob.",
        "field_notes": "Now partially surfaced on southern half (Ikniouen->N'Kob paved), while Boumalne->Tagdilt->Tazazert remains rough rocky shelf up to 2,365m. Skip if cold January storms dust the pass.",
        "route": {"offroad": True, "waypoints": [(31.3728, -5.9840), (31.2610, -5.8230), (31.1480, -5.7750), (31.0200, -5.7600), (30.8690, -5.8640)]},
    },
    {
        "id": "A-SAGHRO-IKN",
        "code": "A-SAGHRO-IKN",
        "mo_ref": "Anti-Atlas / Saghro • Tinghir – Ikniouen – N'Kob",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Draa-Tafilalet",
        "name": "Tinghir (Todra) to N'Kob via Ikniouen & Tazazert",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow"],
        "piste_speed": 42.0,
        "fuel_gap_km": 110,
        "off_ramps": ["A-ALNIF-N12"],
        "re_entries": ["S-ZAGORA-FG-TARMAC"],
        "summary": "Eastern Saghro crossing from Todra/Tinghir through Ikniouen down to N'Kob — now predominantly paved tarmac.",
        "field_notes": "Audit confirmed Ikniouen <-> N'Kob is now mostly tarmac; faster alternative to A-SAGHRO-N if coming out of Todra Gorge, though still climbs high near Tazazert.",
        "route": {"offroad": True, "waypoints": [(31.5147, -5.5328), (31.1920, -5.6800), (31.1480, -5.7750), (30.8690, -5.8640)]},
    },
    {
        "id": "A-ALNIF-N12",
        "code": "A-ALNIF-N12",
        "mo_ref": "Tarmac Escape • R113 / N12 Low-Altitude Spine",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Draa-Tafilalet",
        "name": "Tinghir to Alnif, Tazarine & Zagora (All-Weather Spine)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 64.0,
        "fuel_gap_km": 120,
        "off_ramps": ["A-TAZARINE-MHARECH", "S-ZAGORA-FG-TARMAC"],
        "re_entries": ["S-CHIGAGA-N", "S-TAFRAOUTE-ALNIF"],
        "summary": "Clean, low-altitude paved bypass skirting south around Jebel Saghro and High Atlas snow via R113 & N12.",
        "field_notes": "Baseline v2 Day 3 corridor. Reliable fuel at Tinghir, Alnif, Tazarine, and Zagora. Zero snow risk and fast recovery if storms shut Saghro or Oued Rheris floods.",
        "route": {"offroad": False, "waypoints": [(31.5147, -5.5328), (31.1170, -5.1670), (30.7722, -5.5458), (30.3324, -5.8383)]},
    },
    {
        "id": "A-TAZARINE-MHARECH",
        "code": "A-TAZARINE-MHARECH",
        "mo_ref": "Sahara Approach • Tazarine – Mharech – Oum Jrane",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Draa-Tafilalet",
        "name": "Tazarine to Oum Jrane (via Taghbalt & Mharech Connector)",
        "role": "bailout",
        "surface_tags": ["rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 34.0,
        "fuel_gap_km": 90,
        "off_ramps": ["S-OUMJRANE-ZAGORA"],
        "re_entries": ["S-OUMJRANE-KTAWA", "S-RAMLIA-MAIDER"],
        "summary": "Diagonal off-ramp linking the N12 highway at Tazarine directly into Oum Jrane & the Dakar Maïder basin.",
        "field_notes": "Clean mid-expedition bridge: if Oued Rheris is flooded near Ramlia, bypass via N12 to Tazarine then drop SE here to pick up Piste Ktawa (S-OUMJRANE-KTAWA).",
        "route": {"offroad": True, "waypoints": [(30.7722, -5.5458), (30.6000, -5.2500), (30.5000, -5.0833)]},
    },

    # ================= ZONE 3: EASTERN ERG & DAKAR CORRIDOR =================
    {
        "id": "E-ERG-CHEBBI",
        "code": "E-ERG-CHEBBI",
        "mo_ref": "East / Sahara • R702 / N17 + Erg Chebbi Dune Perimeter (MS)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Erfoud to Merzouga, Erg Chebbi East & Taouz",
        "role": "primary_piste",
        "surface_tags": ["sand", "tarmac"],
        "hazards": ["time"],
        "piste_speed": 32.0,
        "fuel_gap_km": 75,
        "off_ramps": ["S-OUZINA-RAMLIA"],
        "re_entries": ["A-ALNIF-N12"],
        "summary": "Classic eastern erg circuit running south from Erfoud past Merzouga, looping the eastern Erg Chebbi sand sea to Taouz.",
        "field_notes": "Max-Sand / Hybrid Day 3 northern segment. Top up fuel in Erfoud AND Merzouga/Taouz (no reliable fuel from Taouz to Tagounite ~235 km). Paved option available on N13 west side of dunes.",
        "route": {"offroad": True, "waypoints": [(31.4319, -4.2325), (31.0991, -4.0116), (31.0750, -3.9450), (30.9067, -3.9961)]},
    },
    {
        "id": "S-OUZINA-RAMLIA",
        "code": "S-OUZINA-RAMLIA",
        "mo_ref": "Sahara • Classic Dakar Sand Axis (Taouz – Ouzina – Ramlia)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Taouz to Erg Ouzina Dunes & Ramlia (Oued Rheris)",
        "role": "primary_piste",
        "surface_tags": ["sand", "oued"],
        "hazards": ["flood", "time"],
        "piste_speed": 25.0,
        "fuel_gap_km": 110,
        "off_ramps": ["S-TAFRAOUTE-ALNIF"],
        "re_entries": ["S-RAMLIA-MAIDER"],
        "summary": "Pure Paris-Dakar sand terrain: Ouzina's sculpted red dunes into the deep feathery fesh-fesh silt of Oued Rheris at Ramlia.",
        "field_notes": "Air down at Taouz to 14–16 psi. Carry MaxTrax & kinetic recovery rope for Ramlia riverbed crossings. After winter rains, Oued Rheris can run impassably deep — bail via Erfoud->Alnif tarmac.",
        "route": {"offroad": True, "waypoints": [(30.9067, -3.9961), (30.7628, -4.1475), (30.6853, -4.4155)]},
    },
    {
        "id": "S-RAMLIA-MAIDER",
        "code": "S-RAMLIA-MAIDER",
        "mo_ref": "Sahara • Ramlia – Tafraoute Sidi Ali – Oum Jrane",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Ramlia to Tafraoute Sidi Ali & Oum Jrane (Maïder Basin)",
        "role": "primary_piste",
        "surface_tags": ["sand", "oued"],
        "hazards": ["flood", "time"],
        "piste_speed": 28.0,
        "fuel_gap_km": 130,
        "off_ramps": ["S-TAFRAOUTE-ALNIF", "A-TAZARINE-MHARECH"],
        "re_entries": ["S-OUMJRANE-KTAWA", "S-OUMJRANE-ZAGORA"],
        "summary": "Westbound desert continuation across Lac Maïder and fast sandy tracks via Tafraoute Sidi Ali oasis to Oum Jrane.",
        "field_notes": "Tafraoute Sidi Ali has auberges and emergency fuel cans; from here you can bail north toward Alnif (S-TAFRAOUTE-ALNIF), NW to Tazarine, or continue west via Oum Jrane.",
        "route": {"offroad": True, "waypoints": [(30.6853, -4.4155), (30.6735, -4.6890), (30.6306, -4.8053), (30.5000, -5.0833)]},
    },
    {
        "id": "S-TAFRAOUTE-ALNIF",
        "code": "S-TAFRAOUTE-ALNIF",
        "mo_ref": "Sahara Escape • Tafraoute Sidi Ali – Fezzou – Alnif",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Tafraoute Sidi Ali to Fezzou & Alnif Tarmac Bailout",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 46.0,
        "fuel_gap_km": 110,
        "off_ramps": ["A-ALNIF-N12"],
        "re_entries": ["S-OUMJRANE-KTAWA"],
        "summary": "Fast northern escape off the Ramlia–Maïder piste via Fezzou up to fuel and N12/R113 tarmac at Alnif.",
        "field_notes": "Ideal mechanical/time off-ramp after finishing Ouzina & Ramlia if behind schedule before dusk or facing flooded western Maïder pans.",
        "route": {"offroad": True, "waypoints": [(30.6735, -4.6890), (30.9220, -4.8920), (31.1170, -5.1670)]},
    },
    {
        "id": "S-OUMJRANE-KTAWA",
        "code": "S-OUMJRANE-KTAWA",
        "mo_ref": "Sahara • Piste Ktawa (Oum Jrane – Tagounite)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Oum Jrane to Tagounite via Piste Ktawa",
        "role": "primary_piste",
        "surface_tags": ["sand", "rock"],
        "hazards": ["time"],
        "piste_speed": 30.0,
        "fuel_gap_km": 140,
        "off_ramps": ["S-OUMJRANE-ZAGORA"],
        "re_entries": ["S-CHIGAGA-N", "S-ZAGORA-FG-TARMAC"],
        "summary": "SW desert plateau & sand wash piste (OSM 'Piste Ktawa - Sidi Ali Tafraoute') linking Oum Jrane directly into the Draa Valley.",
        "field_notes": "Max-Sand & Hybrid Day 4 morning link (~140 km piste including approach). Reaches Tagounite for fuel & cold drinks right before dropping down N9 to M'Hamid.",
        "route": {"offroad": True, "waypoints": [(30.5000, -5.0833), (29.9804, -5.5801)]},
    },
    {
        "id": "S-OUMJRANE-ZAGORA",
        "code": "S-OUMJRANE-ZAGORA",
        "mo_ref": "Sahara Escape • Oum Jrane – Tizi n'Tafilalet – Zagora",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Eastern Erg & Dakar Corridor",
        "name": "Oum Jrane to Zagora (Fast Draa Tarmac Bailout)",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 42.0,
        "fuel_gap_km": 165,
        "off_ramps": ["S-ZAGORA-FG-TARMAC"],
        "re_entries": ["S-CHIGAGA-N"],
        "summary": "Western escape route out of the Oum Jrane desert camp into Zagora's full hotels, fuel stations, and 4x4 workshops.",
        "field_notes": "Use if a vehicle breaks an axle/CV/leaf spring near Oum Jrane or if weather forecasts storm over Piste Ktawa — straight into Zagora's famous Paris-Dakar repair garages.",
        "route": {"offroad": True, "waypoints": [(30.5000, -5.0833), (30.4300, -5.4800), (30.3324, -5.8383)]},
    },

    # ================= ZONE 4: DRAA VALLEY, ERG CHIGAGA & LAKE IRIKI =================
    {
        "id": "S-CHIGAGA-N",
        "code": "S-CHIGAGA-N",
        "mo_ref": "Sahara • M'Hamid – Oum Lâalag – Erg Chigaga (MO4 S1/MS1)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "M'Hamid to Erg Chigaga via Oum Lâalag (Northern Track)",
        "role": "primary_piste",
        "surface_tags": ["sand"],
        "hazards": ["time"],
        "piste_speed": 22.0,
        "fuel_gap_km": 155,
        "off_ramps": ["S-CHIGAGA-S", "S-ZAGORA-FG-TARMAC"],
        "re_entries": ["S-IRIKI-PAN"],
        "summary": "Most popular northern Erg Chigaga approach passing the Sacred Oasis palm grove at Oum Lâalag into towering star dunes.",
        "field_notes": "Active Baseline/Max-Sand/Hybrid piste! Fill EVERY tank to brim in M'Hamid (~155 km combined Chigaga + Lake Iriki before Foum Zguid fuel). Air down to 14–16 psi exiting M'Hamid.",
        "route": {"offroad": True, "waypoints": [(29.8256, -5.7230), (29.8827, -6.1186), (29.8414, -6.2930)]},
    },
    {
        "id": "S-CHIGAGA-S",
        "code": "S-CHIGAGA-S",
        "mo_ref": "Sahara • M'Hamid – Draa South Bank – Erg Chigaga (MO4 S2 Alt)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "M'Hamid to Erg Chigaga via Southern Dune Edge",
        "role": "bonus_loop",
        "surface_tags": ["sand"],
        "hazards": ["time"],
        "piste_speed": 20.0,
        "fuel_gap_km": 175,
        "off_ramps": ["S-CHIGAGA-N"],
        "re_entries": ["S-IRIKI-PAN"],
        "summary": "Slower, deeper-sand southern variant closer to the Algerian frontier foothills along Oued Draa's dry bed.",
        "field_notes": "Adds softer windblown sand bowls than the busy Oum Lâalag tourist track. Only pick if early in the afternoon with self-recovery gear and full fuel.",
        "route": {"offroad": True, "waypoints": [(29.8256, -5.7230), (29.7400, -5.9500), (29.7700, -6.1800), (29.8414, -6.2930)]},
    },
    {
        "id": "S-IRIKI-PAN",
        "code": "S-IRIKI-PAN",
        "mo_ref": "Sahara • Erg Chigaga – Lake Iriki Dry Pan – Foum Zguid (MO4 S1)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "Erg Chigaga across Lake Iriki Dry Pan to Foum Zguid",
        "role": "primary_piste",
        "surface_tags": ["chott", "sand", "rock"],
        "hazards": ["flood"],
        "piste_speed": 28.0,
        "fuel_gap_km": 85,
        "off_ramps": ["S-IRIKI-NORTH-RIM", "S-ZAGORA-FG-TARMAC"],
        "re_entries": ["S-TISSINT-ASSA"],
        "summary": "Flat ancient clay pan of Lake Iriki followed by stony hamada north up into Foum Zguid tarmac & fuel.",
        "field_notes": "RAIN TRAP WARNING: Check locally in M'Hamid/Chigaga after any Atlas or Draa rain — wet Lake Iriki clay turns into axle-deep soup! In dry Jan conditions it's fast and dramatic.",
        "route": {"offroad": True, "waypoints": [(29.8414, -6.2930), (29.8127, -6.5047), (30.0764, -6.8778)]},
    },
    {
        "id": "S-IRIKI-NORTH-RIM",
        "code": "S-IRIKI-NORTH-RIM",
        "mo_ref": "Sahara • Jebel Bani Northern Rim Flood Bypass (M'Hamid – Foum Zguid)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "M'Hamid to Foum Zguid via Jebel Bani Northern Rim (Flood Bypass)",
        "role": "bailout",
        "surface_tags": ["rock", "sand"],
        "hazards": ["flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 135,
        "off_ramps": ["S-ZAGORA-FG-TARMAC"],
        "re_entries": ["S-TISSINT-ASSA"],
        "summary": "Higher stony piedmont track hugging Jebel Bani above Lake Iriki's northern shoreline to bypass boggy clay after rain.",
        "field_notes": "Stays off the lowest Lake Iriki salt-clay sink! Note: still involves desert oued crossings north of the pan — if torrential rains hit, take full tarmac S-ZAGORA-FG-TARMAC instead.",
        "route": {"offroad": True, "waypoints": [(29.8256, -5.7230), (29.8827, -6.1186), (29.9300, -6.4400), (30.0764, -6.8778)]},
    },
    {
        "id": "S-ZAGORA-FG-TARMAC",
        "code": "S-ZAGORA-FG-TARMAC",
        "mo_ref": "Tarmac Escape • N9 / R108 / R111 (Zagora – Agdz – Tazenakht – Foum Zguid)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "Zagora to Foum Zguid via Agdz & Tazenakht (All-Tarmac Bypass)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 62.0,
        "fuel_gap_km": 110,
        "off_ramps": ["S-TISSINT-ASSA"],
        "re_entries": ["S-TISSINT-ASSA"],
        "summary": "Guaranteed 100% paved bypass when Lake Iriki is flooded (replacing the nonexistent 'N12 direct' road from the original plan).",
        "field_notes": "Verified audit fix: NO direct tarmac joins Tagounite to Foum Zguid — you MUST loop north via Agdz (N9) and Tazenakht (R108/R111), ~226 km tarmac.",
        "route": {"offroad": False, "waypoints": [(30.3324, -5.8383), (30.6950, -6.4460), (30.5730, -7.2040), (30.0764, -6.8778)]},
    },
    {
        "id": "S-TISSINT-ASSA",
        "code": "S-TISSINT-ASSA",
        "mo_ref": "Tarmac Spine • N12 Southern Frontier Corridor (Foum Zguid – Tata – Assa)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki",
        "name": "Foum Zguid to Tissint, Tata, Akka & Assa (N12 Highway)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 68.0,
        "fuel_gap_km": 95,
        "off_ramps": ["F1-GUELMIM-ASSA", "F6-ASSA-SMARA"],
        "re_entries": ["F6-ASSA-SMARA", "DS-N1-SPINE"],
        "summary": "Fast, flat pre-Saharan highway past Tissint oasis waterfall, Tata, Akka, and Foum El Hisn to Assa (F6 staging).",
        "field_notes": "Shared backbone of all 3 variants. Fuel & food available in Foum Zguid, Tata, Akka, and Assa Petrom (west end).",
        "route": {"offroad": False, "waypoints": [(30.0764, -6.8778), (29.9032, -7.3179), (29.7428, -7.9725), (29.3919, -8.2568), (29.0170, -8.8900), (28.6174, -9.4506)]},
    },

    # ================= ZONE 5: FAR WEST & SAHARAN FRONTIER (MO4 F1-F7) =================
    {
        "id": "F6-ASSA-SMARA",
        "code": "F6 (ex-MW6)",
        "mo_ref": "MO4 F6 • Assa – Labouriat – Chott Mezwat – Smara (pp. 266 & 268)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Assa to Smara via Labouriat, KM249 Pinch & Chott Mezwat (MO4 F6)",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "sand", "oued", "chott"],
        "hazards": ["military", "flood"],
        "piste_speed": 35.0,
        "fuel_gap_km": 393,
        "off_ramps": ["F5-MSIED-TANTAN", "F7-TANTAN-SMARA", "F4-AKHFENIR-SMARA"],
        "re_entries": ["DS-N1-SPINE"],
        "summary": "Chris Scott's flagship Far West route (updated Nov 2023): 152 km tarmac past Labouriat + 124 km dirt/Chott Mezwat + 117 km N14 tarmac.",
        "field_notes": "KEY MO4 WARNINGS: (1) Don't miss KM39 SW turnoff (going S to Zag gets turned back); (2) At KM218 F7 Xrds go SOUTH — turning SE enters military lands!; (3) KM249 guelta/sand trap isn't solo-friendly; (4) Keep S & W across Chott Mezwat away from E berm; (5) Carry 50+ fiches.",
        "route": {
            "legs": [
                {"offroad": False, "allow_unpaved": True, "waypoints": [(28.6174, -9.4506), (28.3515, -9.3934), (28.1684, -9.8462), (27.8760, -10.2504)]},
                {"offroad": True, "waypoints": [(27.8760, -10.2504), (27.7673, -10.3833), (27.6166, -10.5216), (27.4837, -10.6481), (27.4035, -10.6626), (27.2844, -10.6495), (27.2768, -10.7263), (27.2259, -10.7728), (27.1719, -10.8666), (27.1750, -10.9067)]},
                {"offroad": False, "waypoints": [(27.1750, -10.9067), (26.9195, -11.7722), (26.7443, -11.6875)]},
            ]
        },
    },
    {
        "id": "F5-MSIED-TANTAN",
        "code": "F5",
        "mo_ref": "MO4 F5 • KM152 – Msied – Tan-Tan (Bailout / Padding Link)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "F6 KM152 Junction to Msied & Tan-Tan (N1 Escape)",
        "role": "bailout",
        "surface_tags": ["rock", "tarmac"],
        "hazards": ["military"],
        "piste_speed": 38.0,
        "fuel_gap_km": 152,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["F7-TANTAN-SMARA"],
        "summary": "Referenced on MO4 p. 266: western off-ramp leaving F6 at KM152 (Gnifida mesas) via Msied directly to Tan-Tan on the N1.",
        "field_notes": "If turned back near KM152/Oued Afra or pressed for daylight/fuel/mechanical margin, exit NW here to Tan-Tan (fuels + hotels + N1 coastal highway).",
        "route": {"offroad": True, "waypoints": [(27.8760, -10.2504), (28.0148, -10.8138), (28.4378, -11.1032)]},
    },
    {
        "id": "F7-TANTAN-SMARA",
        "code": "F7 (ex-MW7)",
        "mo_ref": "MO4 F7 • Tan-Tan – Msied Track – KM218 F6/F7 Crossroads",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Tan-Tan to KM218 F6 Crossroads (MO4 F7 Connector)",
        "role": "primary_piste",
        "surface_tags": ["rock", "sand"],
        "hazards": ["military"],
        "piste_speed": 34.0,
        "fuel_gap_km": 220,
        "off_ramps": ["F5-MSIED-TANTAN"],
        "re_entries": ["F6-ASSA-SMARA"],
        "summary": "Alternate western Far West piste cited on MO4 p. 266 ('partially overlapping F7 remains one of the best routes in the Far West').",
        "field_notes": "Joins F6 right at KM218 Crossroads (27.4837, -10.6481). Useful if you bailed west to Guelmim/Tan-Tan early and still want the dramatic Chott Mezwat southern sector into Smara.",
        "route": {"offroad": True, "waypoints": [(28.4378, -11.1032), (28.0148, -10.8138), (27.4837, -10.6481)]},
    },
    {
        "id": "F1-GUELMIM-ASSA",
        "code": "F1",
        "mo_ref": "MO4 F1 • Guelmim – Oued Draa – Assa Connector (MO4 p. 266)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Guelmim to Assa via Oued Draa Valley Track",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 42.0,
        "fuel_gap_km": 150,
        "off_ramps": ["F-PLAGE-BLANCHE", "DS-N1-SPINE"],
        "re_entries": ["F6-ASSA-SMARA", "S-TISSINT-ASSA"],
        "summary": "Referenced on MO4 p. 266 ('pass F1 coming in from the W'): Oued Draa / pre-Saharan link between Assa and Guelmim.",
        "field_notes": "Great fast link north of Oued Draa connecting Assa west to Guelmim & Plage Blanche (alternatively take fast paved N21).",
        "route": {"offroad": True, "waypoints": [(28.9870, -10.0574), (28.5600, -9.8500), (28.6174, -9.4506)]},
    },
    {
        "id": "F4-AKHFENIR-SMARA",
        "code": "F4",
        "mo_ref": "MO4 F4 • Akhfenir – KM368 Smara/N14 Junction (MO4 p. 268)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Akhfenir to N14/KM368 Smara Junction (MO4 F4)",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["military"],
        "piste_speed": 52.0,
        "fuel_gap_km": 160,
        "off_ramps": ["F-KHENIFISS", "DS-N1-SPINE"],
        "re_entries": ["F6-ASSA-SMARA"],
        "summary": "Cited on MO4 p. 268 at KM368 ('just below the WS line where F4 goes NW towards Akhfenir') linking Smara corridor to the Atlantic coast.",
        "field_notes": "Lets you connect Khenifiss/Akhfenir inland to Smara or abort south off the N14/Smara garrison directly to the Atlantic Voie Express without backtracking via Laâyoune.",
        "route": {"offroad": True, "waypoints": [(28.0667, -12.0333), (26.9195, -11.7722)]},
    },
    {
        "id": "F-PLAGE-BLANCHE",
        "code": "F-PLAGE-BLANCHE",
        "mo_ref": "Ocean / Far West • Guelmim – Aoreora – Plage Blanche – Tan-Tan",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Guelmim to Tan-Tan via Plage Blanche Atlantic Beach (40 km Sand)",
        "role": "bonus_loop",
        "surface_tags": ["sand", "tidal", "tarmac"],
        "hazards": ["tide", "time"],
        "piste_speed": 30.0,
        "fuel_gap_km": 195,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["F-KHENIFISS"],
        "summary": "Iconic wild 40 km Atlantic beach sprint backed by Sahara cliff dunes between Aoreora and Oued Draa mouth.",
        "field_notes": "STRICT LOW-TIDE REQUIREMENT: Check swell + tide charts before descending the Aoreora cliff dunes onto wet firm sand! High tide traps rigs against soft dry ledges. Wash saltwater undercarriage at Tan-Tan.",
        "route": {"offroad": True, "waypoints": [(28.9870, -10.0574), (29.0800, -10.3300), (28.9600, -10.6500), (28.7500, -10.8500), (28.4378, -11.1032)]},
    },
    {
        "id": "F-KHENIFISS",
        "code": "F-KHENIFISS",
        "mo_ref": "Ocean / Far West • Akhfennir – Lagune de Naïla – Tarfaya",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Far West & Frontier (MO4 F1-F7)",
        "name": "Akhfennir to Tarfaya via Khenifiss (Lagune de Naïla) Coastal Dunes",
        "role": "primary_piste",
        "surface_tags": ["sand", "tarmac"],
        "hazards": ["tide"],
        "piste_speed": 32.0,
        "fuel_gap_km": 110,
        "off_ramps": ["F4-AKHFENIR-SMARA"],
        "re_entries": ["DS-N1-SPINE"],
        "summary": "Max-Sand Day 6 ocean-meets-erg finale: Atlantic dunes towering above Khenifiss National Park's turquoise lagoon (no tidal beach trap needed).",
        "field_notes": "Safer alternative to Plage Blanche when tides don't line up — drive right along the N1 Voie Express then drop onto sandy dune rims framing Lagune de Naïla before finishing at Tarfaya.",
        "route": {"offroad": True, "waypoints": [(28.0667, -12.0333), (28.0287, -12.2396), (27.9390, -12.9248)]},
    },

    # ================= ZONE 6: DEEP SOUTH ATLANTIC & MAURITANIA STAGING =================
    {
        "id": "DS-DUNE-BLANCHE",
        "code": "DS-DUNE-BLANCHE",
        "mo_ref": "Deep South • Dakhla PK25 – Dune Blanche – Dakhla Servicing",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Deep South & Mauritania Staging",
        "name": "Dakhla PK25 to Dune Blanche & Town Servicing Loop",
        "role": "bonus_loop",
        "surface_tags": ["sand", "tidal", "tarmac"],
        "hazards": ["tide"],
        "piste_speed": 26.0,
        "fuel_gap_km": 60,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["DS-IMLILI"],
        "summary": "Active rest/servicing loop out to Dakhla Lagoon's gleaming white barkhan dune + Dakhla town workshops and Mauritania provisions.",
        "field_notes": "Time low tide when crossing the tidal sand flat below La Dune Blanche ('Piste bord lagune'). Last full-service city for welding, tires & supermarkets before Mauritania.",
        "route": {"offroad": True, "waypoints": [(23.9017, -15.7851), (23.8220, -15.7448), (23.7170, -15.9500), (23.9017, -15.7851)]},
    },
    {
        "id": "DS-IMLILI",
        "code": "DS-IMLILI",
        "mo_ref": "Deep South • Porto Rico Dunes & Sebkhet Imlili Salt Pools",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Deep South & Mauritania Staging",
        "name": "N1 (Tropic of Cancer) to Porto Rico & Sebkhet Imlili Sand Loop",
        "role": "bonus_loop",
        "surface_tags": ["sand", "chott"],
        "hazards": ["time"],
        "piste_speed": 25.0,
        "fuel_gap_km": 150,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["DS-N1-SPINE"],
        "summary": "77 km Day 9 desert finale off N1 to Porto Rico cliff dunes and Sebkhet Imlili's bizarre oasis-like salt pools populated by tiny trapped cichlids.",
        "field_notes": "Max-Sand & Hybrid Day 9 detour! Easy bailout back west to N1 highway at 23.1600, -16.0350 before pushing to Bir Gandouz / Hotel Barbas.",
        "route": {"offroad": True, "waypoints": [(23.4375, -15.9350), (23.4000, -15.9500), (23.2459, -15.9206), (23.1600, -16.0350)]},
    },
    {
        "id": "DS-N1-SPINE",
        "code": "DS-N1-SPINE",
        "mo_ref": "Tarmac Escape • N1 (TAH 1) Atlantic Coastal Express",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Deep South & Mauritania Staging",
        "name": "Tan-Tan to Tarfaya, Laâyoune, Boujdour, Dakhla & Bir Gandouz (N1)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 68.0,
        "fuel_gap_km": 180,
        "off_ramps": ["F-KHENIFISS", "DS-IMLILI"],
        "re_entries": [],
        "summary": "The 1,180 km fast paved Atlantic expressway — guaranteed all-weather catch-up spine into Dakhla PK25 & Bir Gandouz.",
        "field_notes": "Subsidized tax-free fuel starts past Tarfaya/Laâyoune. Carry 50+ printed French fiches for checkpoints and watch for windblown sand tongues on N1 tarmac south of Boujdour.",
        "route": {
            "legs": [
                {"offroad": False, "waypoints": [(28.4378, -11.1032), (27.9390, -12.9248), (27.1536, -13.2033), (26.1333, -14.4833)]},
                {"offroad": False, "waypoints": [(26.1333, -14.4833), (24.8912, -14.8210), (23.9017, -15.7851), (22.0547, -16.7474)]},
            ]
        },
    },
]


HUBS = [
    {"name": "Tanger Med Port", "lat": 35.8795, "lon": -5.5136, "kind": "camp", "note": "Ferry TVIP / Zero drones"},
    {"name": "Azrou (1,250m)", "lat": 33.4342, "lon": -5.2213, "kind": "camp", "note": "Day 1 stop north of Col du Zad"},
    {"name": "Col du Zad (2,178m)", "lat": 32.9998, "lon": -5.0746, "kind": "pass", "note": "Snow-monitored N13 pass"},
    {"name": "Midelt (1,508m)", "lat": 32.6852, "lon": -4.7451, "kind": "fuel", "note": "Fuel & Cirque de Jaffar gate"},
    {"name": "Errachidia", "lat": 31.9314, "lon": -4.4266, "kind": "fuel", "note": "Ziz exit hub"},
    {"name": "Todra Gorge (1,380m)", "lat": 31.5891, "lon": -5.5968, "kind": "camp", "note": "Snow-safe canyon"},
    {"name": "Tinghir", "lat": 31.5147, "lon": -5.5328, "kind": "fuel", "note": "Fuel & Saghro/R113 gate"},
    {"name": "Boumalne Dadès", "lat": 31.3728, "lon": -5.9840, "kind": "fuel", "note": "Dadès & Saghro north gate"},
    {"name": "Tinejdad", "lat": 31.5128, "lon": -5.0234, "kind": "camp", "note": "Max-Sand D2 staging"},
    {"name": "Erfoud", "lat": 31.4319, "lon": -4.2325, "kind": "fuel", "note": "Fuel & Tafilalet gate"},
    {"name": "Merzouga / Erg Chebbi", "lat": 31.0991, "lon": -4.0116, "kind": "fuel", "note": "Last town fuel before Taouz"},
    {"name": "Taouz", "lat": 30.9067, "lon": -3.9961, "kind": "frontier", "note": "Air down for Ouzina/Ramlia"},
    {"name": "Alnif", "lat": 31.1170, "lon": -5.1670, "kind": "fuel", "note": "R113 fuel & Fezzou escape"},
    {"name": "Tafraoute Sidi Ali", "lat": 30.6735, "lon": -4.6890, "kind": "camp", "note": "Auberges / Maïder gate"},
    {"name": "Oum Jrane", "lat": 30.5000, "lon": -5.0833, "kind": "camp", "note": "Maïder bivouac / Ktawa gate"},
    {"name": "Zagora", "lat": 30.3324, "lon": -5.8383, "kind": "fuel", "note": "Major 4x4 workshops & fuel"},
    {"name": "Tagounite", "lat": 29.9804, "lon": -5.5801, "kind": "fuel", "note": "Ktawa exit & fuel"},
    {"name": "M'Hamid", "lat": 29.8256, "lon": -5.7230, "kind": "fuel", "note": "Fill tanks for 155km sand!"},
    {"name": "Erg Chigaga", "lat": 29.8414, "lon": -6.2930, "kind": "camp", "note": "Bivouac in dunes"},
    {"name": "Foum Zguid", "lat": 30.0764, "lon": -6.8778, "kind": "fuel", "note": "Air up / N12 fuel"},
    {"name": "Tata", "lat": 29.7428, "lon": -7.9725, "kind": "fuel", "note": "Full facilities / N12"},
    {"name": "Assa (Petrom W)", "lat": 28.6174, "lon": -9.4506, "kind": "fuel", "note": "MO4 F6 KM0 staging (fiches)"},
    {"name": "Chott Mezwat (KM258)", "lat": 27.2259, "lon": -10.7728, "kind": "camp", "note": "F6 desert camp (stay S & W)"},
    {"name": "Guelmim", "lat": 28.9870, "lon": -10.0574, "kind": "fuel", "note": "Plage Blanche & N1 hub"},
    {"name": "Tan-Tan", "lat": 28.4378, "lon": -11.1032, "kind": "fuel", "note": "N1 fuel / F5 & F7 gate"},
    {"name": "Akhfennir", "lat": 28.0667, "lon": -12.0333, "kind": "fuel", "note": "Khenifiss dunes & F4 gate"},
    {"name": "Tarfaya", "lat": 27.9390, "lon": -12.9248, "kind": "camp", "note": "Cape Juby Atlantic hub"},
    {"name": "Smara (KM390)", "lat": 26.7443, "lon": -11.6875, "kind": "frontier", "note": "3 fuels + Hotel Sahariano"},
    {"name": "Laâyoune", "lat": 27.1536, "lon": -13.2033, "kind": "fuel", "note": "Major WS city / subsidized fuel"},
    {"name": "Boujdour", "lat": 26.1333, "lon": -14.4833, "kind": "fuel", "note": "Coastal N1 refuel"},
    {"name": "Dakhla PK25", "lat": 23.9017, "lon": -15.7851, "kind": "camp", "note": "Lagoon camp & rest/prep"},
    {"name": "Bir Gandouz (Barbas)", "lat": 22.0547, "lon": -16.7474, "kind": "camp", "note": "Last subsidized fuel / briefing"},
]


PLAYBOOKS = [
    {
        "id": "pb-snow",
        "badge": "❄️ Snow / Ice",
        "title": "Atlas & Saghro Snow Lockout (>1,800m)",
        "trigger": "Storm shuts Jaffar, R704, or Tizi n'Tazazert above 1,800m",
        "steps": [
            "Stay north of Col du Zad in Azrou until midday tarmac clearing.",
            "Skip H-JAFFAR, H-R704, and A-SAGHRO-N/IKN completely.",
            "Use A-ALNIF-N12 (low-altitude R113/N12 tarmac) to bypass south via Alnif & Tazarine, or head to Erfoud/Taouz where dunes stay below 1,000m."
        ],
        "chain": ["H-DADES-SPUR", "A-ALNIF-N12"],
        "avoid": ["H-JAFFAR", "H-R704", "A-SAGHRO-N"],
    },
    {
        "id": "pb-rheris",
        "badge": "🌧️ Flooded Rheris",
        "title": "Oued Rheris / Ramlia Mud Closure",
        "trigger": "Winter rain floods Oued Rheris or soft Maïder salt pans",
        "steps": [
            "From Erfoud/Taouz, abort sand traverse and take paved N12 west through Alnif & Tazarine (A-ALNIF-N12).",
            "Optionally rejoin Piste Ktawa (S-OUMJRANE-KTAWA) via A-TAZARINE-MHARECH if only Ramlia is wet.",
            "Bail north off Ramlia anytime via S-TAFRAOUTE-ALNIF to Fezzou -> Alnif."
        ],
        "chain": ["A-ALNIF-N12", "A-TAZARINE-MHARECH", "S-OUMJRANE-KTAWA"],
        "avoid": ["S-OUZINA-RAMLIA", "S-RAMLIA-MAIDER"],
    },
    {
        "id": "pb-iriki",
        "badge": "🌧️ Flooded Iriki",
        "title": "Lake Iriki Pan Mud Trap",
        "trigger": "Rain turns Lake Iriki clay bed into impassable mire",
        "steps": [
            "Before M'Hamid / Chigaga: confirm pan dryness in Tagounite & M'Hamid.",
            "If damp near lake edge only: run the rocky Jebel Bani northern rim (S-IRIKI-NORTH-RIM).",
            "If heavy storms hit Draa basin: take guaranteed 100% tarmac S-ZAGORA-FG-TARMAC (Zagora -> Agdz -> Tazenakht -> Foum Zguid)."
        ],
        "chain": ["S-IRIKI-NORTH-RIM", "S-ZAGORA-FG-TARMAC", "S-TISSINT-ASSA"],
        "avoid": ["S-IRIKI-PAN"],
    },
    {
        "id": "pb-military",
        "badge": "🚧 F6 Checkpoint",
        "title": "Assa–Smara F6 Military Turnback",
        "trigger": "Turned back at Assa, Labouriat, KM152, or KM218 checkpoints",
        "steps": [
            "Never argue or turn SE at KM218 — treat military orders as final.",
            "If turned back at Assa: take N21 or F1-GUELMIM-ASSA west to Guelmim -> Tan-Tan.",
            "If already at KM152: cut NW on MO4 F5 (F5-MSIED-TANTAN, 142 km) to Tan-Tan, then ride F-KHENIFISS & DS-N1-SPINE."
        ],
        "chain": ["F5-MSIED-TANTAN", "F-KHENIFISS", "DS-N1-SPINE"],
        "avoid": ["F6-ASSA-SMARA"],
    },
    {
        "id": "pb-tide",
        "badge": "🌊 High Tide",
        "title": "High Tide at Plage Blanche or Dune Blanche",
        "trigger": "Swell/high tide blocks Atlantic beach corridors",
        "steps": [
            "Never race an incoming tide on Plage Blanche — bypass inland via N1 to Tan-Tan.",
            "Swap coastal sand for F-KHENIFISS (high dune overlooks above Lagune de Naïla — tide-independent!).",
            "On Day 8/9 use N1 highway past Dakhla or inland DS-IMLILI rim away from lagoon tides."
        ],
        "chain": ["F-KHENIFISS", "DS-N1-SPINE"],
        "avoid": ["F-PLAGE-BLANCHE", "DS-DUNE-BLANCHE"],
    },
    {
        "id": "pb-speed",
        "badge": "⏱️ Behind Clock",
        "title": "Behind Schedule / Mechanical Recovery",
        "trigger": "Lost a day to repairs, punctures, or customs delay",
        "steps": [
            "From Oum Jrane: bail NW via S-OUMJRANE-ZAGORA (167 km) into Zagora mechanics.",
            "From Assa/Tan-Tan: abandon desert pistes completely and blitz DS-N1-SPINE (fast Voie Express / N1).",
            "From Smara: use F4-AKHFENIR-SMARA NW to coast or N14 straight west to Laâyoune."
        ],
        "chain": ["S-OUMJRANE-ZAGORA", "S-ZAGORA-FG-TARMAC", "S-TISSINT-ASSA", "DS-N1-SPINE"],
        "avoid": ["S-OUZINA-RAMLIA", "F6-ASSA-SMARA", "S-IRIKI-PAN"],
    },
]


def fetch_country_outlines():
    """Fetch ultra-compact MAR & ESH coastline/border polygons from Natural Earth GeoJSON."""
    outlines = []
    urls = [
        ("Morocco", "https://raw.githubusercontent.com/johan/world.geo.json/master/countries/MAR.geo.json"),
        ("Western Sahara", "https://raw.githubusercontent.com/johan/world.geo.json/master/countries/ESH.geo.json"),
    ]
    for label, url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Morocco2027Atlas/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                gj = json.loads(resp.read().decode("utf-8"))
            for feat in gj.get("features", []):
                geom = feat.get("geometry", {})
                gtype = geom.get("type")
                rings = geom.get("coordinates", [])
                if gtype == "Polygon":
                    polys = [rings]
                elif gtype == "MultiPolygon":
                    polys = rings
                else:
                    polys = []
                for poly in polys:
                    for ring in poly:
                        # Convert [lon, lat] -> [lat, lon] rounded to 3 decimals
                        outlines.append({"name": label, "coords": [[round(pt[1], 3), round(pt[0], 3)] for pt in ring]})
            print(f"Loaded outline for {label}")
        except Exception as e:
            print(f"Warn: failed outline {label}: {e}")
    return outlines


def simplify_2d(coords_ele, eps=0.005):
    pts = [(round(c[0], 4), round(c[1], 4)) for c in coords_ele]
    s = rdp_simplify(pts, epsilon_deg=eps)
    return [[p[0], p[1]] for p in s]


def build_tarmac_spines(hybrid_data, baseline_data):
    """Extract major paved Moroccan N/A-road lines from existing JSONs for offline basemap."""
    spines = []
    # Hybrid Day 1: Tanger Med -> Azrou
    spines.append({"name": "A5/A2/N13 North", "coords": simplify_2d(hybrid_data[1]["primary"]["coords_ele"], 0.008)})
    # Hybrid Day 2: Azrou -> Midelt -> Errachidia -> Todra -> Tinejdad
    spines.append({"name": "N13/N10 Atlas-Ziz", "coords": simplify_2d(hybrid_data[2]["primary"]["coords_ele"], 0.008)})
    # Max-sand / Hybrid D6 backup or Assa -> Guelmim -> Tan-Tan -> Tarfaya
    spines.append({"name": "N21/N1 Assa-Tarfaya", "coords": simplify_2d(baseline_data[6]["backup"]["coords_ele"], 0.008)})
    return spines


def build_variant_overlays(baseline_data, maxsand_data, hybrid_data):
    """Build lightweight 2D track arrays for toggling our 3 expedition plans underneath the Atlas."""
    overlays = {}
    for key, src in [("baseline", baseline_data), ("maxsand", maxsand_data), ("hybrid", hybrid_data)]:
        days_list = []
        for day in sorted(src):
            st = src[day]
            days_list.append({
                "day": day,
                "name": st["name"],
                "coords": simplify_2d(st["primary"]["coords_ele"], 0.004),
            })
        overlays[key] = days_list
    return overlays


def main():
    baseline_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes.json").read_text(encoding="utf-8"))}
    maxsand_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes_max_sand.json").read_text(encoding="utf-8"))}
    hybrid_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes_hybrid_v3.json").read_text(encoding="utf-8"))}

    routes_out = []
    for idx, spec in enumerate(ROUTES_SPEC, 1):
        print(f"[{idx:02d}/{len(ROUTES_SPEC)}] Fetching {spec['id']}...", flush=True)
        r = route_entry(spec["route"])
        brk = r["breakdown"]
        # Reclassify false rough R702 tag on E-ERG-CHEBBI? Keep raw Valhalla + clean speed model
        unpaved_km = round(brk["unpaved_track_km"], 1)
        paved_km = round(r["total_km"] - unpaved_km, 1)
        reg_spd = 52.0
        p_spd = spec["piste_speed"]
        est_hr = round(
            brk["motorway_km"] / 95.0
            + brk["national_km"] / 68.0
            + brk["regional_local_km"] / reg_spd
            + brk["unpaved_track_km"] / p_spd,
            1,
        )
        # Keep coordinate payload crisp for fast single-file offline HTML
        coords = r["coords_ele"]
        if len(coords) > 220:
            # Re-run light 2D+ele subsample keeping first & last
            step = len(coords) / 180.0
            idxs = [min(len(coords) - 1, int(round(i * step))) for i in range(180)]
            if idxs[-1] != len(coords) - 1:
                idxs.append(len(coords) - 1)
            seen_i = []
            for k in idxs:
                if not seen_i or k > seen_i[-1]:
                    seen_i.append(k)
            coords = [coords[k] for k in seen_i]

        routes_out.append({
            "id": spec["id"],
            "code": spec["code"],
            "mo_ref": spec["mo_ref"],
            "mo_badge": spec["mo_badge"],
            "zone": spec["zone"],
            "name": spec["name"],
            "role": spec["role"],
            "surface_tags": spec["surface_tags"],
            "hazards": spec["hazards"],
            "fuel_gap_km": spec["fuel_gap_km"],
            "est_hr": est_hr,
            "piste_speed": p_spd,
            "off_ramps": spec["off_ramps"],
            "re_entries": spec["re_entries"],
            "summary": spec["summary"],
            "field_notes": spec["field_notes"],
            "total_km": r["total_km"],
            "unpaved_km": unpaved_km,
            "paved_km": max(0.0, paved_km),
            "min_ele_m": r["min_ele_m"],
            "max_ele_m": r["max_ele_m"],
            "ascent_m": r["ascent_m"],
            "descent_m": r["descent_m"],
            "key_roads": r["key_roads"][:8],
            "raw_osm_pts": r["raw_point_count"],
            "coords_ele": coords,
        })
        print(
            f"    OK: {r['total_km']} km ({unpaved_km} unpaved) | {est_hr}h | ele {r['min_ele_m']}..{r['max_ele_m']}m | pts={len(coords)}",
            flush=True,
        )
        time.sleep(0.2)

    atlas_payload = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "route_count": len(routes_out),
        "routes": routes_out,
        "hubs": HUBS,
        "playbooks": PLAYBOOKS,
        "basemap": {
            "outlines": fetch_country_outlines(),
            "spines": build_tarmac_spines(hybrid_data, baseline_data),
        },
        "overlays": build_variant_overlays(baseline_data, maxsand_data, hybrid_data),
    }

    ATLAS_JSON.write_text(json.dumps(atlas_payload, separators=(",", ":")), encoding="utf-8")
    print(f"\nDONE! Wrote {ATLAS_JSON} ({ATLAS_JSON.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
