# Leipzig Network Replay

A scheduled replay of Leipzig trams, buses and S-Bahn trains through a 3D model of the whole city, border to border, inspired by Amblo's Sheffield network-replay demo.
Yellow LVB tram/bus models and white S-Bahn Mitteldeutschland trains follow
OpenStreetMap track and road geometry with smooth, eased motion.

**Honesty label:** positions are *scheduled*, interpolated between stop
times along real track/road geometry. This is not GPS. (Sheffield buses are
recorded GPS from the UK Bus Open Data Service; Leipzig has no equivalent
open vehicle-position archive.) S-Bahn trains in the City Tunnel are shown as a translucent ghost with an
"in City Tunnel" tag.

## Run it

```bash
cd public
python3 -m http.server 8000
# open http://localhost:8000
```

Live: https://leipzig-network.vercel.app (Vercel project `leipzig-network`,
deployed from GitHub `chaitanyamalla/leipzig-network-opnv`).

Any static host works (Vercel, Netlify, GitHub Pages): deploy the `public/`
folder. It loads MapLibre GL, Three.js and OpenFreeMap tiles from CDNs, so
it needs internet access at runtime.

## Rebuild the data

```bash
mkdir -p data
# 1. DELFI local-transit GTFS (~295 MB, no shapes.txt) and regional rail (~9 MB)
curl -L -o data/nv_free_latest.zip https://download.gtfs.de/germany/nv_free/latest.zip
curl -L -o data/rv_free_latest.zip https://download.gtfs.de/germany/rv_free/latest.zip

# 2. Extract Leipzig tram/bus trips for the service date in build_data.py,
#    then merge S-Bahn Mitteldeutschland trips
python3 scripts/build_data.py
python3 scripts/add_sbahn.py

# 3. OSM track geometry via Overpass (tram + rail ways, Leipzig bbox),
#    then route every stop pair: A* on the track graphs for tram/S-Bahn,
#    OSRM driving routes for buses (cached, 1 request/sec)
python3 scripts/build_geometry.py
python3 scripts/compact_data.py   # intern repeated stops (7 MB -> 3 MB)
```

The nationwide local-transit `stop_times.txt` is ~1.5 GB uncompressed, so
`build_data.py` streams it twice. The full rebuild takes a few minutes,
plus ~7 minutes of polite OSRM requests on first run (cached afterwards in
`data/bus_segments_cache.json`).

Geometry coverage for Wed 16 Dec 2026: 730 of 755 stop-to-stop sections in
the model area routed along real geometry (tram 313/320, S-Bahn 43/47,
bus 374/388); the rest fall back to straight lines.

## What's in it

- One weekday (Wed 16 Dec 2026), 00:00–24:00, starting 08:00 at 5×
- 6,409 tram/bus trips + 460 S-Bahn trips (S1–S6, S5X)
- 3D vehicle models: yellow LVB trams (3 segments) and buses, white
  S-Bahn trains with green stripe; line pills above each vehicle
- Smooth motion: eased pull-away/braking along routed geometry, smoothed
  heading through curves
- Tram/bus/S-Bahn toggles with live counts, 1×–120× speeds, ±5 min,
  timeline slider with vehicles-per-15-min histogram
- Click a vehicle: line, destination, next stop, route highlight, follow-cam
- Camera presets incl. City Tunnel
- 3D extruded buildings (OpenMapTiles heights via OpenFreeMap positron style)

## Known limitations / next steps

1. **Scheduled only** — archive DELFI realtime trip updates
   (`realtime.gtfs.de`) for a full day and replay actual delays with a
   scheduled "ghost" vehicle for contrast.
2. **City Tunnel** — trains shown on the surface; a cutaway/ghost treatment
   for the tunnel section is the signature feature still to build.
3. **Buildings** — swap OpenMapTiles heights for Leipzig's official LoD2
   3D city model (CityGML/Shapefile) baked into PMTiles.
4. Night trips that started the previous service day are missing before
   midnight rollover; include the previous day's late trips.
5. Vehicle models are stylised boxes, slightly exaggerated when zoomed out.

## Data & licences

- Timetable: DELFI e.V. via gtfs.de, CC BY 4.0 — LVB, Regionalbus Leipzig,
  S-Bahn Mitteldeutschland (DB Regio Südost, Die Länderbahn). Operator
  names for identification only.
- Geometry and map: © OpenStreetMap contributors (ODbL); bus routing by
  OSRM demo server; tiles/styles by OpenFreeMap.
- The historical LVB GTFS on opendata.leipzig.de is from Dec 2022, which is
  why the current DELFI feed is used instead.
