#!/usr/bin/env python3
"""
Build the 100% standalone offline-capable Chris Scott Morocco Overland OSM Piste Atlas
& Contingency Planner (morocco_overland_atlas.html) plus the complete 30-route
Master Appendix GPX (Morocco_Overland_Chris_Scott_OSM_Appendix.gpx).
"""

import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path("/home/claude/.gemini/antigravity-cli/scratch/morocco-2027-expedition")
ATLAS_JSON = BASE_DIR / "mo_atlas_data.json"
HTML_OUT = BASE_DIR / "morocco_overland_atlas.html"
GPX_OUT = BASE_DIR / "Morocco_Overland_Chris_Scott_OSM_Appendix.gpx"
LEAFLET_CSS = BASE_DIR / "assets" / "leaflet.css"
LEAFLET_JS = BASE_DIR / "assets" / "leaflet.js"


def xml_esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def build_appendix_gpx(atlas: dict) -> str:
    """Build and XML-validate a strict GPX 1.1 containing all 30 Atlas routes + hubs."""
    title = f"Morocco Overland — Chris Scott Piste Atlas ({len(atlas['routes'])} Routes)"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<gpx version="1.1" creator="Morocco 2027 Chris Scott OSM Piste Atlas" '
        'xmlns="http://www.topografix.com/GPX/1/1">',
        "  <metadata>",
        f"    <name>{xml_esc(title)}</name>",
        f"    <desc>{xml_esc('OpenStreetMap-correlated pistes, bailouts, and tarmac escape spines with SRTM <ele> profiles for offline contingency planning.')}</desc>",
        "  </metadata>",
    ]
    sym_map = {
        "fuel": "Gas Station",
        "camp": "Campground",
        "pass": "Summit",
        "frontier": "Danger Area",
    }
    for hub in atlas["hubs"]:
        sym = sym_map.get(hub.get("kind"), "Flag, Blue")
        lines.append(
            f'  <wpt lat="{hub["lat"]:.5f}" lon="{hub["lon"]:.5f}">\n'
            f'    <name>{xml_esc(hub["name"])}</name>\n'
            f'    <desc>{xml_esc(hub.get("note", ""))}</desc>\n'
            f'    <sym>{sym}</sym>\n'
            f"  </wpt>"
        )

    for rt in atlas["routes"]:
        trk_name = f'{rt["code"]} | {rt["name"]} ({rt["total_km"]} km / {rt["unpaved_km"]} km unpaved)'
        lines.append(
            f"  <trk>\n    <name>{xml_esc(trk_name)}</name>\n"
            f"    <desc>{xml_esc(rt['mo_ref'] + ' — ' + rt['summary'])}</desc>\n    <trkseg>"
        )
        for lat, lon, ele in rt["coords_ele"]:
            lines.append(f'      <trkpt lat="{lat:.5f}" lon="{lon:.5f}"><ele>{ele}</ele></trkpt>')
        lines.append("    </trkseg>\n  </trk>")

    lines.append("</gpx>")
    gpx_str = "\n".join(lines)
    ET.fromstring(gpx_str)
    return gpx_str


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Morocco Overland (Chris Scott) OSM Piste Atlas &amp; Offline Contingency Planner</title>
  <link rel="manifest" href="./manifest.json">
  <style>
/* Inlined Leaflet 1.9.4 CSS (Offline-Safe) */
__LEAFLET_CSS__

/* Self-contained Dark Expedition UI Styles */
:root {
  --bg0: #020617;
  --bg1: #0f172a;
  --bg2: #1e293b;
  --bd: #334155;
  --tx0: #f8fafc;
  --tx1: #cbd5e1;
  --tx2: #94a3b8;
  --amber: #fbbf24;
  --orange: #f97316;
  --teal: #14b8a6;
  --emerald: #10b981;
  --sky: #38bdf8;
  --rose: #f43f5e;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg0); color: var(--tx0);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  line-height: 1.4;
}
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
a { color: inherit; text-decoration: none; }
button, select, input { font: inherit; color: inherit; }
button { cursor: pointer; }

