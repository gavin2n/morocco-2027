#!/usr/bin/env python3
"""
Fetch OSM-correlated geometries and SRTM elevation profiles for the 30-route
Chris Scott Morocco Overland OSM Piste Atlas & Offline Contingency Planner.
Also builds lightweight offline vector basemap layers, hubs, and 3-variant
expedition overlays for 100% offline usage.
"""

import json
import math
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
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
        "zone": "Zone 8: Deep South & Mauritania Staging",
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

    # ================= ZONE 0: MIDDLE ATLAS & ORIENTAL / REKKAM =================
    {
        "id": "M-CEDAR-AZROU",
        "code": "M-CEDAR",
        "mo_ref": "Middle Atlas • Azrou Cedar Forests – Ouiouane – Oum Er-Rbia",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Azrou to Aïn Leuh, Lac Ouiouane & Sources Oum Er-Rbia",
        "role": "primary_piste",
        "surface_tags": ["rock", "mud"],
        "hazards": ["snow", "flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 95,
        "off_ramps": [],
        "re_entries": ["H-JAFFAR"],
        "summary": "Forested Middle Atlas volcanic plateaus (~1,600–2,050m) past Barbary macaque cedar groves, crater lakes, and limestone karst.",
        "field_notes": "Wet clay and deep winter snowdrifts above 1,800m in January — stick to plowed N13/N8 if winter fronts sit over Azrou.",
        "route": {"offroad": True, "waypoints": [(33.4342, -5.2213), (33.2890, -5.3830), (33.1330, -5.3440), (33.0460, -5.2350), (33.0530, -5.4080)]},
    },
    {
        "id": "M-BOU-IBLANE",
        "code": "M-IBLANE",
        "mo_ref": "Middle Atlas • Taza – Bou Iblane – Missour Traverse",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Taza to Bou Iblane Massif & Missour (Moulouya Valley)",
        "role": "primary_piste",
        "surface_tags": ["rock", "mud"],
        "hazards": ["snow"],
        "piste_speed": 28.0,
        "fuel_gap_km": 160,
        "off_ramps": ["E-REKKAM-NORTH"],
        "re_entries": ["E-REKKAM-NORTH"],
        "summary": "Remote northern Middle Atlas crossing over Jebel Bou Iblane (~2,200m+ passes) dropping south into arid Missour.",
        "field_notes": "Heavy snow risk Dec–Mar on northern flanks of Jebel Bou Iblane; paved N15/R507 bypasses west if closed.",
        "route": {"offroad": True, "waypoints": [(34.2130, -4.0100), (34.0840, -4.1780), (33.6600, -4.1000), (33.0490, -3.9890)]},
    },
    {
        "id": "E-REKKAM-NORTH",
        "code": "E-REKKAM",
        "mo_ref": "Eastern High Plateaus • Plateau du Rekkam (MO4 E-series)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Missour to Matarka, Tendrara & Bouarfa (Plateau du Rekkam)",
        "role": "primary_piste",
        "surface_tags": ["rock", "sand"],
        "hazards": ["time"],
        "piste_speed": 40.0,
        "fuel_gap_km": 210,
        "off_ramps": ["E-FIGUIG-BOUARFA"],
        "re_entries": ["E-ANOUAL-BOUDNIB"],
        "summary": "Vast empty 1,200m stony alfa-grass steppe spanning the Plateau du Rekkam to the eastern garrison crossroads of Bouarfa.",
        "field_notes": "Big-horizon isolation with long 200+ km fuel stretches; carry full spares. Watch sudden chott mud near Tendrara after rain.",
        "route": {"offroad": True, "waypoints": [(33.0490, -3.9890), (33.3680, -2.7280), (33.0480, -2.0020), (32.5330, -1.9640)]},
    },
    {
        "id": "E-FIGUIG-BOUARFA",
        "code": "E-FIGUIG",
        "mo_ref": "Eastern Sahara • Bouarfa – Figuig Oasis – Beni Tadjit",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Bouarfa to Figuig Border Oasis & Beni Tadjit",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["military"],
        "piste_speed": 42.0,
        "fuel_gap_km": 170,
        "off_ramps": ["E-ANOUAL-BOUDNIB"],
        "re_entries": ["E-ANOUAL-BOUDNIB"],
        "summary": "Eastern borderloop visiting Figuig's seven ancient ksar palm oases against the Algerian frontier before cutting west to Beni Tadjit.",
        "field_notes": "Keep passport & fiches handy near Algerian border posts east of Bouarfa/Figuig.",
        "route": {"offroad": True, "waypoints": [(32.5330, -1.9640), (32.2700, -2.3500), (32.1090, -1.2290), (32.3370, -3.4280)]},
    },
    {
        "id": "E-ANOUAL-BOUDNIB",
        "code": "E-ANOUAL",
        "mo_ref": "Eastern High Atlas • Anoual – Talsint – Boudnib",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Anoual to Talsint, Bouanane & Boudnib",
        "role": "primary_piste",
        "surface_tags": ["rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 36.0,
        "fuel_gap_km": 140,
        "off_ramps": ["E-BOUDNIB-MERZOUGA"],
        "re_entries": ["Z-ZIZ-MESKI"],
        "summary": "Red-rock desert canyons and pre-Saharan passes dropping from the High Atlas eastern tail into Boudnib oasis.",
        "field_notes": "Follows TMT Stages F–H corridor; check Col Belkacem stony descent conditions near Boudnib.",
        "route": {"offroad": True, "waypoints": [(32.6770, -3.0950), (32.5340, -3.4490), (32.0380, -3.0540), (31.9460, -3.6060)]},
    },
    {
        "id": "E-BOUDNIB-MERZOUGA",
        "code": "E-BOUDNIB",
        "mo_ref": "Sahara East • Boudnib – Oued Guir – Merzouga (Erg Chebbi)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 0: Middle Atlas & East / Rekkam",
        "name": "Boudnib to Oued Guir & Merzouga (Eastern Erg Entry)",
        "role": "primary_piste",
        "surface_tags": ["sand", "oued"],
        "hazards": ["flood", "time"],
        "piste_speed": 30.0,
        "fuel_gap_km": 150,
        "off_ramps": ["Z-ZIZ-MESKI"],
        "re_entries": ["E-ERG-CHEBBI"],
        "summary": "Direct southbound Sahara piste from Boudnib past Sahara Cafe sand patches and Oued Ziz/Guir flats straight into Erg Chebbi.",
        "field_notes": "Replaces paved N13 down the Ziz if arriving from eastern Morocco / Nador.",
        "route": {"offroad": True, "waypoints": [(31.9460, -3.6060), (31.5900, -3.7700), (31.0991, -4.0116)]},
    },

    # ================= ZONE 1: HIGH ATLAS & GORGES EXPANDED =================
    {
        "id": "H-TEST-TAROUDANT",
        "code": "H-TEST",
        "mo_ref": "High Atlas West • Asni – Ijoukak – Tizi n'Test – Taroudant",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Asni to Ijoukak & Tizi n'Test (2,100m) to Taroudant",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow", "flood"],
        "piste_speed": 36.0,
        "fuel_gap_km": 110,
        "off_ramps": ["W-TAROUDANT-IGHERM-TATA"],
        "re_entries": ["J-SIROUA-ASKAUN"],
        "summary": "Famous western trans-Atlas pass (R203, 2,100m) dropping steeply into the Souss Valley after Tin Mal Mosque.",
        "field_notes": "Affected by 2023 earthquake repairs & occasional winter snow/mudslides — check R203 status in Marrakech/Asni before committing.",
        "route": {"offroad": True, "waypoints": [(31.2490, -7.9820), (30.9960, -8.1610), (30.8690, -8.3810), (30.4700, -8.8770)]},
    },
    {
        "id": "H-TELOUET-OUNILA",
        "code": "H-TELOUET",
        "mo_ref": "High Atlas • Tichka – Telouet Kasbah – Anmiter – Aït Benhaddou (H2)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Tizi n'Tichka to Telouet, Ounila Valley & Aït Benhaddou",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow", "flood"],
        "piste_speed": 38.0,
        "fuel_gap_km": 85,
        "off_ramps": ["H-FINT-TAZENAKHT"],
        "re_entries": ["H-BOUGUEMEZ-SKOURA"],
        "summary": "Spectacular former salt-caravan valley (P1506) bypassing the main N9 Tichka south ramp past El Glaoui's Telouet kasbah.",
        "field_notes": "Now paved for much of Ounila canyon, though upper mountain spurs (MO4 H2 Anmiter) stay rough & snowy above 2,000m in winter.",
        "route": {"offroad": True, "waypoints": [(31.2860, -7.3810), (31.2890, -7.2370), (31.2170, -7.1770), (31.0470, -7.1300)]},
    },
    {
        "id": "H-BOUGUEMEZ-SKOURA",
        "code": "H-AÏT-IMI",
        "mo_ref": "High Atlas • Aït Bouguemez – Tizi n'Aït Imi (2,910m) – Skoura (H4)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Aït Bouguemez to Megdaz & Skoura via Tizi n'Aït Imi",
        "role": "primary_piste",
        "surface_tags": ["rock"],
        "hazards": ["snow", "flood"],
        "piste_speed": 24.0,
        "fuel_gap_km": 120,
        "off_ramps": ["H-TESSAOUT-MGOUNA"],
        "re_entries": ["J-SAGHRO-WEST"],
        "summary": "High-mountain classic climbing out of the Happy Valley over 2,910m Tizi n'Aït Imi into the remote mudbrick fortress village of Megdaz.",
        "field_notes": "WINTER CLOSURE: Regularly snowed in Dec–Apr above 2,400m. Dry summer/autumn jewel for high-clearance 4x4s.",
        "route": {"offroad": True, "waypoints": [(31.6380, -6.4730), (31.5250, -6.4670), (31.4250, -6.5030), (31.0610, -6.5550)]},
    },
    {
        "id": "H-CATHEDRAL-AHANSAL",
        "code": "H-AHANSAL",
        "mo_ref": "High Atlas • Imilchil – Zaouia Ahansal – Cathédrale Imsfrane (H6/H7)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Imilchil to Zaouia Ahansal, Cathédrale Imsfrane & Bin el Ouidane",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow", "flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 135,
        "off_ramps": ["H-IMILCHIL-AGOUDAL"],
        "re_entries": ["H-R704"],
        "summary": "Towering 1,872m sandstone massif (Cathédrale Imsfrane) and remote Ahansal river gorges linking Central Atlas to Beni Mellal lakes.",
        "field_notes": "Crosses passes over 2,400m east of Zaouia Ahansal — check January snow status before leaving Imilchil.",
        "route": {"offroad": True, "waypoints": [(32.1560, -5.6350), (31.8390, -6.1030), (31.9940, -6.1440), (32.0250, -6.2150), (32.1060, -6.4630)]},
    },
    {
        "id": "H-TESSAOUT-MGOUNA",
        "code": "H-TESSAOUT",
        "mo_ref": "High Atlas • Demnate – Tizi n'Fedrhate – Tessaout – Kelâat M'Gouna",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Demnate across Central High Atlas & Tessaout Valley to Kelâat M'Gouna",
        "role": "primary_piste",
        "surface_tags": ["rock", "tarmac"],
        "hazards": ["snow", "flood"],
        "piste_speed": 28.0,
        "fuel_gap_km": 130,
        "off_ramps": ["H-BOUGUEMEZ-SKOURA"],
        "re_entries": ["J-BOUTHARAR-AMESKAR"],
        "summary": "Wild trans-Atlas gorge axis from Demnate's Imi n'Ifri natural bridge through red-walled Tessaout terraced valleys to the Valley of Roses.",
        "field_notes": "Heavy snow above 2,200m on Tizi n'Fedrhate / Oulaoun in January.",
        "route": {"offroad": True, "waypoints": [(31.7340, -7.0050), (31.4870, -6.6300), (31.4250, -6.5030), (31.2460, -6.1330)]},
    },
    {
        "id": "H-IMILCHIL-AGOUDAL",
        "code": "H-TISLIT",
        "mo_ref": "High Atlas • Imilchil – Lac Tislit – Agoudal (H8/H9 Connector)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Imilchil to Lac Tislit & Agoudal (Plateau des Lacs)",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["snow"],
        "piste_speed": 42.0,
        "fuel_gap_km": 60,
        "off_ramps": ["H-R704"],
        "re_entries": ["H-JAFFAR"],
        "summary": "Short high-plateau connector linking Cirque de Jaffar & Ahansal hubs with Agoudal (head of R704 Todra/Dadès).",
        "field_notes": "Above 2,200m throughout; crisp tarmac across Plateau des Lacs unless snowplows haven't cleared Agoudal.",
        "route": {"offroad": True, "waypoints": [(32.1560, -5.6350), (32.1950, -5.6390), (32.0080, -5.4950)]},
    },
    {
        "id": "H-FINT-TAZENAKHT",
        "code": "H-FINT",
        "mo_ref": "Pre-Sahara • Ouarzazate – Oasis de Fint – Tazenakht",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 1: High Atlas & Gorges (H1–H10)",
        "name": "Ouarzazate to Oasis de Fint & Tazenakht (Anti-Atlas North Gate)",
        "role": "bailout",
        "surface_tags": ["rock", "tarmac"],
        "hazards": [],
        "piste_speed": 42.0,
        "fuel_gap_km": 95,
        "off_ramps": ["S-ZAGORA-FG-TARMAC"],
        "re_entries": ["A-AGDZ-BLEIDA-A11", "J-SIROUA-ASKAUN"],
        "summary": "Low-altitude volcanic valley track past lush film-famous Oasis de Fint linking Ouarzazate toward Tazenakht & Foum Zguid.",
        "field_notes": "Below 1,500m and usable year-round as a mild sandy/stony connector around the N10/R108.",
        "route": {"offroad": True, "waypoints": [(30.9189, -6.8934), (30.8220, -6.9240), (30.5730, -7.2040)]},
    },

    # ================= ZONE 2: JEBEL SAGHRO & SIROUA EXPANDED =================
    {
        "id": "J-BOUTHARAR-AMESKAR",
        "code": "J-BOUTHARAR",
        "mo_ref": "Saghro / Mgoun • Kelâat M'Gouna – Bou Tharar – Dadès (H2/J-series)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Siroua (J1–J8)",
        "name": "Kelâat M'Gouna to Bou Tharar, Alemdoun & Dadès Gorge",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["flood"],
        "piste_speed": 36.0,
        "fuel_gap_km": 70,
        "off_ramps": ["H-DADES-SPUR"],
        "re_entries": ["A-SAGHRO-N"],
        "summary": "Red canyon kasbahs and almond-blossom loop north of N10 tying Valley of Roses directly into Dadès Gorge.",
        "field_notes": "Mostly sealed now except upper Alemdoun–Ameskar rock spurs (~1,700–1,900m); watch oued washouts.",
        "route": {"offroad": True, "waypoints": [(31.2460, -6.1330), (31.3840, -6.2350), (31.4640, -6.1210), (31.4710, -6.0040), (31.3728, -5.9840)]},
    },
    {
        "id": "J-SIROUA-ASKAUN",
        "code": "J-SIROUA",
        "mo_ref": "Jebel Siroua • Taliouine – Askaoun – Tazenakht (MO4 J8)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Siroua (J1–J8)",
        "name": "Taliouine to Askaoun & Tazenakht (Volcanic Jebel Siroua)",
        "role": "primary_piste",
        "surface_tags": ["rock", "tarmac"],
        "hazards": ["snow"],
        "piste_speed": 32.0,
        "fuel_gap_km": 115,
        "off_ramps": ["H-FINT-TAZENAKHT"],
        "re_entries": ["S-ZAGORA-FG-TARMAC"],
        "summary": "Saffron-growing volcanic massif between High Atlas and Anti-Atlas with towering basalt dikes and 2,300m passes.",
        "field_notes": "Cold & snow-dusted above 2,000m in winter; main R106/N10 south skirts below snowline between Taliouine and Tazenakht.",
        "route": {"offroad": True, "waypoints": [(30.5310, -7.9240), (30.7290, -7.7680), (30.6920, -7.5500), (30.5730, -7.2040)]},
    },
    {
        "id": "J-SAGHRO-WEST",
        "code": "J-SAGHRO-W",
        "mo_ref": "Jebel Saghro • Skoura – Toundoute – Tizi n'Tazazert – N'Kob (J4/J6)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Siroua (J1–J8)",
        "name": "Skoura to N'Kob via Western Saghro & Tazazert",
        "role": "primary_piste",
        "surface_tags": ["rock"],
        "hazards": ["snow"],
        "piste_speed": 26.0,
        "fuel_gap_km": 140,
        "off_ramps": ["A-SAGHRO-N"],
        "re_entries": ["A-AGDZ-ZAGORA-EAST"],
        "summary": "Wild western approach across Saghro basalt plains from Skoura palmery over 2,283m Tazazert down to N'Kob.",
        "field_notes": "Rough stony shelves; check snow above 2,000m in January or bail via N9 through Agdz.",
        "route": {"offroad": True, "waypoints": [(31.0610, -6.5550), (31.2580, -6.5310), (31.1480, -5.7750), (30.8690, -5.8640)]},
    },
    {
        "id": "J-NKOB-TAZZARINE",
        "code": "J-NKOB-TZ",
        "mo_ref": "Saghro South • N'Kob – Tazzarine – Taghbalt",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 2: Jebel Saghro & Siroua (J1–J8)",
        "name": "N'Kob to Tazzarine & Taghbalt (Southern Saghro Foothills)",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 48.0,
        "fuel_gap_km": 95,
        "off_ramps": ["A-ALNIF-N12"],
        "re_entries": ["A-TAZARINE-MHARECH"],
        "summary": "Snow-free pre-Saharan corridor linking Jebel Saghro south exits cleanly to Mharech & Maïder.",
        "field_notes": "Clean fast link (~700–1,000m elevation) connecting N'Kob kasbahs straight into A-TAZARINE-MHARECH.",
        "route": {"offroad": True, "waypoints": [(30.8690, -5.8640), (30.7722, -5.5458), (30.6000, -5.2500)]},
    },

    # ================= ZONE 3: ZIZ, KEM KEM & EASTERN ERG EXPANDED =================
    {
        "id": "Z-KEM-KEM",
        "code": "Z-KEMKEM",
        "mo_ref": "Tafilalet South • Taouz – Kem Kem Plateau – Tafraoute Sidi Ali",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Ziz, Erg Chebbi & Dakar (Z1–Z10)",
        "name": "Taouz across Kem Kem Escarpment to Tafraoute Sidi Ali",
        "role": "bonus_loop",
        "surface_tags": ["rock", "sand"],
        "hazards": ["military", "time"],
        "piste_speed": 26.0,
        "fuel_gap_km": 120,
        "off_ramps": ["S-OUZINA-RAMLIA"],
        "re_entries": ["S-RAMLIA-MAIDER"],
        "summary": "Southern border-hugging dinosaur-bed flat plateau loop south of Ouzina/Ramlia avoiding the worst of Oued Rheris mud.",
        "field_notes": "Remote border-zone track — don't stray SE of the plateau track near the Algerian frontier berm.",
        "route": {"offroad": True, "waypoints": [(30.9067, -3.9961), (30.6500, -4.1500), (30.5600, -4.5000), (30.6735, -4.6890)]},
    },
    {
        "id": "Z-ZIZ-MESKI",
        "code": "Z-ZIZ",
        "mo_ref": "Ziz Corridor • Rich – Tunnel du Légionnaire – Errachidia – Erfoud",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Ziz, Erg Chebbi & Dakar (Z1–Z10)",
        "name": "Rich to Errachidia, Blue Source of Meski & Erfoud (Ziz Valley)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 65.0,
        "fuel_gap_km": 70,
        "off_ramps": ["H-AMELLAGO", "E-BOUDNIB-MERZOUGA"],
        "re_entries": ["E-ERG-CHEBBI"],
        "summary": "All-weather paved N13 Ziz Gorge transit connecting the Middle Atlas south to R702/Erfoud dunes.",
        "field_notes": "Reliable year-round transit; stops at Ziz Gorge overlooks & Source Bleue de Meski.",
        "route": {"offroad": False, "waypoints": [(32.2660, -4.4960), (32.1721, -4.3685), (31.9314, -4.4266), (31.8550, -4.2810), (31.4319, -4.2325)]},
    },
    {
        "id": "Z-OUGNAT-ALNIF",
        "code": "Z-OUGNAT",
        "mo_ref": "Tafilalet • Tinejdad – Jebel Ougnat – Alnif",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 3: Ziz, Erg Chebbi & Dakar (Z1–Z10)",
        "name": "Tinejdad across Jebel Ougnat Copper Trails to Alnif",
        "role": "bailout",
        "surface_tags": ["rock", "tarmac"],
        "hazards": [],
        "piste_speed": 36.0,
        "fuel_gap_km": 85,
        "off_ramps": ["A-ALNIF-N12"],
        "re_entries": ["S-TAFRAOUTE-ALNIF"],
        "summary": "Short rugged dark-slate pass link cutting straight south from Tinejdad/N10 to Alnif & Maïder approaches.",
        "field_notes": "Great shortcut between Day 2 Tinejdad and Alnif if skipping Erfoud/Ouzina.",
        "route": {"offroad": True, "waypoints": [(31.5128, -5.0234), (31.2900, -5.0800), (31.1170, -5.1670)]},
    },

    # ================= ZONE 4: DRAA, CHIGAGA & IRIKI EXPANDED =================
    {
        "id": "S-ZAGORA-LIHOUDI-MHAMID",
        "code": "S2-LIHOUDI",
        "mo_ref": "Draa • Zagora – Tamegroute – Erg Lihoudi – M'Hamid (MO4 S2)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa, Chigaga & Iriki (S1–S5)",
        "name": "Zagora to M'Hamid via Oued Draa East Bank & Erg Lihoudi Dunes",
        "role": "bonus_loop",
        "surface_tags": ["sand", "tarmac"],
        "hazards": ["time"],
        "piste_speed": 32.0,
        "fuel_gap_km": 95,
        "off_ramps": ["S-CHIGAGA-N"],
        "re_entries": ["S-CHIGAGA-S"],
        "summary": "Off-pavement Draa east-bank run parallel to N9 dropping past Tamegroute potteries into Erg Lihoudi's small camp dunes above M'Hamid.",
        "field_notes": "Good quick 30-min dune taste if Chigaga isn't in your schedule, or fun morning warm-up before M'Hamid fuel.",
        "route": {"offroad": True, "waypoints": [(30.3324, -5.8383), (30.2620, -5.6750), (29.8840, -5.7020), (29.8256, -5.7230)]},
    },
    {
        "id": "S-RAMLIA-MHARECH-ZAGORA",
        "code": "S-MHARECH",
        "mo_ref": "Sahara • Ramlia – Mharech Gorge – Tizi n'Tafilalet – Zagora",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 4: Draa, Chigaga & Iriki (S1–S5)",
        "name": "Ramlia through Mharech Gorge & Tizi n'Tafilalet to Zagora",
        "role": "primary_piste",
        "surface_tags": ["sand", "rock", "oued"],
        "hazards": ["flood", "time"],
        "piste_speed": 26.0,
        "fuel_gap_km": 175,
        "off_ramps": ["S-TAFRAOUTE-ALNIF", "S-OUMJRANE-KTAWA"],
        "re_entries": ["S-CHIGAGA-N"],
        "summary": "Classic 180 km Paris-Dakar connecting Ramlia via Passe de Mharech directly into Zagora hotels & mechanics.",
        "field_notes": "Combines soft Rheris/Mharech approaches with fast stony plains west of Oum Jrane.",
        "route": {"offroad": True, "waypoints": [(30.6853, -4.4155), (30.6550, -4.8700), (30.4300, -5.4800), (30.3324, -5.8383)]},
    },

    # ================= ZONE 5: CENTRAL ANTI-ATLAS (A1-A11) =================
    {
        "id": "A-AGDZ-BLEIDA-A11",
        "code": "A11",
        "mo_ref": "Central Anti-Atlas • Agdz – Bleida Mines – Bou Azzer – Tazenakht (MO4 A11)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Central Anti-Atlas (A1–A11)",
        "name": "Agdz across Bleida & Bou Azzer Mining Tracks to Tazenakht",
        "role": "primary_piste",
        "surface_tags": ["rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 125,
        "off_ramps": ["S-ZAGORA-FG-TARMAC"],
        "re_entries": ["A-FOUMZGUID-TISSINT-PISTE"],
        "summary": "Highlighted in MO4 Updates (A11): colourful mineral hills south of Agdz through remote Bleida & cobalt mines into Tazenakht.",
        "field_notes": "Low elevation (800–1,400m, snow-safe) rocky piste parallel to R108 tarmac — fun dry shortcut if skipping Chigaga.",
        "route": {"offroad": True, "waypoints": [(30.6950, -6.4460), (30.4220, -6.5020), (30.5200, -6.9150), (30.5730, -7.2040)]},
    },
    {
        "id": "A-AGDZ-ZAGORA-EAST",
        "code": "A-DRAA-E",
        "mo_ref": "Central Anti-Atlas • Agdz – Tamnougalt – Tinzouline – Zagora",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Central Anti-Atlas (A1–A11)",
        "name": "Agdz to Zagora along Left Bank Draa Palm Oases",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 42.0,
        "fuel_gap_km": 95,
        "off_ramps": ["A-AGDZ-BLEIDA-A11"],
        "re_entries": ["S-ZAGORA-LIHOUDI-MHAMID"],
        "summary": "Scenic date-palm oases & pisé kasbahs along the eastern Draa riverbank opposite busy N9 tarmac.",
        "field_notes": "Mostly quiet village tarmac & smooth dirt lanes; zero snow risk.",
        "route": {"offroad": True, "waypoints": [(30.6950, -6.4460), (30.6760, -6.3860), (30.5110, -6.1030), (30.3324, -5.8383)]},
    },
    {
        "id": "A-FOUMZGUID-TISSINT-PISTE",
        "code": "A-TISSINT",
        "mo_ref": "Central Anti-Atlas • Foum Zguid – Jebel Bani Track – Tissint",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Central Anti-Atlas (A1–A11)",
        "name": "Foum Zguid to Tissint Oasis via Jebel Bani Back Piste",
        "role": "bonus_loop",
        "surface_tags": ["rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 34.0,
        "fuel_gap_km": 75,
        "off_ramps": ["S-TISSINT-ASSA"],
        "re_entries": ["A-TATA-AKKA-IGHANE"],
        "summary": "Rocky desert shelf parallel to N12 along Jebel Bani ridges linking Foum Zguid west to Tissint salt-waterfalls.",
        "field_notes": "Short low-commitment dirt leg parallel to N12 highway if you have 1–2 extra hours leaving Iriki.",
        "route": {"offroad": True, "waypoints": [(30.0764, -6.8778), (29.9950, -7.1200), (29.9032, -7.3179)]},
    },
    {
        "id": "A-TATA-AKKA-IGHANE",
        "code": "A5/A6",
        "mo_ref": "Central Anti-Atlas • Tata – Akka Ighane – Tissint Canyon (MO4 A5/A6)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Central Anti-Atlas (A1–A11)",
        "name": "Tata to Akka Ighane & Tissint (Interior Anti-Atlas Canyons)",
        "role": "primary_piste",
        "surface_tags": ["rock", "oued"],
        "hazards": ["flood"],
        "piste_speed": 30.0,
        "fuel_gap_km": 105,
        "off_ramps": ["S-TISSINT-ASSA"],
        "re_entries": ["A-TATA-ICHT-BANI"],
        "summary": "Dramatic folded limestone cliffs north of N12 (MO4 A5/A6): watch September 2024 flood repairs around Oued Anissi.",
        "field_notes": "MO4 Updates note heavy flood damage & sandy stretches near Akka Ighane / Oued Anissi — confirm local passability in Tata.",
        "route": {"offroad": True, "waypoints": [(29.7428, -7.9725), (29.9960, -7.5890), (29.9032, -7.3179)]},
    },
    {
        "id": "A-TATA-ICHT-BANI",
        "code": "A-BANI",
        "mo_ref": "Central Anti-Atlas • Tata – Akka – Tamanart – Icht – Foum El Hisn",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 5: Central Anti-Atlas (A1–A11)",
        "name": "Tata to Icht & Foum El Hisn via Tamanart Gorges",
        "role": "bailout",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 48.0,
        "fuel_gap_km": 120,
        "off_ramps": ["W-TAFRAOUTE-AMTOUDI-ICHT"],
        "re_entries": ["S-TISSINT-ASSA"],
        "summary": "Prehistoric rock-carving palm gorges (Tamanart) & historic Borj Biramane bivouac hub at Icht along the Bani foothills.",
        "field_notes": "Mostly sealed oasis lanes with optional stony Bani ridge overlooks.",
        "route": {"offroad": True, "waypoints": [(29.7428, -7.9725), (29.3919, -8.2568), (29.1800, -8.6800), (29.0630, -8.8560), (29.0170, -8.8900)]},
    },

    # ================= ZONE 6: WESTERN ANTI-ATLAS (W1-W9) =================
    {
        "id": "W-TAROUDANT-IGHERM-TATA",
        "code": "W5/W6",
        "mo_ref": "Western Anti-Atlas • Taroudant – Igherm – Tagmoute – Tata (MO4 W5/W6)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Western Anti-Atlas (W1–W9)",
        "name": "Taroudant to Igherm & Tata (Anti-Atlas Granite Plateau)",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["flood"],
        "piste_speed": 38.0,
        "fuel_gap_km": 130,
        "off_ramps": ["W-TAFRAOUTE-AITMANSOUR"],
        "re_entries": ["S-TISSINT-ASSA"],
        "summary": "Argan hills up to 1,700m Igherm plateau descending past fortified Agadir Igounane granaries to Tata.",
        "field_notes": "Mostly paved R109 + spectacular rough rock/piste shelf variants (W5/W6) dropping into Tagmoute & Tata.",
        "route": {"offroad": True, "waypoints": [(30.4700, -8.8770), (30.0880, -8.4640), (29.9100, -8.1900), (29.7428, -7.9725)]},
    },
    {
        "id": "W-TAFRAOUTE-AITMANSOUR",
        "code": "W-MANSOUR",
        "mo_ref": "Western Anti-Atlas • Tafraoute – Aït Mansour Gorge – Tata",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Western Anti-Atlas (W1–W9)",
        "name": "Tafraoute through Aït Mansour Oasis Gorge to Tata",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock"],
        "hazards": ["flood"],
        "piste_speed": 38.0,
        "fuel_gap_km": 140,
        "off_ramps": ["W-TAFRAOUTE-KERDOUS"],
        "re_entries": ["A-TATA-ICHT-BANI"],
        "summary": "Tight vertical palm-filled quartzite canyon south of Tafraoute continuing east past desert agadirs to Tata.",
        "field_notes": "Narrow canyon shelves; watch flash flooding in Aït Mansour after Atlantic storms.",
        "route": {"offroad": True, "waypoints": [(29.7240, -8.9750), (29.5550, -8.8790), (29.6050, -8.4500), (29.7428, -7.9725)]},
    },
    {
        "id": "W-TAFRAOUTE-KERDOUS",
        "code": "W-KERDOUS",
        "mo_ref": "Western Anti-Atlas • Tafraoute – Ameln – Col du Kerdous – Tiznit",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Western Anti-Atlas (W1–W9)",
        "name": "Tafraoute to Ameln Valley, Col du Kerdous & Tiznit (Atlantic Link)",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 52.0,
        "fuel_gap_km": 95,
        "off_ramps": ["W-SIDI-IFNI-GUELMIM"],
        "re_entries": ["W-TAFRAOUTE-AMTOUDI-ICHT"],
        "summary": "Classic winding paved mountain link (R104) between Tafraoute's pink granite boulders and the Atlantic coastal N1 at Tiznit.",
        "field_notes": "Fast clean bailout if pulling out of the Anti-Atlas toward Agadir or coastal N1.",
        "route": {"offroad": False, "waypoints": [(29.7240, -8.9750), (29.7480, -9.0150), (29.5530, -9.3420), (29.6970, -9.7310)]},
    },
    {
        "id": "W-TAFRAOUTE-AMTOUDI-ICHT",
        "code": "W7/W8",
        "mo_ref": "Western Anti-Atlas • Tafraoute – Amtoudi Canyon – Taghjijt – Icht (MO4 W7/W8)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Western Anti-Atlas (W1–W9)",
        "name": "Tafraoute to Amtoudi Cliff Agadir, Taghjijt & Icht",
        "role": "primary_piste",
        "surface_tags": ["rock", "tarmac"],
        "hazards": ["flood"],
        "piste_speed": 32.0,
        "fuel_gap_km": 150,
        "off_ramps": ["W-SIDI-IFNI-GUELMIM"],
        "re_entries": ["F1-GUELMIM-ASSA"],
        "summary": "Home to Morocco's most photogenic hilltop fortified granary (Agadir Id Aïssa) above emerald rock pools at Amtoudi.",
        "field_notes": "MO4 Updates note heavy flood damage at Azrar gorge south of W8 — confirm southern pistes or run sealed road via Taghjijt.",
        "route": {"offroad": True, "waypoints": [(29.7240, -8.9750), (29.2470, -9.1820), (29.0640, -9.4230), (29.0630, -8.8560)]},
    },
    {
        "id": "W-SIDI-IFNI-GUELMIM",
        "code": "W-IFNI",
        "mo_ref": "Atlantic Coast North • Tiznit – Mirleft – Legzira – Sidi Ifni – Guelmim",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 6: Western Anti-Atlas (W1–W9)",
        "name": "Tiznit to Legzira Arches, Sidi Ifni, Fort Bou Jerif & Guelmim",
        "role": "bonus_loop",
        "surface_tags": ["tarmac", "rock"],
        "hazards": [],
        "piste_speed": 50.0,
        "fuel_gap_km": 85,
        "off_ramps": ["F-PLAGE-BLANCHE"],
        "re_entries": ["F1-GUELMIM-ASSA"],
        "summary": "Scenic wild coastal cliff highway connecting Legzira's red sea-arches and Spanish-colonial Sidi Ifni straight down to Plage Blanche.",
        "field_notes": "Direct Atlantic staging into Fort Bou Jerif (Plage Blanche entry).",
        "route": {"offroad": True, "waypoints": [(29.6970, -9.7310), (29.5780, -10.0360), (29.4450, -10.1150), (29.3790, -10.1720), (29.0800, -10.3300), (28.9870, -10.0574)]},
    },

    # ================= ZONE 7 & 8 EXTRA FAR WEST & DEEP SOUTH =================
    {
        "id": "F2-ASSA-LABOURIAT-KM152",
        "code": "F2",
        "mo_ref": "MO4 F2 • Assa – KM39 – Labouriat – KM152 (Gnifida Mesas)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 7: Far West & Frontier (MO4 F1–F8)",
        "name": "Assa to Labouriat & KM152 (Shared F2/F5/F6 Paved Approach)",
        "role": "bailout",
        "surface_tags": ["tarmac"],
        "hazards": ["military"],
        "piste_speed": 58.0,
        "fuel_gap_km": 152,
        "off_ramps": ["F5-MSIED-TANTAN"],
        "re_entries": ["F6-ASSA-SMARA"],
        "summary": "First 152 km tarmac trunk referenced on MO4 p. 266 ('reversing F5 to Msied, then reversing F2 to KM152').",
        "field_notes": "Remember the KM39 SW turnoff (don't continue down N17/R103 to Zag!). Links right into F5 or F6 at KM152.",
        "route": {"offroad": False, "allow_unpaved": True, "waypoints": [(28.6174, -9.4506), (28.3515, -9.3934), (28.1684, -9.8462), (27.8760, -10.2504)]},
    },
    {
        "id": "F8-SMARA-LAAYOUNE-SOUTH",
        "code": "F8",
        "mo_ref": "MO4 F8 • Smara – Boucraa – Laâyoune (MO4 p. 272)",
        "mo_badge": "MO4 Photo-Verified",
        "zone": "Zone 7: Far West & Frontier (MO4 F1–F8)",
        "name": "Smara to Laâyoune via Boucraa Southern Track (MO4 F8)",
        "role": "primary_piste",
        "surface_tags": ["tarmac", "rock", "sand"],
        "hazards": ["military"],
        "piste_speed": 42.0,
        "fuel_gap_km": 220,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["DS-N1-SPINE"],
        "summary": "Southern alternative out of Smara skirting the Boucraa phosphate belt toward Laâyoune instead of paved northern N14.",
        "field_notes": "Close to Western Sahara security berms & phosphate conveyor — check Smara gendarmerie clearance and carry 50+ fiches; N14 is fastest.",
        "route": {"offroad": True, "waypoints": [(26.7443, -11.6875), (26.3300, -12.8500), (27.1536, -13.2033)]},
    },
    {
        "id": "F-TARFAYA-LAAYOUNE-COAST",
        "code": "F-COAST",
        "mo_ref": "Ocean / Far West • Tarfaya – Sebkha Tah (-55m) – Foum El Oued (p. 278)",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 7: Far West & Frontier (MO4 F1–F8)",
        "name": "Tarfaya to Laâyoune Plage via Sebkha Tah & Shipwreck Beaches",
        "role": "bonus_loop",
        "surface_tags": ["tarmac", "sand", "chott"],
        "hazards": ["tide"],
        "piste_speed": 46.0,
        "fuel_gap_km": 100,
        "off_ramps": ["DS-N1-SPINE"],
        "re_entries": ["DS-BOUJDOUR-DAKHLA-COAST"],
        "summary": "MO4 p. 278 coastal variant past Africa's lowest salt pan Sebkha Tah (-55m) and rusty trawler wrecks into Foum El Oued.",
        "field_notes": "Check MO4 Update 4.15 on Tarfaya coast road; parallel N1 Voie Express runs just inland.",
        "route": {"offroad": True, "waypoints": [(27.9390, -12.9248), (27.7100, -12.8500), (27.5100, -13.1200), (27.1736, -13.3989)]},
    },
    {
        "id": "DS-BOUJDOUR-DAKHLA-COAST",
        "code": "DS-CLIFFS",
        "mo_ref": "Deep South • Foum El Oued – Boujdour – Oued Lakraa – Dakhla PK25",
        "mo_badge": "MO3/MO4 OSM Corridor",
        "zone": "Zone 8: Deep South & Mauritania Staging",
        "name": "Foum El Oued to Boujdour, Oued Lakraa Cliffs & Dakhla PK25",
        "role": "tarmac_escape",
        "surface_tags": ["tarmac"],
        "hazards": [],
        "piste_speed": 68.0,
        "fuel_gap_km": 160,
        "off_ramps": ["DS-DUNE-BLANCHE", "DS-IMLILI"],
        "re_entries": ["DS-N1-SPINE"],
        "summary": "Baseline v2 Day 7 / Hybrid Day 8 cliff-top coastal N1 transit past Boujdour lighthouse & Oued Lakraa shipwrecks into Dakhla lagoon.",
        "field_notes": "Watch windblown sand drifts on N1 south of Boujdour; subsidized tax-free fuel all the way.",
        "route": {"offroad": False, "waypoints": [(27.1736, -13.3989), (26.1333, -14.4833), (24.8912, -14.8210), (23.9017, -15.7851)]},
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


TMT_URL = "https://motorcycleadventures.eu/output/tmt/Trans-Morocco-Trail-Map-v4.13.gpx"
HAT_URL = "https://motorcycleadventures.eu/output/hat/High-Atlas-Traverse-v2.27.gpx"
TMT_CACHE = Path("/tmp/Trans-Morocco-Trail-Map-v4.13.gpx")
HAT_CACHE = Path("/tmp/High-Atlas-Traverse-v2.27.gpx")

ZONE_NORMALIZE = {
    "Zone 1: High Atlas & Gorges": "Zone 1: High Atlas & Gorges (H1–H10)",
    "Zone 2: Jebel Saghro & Draa-Tafilalet": "Zone 2: Jebel Saghro & Siroua (J1–J8)",
    "Zone 3: Eastern Erg & Dakar Corridor": "Zone 3: Ziz, Erg Chebbi & Dakar (Z1–Z10)",
    "Zone 4: Draa Valley, Erg Chigaga & Lake Iriki": "Zone 4: Draa, Chigaga & Iriki (S1–S5)",
    "Zone 5: Far West & Frontier (MO4 F1-F7)": "Zone 7: Far West & Frontier (MO4 F1–F8)",
    "Zone 6: Deep South & Mauritania Staging": "Zone 8: Deep South & Mauritania Staging",
}


def haversine_km(a, b):
    r = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = math.radians(b[0] - a[0]), math.radians(b[1] - a[1])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(math.sqrt(min(1.0, x)))


def load_or_fetch_bytes(url: str, cache_path: Path) -> bytes:
    if cache_path.exists() and cache_path.stat().st_size > 10000:
        return cache_path.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": "Morocco2027Atlas/1.0"})
    data = urllib.request.urlopen(req, timeout=35).read()
    cache_path.write_bytes(data)
    return data


def simplify_coords_ele(pts, max_pts=120, start_eps=0.0012):
    """Simplify [lat, lon, ele] preserving exact elevation of kept original vertices."""
    if len(pts) <= max_pts:
        return [[round(p[0], 5), round(p[1], 5), int(round(p[2]))] for p in pts]
    pts2 = [(p[0], p[1]) for p in pts]
    eps = start_eps
    simp = rdp_simplify(pts2, epsilon_deg=eps)
    for _ in range(10):
        if len(simp) <= max_pts:
            break
        eps *= 1.35
        simp = rdp_simplify(pts2, epsilon_deg=eps)
    out = []
    ptr = 0
    for s in simp:
        while ptr < len(pts2) - 1 and pts2[ptr] != s:
            ptr += 1
        p = pts[ptr]
        out.append([round(p[0], 5), round(p[1], 5), int(round(p[2]))])
    return out


def parse_gpx_suite(url: str, cache_path: Path, src_key: str, badge: str, zone_name: str):
    """Parse official TMT/HAT GPX tracks + Danger/Fuel POIs cleanly."""
    ns = {"g": "http://www.topografix.com/GPX/1/1"}
    root = ET.fromstring(load_or_fetch_bytes(url, cache_path))

    routes = []
    bailout_codes = {"KK", "NN", "PP", "RR", "SS", "WW", "ZZ", "H3.1"}
    raw_tracks = []
    for trk in root.findall("g:trk", ns):
        nm = (trk.findtext("g:name", "", ns) or "").strip()
        if "watershed" in nm.lower():
            continue
        code_raw = nm.split()[0] if nm else "TRK"
        pts = []
        for pt in trk.findall(".//g:trkpt", ns):
            lat = float(pt.attrib["lat"])
            lon = float(pt.attrib["lon"])
            ele_el = pt.find("g:ele", ns)
            ele = float(ele_el.text) if (ele_el is not None and ele_el.text) else 0.0
            pts.append((lat, lon, ele))
        if len(pts) < 2:
            continue
        raw_tracks.append((nm, code_raw, pts))

    prefix = "TMT" if src_key == "tmt" else "HAT"
    id_by_code = {c: f"{prefix}-{c}" for _, c, _ in raw_tracks}

    for i, (nm, code_raw, pts) in enumerate(raw_tracks):
        total_km = round(sum(haversine_km(pts[k], pts[k + 1]) for k in range(len(pts) - 1)), 1)
        eles = [p[2] for p in pts]
        min_e = int(round(min(eles)))
        max_e = int(round(max(eles)))
        ascent = int(round(sum(max(0.0, eles[k] - eles[k - 1]) for k in range(1, len(eles)))))
        descent = int(round(sum(max(0.0, eles[k - 1] - eles[k]) for k in range(1, len(eles)))))
        coords_ele = simplify_coords_ele(pts, max_pts=115)

        is_bail = (code_raw in bailout_codes) or any(w in nm.lower() for w in ("divert", "diversion", "bypass", "detour", "alt"))
        role = "bailout" if is_bail else "primary_piste"
        is_all_road = ("p6052" in nm.lower() and code_raw == "C") or ("highway to taourirt" in nm.lower() and False)
        unpaved_km = 0.0 if is_all_road else round(total_km * 0.85, 1)
        paved_km = round(total_km - unpaved_km, 1)
        spd = 26.0 if (src_key == "hat" or max_e >= 2200) else (32.0 if code_raw in {"I", "J", "K", "S"} else 36.0)
        est_hr = round(total_km / spd, 1)

        hazards = []
        if max_e >= 1800 or src_key == "hat":
            hazards.append("snow")
        if re.search(r"river|gorge|ford|oued|iriki|rheris|foum zguid|tata|assif|diversion|bouguemez|agouti|anil", nm, re.I) or code_raw in {"K", "KK", "P", "PP", "S", "W", "WW", "ZZ", "H2", "H3"}:
            hazards.append("flood")
        if "cap draa" in nm.lower() or code_raw == "ZZ":
            hazards.append("tide")
        if total_km >= 185:
            hazards.append("time")

        surf = ["rock"]
        if src_key == "tmt" and code_raw in {"I", "J", "K", "KK", "S", "SS", "Y", "Z", "ZZ"}:
            surf = ["sand", "oued"]
        elif src_key == "hat":
            surf = ["rock", "mud"]

        # Wire off-ramps / re-entries between stages & their alt diversions + adjacent stages
        off_ramps, re_entries = [], []
        alt_map = {"K": "KK", "N": "NN", "P": "PP", "R": "RR", "S": "SS", "W": "WW", "Z": "ZZ", "H3": "H3.1"}
        rev_alt = {v: k for k, v in alt_map.items()}
        if code_raw in alt_map and alt_map[code_raw] in id_by_code:
            off_ramps.append(id_by_code[alt_map[code_raw]])
        if code_raw in rev_alt and rev_alt[code_raw] in id_by_code:
            re_entries.append(id_by_code[rev_alt[code_raw]])
        if not is_bail and i + 1 < len(raw_tracks):
            nxt = raw_tracks[i + 1]
            if nxt[1] in alt_map.values() and i + 2 < len(raw_tracks):
                re_entries.append(f"{prefix}-{raw_tracks[i+2][1]}")
            elif nxt[1] not in alt_map.values():
                re_entries.append(f"{prefix}-{nxt[1]}")

        routes.append({
            "id": f"{prefix}-{code_raw}",
            "code": f"{prefix} {code_raw}",
            "source": src_key,
            "mo_ref": f"Official {prefix} • {nm} (Chris Scott & Ed Gill)",
            "mo_badge": badge,
            "zone": zone_name,
            "name": nm,
            "role": role,
            "surface_tags": surf,
            "hazards": hazards,
            "fuel_gap_km": int(round(total_km)),
            "est_hr": est_hr,
            "piste_speed": spd,
            "off_ramps": off_ramps,
            "re_entries": re_entries,
            "summary": f"Official {prefix} tracklog segment ({nm}, {total_km} km, max {max_e}m). Credits: Chris Scott, Ed Gill & Motorcycle Adventures.",
            "field_notes": f"Official GPX track with native SRTM <ele> ({min_e}m..{max_e}m). " + ("High-elevation mountain track — check snow above 1,800m." if "snow" in hazards else "Check local river/sand conditions before committing."),
            "total_km": total_km,
            "unpaved_km": unpaved_km,
            "paved_km": max(0.0, paved_km),
            "min_ele_m": min_e,
            "max_ele_m": max_e,
            "ascent_m": ascent,
            "descent_m": descent,
            "key_roads": [prefix, badge],
            "raw_osm_pts": len(pts),
            "coords_ele": coords_ele,
        })

    pois = []
    for wpt in root.findall("g:wpt", ns):
        sym = (wpt.findtext("g:sym", "", ns) or "")
        nm = (wpt.findtext("g:name", "", ns) or "").strip()
        if not nm:
            continue
        if "Danger" in sym:
            kind = "hazard"
        elif "Gas" in sym:
            kind = "fuel"
        else:
            continue
        pois.append({
            "name": nm,
            "lat": round(float(wpt.attrib["lat"]), 4),
            "lon": round(float(wpt.attrib["lon"]), 4),
            "kind": kind,
            "src": prefix,
        })

    print(f"Parsed official {prefix} GPX: {len(routes)} tracks, {len(pois)} danger/fuel POIs")
    return routes, pois


def main():
    baseline_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes.json").read_text(encoding="utf-8"))}
    maxsand_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes_max_sand.json").read_text(encoding="utf-8"))}
    hybrid_data = {st["day"]: st for st in json.loads((OUT_DIR / "osm_routes_hybrid_v3.json").read_text(encoding="utf-8"))}

    refresh_all = "--refresh-all" in sys.argv
    cached_by_id = {}
    cached_outlines = []
    if ATLAS_JSON.exists() and not refresh_all:
        try:
            old = json.loads(ATLAS_JSON.read_text(encoding="utf-8"))
            cached_by_id = {r["id"]: r for r in old.get("routes", [])}
            cached_outlines = old.get("basemap", {}).get("outlines", [])
            print(f"Loaded {len(cached_by_id)} cached routes from {ATLAS_JSON.name}")
        except Exception:
            pass

    routes_out = []
    for idx, spec in enumerate(ROUTES_SPEC, 1):
        rid = spec["id"]
        zone = ZONE_NORMALIZE.get(spec["zone"], spec["zone"])
        if rid in cached_by_id and not refresh_all:
            c = cached_by_id[rid]
            c.update({
                "code": spec["code"],
                "source": "mo4_osm",
                "mo_ref": spec["mo_ref"],
                "mo_badge": spec["mo_badge"],
                "zone": zone,
                "name": spec["name"],
                "role": spec["role"],
                "surface_tags": spec["surface_tags"],
                "hazards": spec["hazards"],
                "fuel_gap_km": spec["fuel_gap_km"],
                "piste_speed": spec["piste_speed"],
                "off_ramps": spec["off_ramps"],
                "re_entries": spec["re_entries"],
                "summary": spec["summary"],
                "field_notes": spec["field_notes"],
            })
            # Cap cached routes <= 140 pts for compact offline HTML
            if len(c["coords_ele"]) > 140:
                c["coords_ele"] = simplify_coords_ele(c["coords_ele"], max_pts=130, start_eps=0.0010)
            routes_out.append(c)
            print(f"[{idx:02d}/{len(ROUTES_SPEC)}] Cached {rid}: {c['total_km']} km ({len(c['coords_ele'])} pts)", flush=True)
            continue

        print(f"[{idx:02d}/{len(ROUTES_SPEC)}] Fetching {rid}...", flush=True)
        try:
            r = route_entry(spec["route"])
        except Exception as e:
            print(f"  ERR fetching {rid}: {e}", flush=True)
            continue

        brk = r["breakdown"]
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
        coords = simplify_coords_ele(r["coords_ele"], max_pts=130, start_eps=0.0010)

        routes_out.append({
            "id": rid,
            "code": spec["code"],
            "source": "mo4_osm",
            "mo_ref": spec["mo_ref"],
            "mo_badge": spec["mo_badge"],
            "zone": zone,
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

    tmt_routes, tmt_pois = parse_gpx_suite(
        TMT_URL, TMT_CACHE, "tmt", "Official TMT v4.13 GPX", "TMT: Trans Morocco Trail (A–Z, Official GPX)"
    )
    hat_routes, hat_pois = parse_gpx_suite(
        HAT_URL, HAT_CACHE, "hat", "Official H.A.T v2.27 GPX", "H.A.T: High Atlas Traverse (H0–H4, Official GPX)"
    )
    all_routes = routes_out + tmt_routes + hat_routes
    field_pois = tmt_pois + hat_pois

    atlas_payload = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "route_count": len(all_routes),
        "routes": all_routes,
        "hubs": HUBS,
        "field_pois": field_pois,
        "playbooks": PLAYBOOKS,
        "basemap": {
            "outlines": cached_outlines if cached_outlines else fetch_country_outlines(),
            "spines": build_tarmac_spines(hybrid_data, baseline_data),
        },
        "overlays": build_variant_overlays(baseline_data, maxsand_data, hybrid_data),
    }

    ATLAS_JSON.write_text(json.dumps(atlas_payload, separators=(",", ":")), encoding="utf-8")
    print(f"\nDONE! Wrote {ATLAS_JSON} ({ATLAS_JSON.stat().st_size // 1024} KB) — {len(all_routes)} routes + {len(field_pois)} field POIs")


if __name__ == "__main__":
    main()
