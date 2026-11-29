# Data licensing

The **code** in `scripts/` is MIT (see `LICENSE`). The **data** is not MIT.

| Path | Derived from | Licence / terms |
|---|---|---|
| `data/osm/*.json` (including `entrances.json`) | OpenStreetMap via Overpass API (read-only) | **ODbL 1.0**: (c) OpenStreetMap contributors |
| `gtfs/shapes.txt`, stop coordinates in `gtfs/stops.txt`, and fare distances that use track kilometres | Extracted or computed from OpenStreetMap (station positions, route geometry) | **ODbL 1.0** (Derived Database): (c) OpenStreetMap contributors |
| `data/stations.json` official names; `data/timetables/timetable.json`; `data/fares/raw/`; `data/source/mmrcl/` (including `station-detail/`, `search-by-facility-category.json`, `line-details-LN3.json`) | Official public operator websites and the public JSON those sites use for their own pages (MMOPL, MMMOCL, MMRCL / portal.mmrcl.com), retrieved 29 Nov 2026 | Facts from official public timetables, fare calculators, station-detail gates and press releases, cited; not an official copy |
| `data/source/mmmocl/*.svg` | Official MMMOCL line-map SVGs (line colours `#FFC600` and `#DA291C`) | Operator artwork used only as a source of the published colour values; not redistributed as a map product |
| Line 1 route colour `#00AEEF` in `data/network.json` and `gtfs/routes.txt` | English Wikipedia Module:Adjacent stations/Mumbai Metro, revision 1378696473 (2026-10-05) | **CC BY-SA 4.0**: Wikipedia contributors (the colour value only; no module prose is copied) |
| `gtfs/` and `release/*.zip` as a whole | All of the above | **ODbL 1.0** as a database (it contains OSM-derived stop locations and shapes), with the attributions in `attributions.txt` |

## Community-generated, unofficial

The whole feed and every derived file here is **community-generated and community-maintained**. It is not produced, endorsed or verified by, and not affiliated with, MMOPL, MMMOCL, MMRCL, MMRDA or the Government of Maharashtra, and it is not an official copy of their timetables or fare tables. Those organisations are credited as the **sources** of timetable, fare and colour facts (see the table above, `attributions.txt` and `gtfs/attributions.txt`). That credit does not mean they authored or endorse this feed. Corrections are made through GitHub issues and pull requests.

## Share-alike (ODbL): what it means for users of this feed

Stop coordinates and shapes are a **Derived Database** of OpenStreetMap. If you publicly use or redistribute this feed, or a database derived from it, you must:

1. keep the attribution "(c) OpenStreetMap contributors, ODbL 1.0" (it is in `gtfs/attributions.txt` and `attributions.txt`), and
2. offer the derived database (or the changes, or a way to recreate it) under ODbL 1.0.

Produced Works (a rendered map, a trip planner's results) only need attribution. See https://www.openstreetmap.org/copyright.

## No OpenStreetMap edits

This project only **reads** OpenStreetMap. It makes no edits, imports or automated changes to OSM. The GTFS files contain no OSM identifiers or links; `data/stations.json` and `data/network.json` keep OSM node and relation ids only so that the build can reproduce coordinates and shapes.
