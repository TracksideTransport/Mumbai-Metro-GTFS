#!/usr/bin/env python3
"""Refresh the OSM extracts in data/osm/ (route geometry, station nodes and subway entrances).

Overpass instances are frequently at capacity, so several mirrors are tried.
This script is read-only: it never writes to the OpenStreetMap API.
Data (c) OpenStreetMap contributors, ODbL.
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "osm"
MIRRORS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
BBOX = "18.85,72.78,19.40,73.15"  # includes Line 3 south of Churchgate
QUERIES = {
    "routes.json": (
        f'[out:json][timeout:120];rel["route"~"subway|light_rail"]'
        f'["network"="Mumbai Metro"]({BBOX});out geom;'
    ),
    "stations.json": f"""[out:json][timeout:120];(
      node["station"="subway"]({BBOX});
      node["railway"="station"]["station"="subway"]({BBOX});
      node["public_transport"="station"]["subway"="yes"]({BBOX});
      node["railway"="stop"]["subway"="yes"]({BBOX});
      node["public_transport"="stop_position"]["name"]({BBOX});
    );out body;""",
    "entrances.json": f"""[out:json][timeout:180];
node["railway"="subway_entrance"]({BBOX});
out body;""",
}


def run(query):
    body = urllib.parse.urlencode({"data": query}).encode()
    last = None
    for attempt in range(3):
        for url in MIRRORS:
            req = urllib.request.Request(
                url, body,
                {"User-Agent": "Mumbai-Metro-GTFS/0.1 (community unofficial; read-only Overpass)"},
            )
            try:
                with urllib.request.urlopen(req, timeout=150) as r:
                    data = r.read()
                if data.lstrip().startswith(b"{"):
                    print(f"  ok {url} {len(data)} bytes")
                    return data
                print(f"  non-json {url} {data[:80]!r}", file=sys.stderr)
            except Exception as e:  # noqa: BLE001
                last = e
                print(f"  {url}: {e}", file=sys.stderr)
        time.sleep(15 * (attempt + 1))
    raise SystemExit(f"all Overpass mirrors failed: {last}")


OUT.mkdir(parents=True, exist_ok=True)
for name, q in QUERIES.items():
    print("fetching", name)
    (OUT / name).write_bytes(run(q))
