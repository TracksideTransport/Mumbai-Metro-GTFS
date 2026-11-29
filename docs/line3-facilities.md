# Line 3 facilities (experimental GTFS-Facilities extension)

These files are **not part of the official GTFS Schedule specification**. They follow the experimental GTFS-Facilities schema documented in the [MBTA GTFS reference](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md) (`facilities.txt`, `facilities_properties.txt`, `facilities_properties_definitions.txt`). That is the established three-file schema used in production feeds (MBTA, and similarly by other agencies). It is not an adopted MobilityData specification.

A related, simpler proposal on the official GTFS tracker, [google/transit#608](https://github.com/google/transit/issues/608) (Station and stop amenities, February 2026), would add `stop_amenities.txt` to record only whether a type of amenity is present at a stop. That file cannot represent individual lifts or escalators, so this feed uses the facilities.txt schema instead.

MobilityData `gtfs-validator` 8.0.1 does not understand the extension. It reports three `unknown_file` **INFO** notices (not errors) for the three files.

## Source

Official public MMRCL portal payloads, cached under `data/source/mmrcl/`:

- `station-detail/{CODE}.json` — `lifts` (each elevator and escalator, with official `code`, `description_location`, `available_outside_inside`, `divyang_friendly`) and `station_facilities[].detail_list[]` (station-level amenities by official `facility_name`).
- `search-by-facility-category.json` — used as a station-list cross-check (same 27 codes and names). Its amenity flags are coarse (`lift`, `divyang-friendly`, plus airport/interchange at a few stations) and are not turned into rows of their own.

`stop_id` on every facility is the Line 3 **parent station** (for example `L3_SIDV`), as the schema requires when a facility is associated with more than one child stop. Official payloads do not give usable lift or amenity coordinates, so `facility_lat` and `facility_lon` are empty.

## Counts (`mm-20261129.6`)

| File | Rows |
|---|---|
| `facilities.txt` | 706 |
| `facilities_properties.txt` | 463 (all `property_id=note`) |
| `facilities_properties_definitions.txt` | 1 (`note`) |

All 27 Line 3 parent stations have at least one facility.

### `facility_type` in `facilities.txt`

| Type | `facility_class` | Rows | Official source |
|---|---|---|---|
| `elevator` | 1 (pedestrian access) | 158 | `lifts` where `lift_type` is Lift / LIFT |
| `escalator` | 1 (pedestrian access) | 305 | `lifts` where `lift_type` is Escalator / ESCALATOR |
| `fare-vending-machine` | 4 (fare collection) | 27 | "Ticket vending & Card recharge" (every station) |
| `parking-area` | 3 (private mode access) | 2 | "Parking Facilities" at Aarey JVLR (`ARYJ`) and Sahar Road (`SHRR`) only |
| `other` | 4, 5 or 6 | 214 | Official amenity names that have no matching `facility_type` in the schema (see below) |

### Station amenities recorded as `other`

Official `facility_name` is kept in `facility_short_name`. Class follows the MBTA category list as closely as possible:

| Official name | Stations | `facility_class` | Notes |
|---|---|---|---|
| First Aid Assistance | 27 | 6 (amenities) | |
| Separate Toilets | 27 | 6 | There is no `restroom` type in the schema |
| Extra Wide Automatic Flag Gates | 26 | 4 (fare collection) | Not listed at Marol Naka (MNK) |
| Group Ticketing | 27 | 4 | |
| Customer care | 27 | 5 (information and assistance) | |
| Drinking water facility | 27 | 6 | |
| Public Wifi Available | 26 | 6 | Not listed at Science Centre (SCMU) |
| Female CISF Staff | 27 | 5 | |

## Field mapping

For each elevator or escalator:

- `facility_id`: `fac_{parent_stop_id}_{seq}` (unique per station, 001…)
- `facility_code` and `facility_short_name`: official equipment `code` (for example `L1`, `C-P`)
- `facility_long_name`: `{station} Elevator|Escalator {code} ({location})`
- `facility_desc` and a `note` property: official location, then inside/outside, joined with `; `
- `wheelchair_facility`: `1` if official `divyang_friendly` is true (all 158 elevators in this extract), otherwise `2` (all 305 escalators)

For station-level amenities:

- `facility_short_name`: official `facility_name`
- `facility_long_name`: `{station}: {facility_name}`
- `facility_code`, `facility_desc`, and coordinates are empty
- `wheelchair_facility`: `0` (no per-amenity accessibility flag)

Official wording is tidied only for case and whitespace.

## Left out

- **"Differently Abled Friendly"** — a station-wide flag, not a discrete facility. Elevator accessibility is already in `wheelchair_facility`.
- **"Reserved Spaces for wheelchair in train"** — an on-board feature, not a station facility. Not listed at Marol Naka (`MNK`).
- **Lines 1, 2A, 2B, 7 and 9** — no comparable official per-station inventory in the sources used for this feed.
- **`pathways.txt`** — official lift `from_gate_code` / `to_gate_code` / `from_platform_code` / `to_platform_code` were empty.
- **Live equipment status** — the `status` field in station-detail appears stale (many timestamps are more than a year old) and is not used.
- **Facility coordinates** — not present in the official payloads.

## Sample rows

Siddhivinayak elevator L1:

```
facility_id,facility_code,facility_class,facility_type,stop_id,facility_short_name,facility_long_name,facility_desc,facility_lat,facility_lon,wheelchair_facility
fac_L3_SIDV_018,L1,1,elevator,L3_SIDV,L1,Siddhivinayak Elevator L1 (Ground To Concourse),Ground To Concourse; outside station,,,1
```

Siddhivinayak ticket vending:

```
fac_L3_SIDV_023,,4,fare-vending-machine,L3_SIDV,Ticket vending & Card recharge,Siddhivinayak: Ticket vending & Card recharge,,,,0
```
