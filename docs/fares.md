# How the Mumbai Metro fares are built

> **UNOFFICIAL.** Fares come from the operators' public fare calculators and from slabs checked against those calculators. They are not an official fare list. Confirm at the station, on the operator's app, or on the operator's website before travelling.

The feed prices **adult single journeys** only, in GTFS Fares v2, for every ordered pair of stations that one operator will sell as one ticket. Amounts are rupees 10, 20, 30, 40, 50, 60 or 70. There is no through ticket between different operators, and none between MMMOCL Line 2B and Lines 2A/7/9.

## 1. Line 1 (MMOPL) — official matrix

Every one of the 66 undirected pairs (132 directed pairs) is the official result of the MMOPL fare calculator on [Ticket Fares](https://www.reliancemumbaimetro.com/ticket-fares) (ASP.NET postback, retrieved 29 Nov 2026). Fares are ₹10, ₹20, ₹30 or ₹40. Versova–Ghatkopar is ₹40. Snapshots: `data/fares/raw/line1/line1_pairs.json`. These pairs are not flagged as near a slab edge, because they are not inferred from distance.

## 2. Line 3 (MMRCL) — official chainage and a checked slab table

Station chainage is the official value returned by the public fare-calculator API that [mmrcl.com](https://mmrcl.com/) uses for its own pages (`POST /en/api/v2/fare-calculator/`, retrieved 29 Nov 2026). The fare is the official `fare_amount` (not `special_fare`, which is sometimes higher: for example Aarey JVLR–Dadar Metro is ₹50 ordinary / ₹60 special). Distance slabs, checked against official calculator results including edge pairs, are:

| Chargeable km | Fare |
|---|---|
| ≤ 2 | ₹10 |
| ≤ 5 | ₹20 |
| ≤ 8 | ₹30 |
| ≤ 12 | ₹40 |
| ≤ 18 | ₹50 |
| ≤ 25 | ₹60 |
| otherwise (max official end-to-end 33.61 km) | ₹70 |

Aarey JVLR–Cuffe Parade is ₹70. Checks included SEEPZ–Santacruz Metro (8.531 km → ₹40), Aarey JVLR–Mahalaxmi Metro (24.301 km → ₹60) and Aarey JVLR–Jagannath Shankar Sheth Metro (25.388 km → ₹70). CSMI Airport-T1–Bandra-Kurla Complex is 4.524 km and official ₹20, so the ₹20/₹30 split is at 5 km, not 4 km. Pairs whose official distance sits close to a slab edge are listed in `data/fares/near_slab_edge.csv`.

## 3. Lines 2A, 2B, 7 and 9 (MMMOCL) — official calculator, inferred slabs

Fares were read from the official MMMOCL fare calculator (`POST pasenger_info/fare_details` on [mmmocl.co.in](https://www.mmmocl.co.in/), English, retrieved 29 Nov 2026). Mid-corridor checks:

- Dahisar (East)–Goregaon West ₹30 (about 14.7 km)
- Dahisar (East)–Dahanukarwadi ₹20
- Dindoshi–Magathane ₹20
- Poisar–Ovaripada ₹20
- Andheri (West)–Gundavali ₹60, equal to ₹30 + ₹30 via Dahisar (East)

Inferred slabs, which then reproduced those official results:

| Chargeable km | Fare |
|---|---|
| ≤ 3 | ₹10 |
| ≤ 12 | ₹20 |
| ≤ 21 | ₹30 |
| (cross-corridor 2A ↔ 7/9) | sum of the two legs via Dahisar (East) |

Chargeable kilometres for pairs not in the snapshot are the OpenStreetMap track distance along that corridor (not scaled to the official line length, which would have moved some mid-corridor stations across a slab). 54 directed pairs on the 2A/7/9 network and 4 on Line 2B are near a slab edge and are flagged.

Line 2B has **no official fare** to Lines 2A, 7 or 9, so this feed has no `fare_leg_rules` between `mmmocl_2b` and `mmmocl_2a79`. Chembur is in the fare table (₹10 to Diamond Garden, ₹20 to Mandale) and is included, even though the network page still says five stations.

## 4. Fare media

Same single-journey amount on every medium that operator offers (from the official fare-media / ticketing pages, retrieved 29 Nov 2026):

| Operator | `fare_media_id` | GTFS type | What it is |
|---|---|---|---|
| MMOPL | `paper_qr` | 1 | Paper QR single-journey ticket |
| MMOPL | `smart_card` | 2 | Line 1 smart card |
| MMOPL | `mobile_qr` | 4 | Mobile QR via Paytm, PhonePe or WhatsApp |
| MMMOCL | `paper_qr` | 1 | Paper QR single-journey ticket |
| MMMOCL | `ncmc_card` | 2 | Mumbai1 NCMC card |
| MMMOCL | `mumbai_one_app` | 4 | Mumbai One ticketing app |
| MMMOCL | `mobile_qr` | 4 | Mobile QR via WhatsApp |
| MMRCL | `paper_qr` | 1 | Paper QR single-journey ticket |
| MMRCL | `metroconnect3` | 4 | MetroConnect3 app |

A `fare_product_id` such as `sjt_mmople_line1_40` is sold on each of that operator's media at the same price (Fares v2 composite key `fare_product_id` + `fare_media_id`).

## 5. In the GTFS

- `fare_leg_rules.txt`: 1,920 rules (Line 1 132, Line 3 702, Lines 2A/7/9 1,056, Line 2B 30).
- `fare_products.txt`: 58 rows = each amount × that operator's media.
- `networks.txt` / `route_networks.txt` / `fare_leg_join_rules.txt`: legs on the same network join into one end-to-end fare (a 2A short plus a through 2A train, or a Line 7 train plus a Line 9 train). Changing operator, or changing between Line 2B and 2A/7/9, is two tickets.

## 6. Not included

- Child, return, season, concession, tourist or group tickets.
- MMRCL `special_fare` (time-limited or promotional); the feed uses ordinary `fare_amount`.
- Journeys that need two operators, or Line 2B plus 2A/7/9.
