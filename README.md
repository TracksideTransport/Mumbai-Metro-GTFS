# Mumbai-Metro-GTFS

[![Validate GTFS](https://github.com/TracksideTransport/Mumbai-Metro-GTFS/actions/workflows/validate.yml/badge.svg)](https://github.com/TracksideTransport/Mumbai-Metro-GTFS/actions/workflows/validate.yml)

> **COMMUNITY-GENERATED AND COMMUNITY-MAINTAINED. UNOFFICIAL.** This feed is compiled and maintained by volunteers. It is not produced, endorsed, verified or supported by, and not affiliated with, Mumbai Metro One Private Limited (MMOPL), Maha Mumbai Metro Operation Corporation Limited (MMMOCL), Mumbai Metro Rail Corporation Limited (MMRCL), the Mumbai Metropolitan Region Development Authority (MMRDA), or the Government of Maharashtra. Times and fares come from the operators' public websites and fare calculators, and some timetable detail is estimated where the operators do not publish it, so either may be wrong or out of date. **Always check times and fares on official channels (station counter, the operator's app or website) before you travel.**

## Community notes

- **Who maintains this:** the community, through GitHub. There is no official owner. Corrections are welcome: open an [issue](https://github.com/TracksideTransport/Mumbai-Metro-GTFS/issues) or send a pull request.
- **Timetable corrections:** give the line, direction, station, date and what differs. If you can, cite a newer official timetable, press release or first/last notice. Fixes go into `data/` and `scripts/`, then the feed is rebuilt and re-validated (`make all`, `make validate`; 0 errors required).
- **Fares in this feed:** adult single-journey fares only, in GTFS Fares v2, for every ordered pair of stations that the same operator will sell as one ticket. Child, return, season, concession and group fares are not included. There is no through ticket between Line 2B and Lines 2A/7/9, and no through ticket between different operators, so those journeys are two (or more) fares.
- **How fares are worked out:** Line 1 uses the official MMOPL fare calculator result for every station pair. Line 3 uses official MMRCL chainage and a slab table checked against the official MMRCL fare calculator, including pairs at slab edges. Lines 2A, 2B, 7 and 9 use official MMMOCL fare-calculator results to infer distance slabs, then apply those slabs to OpenStreetMap track distance; journeys between Line 2A and Lines 7/9 are the sum of the two legs via Dahisar (East), which is how the official calculator prices them. Details: [`docs/fares.md`](docs/fares.md).
- **Flagged and unconfirmed parts:** 196 directed pairs sit near a slab edge (`data/fares/near_slab_edge.csv`) and could be one slab off if the operator's chargeable distance differs. Line 1 and Line 3 weekday peak *clock windows*, Line 3's opposite-direction first and last trains, and all intermediate stop times (estimated at 30 km/h) are unconfirmed assumptions and are listed under Gaps below.
- **Fare corrections from real tickets are very welcome.** Open an issue with the stations, the fare paid, the medium (paper QR, smart card, NCMC, or app) and the date, plus a photo or app screenshot if you can.

A community GTFS feed for **Mumbai Metro** lines that were in passenger service on 29 November 2026: Line 1 (MMOPL), Lines 2A, 2B Phase 1, 7 and 9 Phase 1 (MMMOCL), and Line 3 Aqua (MMRCL). It uses **GTFS Fares v2**, with fare media for the paper, card and app tickets each operator actually offers. It is modelled on [Pune-Metro-GTFS](https://github.com/TracksideTransport/Pune-Metro-GTFS) and the Fares v2 approach of [Mumbai-Suburban-Rail-GTFS](https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS) and [Pune-Suburban-Rail-GTFS](https://github.com/TracksideTransport/Pune-Suburban-Rail-GTFS). It does not use Moovit, m-Indicator, Google or other third-party app data, and it does not reverse-engineer mobile apps.

## Status of feed version `mm-20261129.6`: stops, routes, timetable, shapes and fares

| Item | State |
|---|---|
| Agencies | **3**: MMOPL (`https://www.reliancemumbaimetro.com/`), MMMOCL (`https://www.mmmocl.co.in/`), MMRCL (`https://mmrcl.com/`). One agency per operator. |
| Stations | **78** unique stations. **28** parent stations (27 Line 3 stations plus `DAHISAR_EAST`), **106** platforms, **76** Line 3 entrances (`location_type=2`). Official names from the operators. Line 3 parents use official MMRCL coordinates; platforms are snapped to the OpenStreetMap track; entrances use official gate coordinates, UTM 43N conversions, or a matching OSM `subway_entrance` (extract 29 Nov 2026). |
| Routes | **7**: Line 1 Versova–Ghatkopar (Blue `#00AEEF`); Line 2A Dahisar (East)–Andheri (West) (Yellow `#FFC600`); Line 2B Phase 1 Chembur–Maharashtra Nagar (Mandale) (Yellow `#FFC600`); Line 3 Aarey JVLR–Cuffe Parade (Aqua `#059DB2`, official code `LN3`, 27 stations, 33.61 km); Line 7 Gundavali–Ovaripada (Red `#DA291C`); Line 9 Phase 1 Dahisar (East)–Kashigaon (Red `#DA291C`); Line 7/9 through Gundavali–Kashigaon (Red `#DA291C`). |
| Fares | Adult single journey, every intra-network station pair: **1,920** `fare_leg_rules`, **58** `fare_products` (amounts ₹10–₹70), **6** `fare_media`, **4** networks, **4** `fare_leg_join_rules`. See [`docs/fares.md`](docs/fares.md). |
| Timetable | **24** representative trips, **310** stop times, **20** `frequencies` rows (Line 1 and Line 3 only). MMMOCL patterns are the official first and last trains only (no headway is published). Line 1 and Line 3 use weekday frequencies; MMMOCL first/last trains are daily. Intermediate times are estimated. Details: [`data/timetables/SOURCES.md`](data/timetables/SOURCES.md). |
| Shapes | **15** polylines from OpenStreetMap route relations, clipped to the stops of each pattern. |
| Transfers | **6** (3 official interchanges, both ways): Line 1 D.N. Nagar ↔ Line 2A Andheri (West); Line 1 Western Express Highway ↔ Line 7 Gundavali; Line 1 Marol Naka ↔ Line 3 Marol Naka. Minimum time is the OSM walking time, or 180 seconds if shorter. |
| Facilities (extension) | Line 3 only: **706** rows in experimental `facilities.txt` (158 elevators, 305 escalators, 243 station amenities), plus `facilities_properties.txt` (463 location notes) and `facilities_properties_definitions.txt`. Linked to the 27 Line 3 parent `stop_id`s. Not part of official GTFS Schedule; see [`docs/line3-facilities.md`](docs/line3-facilities.md). |
| Validation | MobilityData gtfs-validator **8.0.1**, `--country_code in`: **0 errors**. One warning (`trip_coverage_not_active_for_next7_days`) appears when the validator's date is a Sunday, because Line 1 and Line 3 are weekday-only. Three `unknown_file` INFO notices for the experimental facilities files (not errors). Report in `release/validation/` after `make validate`. |

- **Feed:** `release/mumbai-metro-gtfs.zip`, unzipped copy in `gtfs/`.
- **Calendar:** 29 Nov 2026 – 28 Nov 2027. Later revisions, blockades and special services are **not** modelled.

### Operational lines as of 29 November 2026

Taken from MMMOCL's "Network Under Operation" page and from MMRCL (Line 3 fully open, 27 stations). Lines 4, 4A, 5, 6, 7A, 8, the rest of Line 9, and Lines 10–14 were not in passenger service and are left out. Navi Mumbai Metro is a separate system and is not in this feed.

| Line | Operator | Official extent | Colour | Timetable source (retrieved 29 Nov 2026, America/New_York) |
|---|---|---|---|---|
| 1 | MMOPL | Versova–Ghatkopar, 12 stations | `#00AEEF` (Wikipedia Module:Adjacent stations/Mumbai Metro, [rev 1378696473](https://en.wikipedia.org/w/index.php?title=Module:Adjacent_stations/Mumbai_Metro&oldid=1378696473), 5 Oct 2026, CC BY-SA; no official hex was published on the operator site) | [Metro Train Schedule](https://www.reliancemumbaimetro.com/metro-train-schedule.aspx): first 05:30 both ends; last Versova 23:25, Ghatkopar 23:50; weekday headway 3.5 min peak / 7 min off-peak. Weekend timetable unpublished (a different schedule is followed). Peak *clock windows* used here (08:00–11:00 and 17:00–20:00) are an unconfirmed assumption. |
| 2A | MMMOCL | Dahisar (East)–Andheri (West), 17 stations, plus Dahanukarwadi shorts | `#FFC600` (official MMMOCL line-map SVG) | [Train Time Table](https://www.mmmocl.co.in/train-time-table): first and last trains only. Full line: first Dahisar→Andheri 06:00, Andheri→Dahisar 05:55; last Dahisar→Andheri 22:35, Andheri→Dahisar 23:00. Shorts as listed in `SOURCES.md`. No headway published. |
| 2B Phase 1 | MMMOCL | Chembur–Maharashtra Nagar (Mandale) | `#FFC600` (official SVG) | Official first both ways 06:00; last Chembur→Mandale 22:30, Mandale→Chembur 22:15. The network page still says "5 stations"; the official fare table also sells **Chembur** (six stops including Diamond Garden). This feed includes all six. |
| 3 Aqua | MMRCL | Aarey JVLR–Cuffe Parade, 27 stations, 33.61 km, max fare ₹70 | `#059DB2` (official `line_color` on mmrcl.com / portal.mmrcl.com, code `LN3`) | Website widget: first from Aarey JVLR 05:55, last from Cuffe Parade 22:30. Press release 3 Nov 2026: 337 weekday trips from 2 Nov 2026, peak headway 4 min 25 sec. Opposite-direction first/last are not published separately (same clock times used both ways). Off-peak headway 7 min 50 sec is fitted so both directions sum to about 337 weekday trips. Peak windows 08:00–11:00 and 17:00–21:00 are unconfirmed. Weekend timetable unpublished; Line 3 is weekday-only in this feed. |
| 7 | MMMOCL | Gundavali–Ovaripada, 13 stations, 16.5 km | `#DA291C` (official SVG) | First/last published only for Dahisar (East)–Gundavali (05:58 / 22:38) and for the Line 7/9 through service. No headway. |
| 9 Phase 1 | MMMOCL | Dahisar (East)–Kashigaon, 4 stations, 4.68 km | `#DA291C` (official SVG) | First/last published only Dahisar (East)→Kashigaon 06:33 / 23:33. Through Gundavali–Kashigaon: first 06:00 / 05:50, last 23:00 / 22:30. |

## GTFS Fares v2 model

- `areas.txt` / `stop_areas.txt`: one area per station. The two Dahisar (East) platforms share the parent area `DAHISAR_EAST`.
- `networks.txt` / `route_networks.txt`: `mmople_line1` (Line 1), `mmmocl_2a79` (Lines 2A, 7, 9 and the 7/9 through route), `mmmocl_2b` (Line 2B), `mmrcl_line3` (Line 3). `routes.txt` has no `network_id`.
- `fare_leg_rules.txt`: one rule per ordered station pair inside a network, pointing at a fare product.
- `fare_media.txt`, only the media that operator offers, at the same single-journey price:
  - Line 1 (MMOPL): `paper_qr`, `smart_card`, `mobile_qr` (Paytm, PhonePe or WhatsApp).
  - Lines 2A/2B/7/9 (MMMOCL): `paper_qr`, `ncmc_card` (Mumbai1 NCMC), `mumbai_one_app`, `mobile_qr` (WhatsApp).
  - Line 3 (MMRCL): `paper_qr`, `metroconnect3` (MetroConnect3 app).
- `rider_categories.txt`: `adult` (default). Each fare product is an adult single journey on one of those media.
- `fare_leg_join_rules.txt`: consecutive legs on the *same* network are one effective leg (for example a Line 2A short working plus a through 2A train, or a Line 7 train plus a Line 9 train). A change between different networks (Line 1 to Line 3, or Line 2A to Line 2B) is two tickets. No `fare_transfer_rules` are defined, because those would add a second fare on top of the first.


## Line 3 station model (parents, platforms, exits)

Each Line 3 station is a GTFS parent (`location_type=1`, official MMRCL coordinates) with two platform children (`location_type=0`, one per direction: `_SB` towards Cuffe Parade, `_NB` towards Aarey JVLR) and open exits as entrances (`location_type=2`). The official gate letter is in `stop_code` (for example `A1`); `stop_name` is the official destinations joined with `, ` (for example `Shree Siddhivinayak Mandir, Sane Guruji Vidyalaya`); `stop_desc` and `platform_code` are empty. This follows the GTFS Schedule `stops.txt` field definitions (gtfs.org, revised 26 Nov 2026). Closed official gates are omitted. 76 of 123 open official gates have a reliable location and are in the feed (64 from WGS 84 `gate_latitude`/`gate_longitude`, 4 Sahar Road gates converted from UTM zone 43N, 8 from a matching OSM subway entrance within 250 m). **47 open gates are left out** because the official payload had no usable coordinates and no OSM entrance matched the gate letter; they are listed in [`docs/line3-exits.md`](docs/line3-exits.md). Lift `from`/`to` fields were empty, so there is no `pathways.txt`.

Line 3 lifts, escalators and station amenities from the same official station-detail and facility-category payloads are published in the experimental GTFS-Facilities files (`facilities.txt`, `facilities_properties.txt`, `facilities_properties_definitions.txt`). Each facility is linked to the parent station `stop_id`. This is an extension, not official GTFS Schedule; the validator reports those files as `unknown_file` INFO, not errors. Details and field mapping: [`docs/line3-facilities.md`](docs/line3-facilities.md).

The 27 Line 3 stations were cross-checked against the public [`search-by-facility-category`](https://portal.mmrcl.com/en/api/v2/search-by-facility-category/) list: the same 27 codes and names. Two stations have a different AFC code (`VIDN`/`BNDC`, `BDRM`/`BKC`); this feed uses the portal `code` in `stop_id` and `stop_code`, which is also the station-detail URL key. The line-details endpoint is documented as a future GTFS-RT alerts source in [`docs/line3-portal-api.md`](docs/line3-portal-api.md). This feed is Schedule + Fares v2, plus the Line 3 facilities extension; it does not include GTFS-RT.

## Gaps and why

1. **Stop times are estimated.** Operators publish first and last trains, and in some cases a headway, but not a public station-to-station timetable. Intermediate arrival and departure times are run along the shape at a commercial speed of 30 km/h, and arrival equals departure at every stop. Treat them as a travel-time sketch, not as a clock-face timetable.
2. **Line 1 and Line 3 peak-hour clock windows are unconfirmed.** Official sources give a peak headway but not the hours it applies. This feed uses 08:00–11:00 and 17:00–20:00 (Line 1) or 17:00–21:00 (Line 3).
3. **Line 3 opposite first/last trains are not published separately.** The website gives first from Aarey JVLR 05:55 and last from Cuffe Parade 22:30; both directions use those clock times.
4. **Line 1 and Line 3 weekend service is unpublished**, so those routes are weekday-only in this feed. MMMOCL first and last trains are modelled daily.
5. **MMMOCL headways are not published**, so those routes have only the official first and last trip in each published direction (no `frequencies.txt` rows). A trip planner will show those trains, not a full day's service.
6. **196 directed pairs are near a slab edge** and may differ from the ticket by one slab if the operator's chargeable kilometres differ from the distance used here. Line 1 is a complete official matrix and is not flagged.
7. **Line 2B station count.** The official fare table includes Chembur and Diamond Garden (six stops); the network page still says five stations. Chembur is included because the calculator sells tickets from it.
8. No child, return, season, concession or tourist fares. No time-varying or special fares (MMRCL's `special_fare` field is not used; the feed uses `fare_amount` only).
9. Interchanges with Indian Railways, monorail or buses are not modelled.
10. **47 Line 3 open exits are omitted** because they have no official WGS 84 (or convertible) coordinates and no matching OSM entrance. Closed official gates are also omitted. Bandra-Kurla Complex officially lists four platforms; the feed keeps one per direction. Details: [`docs/line3-exits.md`](docs/line3-exits.md).
11. **Line 3 facilities have no coordinates**, and the official lift `from`/`to` fields were empty, so there is no `pathways.txt` and `facility_lat`/`facility_lon` are empty. Facilities are not published for Lines 1, 2A, 2B, 7 or 9 (no comparable official per-station inventory). The official flags "Differently Abled Friendly" and "Reserved Spaces for wheelchair in train" are not modelled as facilities. Details: [`docs/line3-facilities.md`](docs/line3-facilities.md).

## Rebuild

Needs Python 3.10+ (standard library only) and Java 17+ for validation.

```sh
make osm        # read-only Overpass download into data/osm/ (skips existing files)
make all        # build gtfs/ and release/mumbai-metro-gtfs.zip
make validate VALIDATOR=/path/to/gtfs-validator-8.0.1-cli.jar
```

`scripts/fetch_osm.py` downloads route and station geometries (read-only). `scripts/build_gtfs.py` builds the feed from `data/network.json`, `data/stations.json`, `data/timetables/timetable.json`, official fare snapshots under `data/fares/raw/`, and the OSM extract.

## Licensing and attribution

- **Code** (`scripts/`): MIT, see `LICENSE`.
- **Data**: see `DATA_LICENSE.md`. The feed as a whole is **ODbL 1.0** because it contains OpenStreetMap-derived stop locations and shapes: (c) OpenStreetMap contributors. Wikipedia contributors (CC BY-SA 4.0) for the Line 1 colour only. The operators' timetables, fare calculators, fare-media pages and press releases are cited as sources of fact.
- Attribution is in `gtfs/attributions.txt` and `attributions.txt`. The feed is community-generated and unofficial (see the note at the top).
- **This project never edits OpenStreetMap.** All OSM access is read-only. The GTFS files contain no OSM identifiers.
