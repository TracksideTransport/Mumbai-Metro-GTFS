# MMRCL public portal API (Line 3)

These are the same unauthenticated public JSON endpoints that https://mmrcl.com/ uses for its own pages. Fetched 29 November 2026 (America/New_York). No GTFS-Realtime feed is built from them yet.

## `GET https://portal.mmrcl.com/en/api/v2/line-details/LN3/`

HTTP 200, 408 bytes. Cached at `data/source/mmrcl/line-details-LN3.json`.

Response shape: a **2-element JSON array**.

- `[0]` — static line facts plus a live service status:
  - `id` 2, `name` "Line 3", `line_color` "#059DB2", `line_code` "LN3"
  - `distance` 33.61, `fare` 70, `special_fare` 70
  - `time_travel` 0 (no published journey time)
  - `station_count` 27, `note` ""
  - `first_station` `{id: 3, name: "Aarey JVLR", code / afc_station_code: "ARYJ"}`
  - `last_station` `{id: 53, name: "Cuffe Parade", code / afc_station_code: "CUP"}`
  - `junction` 0, `status` "Normal Service"
- `[1]` — `{stations_updates: "", line_updates: []}` at the time of the fetch.

**Candidate for a future GTFS-RT service alerts feed:** `[1].line_updates` / `stations_updates` and `[0].status` are the live fields. They were empty / `Normal Service` on 29 Nov 2026, so this extract is useful mainly as a contract sample. Static fields used in the Schedule feed: colour, distance, max fare, termini, station count. No authentication. This repository does not build a realtime feed.

## `GET https://portal.mmrcl.com/en/api/v2/search-by-facility-category/`

HTTP 200, 32,844 bytes. Cached at `data/source/mmrcl/search-by-facility-category.json`.

Shape: `{status: true, message: "Searched data", data: [27 stations]}`. Each station includes `id`, `code`, `afc_station_code`, `name`, `commercial_name`, `latitude`, `longitude`, facilities, and `metro_lines`.

Cross-check against this feed (29 Nov 2026): the 27 official `code` values and names match `data/stations.json` exactly. Two stations have a different AFC code, and station-detail URLs use `code` (so this feed's `stop_id` / `stop_code` follow `code`, not AFC):

- Bandra Colony: `code` VIDN, `afc_station_code` BNDC
- Bandra-Kurla Complex: `code` BDRM, `afc_station_code` BKC

Only Marol Naka is marked as an interchange in this payload.

## `GET https://portal.mmrcl.com/en/api/v2/station-detail/{CODE}/`

Fetched at about one request per second for all 27 official `code` values. All HTTP 200. Cached under `data/source/mmrcl/station-detail/`.

Each document is a station object: `gates`, `platforms`, `lifts`, `first_last_train`, ticket counters, nearby places, official `latitude` / `longitude`, and the same identity fields as the facility list.

- **Gates:** 137 total. Open gates with a reliable location become GTFS entrances (`location_type=2`). Closed gates are omitted. Four Sahar Road gates arrived in UTM zone 43N instead of WGS 84 and were converted (see [line3-exits.md](line3-exits.md)).
- **Platforms:** typically two (Platform 1 towards Cuffe Parade, Platform 2 towards Aarey JVLR). Bandra-Kurla Complex (`BDRM`) lists four; the feed keeps one platform per direction and notes the rest.
- **Lifts:** each elevator and escalator (official `code`, `description_location`, `divyang_friendly`) is written to the experimental `facilities.txt` (see [line3-facilities.md](line3-facilities.md)). `from` / `to` gate and platform codes were empty, so **no `pathways.txt`** is generated.
- **`station_facilities`:** official amenity names (toilets, ticket vending, customer care, wifi, parking, and others) become station-level rows in `facilities.txt`, linked to the parent `stop_id`.
- **`first_last_train`:** the weekdays / Saturday / Sunday arrays were all empty. Official first/last and headways therefore come from the public website widget and press release, not this field.

## `GET https://portal.mmrcl.com/en/api/v2/line-list/`

HTTP 200, 265 bytes. Cached at `data/source/mmrcl/line-list.json`. Single Line 3 record with `status` "Normal Service". The feed uses `line_color` `#059DB2` from line-details, not the highlight colours `#33FFFF`.
