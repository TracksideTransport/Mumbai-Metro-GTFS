# Line 3 exits and platforms

Official gate lists come from `data/source/mmrcl/station-detail/{CODE}.json` (public `station-detail` API, retrieved 29 Nov 2026, America/New_York). Build notes are also written to `data/source/mmrcl/entrance-notes.txt`.

**76 open gates** are in `stops.txt` as entrances (`location_type=2`, parent = the Line 3 station). Field use follows the [GTFS Schedule Reference](https://gtfs.org/schedule/reference/#stopstxt) for `stops.txt` (revised 26 November 2026), not the MBTA combined-name style:

- `stop_code` is the official gate letter (for example `A1`). The spec defines it as “Short text or a number that identifies the location for riders. These codes are often used in phone-based transit information systems or printed on signage to make it easier for riders to get information for a particular location. […] This field should be left empty for locations without a code presented to riders.”
- `stop_name` is the rider-facing name of the location: every official `gates[].locations` entry, in official order, joined with `, `, with no truncation (the spec has no length limit). Example: `Shree Siddhivinayak Mandir, Sane Guruji Vidyalaya`. The gate number is not repeated in `stop_name`.
- `stop_desc` is left empty. The spec says it “Should not be a duplicate of `stop_name`,” and there is no distinct official description beyond the destinations already in `stop_name`.
- `platform_code` is left empty. The spec defines it as a “Platform identifier for a platform stop,” which does not apply to entrances (`location_type=2`).

Official wording is tidied only for whitespace. **47 open gates are omitted** rather than given invented coordinates; their official destinations are listed below. Closed official gates are omitted and listed below. There is no `pathways.txt` (lift from/to codes were empty).

Every official gate in the 29 Nov 2026 station-detail payload had at least one destination, so no included or omitted open exit is missing a landmark.

## How coordinates were chosen

1. Official WGS 84 `gate_latitude` / `gate_longitude` when they fall in the Mumbai area.
2. Otherwise, if the numbers look like projected metres, convert UTM zone 43N and keep the point only if it lands within 400 m of the station (used for Sahar Road A2–A5, 53–85 m from the official station point).
3. Otherwise a matching OSM `subway_entrance` within 250 m of the parent, matched by gate letter/number (`data/osm/entrances.json`, read-only, ODbL). OSM identifiers are not written to the GTFS.
4. If none of those work, the exit is left out.

Line 3 parent stations use official MMRCL latitude/longitude. Platforms use the OpenStreetMap track (one platform per direction: `_SB` towards Cuffe Parade, `_NB` towards Aarey JVLR).

## Per station

| Code | Station | Entrances in feed | Closed gates omitted | Notes |
|---|---|---|---|---|
| ARYJ | Aarey JVLR | 1: A1/B1 (osm_entrance/12307248578) | — | — |
| SEPZ | SEEPZ | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — |
| MIDC | MIDC-Andheri | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — |
| MNK | Marol Naka | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — |
| CSIA | CSMI-Airport - T2 | 2: A1 (official), A2 (official) | B1 | — |
| SHRR | Sahar Road | 6: A1 (official), A2 (UTM 43N), A3 (UTM 43N), A4 (UTM 43N), A5 (UTM 43N), B1 (official) | — | — |
| CIAD | CSMI Airport-T1 | 2: A1 (official), B1 (official) | — | — |
| STZM | Santacruz Metro | 3: A2 (official), B1 (official), B2 (official) | A1 | — |
| VIDN | Bandra Colony | 4: A1 (official), A2 (official), B1 (official), B2 (official) | — | — |
| BDRM | Bandra-Kurla Complex | 6: A5 (official), A4 (official), A3 (official), B1 (official), A2 (official), A1 (official) | — | official API lists 4 platforms Platform No. 3 towards Cuffe Parade; Platform No. 2B towards Aarey JVLR; Platform No. 2A towards Aarey JVLR; Platform No. 1 towards Aarey JVLR — feed includes one platform per direction. |
| DHAV | Dharavi | 4: A2 (official), B2 (official), B1 (official), A1 (official) | — | — |
| SDIT | Shitala Devi Mandir | 5: B2 (official), B1 (official), A1 (official), A2 (official), B3 (official) | — | — |
| DDRM | Dadar Metro | 5: A3 (official), A4 (official), B3 (official), B1 (official), A2 (official) | B2, A1 | — |
| SIDV | Siddhivinayak | 7: A2 (official), A3 (official), A4 (official), B1 (official), A5 (official), A1 (official), B2 (official) | — | — |
| WOR | Worli | 6: A1 (official), B1 (official), B3 (official), B4 (official), A2 (official), B2 (official) | — | — |
| ACA | Acharya Atre Chowk | 6: A2 (official), B2 (official), B5 (official), A4 (official), A3 (official), A1 (official) | B3, B4, B1 | — |
| SCMU | Science Centre | 0: — | — | — |
| MLXM | Mahalaxmi Metro | 0: — | — | — |
| MCLM | Jagannath Shankar Sheth Metro | 0: — | — | — |
| GTRM | Grant Road Metro | 0: — | — | — |
| GIRG | Girgaon | 0: — | A1 | — |
| KLBD | Kalbadevi | 1: B1 (osm_entrance/13649538883) | A1 | — |
| CSTM | Chhatrapati Shivaji Maharaj Terminus Metro | 0: — | — | — |
| HUC | Hutatma Chowk | 3: B2 (osm_entrance/13464335937), B3 (osm_entrance/14100567595), B4 (osm_entrance/14100628906) | B1, A4 | — |
| CHGM | Churchgate Metro | 3: A2 (osm_entrance/13471766151), B2 (osm_entrance/14101252987), B1 (osm_entrance/14101252997) | A3, A5 | — |
| VIDB | Vidhan Bhavan | 0: — | — | — |
| CUP | Cuffe Parade | 0: — | B1 | — |

## Omitted open gates and where they lead

These official open gates have no usable official coordinates and no matching OSM entrance, so they are not in `stops.txt`. Destinations are the official `locations` wording, tidied only for whitespace.

| Station | Exit | Leads to |
|---|---|---|
| Science Centre (`SCMU`) | A1 | Mahalaxmi Race Course, Amateur Riders' Club |
| Science Centre (`SCMU`) | B2 | Nehru Science Centre, Nehru Planetarium |
| Science Centre (`SCMU`) | B3 | Four Seasons Hotel, ST Peter's Cemetery |
| Science Centre (`SCMU`) | A3 | Haji Usman Seth Rakhangi Chowk, Namaste Tower |
| Science Centre (`SCMU`) | A4 | Haji Usman Seth Rakhangi Chowk, Mahalaxmi Sports Stadium |
| Science Centre (`SCMU`) | A6 | Anand Niketan General Hospital, Famous Studio |
| Mahalaxmi Metro (`MLXM`) | A1 | RTO Colony, Ghas Gali Road, Belvedere Court |
| Mahalaxmi Metro (`MLXM`) | B2 | Dhobi Ghat, Mahalaxmi Suburban Railway Station[Western] |
| Mahalaxmi Metro (`MLXM`) | B3 | Vivarea Tower A, Bellagio Residency |
| Mahalaxmi Metro (`MLXM`) | B5 | RTO Colony, Ghas Gali Road, Agripada Police Station |
| Mahalaxmi Metro (`MLXM`) | A2 | Agripada Police Station, Kalpatura Heights |
| Mahalaxmi Metro (`MLXM`) | A4 | Vivarea Tower C&D, One Mahalaxmi |
| Jagannath Shankar Sheth Metro (`MCLM`) | A1 | Lamington Road, Nathani Heights |
| Jagannath Shankar Sheth Metro (`MCLM`) | A2 | Mumbai Central Suburban Railway Station [Western], Bellasis Road |
| Jagannath Shankar Sheth Metro (`MCLM`) | A4 | Mumbai Central Railway Station, Mumbai Central Suburban Railway Station [Western] |
| Jagannath Shankar Sheth Metro (`MCLM`) | B2 | Nair Hospital Dental College & Hostel, Nair Hospital |
| Jagannath Shankar Sheth Metro (`MCLM`) | B3 | Nair Hospital Dental College & Hostel, Nair Hospital |
| Jagannath Shankar Sheth Metro (`MCLM`) | B4 | Maratha Mandir, Maratha Mandir's Babasaheb Gawde Institute Of Technology |
| Jagannath Shankar Sheth Metro (`MCLM`) | A5 | MSRTC Intercity Bus Depot, Jehengir Boman Behram Road |
| Grant Road Metro (`GTRM`) | A2 | Shree Babulnath Mandir, August Kranti Maiden |
| Grant Road Metro (`GTRM`) | B1 | Nana Chowk, Hanging Gardens |
| Grant Road Metro (`GTRM`) | A1 | Malabar Hills, BMC D Ward Office |
| Girgaon (`GIRG`) | A2 | Chira Bazar Mini Fire Station, Giragaon Mukya Dakhghar |
| Girgaon (`GIRG`) | B1 | Giragaon Chowpatty, Kranti Nagar |
| Kalbadevi (`KLBD`) | A2 | C Ward Office, S.K. Patil Garden |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | A3 | Court of Small Cases, Bombay Gymkhana |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | A4 | Press Club, Azad Maidan |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | A1 | Brihanmumbai Muncipal Corporation Head Office, Chief Metropolitian Magistrate Court |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | B1 | Cama & Albless Hospital, St. Xavier's College |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | B2 | Metro INOX Cinema, Bombay Hospital |
| Chhatrapati Shivaji Maharaj Terminus Metro (`CSTM`) | A2 | Chhatrapati Shivaji Maharaj Terminus, Manish Market |
| Hutatma Chowk (`HUC`) | A1 | Hutatma Memorial, Bombay High Court |
| Hutatma Chowk (`HUC`) | A2 | Siddharth College Of Law, Fountain Telecom |
| Hutatma Chowk (`HUC`) | A3 | The J.N. Petit Library & Reading Room, The J.B. Petit High School |
| Churchgate Metro (`CHGM`) | A4 | Yashodhan, The Cricket Club of India Ltd[CCI] |
| Churchgate Metro (`CHGM`) | A1 | Mantralaya, Petroleum House |
| Vidhan Bhavan (`VIDB`) | A1 | Veej Bhavan, Badhwar Park |
| Vidhan Bhavan (`VIDB`) | A2 | Manora - Navin Amadar Niwas, Nariman Point Fire Station |
| Vidhan Bhavan (`VIDB`) | B3 | Manora - Navin Amadar Niwas, Free Press Journal Marg |
| Vidhan Bhavan (`VIDB`) | B4 | Air India Building, National Centre Performing Arts [NCPA] |
| Vidhan Bhavan (`VIDB`) | B5 | Maharashtra Vidhan Bhavan, Cr2 Mall |
| Vidhan Bhavan (`VIDB`) | B1 | Mantralaya, New Administrative Build. Govt. of Maharashtra |
| Vidhan Bhavan (`VIDB`) | B2 | Sachivalaya Gymkhana, Oval Maidan |
| Vidhan Bhavan (`VIDB`) | A3 | Manora - Navin Amadar Niwas, Nariman Point Fire Station |
| Cuffe Parade (`CUP`) | A2 | World Trade Center, Colaba Woods Garden |
| Cuffe Parade (`CUP`) | B2 | President Hotel, G.D. Somani School |
| Cuffe Parade (`CUP`) | A1 | Backbay Bus Depot, Navy Nagar |

None of these omitted gates lacked an official destination.

Southern stations from Science Centre to Cuffe Parade are where official gate coordinates are mostly missing, and OSM often has no letter-matched entrance (at CSMT, named OSM nodes describe nearby destinations, not official gate letters, so they were not assigned).

