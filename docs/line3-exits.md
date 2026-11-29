# Line 3 exits and platforms

Official gate lists come from `data/source/mmrcl/station-detail/{CODE}.json` (public `station-detail` API, retrieved 29 Nov 2026, America/New_York). Build notes are also written to `data/source/mmrcl/entrance-notes.txt`.

**76 open gates** are in `stops.txt` as entrances (`location_type=2`, `stop_name` like `Exit A2`, parent = the Line 3 station). **47 open gates are omitted** rather than given invented coordinates. Closed official gates are omitted and listed below. There is no `pathways.txt` (lift from/to codes were empty).

## How coordinates were chosen

1. Official WGS 84 `gate_latitude` / `gate_longitude` when they fall in the Mumbai area.
2. Otherwise, if the numbers look like projected metres, convert UTM zone 43N and keep the point only if it lands within 400 m of the station (used for Sahar Road A2–A5, 53–85 m from the official station point).
3. Otherwise a matching OSM `subway_entrance` within 250 m of the parent, matched by gate letter/number (`data/osm/entrances.json`, read-only, ODbL). OSM identifiers are not written to the GTFS.
4. If none of those work, the exit is left out.

Line 3 parent stations use official MMRCL latitude/longitude. Platforms use the OpenStreetMap track (one platform per direction: `_SB` towards Cuffe Parade, `_NB` towards Aarey JVLR).

## Per station

| Code | Station | Entrances in feed | Open gates omitted | Closed gates omitted | Notes |
|---|---|---|---|---|---|
| ARYJ | Aarey JVLR | 1: A1/B1 (osm_entrance/12307248578) | — | — | — |
| SEPZ | SEEPZ | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — | — |
| MIDC | MIDC-Andheri | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — | — |
| MNK | Marol Naka | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — | — |
| CSIA | CSMI-Airport - T2 | 2: A1 (official), A2 (official) | — | B1 | — |
| SHRR | Sahar Road | 6: A1 (official), A2 (UTM 43N), A3 (UTM 43N), A4 (UTM 43N), A5 (UTM 43N), B1 (official) | — | — | — |
| CIAD | CSMI Airport-T1 | 2: A1 (official), B1 (official) | — | — | — |
| STZM | Santacruz Metro | 3: A2 (official), B1 (official), B2 (official) | — | A1 | — |
| VIDN | Bandra Colony | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — | — |
| BDRM | Bandra-Kurla Complex | 6: A5 (official), A4 (official), A3 (official), B1 (official), A2 (official), A1 (official) | — | — | official API lists 4 platforms Platform No. 3 towards Cuffe Parade; Platform No. 2B towards Aarey JVLR; Platform No. 2A towards Aarey JVLR; Platform No. 1 towards Aarey JVLR — feed includes one platform per direction. |
| DHAV | Dharavi | 4: A2 (official), B2 (official), B1 (official), A1 (official) | — | — | — |
| SDIT | Shitala Devi Mandir | 5: B2 (official), B1 (official), A1 (official), A2 (official), B3 (official) | — | — | — |
| DDRM | Dadar Metro | 5: A3 (official), A4 (official), B3 (official), B1 (official), A2 (official) | — | B2, A1 | — |
| SIDV | Siddhivinayak | 7: A2 (official), A3 (official), A4 (official), B1 (official), A5 (official), A1 (official), B2 (official) | — | — | — |
| WOR | Worli | 6: A1 (official), B1 (official), B3 (official), B4 (official), A2 (official), B2 (official) | — | — | — |
| ACA | Acharya Atre Chowk | 6: A2 (official), B2 (official), B5 (official), A4 (official), A3 (official), A1 (official) | — | B3, B4, B1 | — |
| SCMU | Science Centre | 0: — | A1, B2, B3, A3, A4, A6 | — | — |
| MLXM | Mahalaxmi Metro | 0: — | A1, B2, B3, B5, A2, A4 | — | — |
| MCLM | Jagannath Shankar Sheth Metro | 0: — | A1, A2, A4, B2, B3, B4, A5 | — | — |
| GTRM | Grant Road Metro | 0: — | A2, B1, A1 | — | — |
| GIRG | Girgaon | 0: — | A2, B1 | A1 | — |
| KLBD | Kalbadevi | 1: B1 (osm_entrance/13649538883) | A2 | A1 | — |
| CSTM | Chhatrapati Shivaji Maharaj Terminus Metro | 0: — | A3, A4, A1, B1, B2, A2 | — | — |
| HUC | Hutatma Chowk | 3: B2 (osm_entrance/13464335937), B3 (osm_entrance/14100567595), B4 (osm_entrance/14100628906) | A1, A2, A3 | B1, A4 | — |
| CHGM | Churchgate Metro | 3: A2 (osm_entrance/13471766151), B2 (osm_entrance/14101252987), B1 (osm_entrance/14101252997) | A4, A1 | A3, A5 | — |
| VIDB | Vidhan Bhavan | 0: — | A1, A2, B3, B4, B5, B1, B2, A3 | — | — |
| CUP | Cuffe Parade | 0: — | A2, B2, A1 | B1 | — |

Southern stations from Science Centre to Cuffe Parade are where official gate coordinates are mostly missing, and OSM often has no letter-matched entrance (at CSMT, named OSM nodes describe nearby destinations, not official gate letters, so they were not assigned).

