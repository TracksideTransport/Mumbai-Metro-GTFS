# Timetable sources

All pages were retrieved on 29 November 2026 (America/New_York) through the operators' public websites. Intermediate station times are not published; the feed estimates them at 30 km/h along the OpenStreetMap shape. Arrival equals departure at every stop.

## Line 1 (MMOPL)

- Source: https://www.reliancemumbaimetro.com/metro-train-schedule.aspx
- Official text (as published): first train from Versova 05:30 and from Ghatkopar 05:30; last from Versova 23:25; last from Ghatkopar 23:50; weekday (Monday to Friday) headway 3.5 minutes in peak hours and 7 minutes off-peak. "On Saturdays, Sundays and public holidays a different schedule is followed depending on commuter footfall."
- In this feed: weekday `frequencies.txt` only. Peak clock windows 08:00–11:00 and 17:00–20:00 are **unconfirmed** (the page does not give them). Weekend service is omitted.

## Lines 2A, 2B, 7 and 9 (MMMOCL)

- Source: https://www.mmmocl.co.in/train-time-table ("Train Time Table") and https://www.mmmocl.co.in/ (Network Under Operation), retrieved 29 Nov 2026.
- Official figures are first and last trains only. No headway or intermediate times are published, so these routes have no `frequencies.txt` rows: each published first and last departure is one trip.

| Pattern | First | Last |
|---|---|---|
| 2A Dahisar (East) → Andheri (West) | 06:00 | 22:35 |
| 2A Andheri (West) → Dahisar (East) | 05:55 | 23:00 |
| 2A Dahanukarwadi → Dahisar (East) / reverse first | 05:55 both ways | Last published only Dahisar (East) → Dahanukarwadi 23:35 |
| 2A Dahanukarwadi → Andheri (West) | 05:50 | (none published) |
| 7/9 Gundavali → Kashigaon | 06:00 | 23:00 |
| 7/9 Kashigaon → Gundavali | 05:50 | 22:30 |
| 7 Dahisar (East) → Gundavali | 05:58 | 22:38 (this direction only) |
| 9 Dahisar (East) → Kashigaon | 06:33 | 23:33 (this direction only) |
| 2B Chembur → Maharashtra Nagar (Mandale) | 06:00 | 22:30 |
| 2B Maharashtra Nagar (Mandale) → Chembur | 06:00 | 22:15 |

Line 2B is built over all six fare-table stops, including Chembur (see `docs/fares.md`).

## Line 3 Aqua (MMRCL)

- First/last: MMRCL website passenger widget (English i18n in the public mmrcl.com JavaScript bundle), retrieved 29 Nov 2026: "First metro runs from Aarey JVLR at 05:55AM"; "Last metro runs from Cuffe Parade at 10:30PM". The opposite first and last are **not published separately**; this feed uses the same clock times both ways.
- Service level: MMRCL press release "46 Additional Train services on Aqua Line from 2nd Nov -Less waiting and fast travel" (3 Nov 2026): weekday trips increased from 291 to **337** with effect from 2 November 2026; peak headway reduced from 4 minutes 50 seconds to **4 minutes 25 seconds**; weekend services follow a separate, unpublished timetable. The older widget headway of 5 minutes 55 seconds is not used for weekday peak.
- In this feed: weekday `frequencies.txt` only. Peak headway 4 min 25 sec (265 s). Off-peak headway 7 min 50 sec (470 s) is **fitted** so that both directions sum to about 337 weekday trips. Peak windows 08:00–11:00 and 17:00–21:00 are **unconfirmed**.
- Ticket sales window from the public `metro-downtime` endpoint (first ticket 05:45, last ticket 23:15) is **not** used as a first/last train time.

## What this is not

- Not a clock-face station timetable. Intermediate times are estimated.
- Not a real-time feed. Cancellations, blockades and extra trains are not modelled.
- Not Navi Mumbai Metro, and not Mumbai Metro lines that were not yet in passenger service on 29 November 2026.
