// Morocco 2027 Expedition — Offline PWA & Map Tile Service Worker
const CACHE_NAME = "morocco-2027-v12";
const TILE_CACHE = "morocco-2027-tiles-v1";

const PRECACHE_URLS = [
  "./",
  "./index.html",
  "./morocco_2027_osm_expedition_master.html",
  "./morocco_2027_osm_max_sand.html",
  "./morocco_2027_osm_hybrid_v3.html",
  "./morocco_overland_atlas.html",
  "./Morocco_2027_OSM_Master_Expedition.gpx",
  "./Morocco_2027_OSM_Max_Sand.gpx",
  "./Morocco_2027_OSM_Hybrid_v3.gpx",
  "./Morocco_Overland_Chris_Scott_OSM_Appendix.gpx",
  "./Dakhla_Challenge_2012.gpx",
  "./llms.txt",
  "./manifest.json",
  "./assets/leaflet.css",
  "./assets/leaflet.js"
];

const TILE_HOSTS = [
  "tile.opentopomap.org",
  "tile.openstreetmap.org",
  "server.arcgisonline.com",
  "openstreetmap.fr"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(PRECACHE_URLS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k !== CACHE_NAME && k !== TILE_CACHE)
            .map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(req).then((cached) => {
        const netFetch = fetch(req)
          .then((resp) => {
            if (resp && resp.ok) {
              const copy = resp.clone();
              caches.open(CACHE_NAME).then((c) => c.put(req, copy));
            }
            return resp;
          })
          .catch(() => cached || (req.mode === "navigate" ? caches.match("./index.html") : undefined));
        return cached || netFetch;
      })
    );
    return;
  }

  if (TILE_HOSTS.some((h) => url.hostname.endsWith(h))) {
    event.respondWith(
      caches.match(req).then((cached) => {
        if (cached) return cached;
        return fetch(req)
          .then((resp) => {
            if (resp && (resp.ok || resp.type === "opaque")) {
              const copy = resp.clone();
              caches.open(TILE_CACHE).then((c) => c.put(req, copy));
            }
            return resp;
          })
          .catch(() => cached);
      })
    );
  }
});