/* Header */
.topbar {
  background: var(--bg1);
  border-bottom: 1px solid var(--bg2);
  padding: 10px 16px;
  position: sticky; top: 0; z-index: 1000;
}
.topbar-inner {
  max-width: 1520px; margin: 0 auto;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
}
.nav-pills { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.nav-pill {
  padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: 700;
  background: var(--bg2); border: 1px solid var(--bd); color: var(--tx1);
}
.nav-pill:hover { background: #334155; }
.nav-pill.active { background: rgba(245,158,11,0.2); border-color: rgba(245,158,11,0.65); color: var(--amber); }
.badge-title {
  background: var(--amber); color: #020617; font-weight: 800; font-size: 11px;
  padding: 3px 8px; border-radius: 5px; text-transform: uppercase; letter-spacing: 0.04em;
}
.title-block h1 { margin: 0; font-size: 15px; font-weight: 800; color: #fff; }
.title-block p { margin: 2px 0 0; font-size: 11px; color: var(--tx2); }
.actions-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.btn {
  padding: 6px 10px; border-radius: 7px; font-size: 11px; font-weight: 700;
  border: 1px solid var(--bd); background: var(--bg2); color: var(--tx0);
  display: inline-flex; align-items: center; gap: 5px;
}
.btn:hover { filter: brightness(1.12); }
.btn-emerald { background: #047857; border-color: #10b981; }
.btn-indigo { background: #3730a3; border-color: #6366f1; }
.btn-amber { background: #b45309; border-color: #f59e0b; }
.btn-rose { background: #9f1239; border-color: #f43f5e; }
.select-dark {
  background: var(--bg0); border: 1px solid var(--bd); border-radius: 7px;
  padding: 5px 8px; font-size: 11px; color: var(--tx0);
}
.status-chip {
  font-size: 10px; font-weight: 700; padding: 3px 7px; border-radius: 99px;
  border: 1px solid #065f46; background: rgba(6,78,59,0.5); color: #6ee7b7;
}
.status-chip.offline { border-color: #92400e; background: rgba(120,53,15,0.5); color: #fcd34d; }

/* Scenario + Reference Bar */
.control-strip {
  background: #0b1222; border-bottom: 1px solid var(--bg2); padding: 8px 16px;
}
.control-inner {
  max-width: 1520px; margin: 0 auto;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
}
.chip-group { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; }
.strip-lbl { font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--tx2); margin-right: 4px; }
.chip {
  padding: 4px 9px; border-radius: 99px; font-size: 11px; font-weight: 600;
  background: var(--bg1); border: 1px solid var(--bd); color: var(--tx1);
}
.chip:hover { border-color: var(--amber); }
.chip.active-scen { background: rgba(244,63,94,0.22); border-color: var(--rose); color: #fda4af; }
.chip.active-normal { background: rgba(245,158,11,0.22); border-color: var(--amber); color: #fde68a; }
.chip.active-overlay { background: rgba(20,184,166,0.22); border-color: var(--teal); color: #5eead4; }

/* Workspace Grid */
.workspace {
  max-width: 1520px; width: 100%; margin: 0 auto; padding: 12px 16px 20px;
  display: grid; grid-template-columns: 450px 1fr; gap: 14px; align-items: start;
}
@media (max-width: 1080px) {
  .workspace { grid-template-columns: 1fr; }
}

/* Sidebar */
.sidebar {
  display: flex; flex-direction: column; gap: 10px;
  max-height: calc(100vh - 125px); overflow-y: auto; padding-right: 4px;
}
@media (max-width: 1080px) {
  .sidebar { max-height: none; overflow-y: visible; }
}
.card {
  background: var(--bg1); border: 1px solid var(--bg2); border-radius: 12px; padding: 12px;
}
.filter-row { display: flex; gap: 6px; margin-bottom: 8px; }
.search-input {
  flex: 1; background: var(--bg0); border: 1px solid var(--bd); border-radius: 7px;
  padding: 6px 10px; font-size: 12px; outline: none;
}
.search-input:focus { border-color: var(--amber); }
.role-tabs { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; }
.role-tab {
  font-size: 10px; font-weight: 700; padding: 3px 7px; border-radius: 5px;
  background: var(--bg0); border: 1px solid var(--bg2); color: var(--tx2);
}
.role-tab.active { background: #1e293b; border-color: var(--amber); color: var(--amber); }

.route-list { max-height: 250px; overflow-y: auto; display: flex; flex-direction: column; gap: 5px; padding-right: 2px; }
.route-item {
  background: var(--bg0); border: 1px solid var(--bg2); border-radius: 8px; padding: 7px 9px;
  text-align: left; display: flex; flex-direction: column; gap: 3px; width: 100%;
}
.route-item:hover { border-color: #475569; }
.route-item.selected { border-color: var(--amber); background: rgba(245,158,11,0.1); }
.route-item.hazard-hit { border-color: rgba(244,63,94,0.7); background: rgba(136,19,55,0.18); }
.route-item.safe-rec { border-color: rgba(16,185,129,0.75); background: rgba(6,78,59,0.2); }

.rt-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; font-size: 10px; }
.rt-code { font-weight: 800; color: var(--amber); }
.rt-name { font-size: 11px; font-weight: 600; color: var(--tx0); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tag {
  display: inline-block; font-size: 9px; font-weight: 700; padding: 1px 5px; border-radius: 4px;
  text-transform: uppercase;
}
.tag-primary { background: rgba(249,115,22,0.18); color: #fdba74; border: 1px solid rgba(249,115,22,0.4); }
.tag-bailout { background: rgba(16,185,129,0.18); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.4); }
.tag-tarmac { background: rgba(56,189,248,0.18); color: #7dd3fc; border: 1px solid rgba(56,189,248,0.4); }
.tag-bonus { background: rgba(168,85,247,0.18); color: #d8b4fe; border: 1px solid rgba(168,85,247,0.4); }
.tag-mo4 { background: rgba(251,191,36,0.2); color: #fde68a; border: 1px solid rgba(251,191,36,0.5); }
.tag-dc12 { background: rgba(132,204,22,0.18); color: #bef264; border: 1px solid rgba(132,204,22,0.45); }
.tag-avoid { background: rgba(244,63,94,0.25); color: #fda4af; border: 1px solid rgba(244,63,94,0.6); }
.tag-safe { background: rgba(16,185,129,0.28); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.7); }

/* Detail Field Card */
.metrics-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; margin: 8px 0; }
.metric-box {
  background: var(--bg0); border: 1px solid var(--bg2); border-radius: 7px; padding: 6px 4px; text-align: center;
}
.metric-lbl { display: block; font-size: 9px; color: var(--tx2); text-transform: uppercase; }
.metric-val { font-size: 11px; font-weight: 700; color: var(--amber); }
.notes-box {
  background: rgba(120,53,15,0.22); border: 1px solid rgba(217,119,6,0.45);
  border-radius: 8px; padding: 8px 10px; font-size: 11px; color: #fde68a; margin-top: 8px;
}
.link-pills { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
.link-pill {
  font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 5px;
  background: var(--bg2); border: 1px solid var(--bd); color: var(--sky);
}
.link-pill:hover { border-color: var(--sky); background: #334155; }

/* Builder Tray */
.builder-card { border: 1px solid rgba(20,184,166,0.55); background: rgba(15,23,42,0.95); }
.builder-item {
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  background: var(--bg0); border: 1px solid var(--bg2); border-radius: 6px; padding: 5px 8px; font-size: 11px;
}

/* Map Column */
.map-col { display: flex; flex-direction: column; gap: 10px; }
.map-wrap {
  position: relative; height: 590px; border-radius: 12px; overflow: hidden;
  border: 1px solid var(--bg2); background: #070d19;
}
@media (max-width: 1080px) { .map-wrap { height: 430px; } }
#map { width: 100%; height: 100%; background: #070d19; }
.map-legend {
  position: absolute; bottom: 12px; left: 12px; z-index: 900;
  background: rgba(15,23,42,0.92); border: 1px solid var(--bd); border-radius: 8px;
  padding: 8px 10px; font-size: 10px; color: var(--tx1); max-width: 245px;
}
.leg-row { display: flex; align-items: center; gap: 6px; margin-top: 3px; }
.leg-line { width: 18px; height: 3px; display: inline-block; border-radius: 2px; }

/* Playbook Banner */
.playbook-panel {
  background: var(--bg1); border: 1px solid rgba(244,63,94,0.55); border-radius: 10px; padding: 10px 12px;
}
.hidden { display: none !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #020617; }
::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
  </style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
      <div class="nav-pills">
        <a href="./index.html" class="nav-pill">&larr; Route Hub</a>
        <a href="./morocco_2027_osm_expedition_master.html" class="nav-pill">Baseline v2 (F6)</a>
        <a href="./morocco_2027_osm_max_sand.html" class="nav-pill">Max-Sand</a>
        <a href="./morocco_2027_osm_hybrid_v3.html" class="nav-pill">Hybrid v3</a>
        <span class="nav-pill active">🗺️ MO4 Piste Atlas</span>
      </div>
      <div class="title-block">
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <span id="hdr-route-badge" class="badge-title">Offline Piste Atlas • 112 Routes</span>
          <span id="net-status" class="status-chip">Checking network...</span>
        </div>
        <h1>Chris Scott <em>Morocco Overland</em>, TMT &amp; H.A.T Offline Piste Atlas</h1>
        <p>Official TMT v4.13 (33) + High Atlas Traverse v2.27 (6) + 8-Region MO4 OSM Corridors (66, incl. photo-verified Far West F1–F8) + Dakhla Challenge 2012 (7)</p>
      </div>
    </div>

    <div class="actions-bar">
      <select id="layer-select" class="select-dark" onchange="switchBaseLayer(this.value)">
        <option value="offline">🧭 Offline Vector Topo (Always Works)</option>
        <option value="topo" selected>🏔️ OpenTopoMap (Online)</option>
        <option value="sat">🛰️ Esri World Satellite (Online)</option>
        <option value="osm">🗺️ OpenStreetMap (Online)</option>
      </select>
      <button id="btn-all-gpx" class="btn btn-emerald" onclick="downloadAllAtlasGPX()">📥 All Pistes GPX</button>
      <button class="btn btn-indigo" onclick="saveOfflineHTML()">💾 Save Offline HTML</button>
    </div>
  </div>
</header>

<section class="control-strip">
  <div class="control-inner">
    <div class="chip-group">
      <span class="strip-lbl">Scenario:</span>
      <button class="chip active-normal" id="scen-none" onclick="setScenario('none')">✨ Normal</button>
      <button class="chip" id="scen-snow" onclick="setScenario('snow')">❄️ Snow (&gt;1.8km)</button>
      <button class="chip" id="scen-flood" onclick="setScenario('flood')">🌧️ Flood</button>
      <button class="chip" id="scen-military" onclick="setScenario('military')">🚧 F6 Check</button>
      <button class="chip" id="scen-tide" onclick="setScenario('tide')">🌊 High Tide</button>
      <button class="chip" id="scen-time" onclick="setScenario('time')">⏱️ Fast Escape</button>
    </div>
    <div class="chip-group">
      <span class="strip-lbl">Layers:</span>
      <button class="chip active-overlay" id="src-mo4_osm" onclick="toggleSource('mo4_osm')">🟠 MO4/OSM</button>
      <button class="chip active-overlay" id="src-tmt" onclick="toggleSource('tmt')">🩵 TMT v4.13</button>
      <button class="chip active-overlay" id="src-hat" onclick="toggleSource('hat')">🟣 H.A.T v2.27</button>
      <button class="chip active-overlay" id="src-dakhla2012" onclick="toggleSource('dakhla2012')">🟩 Dakhla '12</button>
      <button class="chip" id="src-pois" onclick="toggleFieldPois()">⚠️ Field POIs</button>
    </div>
    <div class="chip-group">
      <span class="strip-lbl">Ref:</span>
      <button class="chip active-overlay" id="ov-hybrid" onclick="setOverlay('hybrid')">Hybrid v3</button>
      <button class="chip" id="ov-maxsand" onclick="setOverlay('maxsand')">Max-Sand</button>
      <button class="chip" id="ov-baseline" onclick="setOverlay('baseline')">Baseline v2</button>
      <button class="chip" id="ov-none" onclick="setOverlay('none')">Hide</button>
    </div>
  </div>
</section>

<main class="workspace">
  <!-- LEFT SIDEBAR -->
  <aside class="sidebar">
    <!-- Filter & List -->
    <div class="card">
      <div class="filter-row">
        <input id="search-input" class="search-input" type="text" placeholder="Search piste, MO4/TMT code (F6, S1, TMT K, Saghro, Figuig)..." oninput="onFilterChange()">
        <button class="btn" onclick="fitFilteredRoutes()">Fit</button>
        <button class="btn btn-emerald" title="Export currently filtered routes as GPX" onclick="downloadFilteredGPX()">📥 Filter GPX</button>
      </div>
      <div class="filter-row" style="align-items:center;">
        <select id="zone-select" class="select-dark" style="flex:1;min-width:0;" onchange="onFilterChange()">
          <option value="all">All 8 MO4 Regions + TMT &amp; H.A.T</option>
        </select>
        <label style="font-size:10px;color:#cbd5e1;display:inline-flex;align-items:center;gap:4px;white-space:nowrap;cursor:pointer;">
          <input type="checkbox" id="isolate-map-cb" onchange="renderAllRoutes()"> Map matches filter
        </label>
      </div>
      <div class="role-tabs">
        <button class="role-tab active" id="tab-all" onclick="setRoleFilter('all')">All</button>
        <button class="role-tab" id="tab-primary_piste" onclick="setRoleFilter('primary_piste')">Primary</button>
        <button class="role-tab" id="tab-bailout" onclick="setRoleFilter('bailout')">Bailouts</button>
        <button class="role-tab" id="tab-tarmac_escape" onclick="setRoleFilter('tarmac_escape')">Tarmac</button>
        <button class="role-tab" id="tab-bonus_loop" onclick="setRoleFilter('bonus_loop')">Loops</button>
        <button class="role-tab" id="tab-mo4" onclick="setRoleFilter('mo4')">MO4 Verified</button>
        <button class="role-tab" id="tab-tmt" onclick="setRoleFilter('tmt')">TMT (33)</button>
        <button class="role-tab" id="tab-hat" onclick="setRoleFilter('hat')">H.A.T (6)</button>
        <button class="role-tab" id="tab-dakhla2012" onclick="setRoleFilter('dakhla2012')">Dakhla '12 (7)</button>
      </div>
      <div id="route-list-count" style="font-size:10px;color:#94a3b8;margin-bottom:4px;" class="mono">-</div>
      <div id="route-list" class="route-list"></div>
    </div>

    <!-- Selected Route Field Card -->
    <div class="card" id="detail-card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
          <span id="d-code" class="rt-code mono" style="font-size:13px;">-</span>
          <span id="d-mo-badge" class="tag tag-mo4">-</span>
          <span id="d-role-tag" class="tag">-</span>
        </div>
        <span id="d-zone" style="font-size:10px;color:#94a3b8;">-</span>
      </div>
      <h2 id="d-name" style="margin:6px 0 2px;font-size:14px;font-weight:800;color:#fff;">-</h2>
      <div id="d-moref" style="font-size:11px;color:#94a3b8;">-</div>

      <div class="metrics-grid">
        <div class="metric-box"><span class="metric-lbl">OSM Dist</span><span id="d-km" class="metric-val mono">-</span></div>
        <div class="metric-box"><span class="metric-lbl">Unpaved</span><span id="d-unp" class="metric-val mono" style="color:#fb923c;">-</span></div>
        <div class="metric-box"><span class="metric-lbl">Est. Drive</span><span id="d-hr" class="metric-val mono" style="color:#34d399;">-</span></div>
        <div class="metric-box"><span class="metric-lbl">Max Ele</span><span id="d-ele" class="metric-val mono" style="color:#7dd3fc;">-</span></div>
        <div class="metric-box"><span class="metric-lbl">Fuel Gap</span><span id="d-fuel" class="metric-val mono" style="color:#fda4af;">-</span></div>
      </div>

      <!-- Visual 3-Way Terrain Mix Guide -->
      <div style="background:#020617;border:1px solid #1e293b;border-radius:8px;padding:6px 8px;margin-bottom:8px;">
        <div style="display:flex;justify-content:space-between;font-size:10px;color:#94a3b8;margin-bottom:4px;">
          <span>Terrain Mix (Rough Est.)</span>
          <span id="d-terrain-txt" class="mono" style="color:#cbd5e1;">-</span>
        </div>
        <div id="d-terrain-bar"></div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;font-size:10px;color:#94a3b8;margin-top:4px;">
          <span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:#64748b;margin-right:3px;"></span>🛣️ Tarmac</span>
          <span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:#c2410c;margin-right:3px;"></span>🪨 Trail / Pan</span>
          <span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:#fbbf24;margin-right:3px;"></span>🏜️ Sand / Dunes</span>
        </div>
      </div>

      <!-- Pure-SVG SRTM Elevation Graph (Zero external deps) -->
      <div style="background:#020617;border:1px solid #1e293b;border-radius:8px;padding:6px;">
        <div style="display:flex;justify-content:space-between;font-size:10px;color:#94a3b8;margin-bottom:3px;">
          <span>📈 SRTM Elevation Profile</span>
          <span id="d-ele-range" class="mono">-</span>
        </div>
        <svg id="d-ele-svg" viewBox="0 0 400 84" width="100%" height="78" style="display:block;"></svg>
      </div>

      <p id="d-summary" style="margin:8px 0 0;font-size:11.5px;color:#cbd5e1;"></p>
      <div id="d-notes" class="notes-box"></div>

      <div style="margin-top:8px;font-size:10.5px;">
        <div style="color:#94a3b8;font-weight:700;">🚪 Ways Off (Off-Ramps):</div>
        <div id="d-offramps" class="link-pills"></div>
        <div style="color:#94a3b8;font-weight:700;margin-top:6px;">↩️ Back On Track (Re-Entries):</div>
        <div id="d-reentries" class="link-pills"></div>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:10px;padding-top:8px;border-top:1px solid #1e293b;">
        <button class="btn btn-emerald" style="justify-content:center;" onclick="addSelectedToDetour()">➕ Add to Detour Builder</button>
        <button class="btn btn-amber" style="justify-content:center;" onclick="downloadSingleRouteGPX()">📥 Download Track GPX</button>
      </div>
    </div>

    <!-- Custom Detour / Bailout Stitcher -->
    <div class="card builder-card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
        <div>
          <div style="font-size:11px;font-weight:800;color:#5eead4;text-transform:uppercase;">🛠️ Custom Detour / Bailout Builder</div>
          <div style="font-size:10px;color:#94a3b8;">Chain pistes &amp; tarmac escapes offline and export one GPX</div>
        </div>
        <button class="btn" style="padding:3px 7px;font-size:10px;" onclick="clearDetour()">Clear</button>
      </div>

      <div id="builder-list" style="display:flex;flex-direction:column;gap:4px;margin:8px 0;"></div>

      <div style="display:flex;justify-content:space-between;align-items:center;font-size:11px;background:#020617;border:1px solid #1e293b;border-radius:7px;padding:6px 8px;">
        <span class="mono" id="builder-stats">0 tracks • 0 km</span>
        <span class="mono" id="builder-dl-status" style="font-weight:700;color:#34d399;">Jan Daylight: 10.5h</span>
      </div>
      <div id="builder-terrain-wrap" style="margin-top:5px;"></div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:7px;">
        <button class="btn" style="justify-content:center;" onclick="zoomDetourChain()">🎯 Preview on Map</button>
        <button class="btn btn-emerald" style="justify-content:center;" onclick="exportDetourGPX()">📥 Export Stitched GPX</button>
      </div>
    </div>
  </aside>

  <!-- RIGHT MAP + PLAYBOOK COLUMN -->
  <section class="map-col">
    <div id="playbook-banner" class="playbook-panel hidden">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
        <div style="flex:1;min-width:260px;">
          <div style="display:flex;align-items:center;gap:6px;margin-bottom:3px;flex-wrap:wrap;">
            <span id="pb-badge" class="tag tag-avoid">-</span>
            <strong id="pb-title" style="font-size:13px;color:#fff;">-</strong>
            <span id="pb-flood-switch" class="hidden" style="display:inline-flex;gap:4px;">
              <button class="role-tab" id="pbf-rheris" onclick="showPlaybook('pb-rheris')">Rheris / Ramlia</button>
              <button class="role-tab" id="pbf-iriki" onclick="showPlaybook('pb-iriki')">Lake Iriki Pan</button>
            </span>
          </div>
          <div id="pb-trigger" style="font-size:11px;color:#fda4af;margin-bottom:4px;"></div>
          <ol id="pb-steps" style="margin:0;padding-left:18px;font-size:11px;color:#cbd5e1;"></ol>
        </div>
        <div style="display:flex;flex-direction:column;gap:5px;">
          <button class="btn btn-emerald" onclick="loadPlaybookIntoBuilder()">⚡ Load Escape Chain into Builder</button>
          <button class="btn" onclick="setScenario('none')">Dismiss Filter</button>
        </div>
      </div>
    </div>

    <div class="map-wrap">
      <div id="map"></div>
      <div class="map-legend">
        <div style="font-weight:800;color:#fff;border-bottom:1px solid #334155;padding-bottom:3px;margin-bottom:3px;">Piste Atlas Legend</div>
        <div class="leg-row"><span class="leg-line" style="background:#fbbf24;height:4px;"></span> Selected Route</div>
        <div class="leg-row"><span class="leg-line" style="background:#f97316;border-top:2px dashed #fdba74;"></span> MO4 / OSM Piste</div>
        <div class="leg-row"><span class="leg-line" style="background:#06b6d4;"></span> Official TMT v4.13 (A–Z)</div>
        <div class="leg-row"><span class="leg-line" style="background:#d946ef;"></span> Official H.A.T v2.27 (H0–H4)</div>
        <div class="leg-row"><span class="leg-line" style="background:#84cc16;"></span> Dakhla Challenge 2012 (Days 1–7)</div>
        <div class="leg-row"><span class="leg-line" style="background:#10b981;"></span> Bailout / Safe Escape</div>
        <div class="leg-row"><span class="leg-line" style="background:#38bdf8;"></span> All-Weather Tarmac Spine</div>
        <div class="leg-row"><span class="leg-line" style="background:#14b8a6;border-top:2px dashed #5eead4;"></span> Expedition Reference</div>
      </div>
    </div>

    <div class="card" style="font-size:11px;color:#94a3b8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;">
      <span><strong>Sources &amp; Credits:</strong> Official GPX tracks for <strong>Trans Morocco Trail (v4.13)</strong> &amp; <strong>High Atlas Traverse (v2.27)</strong> by <strong>Chris Scott &amp; Ed Gill</strong> (<a href="https://transmoroccotrail.org" target="_blank" style="color:#38bdf8;text-decoration:underline;">transmoroccotrail.org</a>, <a href="https://motorcycleadventures.eu/tmt/" target="_blank" style="color:#38bdf8;text-decoration:underline;">motorcycleadventures.eu</a>); Far West F1–F8 photo-verified from <em>Morocco Overland 4</em> pp. 266/268; <strong>Dakhla Challenge 2012</strong> 7-day GPS tracklog from <a href="https://www.google.com/maps/d/viewer?mid=1vLWhx7UDfmRdbj9lGgMLz1rURVw" target="_blank" rel="noopener noreferrer" style="color:#bef264;text-decoration:underline;">Google My Maps</a>; regional corridors routed via Valhalla OSM + SRTM (<a href="./llms.txt" style="color:#818cf8;text-decoration:underline;">llms.txt</a>).</span>
      <span class="mono">Offline Vector + PWA Ready</span>
    </div>
  </section>
</main>

<script>
// Embedded Leaflet 1.9.4 JS (Offline-Safe)
__LEAFLET_JS__
</script>

<script>
const ATLAS = __ATLAS_JSON__;
const ROUTES = ATLAS.routes;
const ROUTES_BY_ID = Object.fromEntries(ROUTES.map(r => [r.id, r]));
const PLAYBOOKS_BY_ID = Object.fromEntries(ATLAS.playbooks.map(pb => [pb.id, pb]));
const SCEN_TO_PB = { snow: "pb-snow", flood: "pb-rheris", military: "pb-military", tide: "pb-tide", time: "pb-speed" };

let map;
let tileLayerOnline = null;
let offlineLandGroup = L.layerGroup();
let hubsGroup = L.layerGroup();
let poisGroup = L.layerGroup();
let overlayGroup = L.layerGroup();
let routesGroup = L.layerGroup();
let builderGroup = L.layerGroup();

let selectedId = "F6-ASSA-SMARA";
let activeScenario = "none";
let activePlaybookId = "pb-snow";
let activeRoleFilter = "all";
let activeOverlay = "hybrid";
let visibleSources = { mo4_osm: true, tmt: true, hat: true, dakhla2012: true };
let showFieldPois = false;
let detourChain = [];

const TILE_URLS = {
  topo: { url: "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", attr: "OSM + SRTM | OpenTopoMap", maxZoom: 17 },
  sat: { url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", attr: "Esri World Imagery", maxZoom: 18 },
  osm: { url: "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", attr: "OpenStreetMap", maxZoom: 19 }
};

document.addEventListener("DOMContentLoaded", () => {
  initCountsAndZones();
  initMap();
  updateNetStatus();
  window.addEventListener("online", updateNetStatus);
  window.addEventListener("offline", updateNetStatus);

  renderOverlay();
  renderAllRoutes();
  renderRouteList();
  const _params = new URLSearchParams(location.search);
  const _srcParam = _params.get("source");
  const _rtParam = _params.get("route");
  if (_srcParam === "dakhla2012") {
    setRoleFilter("dakhla2012");
    selectRoute("DC12-D1", false);
    fitFilteredRoutes();
  } else if (_rtParam && ROUTES_BY_ID[_rtParam]) {
    selectRoute(_rtParam, true);
  } else {
    selectRoute("F6-ASSA-SMARA", true);
  }
  renderBuilder();

  if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
});

function initCountsAndZones() {
  const cMo4 = ROUTES.filter(r => r.source === "mo4_osm").length;
  const cTmt = ROUTES.filter(r => r.source === "tmt").length;
  const cHat = ROUTES.filter(r => r.source === "hat").length;
  const cDc12 = ROUTES.filter(r => r.source === "dakhla2012").length;
  const cPois = (ATLAS.field_pois || []).length;

  document.getElementById("hdr-route-badge").textContent = `Offline Piste Atlas • ${ROUTES.length} Routes`;
  document.getElementById("btn-all-gpx").textContent = `📥 All ${ROUTES.length} GPX`;
  document.getElementById("src-mo4_osm").textContent = `🟠 MO4/OSM (${cMo4})`;
  document.getElementById("src-tmt").textContent = `🩵 TMT v4.13 (${cTmt})`;
  document.getElementById("src-hat").textContent = `🟣 H.A.T v2.27 (${cHat})`;
  document.getElementById("src-dakhla2012").textContent = `🟩 Dakhla '12 (${cDc12})`;
  document.getElementById("src-pois").textContent = `⚠️ POIs (${cPois})`;
  document.getElementById("tab-all").textContent = `All (${ROUTES.length})`;
  document.getElementById("tab-tmt").textContent = `TMT (${cTmt})`;
  document.getElementById("tab-hat").textContent = `H.A.T (${cHat})`;
  document.getElementById("tab-dakhla2012").textContent = `Dakhla '12 (${cDc12})`;

  const sel = document.getElementById("zone-select");
  const zoneCounts = new Map();
  ROUTES.forEach(r => zoneCounts.set(r.zone, (zoneCounts.get(r.zone) || 0) + 1));
  sel.innerHTML = `<option value="all">All Regions + TMT/H.A.T/Dakhla '12 (${ROUTES.length})</option>`;
  for (const [z, cnt] of zoneCounts.entries()) {
    const opt = document.createElement("option");
    opt.value = z;
    opt.textContent = `${z} (${cnt})`;
    sel.appendChild(opt);
  }
}

function updateNetStatus() {
  const el = document.getElementById("net-status");
  if (navigator.onLine) {
    el.textContent = "🟢 Online + Offline Vector Ready";
    el.className = "status-chip";
  } else {
    el.textContent = "✈️ Offline Mode (Vector Basemap Active)";
    el.className = "status-chip offline";
    document.getElementById("layer-select").value = "offline";
    switchBaseLayer("offline");
  }
}

function initMap() {
  map = L.map("map", { center: [29.6, -7.8], zoom: 6, preferCanvas: true });
  buildOfflineVectorLayer();
  buildFieldPoisLayer();
  overlayGroup.addTo(map);
  routesGroup.addTo(map);
  builderGroup.addTo(map);
  hubsGroup.addTo(map);

  if (navigator.onLine) {
    switchBaseLayer("topo");
  } else {
    document.getElementById("layer-select").value = "offline";
    switchBaseLayer("offline");
  }
}

function buildOfflineVectorLayer() {
  offlineLandGroup.clearLayers();
  hubsGroup.clearLayers();
  // Graticule lines every 2 degrees
  for (let lat = 22; lat <= 36; lat += 2) {
    L.polyline([[lat, -17.5], [lat, -1.5]], { color: "#0f1e36", weight: 1, interactive: false }).addTo(offlineLandGroup);
  }
  for (let lon = -16; lon <= -2; lon += 2) {
    L.polyline([[21.5, lon], [36.0, lon]], { color: "#0f1e36", weight: 1, interactive: false }).addTo(offlineLandGroup);
  }
  // Coastline / country outlines
  (ATLAS.basemap.outlines || []).forEach(poly => {
    L.polygon(poly.coords, {
      color: "#334155", weight: 1.4, fillColor: "#0f172a", fillOpacity: 0.72, interactive: false
    }).addTo(offlineLandGroup);
  });
  // Major paved tarmac network spines
  (ATLAS.basemap.spines || []).forEach(sp => {
    L.polyline(sp.coords, { color: "#1e3a5f", weight: 2, opacity: 0.85, interactive: false }).addTo(offlineLandGroup);
  });
  // Hubs & waypoints (always visible across online & offline modes)
  const kindColors = { fuel: "#ef4444", camp: "#f59e0b", pass: "#38bdf8", frontier: "#a855f7" };
  ATLAS.hubs.forEach(h => {
    const m = L.circleMarker([h.lat, h.lon], {
      radius: h.kind === "pass" ? 4.5 : 4,
      color: "#020617", weight: 1.5,
      fillColor: kindColors[h.kind] || "#cbd5e1", fillOpacity: 0.92
    });
    m.bindTooltip(`<b>${h.name}</b><br>${h.note}`, { direction: "top" });
    m.addTo(hubsGroup);
  });
}

function buildFieldPoisLayer() {
  poisGroup.clearLayers();
  (ATLAS.field_pois || []).forEach(p => {
    const isHaz = p.kind === "hazard";
    const m = L.circleMarker([p.lat, p.lon], {
      radius: isHaz ? 4 : 3.5,
      color: "#020617",
      weight: 1,
      fillColor: isHaz ? "#fb7185" : "#22c55e",
      fillOpacity: 0.9
    });
    m.bindTooltip(`<b>[${p.src} ${isHaz ? "⚠️ Hazard" : "⛽ Fuel"}]</b> ${p.name}`, { direction: "top" });
    m.addTo(poisGroup);
  });
}

function toggleSource(src) {
  visibleSources[src] = !visibleSources[src];
  const el = document.getElementById(`src-${src}`);
  el.className = visibleSources[src] ? "chip active-overlay" : "chip";
  renderAllRoutes();
}

function toggleFieldPois() {
  showFieldPois = !showFieldPois;
  const el = document.getElementById("src-pois");
  el.className = showFieldPois ? "chip active-scen" : "chip";
  if (showFieldPois) poisGroup.addTo(map);
  else map.removeLayer(poisGroup);
}

function switchBaseLayer(key) {
  if (tileLayerOnline) {
    map.removeLayer(tileLayerOnline);
    tileLayerOnline = null;
  }
  if (key === "offline" || !TILE_URLS[key]) {
    if (!map.hasLayer(offlineLandGroup)) {
      offlineLandGroup.addTo(map);
    }
    return;
  }
  if (map.hasLayer(offlineLandGroup)) {
    map.removeLayer(offlineLandGroup);
  }
  const spec = TILE_URLS[key];
  tileLayerOnline = L.tileLayer(spec.url, { maxZoom: spec.maxZoom, attribution: spec.attr });
  tileLayerOnline.on("tileerror", () => {
    if (!map.hasLayer(offlineLandGroup)) {
      offlineLandGroup.addTo(map);
    }
  });
  tileLayerOnline.addTo(map);
  tileLayerOnline.bringToBack();
}

function getScenarioRule(route) {
  if (activeScenario === "none") return "normal";
  if (activeScenario === "snow") {
    if (route.hazards.includes("snow") || route.max_ele_m >= 1800) return "avoid";
    if (route.role === "tarmac_escape" || (route.role === "bailout" && route.max_ele_m < 1800)) return "safe";
  } else if (activeScenario === "flood") {
    if (route.role === "tarmac_escape" || route.id === "S-IRIKI-NORTH-RIM" || route.id === "S-TAFRAOUTE-ALNIF") return "safe";
    if (route.hazards.includes("flood")) return "avoid";
  } else if (activeScenario === "military") {
    if (route.id === "F6-ASSA-SMARA" || route.hazards.includes("military")) {
      return route.role === "bailout" ? "safe" : "avoid";
    }
    if (route.id === "F5-MSIED-TANTAN" || route.id === "F1-GUELMIM-ASSA" || route.id === "F-KHENIFISS" || route.id === "DS-N1-SPINE") return "safe";
  } else if (activeScenario === "tide") {
    if (route.hazards.includes("tide")) return "avoid";
    if (route.id === "F-KHENIFISS" || route.id === "DS-N1-SPINE" || route.id === "DS-IMLILI") return "safe";
  } else if (activeScenario === "time") {
    if (route.unpaved_km > 60) return "avoid";
    if (route.role === "tarmac_escape" || route.role === "bailout") return "safe";
  }
  return "normal";
}

function showPlaybook(pbId) {
  const pb = PLAYBOOKS_BY_ID[pbId];
  if (!pb) return;
  activePlaybookId = pbId;
  document.getElementById("pb-badge").textContent = pb.badge;
  document.getElementById("pb-title").textContent = pb.title;
  document.getElementById("pb-trigger").textContent = `Trigger: ${pb.trigger}`;
  document.getElementById("pb-steps").innerHTML = pb.steps.map(s => `<li>${s}</li>`).join("");
  const fsw = document.getElementById("pb-flood-switch");
  if (activeScenario === "flood") {
    fsw.classList.remove("hidden");
    document.getElementById("pbf-rheris").classList.toggle("active", pbId === "pb-rheris");
    document.getElementById("pbf-iriki").classList.toggle("active", pbId === "pb-iriki");
  } else {
    fsw.classList.add("hidden");
  }
}

function setScenario(scen) {
  activeScenario = scen;
  document.querySelectorAll("[id^='scen-']").forEach(el => {
    el.className = "chip";
  });
  const btn = document.getElementById(`scen-${scen}`);
  if (btn) btn.className = scen === "none" ? "chip active-normal" : "chip active-scen";

  const banner = document.getElementById("playbook-banner");
  if (scen === "none" || !SCEN_TO_PB[scen]) {
    banner.classList.add("hidden");
  } else {
    banner.classList.remove("hidden");
    showPlaybook(SCEN_TO_PB[scen]);
  }

  renderAllRoutes();
  renderRouteList();
}

function loadPlaybookIntoBuilder() {
  const pb = PLAYBOOKS_BY_ID[activePlaybookId];
  if (!pb) return;
  detourChain = pb.chain.filter(id => ROUTES_BY_ID[id]);
  renderBuilder();
  zoomDetourChain();
}

function setOverlay(ov) {
  activeOverlay = ov;
  document.querySelectorAll("[id^='ov-']").forEach(el => { el.className = "chip"; });
  const btn = document.getElementById(`ov-${ov}`);
  if (btn) btn.className = "chip active-overlay";
  renderOverlay();
}

function renderOverlay() {
  overlayGroup.clearLayers();
  if (activeOverlay === "none" || !ATLAS.overlays[activeOverlay]) return;
  ATLAS.overlays[activeOverlay].forEach(d => {
    L.polyline(d.coords, {
      color: "#14b8a6", weight: 5, opacity: 0.35, dashArray: "10, 6"
    }).bindTooltip(`Active Expedition Overlay (${activeOverlay}) Day ${d.day}: ${d.name}`).addTo(overlayGroup);
  });
}

function getFilteredRoutes() {
  const q = (document.getElementById("search-input").value || "").trim().toLowerCase();
  const zoneVal = (document.getElementById("zone-select").value || "all");
  return ROUTES.filter(rt => {
    if (zoneVal !== "all" && rt.zone !== zoneVal) return false;
    if (activeRoleFilter === "mo4" && rt.mo_badge !== "MO4 Photo-Verified") return false;
    else if (activeRoleFilter === "tmt" && rt.source !== "tmt") return false;
    else if (activeRoleFilter === "hat" && rt.source !== "hat") return false;
    else if (activeRoleFilter === "dakhla2012" && rt.source !== "dakhla2012") return false;
    else if (!["all", "mo4", "tmt", "hat", "dakhla2012"].includes(activeRoleFilter) && rt.role !== activeRoleFilter) return false;
    if (q) {
      const hay = `${rt.id} ${rt.code} ${rt.name} ${rt.mo_ref} ${rt.zone} ${rt.summary} ${rt.field_notes}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function calcTerrainMixFromKm(tarmacKm, trailKm, sandKm) {
  const tar = Math.max(0, +tarmacKm.toFixed(1));
  const trl = Math.max(0, +trailKm.toFixed(1));
  const snd = Math.max(0, +sandKm.toFixed(1));
  const tot = tar + trl + snd;
  if (tot <= 0.01) {
    return { tarmacKm: 0, trailKm: 0, sandKm: 0, tarmacPct: 100, trailPct: 0, sandPct: 0 };
  }
  let pTar = Math.round((100 * tar) / tot);
  const pSnd = Math.round((100 * snd) / tot);
  const pTrl = Math.max(0, 100 - pTar - pSnd);
  if (pTar + pTrl + pSnd !== 100) pTar = Math.max(0, 100 - pTrl - pSnd);
  return { tarmacKm: tar, trailKm: trl, sandKm: snd, tarmacPct: pTar, trailPct: pTrl, sandPct: pSnd };
}

function getRouteTerrainMix(rt) {
  const unp = Math.max(0, rt.unpaved_km || 0);
  const pav = Math.max(0, (rt.total_km || 0) - unp);
  if (unp <= 0.01) return calcTerrainMixFromKm(pav, 0, 0);
  const tags = rt.surface_tags || [];
  let sandShare = 0.0;
  if (tags.includes("sand")) {
    if (tags.length === 1) sandShare = 0.85;
    else if (tags.includes("tidal")) sandShare = 0.80;
    else sandShare = 0.60;
  } else if (tags.includes("chott")) {
    sandShare = 0.25;
  }
  const snd = unp * sandShare;
  const trl = unp - snd;
  return calcTerrainMixFromKm(pav, trl, snd);
}

function renderTerrainBarHTML(mix, heightPx = 5) {
  const tip = `Tarmac ${mix.tarmacPct}% (${mix.tarmacKm}km) | Trail ${mix.trailPct}% (${mix.trailKm}km) | Sand ${mix.sandPct}% (${mix.sandKm}km)`;
  return `<div style="display:flex;width:100%;height:${heightPx}px;border-radius:99px;overflow:hidden;background:#1e293b;" title="${tip}">`
    + (mix.tarmacPct > 0 ? `<div style="width:${mix.tarmacPct}%;background:#64748b;"></div>` : "")
    + (mix.trailPct > 0 ? `<div style="width:${mix.trailPct}%;background:#c2410c;"></div>` : "")
    + (mix.sandPct > 0 ? `<div style="width:${mix.sandPct}%;background:#fbbf24;"></div>` : "")
    + `</div>`;
}

function onFilterChange() {
  renderRouteList();
  renderAllRoutes();
}

function roleColor(rt) {
  if (rt.source === "tmt") return rt.role === "bailout" ? "#10b981" : "#06b6d4";
  if (rt.source === "hat") return rt.role === "bailout" ? "#10b981" : "#d946ef";
  if (rt.source === "dakhla2012") return rt.role === "bailout" ? "#10b981" : "#84cc16";
  if (rt.role === "primary_piste") return "#f97316";
  if (rt.role === "bailout") return "#10b981";
  if (rt.role === "tarmac_escape") return "#38bdf8";
  return "#a855f7";
}

function renderAllRoutes() {
  routesGroup.clearLayers();
  const isolate = document.getElementById("isolate-map-cb").checked;
  const allowedIds = isolate ? new Set(getFilteredRoutes().map(r => r.id)) : null;

  ROUTES.forEach(rt => {
    const isSel = rt.id === selectedId;
    if (!isSel) {
      if (!visibleSources[rt.source]) return;
      if (allowedIds && !allowedIds.has(rt.id)) return;
    }
    const status = getScenarioRule(rt);
    let color = roleColor(rt);
    let weight = isSel ? 5.5 : (rt.source === "mo4_osm" ? 2.5 : 2.8);
    let opacity = isSel ? 1.0 : (rt.source === "mo4_osm" ? 0.65 : 0.78);
    let dashArray = (rt.role === "primary_piste" && rt.source === "mo4_osm") ? "7, 5" : (rt.role === "bonus_loop" ? "4, 4" : null);

    if (status === "avoid") {
      color = "#f43f5e"; dashArray = "5, 6"; opacity = isSel ? 1.0 : 0.78;
    } else if (status === "safe") {
      color = "#10b981"; weight = isSel ? 5.5 : 3.8; opacity = 0.95; dashArray = null;
    }
    if (isSel) {
      L.polyline(rt.coords_ele.map(c => [c[0], c[1]]), {
        color: "#020617", weight: 8, opacity: 0.85
      }).addTo(routesGroup);
      color = "#fbbf24";
    }
    const line = L.polyline(rt.coords_ele.map(c => [c[0], c[1]]), {
      color, weight, opacity, dashArray
    });
    line.on("click", () => selectRoute(rt.id, false));
    line.bindTooltip(`<b>${rt.code}</b> — ${rt.name} (${rt.total_km} km | ${rt.unpaved_km} dirts)`, { sticky: true });
    line.addTo(routesGroup);
  });
}

function setRoleFilter(role) {
  activeRoleFilter = role;
  document.querySelectorAll(".role-tab").forEach(el => el.classList.remove("active"));
  document.getElementById(`tab-${role}`).classList.add("active");
  onFilterChange();
}

function renderRouteList() {
  const container = document.getElementById("route-list");
  container.innerHTML = "";
  const filtered = getFilteredRoutes();
  const totKm = filtered.reduce((s, r) => s + r.total_km, 0);
  document.getElementById("route-list-count").textContent =
    `Showing ${filtered.length} / ${ROUTES.length} routes • ${Math.round(totKm).toLocaleString()} cumulative km`;

  if (!filtered.length) {
    container.innerHTML = `<div style="padding:12px;font-size:11px;color:#94a3b8;text-align:center;">No matching pistes found.</div>`;
    return;
  }

  filtered.forEach(rt => {
    const status = getScenarioRule(rt);
    const btn = document.createElement("button");
    btn.className = "route-item" + (rt.id === selectedId ? " selected" : "") + (status === "avoid" ? " hazard-hit" : (status === "safe" ? " safe-rec" : ""));
    btn.onclick = () => selectRoute(rt.id, true);

    const roleTagCls = rt.role === "primary_piste" ? "tag-primary" : (rt.role === "bailout" ? "tag-bailout" : (rt.role === "tarmac_escape" ? "tag-tarmac" : "tag-bonus"));
    const srcBadge = rt.source === "tmt" ? `<span class="tag tag-tarmac">TMT</span>` : (rt.source === "hat" ? `<span class="tag tag-bonus">H.A.T</span>` : (rt.source === "dakhla2012" ? `<span class="tag tag-dc12">DC '12</span>` : ""));
    const statusBadge = status === "avoid" ? `<span class="tag tag-avoid">AVOID</span>` : (status === "safe" ? `<span class="tag tag-safe">SAFE</span>` : "");

    const mix = getRouteTerrainMix(rt);
    btn.innerHTML = `
      <div class="rt-top">
        <div style="display:flex;align-items:center;gap:4px;flex-wrap:wrap;">
          <span class="rt-code mono">${rt.code}</span>
          ${srcBadge}
          <span class="tag ${roleTagCls}">${rt.role.replace("_", " ")}</span>
          ${statusBadge}
        </div>
        <span class="mono" style="color:#94a3b8;white-space:nowrap;">${rt.total_km}km</span>
      </div>
      <div class="rt-name">${rt.name}</div>
      ${renderTerrainBarHTML(mix, 4)}
    `;
    container.appendChild(btn);
  });
}

function selectRoute(id, doZoom = true) {
  const rt = ROUTES_BY_ID[id];
  if (!rt) return;
  selectedId = id;
  renderRouteList();
  renderAllRoutes();

  document.getElementById("d-code").textContent = rt.code;
  const moEl = document.getElementById("d-mo-badge");
  moEl.textContent = rt.mo_badge;
  moEl.className = rt.mo_badge === "MO4 Photo-Verified" ? "tag tag-mo4" : (rt.source === "dakhla2012" ? "tag tag-dc12" : "tag tag-tarmac");

  const roleEl = document.getElementById("d-role-tag");
  roleEl.textContent = rt.role.replace("_", " ");
  roleEl.className = "tag " + (rt.role === "primary_piste" ? "tag-primary" : (rt.role === "bailout" ? "tag-bailout" : (rt.role === "tarmac_escape" ? "tag-tarmac" : "tag-bonus")));

  document.getElementById("d-zone").textContent = rt.zone;
  document.getElementById("d-name").textContent = rt.name;
  document.getElementById("d-moref").textContent = rt.mo_ref;

  document.getElementById("d-km").textContent = `${rt.total_km} km`;
  document.getElementById("d-unp").textContent = `${rt.unpaved_km} km`;
  document.getElementById("d-hr").textContent = `~${rt.est_hr}h`;
  document.getElementById("d-ele").textContent = `${rt.max_ele_m}m`;
  document.getElementById("d-fuel").textContent = `${rt.fuel_gap_km} km`;

  const mix = getRouteTerrainMix(rt);
  document.getElementById("d-terrain-txt").textContent =
    `${mix.tarmacPct}%T (${mix.tarmacKm}km) • ${mix.trailPct}%Tr (${mix.trailKm}km) • ${mix.sandPct}%S (${mix.sandKm}km)`;
  document.getElementById("d-terrain-bar").innerHTML = renderTerrainBarHTML(mix, 9);

  document.getElementById("d-summary").textContent = rt.summary;
  document.getElementById("d-notes").textContent = `⚠️ ${rt.field_notes}`;

  renderEleSVG(rt);

  const renderLinks = (ids, containerId) => {
    const el = document.getElementById(containerId);
    if (!ids || !ids.length) {
      el.innerHTML = `<span style="font-size:10px;color:#64748b;">Terminal / coastal terminus</span>`;
      return;
    }
    el.innerHTML = ids.filter(cid => ROUTES_BY_ID[cid]).map(cid => {
      const target = ROUTES_BY_ID[cid];
      return `<button class="link-pill" onclick="selectRoute('${cid}', true)">${target.code} (${target.total_km}km) &rarr;</button>`;
    }).join("");
  };
  renderLinks(rt.off_ramps, "d-offramps");
  renderLinks(rt.re_entries, "d-reentries");

  if (doZoom) {
    map.flyToBounds(L.latLngBounds(rt.coords_ele.map(c => [c[0], c[1]])), { padding: [36, 36], duration: 0.7 });
  }
}

function renderEleSVG(rt) {
  const svg = document.getElementById("d-ele-svg");
  const pts = rt.coords_ele;
  const eles = pts.map(p => p[2]);
  const minE = Math.min(0, ...eles);
  const maxE = Math.max(200, ...eles) * 1.08;
  document.getElementById("d-ele-range").textContent = `${rt.min_ele_m}..${rt.max_ele_m}m (+${rt.ascent_m}m)`;

  const W = 400, H = 84, pL = 34, pR = 8, pT = 8, pB = 14;
  const pw = W - pL - pR, ph = H - pT - pB;
  const mapX = i => pL + (i / Math.max(1, pts.length - 1)) * pw;
  const mapY = e => pT + ph - ((e - minE) / Math.max(1, maxE - minE)) * ph;

  const linePts = pts.map((p, i) => `${mapX(i).toFixed(1)},${mapY(p[2]).toFixed(1)}`).join(" ");
  const areaPts = `${pL},${pT + ph} ${linePts} ${pL + pw},${pT + ph}`;

  let snowHtml = "";
  if (maxE >= 1800) {
    const sy = mapY(1800).toFixed(1);
    snowHtml = `<line x1="${pL}" y1="${sy}" x2="${pL + pw}" y2="${sy}" stroke="#38bdf8" stroke-width="1" stroke-dasharray="4,3"/>
                <text x="${pL + pw - 2}" y="${Math.max(10, sy - 3)}" fill="#7dd3fc" font-size="8" text-anchor="end">1,800m snowline</text>`;
  }

  svg.innerHTML = `
    <defs>
      <linearGradient id="eleGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.45"/>
        <stop offset="100%" stop-color="#f97316" stop-opacity="0.04"/>
      </linearGradient>
    </defs>
    <line x1="${pL}" y1="${pT + ph}" x2="${pL + pw}" y2="${pT + ph}" stroke="#1e293b" stroke-width="1"/>
    <line x1="${pL}" y1="${pT}" x2="${pL + pw}" y2="${pT}" stroke="#1e293b" stroke-width="1"/>
    ${snowHtml}
    <polygon points="${areaPts}" fill="url(#eleGrad)"/>
    <polyline points="${linePts}" fill="none" stroke="#fbbf24" stroke-width="2"/>
    <text x="2" y="${pT + 6}" fill="#64748b" font-size="8">${Math.round(maxE)}m</text>
    <text x="2" y="${pT + ph}" fill="#64748b" font-size="8">${Math.round(minE)}m</text>
    <text x="${pL}" y="${H - 2}" fill="#94a3b8" font-size="8">0 km</text>
    <text x="${pL + pw}" y="${H - 2}" fill="#94a3b8" font-size="8" text-anchor="end">${rt.total_km} km</text>
  `;
}

function fitFilteredRoutes() {
  const list = getFilteredRoutes();
  const rts = list.length ? list : ROUTES;
  const pts = rts.flatMap(r => r.coords_ele.map(c => [c[0], c[1]]));
  if (pts.length) map.flyToBounds(L.latLngBounds(pts), { padding: [20, 20], duration: 0.8 });
}

function downloadFilteredGPX() {
  const rts = getFilteredRoutes();
  if (!rts.length) { alert("No matching routes in filter."); return; }
  const gpx = buildGPXFromRoutes(rts, `Morocco Overland Filtered (${rts.length} Routes)`, true);
  triggerBlobDownload(gpx, `Morocco_Overland_Filtered_${rts.length}.gpx`);
}

/* Custom Detour Builder */
function addSelectedToDetour() {
  if (!detourChain.includes(selectedId)) {
    detourChain.push(selectedId);
  }
  renderBuilder();
}

function removeDetourIdx(idx) {
  detourChain.splice(idx, 1);
  renderBuilder();
}

function clearDetour() {
  detourChain = [];
  renderBuilder();
}

function renderBuilder() {
  const list = document.getElementById("builder-list");
  builderGroup.clearLayers();
  if (!detourChain.length) {
    list.innerHTML = `<div style="font-size:11px;color:#64748b;padding:4px 0;">Empty — click "➕ Add to Detour Builder" on any piste or load a Playbook chain above.</div>`;
    document.getElementById("builder-stats").textContent = "0 tracks • 0 km";
    document.getElementById("builder-dl-status").textContent = "Jan Daylight: 10.5h";
    document.getElementById("builder-dl-status").style.color = "#34d399";
    document.getElementById("builder-terrain-wrap").innerHTML = "";
    return;
  }

  let totKm = 0, unpKm = 0, totHr = 0;
  let sumTar = 0, sumTrl = 0, sumSnd = 0;
  list.innerHTML = "";
  detourChain.forEach((id, i) => {
    const rt = ROUTES_BY_ID[id];
    if (!rt) return;
    totKm += rt.total_km;
    unpKm += rt.unpaved_km;
    totHr += rt.est_hr;
    const m = getRouteTerrainMix(rt);
    sumTar += m.tarmacKm;
    sumTrl += m.trailKm;
    sumSnd += m.sandKm;

    L.polyline(rt.coords_ele.map(c => [c[0], c[1]]), {
      color: "#2dd4bf", weight: 6, opacity: 0.85
    }).addTo(builderGroup);

    const row = document.createElement("div");
    row.className = "builder-item";
    row.innerHTML = `
      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"><b style="color:#5eead4;">${i + 1}. ${rt.code}</b> — ${rt.total_km}km (~${rt.est_hr}h)</span>
      <button class="btn" style="padding:1px 6px;font-size:10px;" onclick="removeDetourIdx(${i})">&times;</button>
    `;
    list.appendChild(row);
  });

  document.getElementById("builder-stats").textContent =
    `${detourChain.length} seg • ${totKm.toFixed(1)} km (${unpKm.toFixed(1)} dirt) • ~${totHr.toFixed(1)}h`;
  const comboMix = calcTerrainMixFromKm(sumTar, sumTrl, sumSnd);
  document.getElementById("builder-terrain-wrap").innerHTML =
    renderTerrainBarHTML(comboMix, 6)
    + `<div class="mono" style="font-size:10px;color:#94a3b8;margin-top:3px;">Combined Mix: ${comboMix.tarmacPct}% tarmac • ${comboMix.trailPct}% trail • ${comboMix.sandPct}% sand</div>`;
  const dl = document.getElementById("builder-dl-status");
  if (totHr > 10.5) {
    dl.textContent = `⚠️ ${totHr.toFixed(1)}h > 10.5h (Split 2 Days!)`;
    dl.style.color = "#fb7185";
  } else {
    dl.textContent = `✅ Fits 10.5h Jan Day (${totHr.toFixed(1)}h)`;
    dl.style.color = "#34d399";
  }
}

function zoomDetourChain() {
  if (!detourChain.length) return;
  const pts = detourChain.flatMap(id => (ROUTES_BY_ID[id] ? ROUTES_BY_ID[id].coords_ele.map(c => [c[0], c[1]]) : []));
  if (pts.length) map.flyToBounds(L.latLngBounds(pts), { padding: [30, 30], duration: 0.8 });
}

/* XML-Valid GPX Generation & Offline Save */
function xmlEsc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&apos;");
}

function buildGPXFromRoutes(rtList, title, includeHubs = false) {
  let xml = `<?xml version="1.0" encoding="UTF-8"?>\n`;
  xml += `<gpx version="1.1" creator="Morocco 2027 MO4 Piste Atlas" xmlns="http://www.topografix.com/GPX/1/1">\n`;
  xml += `  <metadata>\n    <name>${xmlEsc(title)}</name>\n  </metadata>\n`;
  if (includeHubs) {
    ATLAS.hubs.forEach(h => {
      xml += `  <wpt lat="${h.lat.toFixed(5)}" lon="${h.lon.toFixed(5)}">\n    <name>${xmlEsc(h.name)}</name>\n    <desc>${xmlEsc(h.note)}</desc>\n  </wpt>\n`;
    });
  }
  rtList.forEach((rt, idx) => {
    const nm = `${idx + 1}. ${rt.code}: ${rt.name} (${rt.total_km} km)`;
    xml += `  <trk>\n    <name>${xmlEsc(nm)}</name>\n    <trkseg>\n`;
    rt.coords_ele.forEach(c => {
      xml += `      <trkpt lat="${c[0].toFixed(5)}" lon="${c[1].toFixed(5)}"><ele>${c[2]}</ele></trkpt>\n`;
    });
    xml += `    </trkseg>\n  </trk>\n`;
  });
  xml += `</gpx>`;
  return xml;
}

function triggerBlobDownload(content, filename, mime = "application/gpx+xml") {
  const blob = content instanceof Blob ? content : new Blob([content], { type: mime });
  const u = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = u; a.download = filename;
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
  URL.revokeObjectURL(u);
}

function downloadSingleRouteGPX() {
  const rt = ROUTES_BY_ID[selectedId];
  if (!rt) return;
  const gpx = buildGPXFromRoutes([rt], `${rt.code} - ${rt.name}`, false);
  triggerBlobDownload(gpx, `MO4_${rt.id}.gpx`);
}

function exportDetourGPX() {
  if (!detourChain.length) {
    alert("Add at least 1 piste to the Custom Detour Builder first.");
    return;
  }
  const rts = detourChain.map(id => ROUTES_BY_ID[id]).filter(Boolean);
  const gpx = buildGPXFromRoutes(rts, `Morocco 2027 Custom Detour (${rts.map(r => r.code).join(" -> ")})`, true);
  triggerBlobDownload(gpx, "Morocco_2027_Custom_Detour.gpx");
}

function downloadAllAtlasGPX() {
  const gpx = buildGPXFromRoutes(ROUTES, `Morocco Overland — Chris Scott Piste Atlas (${ROUTES.length} Routes)`, true);
  triggerBlobDownload(gpx, "Morocco_Overland_Chris_Scott_OSM_Appendix.gpx");
}

async function saveOfflineHTML() {
  try {
    if (location.protocol.startsWith("http")) {
      const resp = await fetch("./morocco_overland_atlas.html");
      if (resp.ok) {
        triggerBlobDownload(await resp.blob(), "morocco_overland_atlas.html", "text/html");
        return;
      }
    }
  } catch (e) {}
  triggerBlobDownload("<!DOCTYPE html>\n" + document.documentElement.outerHTML, "morocco_overland_atlas.html", "text/html");
}
</script>
</body>
</html>
"""


def main():
    atlas = json.loads(ATLAS_JSON.read_text(encoding="utf-8"))
    gpx_xml = build_appendix_gpx(atlas)
    GPX_OUT.write_text(gpx_xml, encoding="utf-8")
    print(f"Validated & wrote Atlas Master GPX: {GPX_OUT} ({len(gpx_xml) // 1024} KB)")

    l_css = LEAFLET_CSS.read_text(encoding="utf-8")
    # Strip relative images/ URLs in CSS so standalone offline copy triggers zero 404s
    l_css = re.sub(r"background-image:\s*url\(images/[^)]+\);?", "background-image: none;", l_css)
    l_js = LEAFLET_JS.read_text(encoding="utf-8")
    atlas_js = json.dumps(atlas, separators=(",", ":")).replace("</", r"<\/")

    html_doc = (
        HTML_TEMPLATE
        .replace("__LEAFLET_CSS__", l_css)
        .replace("__LEAFLET_JS__", l_js)
        .replace("__ATLAS_JSON__", atlas_js)
    )
    HTML_OUT.write_text(html_doc, encoding="utf-8")
    print(f"Wrote standalone offline MO4 Piste Atlas HTML: {HTML_OUT} ({len(html_doc) // 1024} KB)")


if __name__ == "__main__":
    main()
