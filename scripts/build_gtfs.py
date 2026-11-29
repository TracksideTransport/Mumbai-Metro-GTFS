#!/usr/bin/env python3
"""Build the unofficial Mumbai Metro static GTFS feed (Fares v2).

Standard library only. Inputs live under data/. Writes gtfs/ and
release/mumbai-metro-gtfs.zip. Coordinates and shapes come from
OpenStreetMap (read-only, ODbL); official names, codes, times and
fares come from the operators' public websites.
"""
from __future__ import annotations

import csv, io, json, math, re, zipfile
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT, REL = ROOT / "data", ROOT / "gtfs", ROOT / "release"
R_EARTH = 6371008.8

NETWORK = json.loads((DATA / "network.json").read_text())
STATIONS = json.loads((DATA / "stations.json").read_text())
TIMETABLE = json.loads((DATA / "timetables" / "timetable.json").read_text())
LINE3_OFFICIAL = json.loads((DATA / "source" / "mmrcl" / "line3_stations.json").read_text())
OSM_ROUTES = {e["id"]: e for e in json.loads((DATA / "osm" / "routes.json").read_text())["elements"]}
OSM_NODES = {e["id"]: e for e in json.loads((DATA / "osm" / "stations.json").read_text())["elements"]}
OSM_ENTRANCES = [
    e for e in json.loads((DATA / "osm" / "entrances.json").read_text())["elements"]
    if e.get("type") == "node" and "lat" in e
]

FEED_START = NETWORK["feed_start"]
FEED_END = NETWORK["feed_end"]
FEED_VERSION = NETWORK["feed_version"]
SPEED_KMH = float(NETWORK["commercial_speed_kmh"])  # estimated stop times only

# Inferred from official MMRCL fare-calculator distances (see docs/fares.md).
LINE3_SLABS = [(2, 10), (5, 20), (8, 30), (12, 40), (18, 50), (25, 60), (999, 70)]
# Inferred from official MMMOCL fare-calculator results + OSM track km.
MMMOCL_SLABS = [(3, 10), (12, 20), (21, 30), (24, 40), (32, 50), (40, 60), (999, 70)]
NEAR_EDGE_KM = 0.4

# ---------------------------------------------------------------------------
# geometry
# ---------------------------------------------------------------------------

def hav(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(min(1.0, h)))


def gate_slug(name):
    s = re.sub(r"[^A-Za-z0-9]+", "", name)
    return s or "X"


def match_osm_gate(gate_name, osm_name):
    def toks(s):
        s = s.upper().replace("-", "").replace(" ", "")
        for tok in ("GATE", "NO.", "NO", "EXIT", "ENTRY", "(LIFT)", "LIFT"):
            s = s.replace(tok, "")
        parts = re.findall(r"[A-Z]?\d+[A-Z]?", s) or ([s] if s else [])
        return {p for p in parts if p}

    g, o = toks(gate_name), toks(osm_name)
    if not g or not o:
        return False
    return bool(g & o) or gate_name.upper().replace(" ", "") in osm_name.upper().replace(" ", "")


def utm_to_wgs84(easting, northing, zone=43, northern=True):
    """Inverse UTM on WGS84. A few MMRCL gate coordinates are stored as UTM 43N."""
    a = 6378137.0
    f = 1 / 298.257223563
    e2 = f * (2 - f)
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    k0 = 0.9996
    x = easting - 500000.0
    y = northing if northern else northing - 10000000.0
    lon0 = math.radians((zone - 1) * 6 - 180 + 3)
    M = y / k0
    mu = M / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    phi1 = (
        mu
        + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu)
        + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
        + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
        + (1097 * e1 ** 4 / 512) * math.sin(8 * mu)
    )
    e2p = e2 / (1 - e2)
    sinp, cosp = math.sin(phi1), math.cos(phi1)
    tanp = math.tan(phi1)
    N1 = a / math.sqrt(1 - e2 * sinp ** 2)
    T1 = tanp ** 2
    C1 = e2p * cosp ** 2
    R1 = a * (1 - e2) / (1 - e2 * sinp ** 2) ** 1.5
    D = x / (N1 * k0)
    lat = phi1 - (N1 * tanp / R1) * (
        D ** 2 / 2
        - (5 + 3 * T1 + 10 * C1 - 4 * C1 ** 2 - 9 * e2p) * D ** 4 / 24
        + (61 + 90 * T1 + 298 * C1 + 45 * T1 ** 2 - 252 * e2p - 3 * C1 ** 2) * D ** 6 / 720
    )
    lon = lon0 + (
        D
        - (1 + 2 * T1 + C1) * D ** 3 / 6
        + (5 - 2 * C1 + 28 * T1 - 3 * C1 ** 2 + 8 * e2p + 24 * T1 ** 2) * D ** 5 / 120
    ) / cosp
    return math.degrees(lat), math.degrees(lon)


def is_wgs84_mumbai(lat, lon):
    return 18.8 <= lat <= 19.5 and 72.7 <= lon <= 73.2


def tidy_official(text):
    """Keep official wording; only collapse whitespace (including around commas)."""
    s = re.sub(r"\s+", " ", (text or "").strip())
    s = re.sub(r"\s*,\s*", ", ", s)
    letters = [c for c in s if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        # Title-case an all-caps phrase, then restore likely acronyms of 2+ letters
        # already handled by not touching mixed-case official strings.
        s = s.title()
    return s


def official_gate_destinations(gate):
    out, seen = [], set()
    for loc in gate.get("locations") or []:
        raw = loc.get("location") if isinstance(loc, dict) else loc
        text = tidy_official(raw or "")
        if not text:
            continue
        key = text.casefold()
        if key in seen:
            continue
        seen.add(key)
        out.append(text)
    return out


def exit_name_and_desc(gate_name, dests):
    """GTFS Schedule convention for a numbered entrance (location_type=2).

    From the GTFS Schedule Reference (gtfs.org, revised 26 Nov 2026):
    - stop_code is "short text or a number that identifies the location
      for riders" and "should be left empty for locations without a
      code presented to riders" — the official gate letter (A1, B2).
    - stop_name is the rider-facing name of the location. Destinations
      from official gates[].locations are kept in official order and
      joined with ', ', with no truncation (the spec has no length
      limit). The gate number is not repeated here (best practice:
      do not add stop codes to stop_name).
    - stop_desc "should not be a duplicate of stop_name", so it is
      left empty unless a distinct description exists (none does).
    - platform_code is "for a platform stop", so it stays empty.
    """
    if not dests:
        return gate_name, ""
    return ", ".join(dests), ""





def node_ll(nid):
    n = OSM_NODES.get(int(nid))
    if not n or "lat" not in n:
        raise SystemExit(f"OSM node {nid} missing from data/osm/stations.json")
    return float(n["lat"]), float(n["lon"])


def relation_shape(rel_id):
    rel = OSM_ROUTES[int(rel_id)]
    coords = []
    for m in rel.get("members") or []:
        if m.get("type") == "way" and "geometry" in m:
            for p in m["geometry"]:
                pt = (p["lat"], p["lon"])
                if not coords or hav(coords[-1], pt) > 0.3:
                    coords.append(pt)
    if len(coords) < 2:
        raise SystemExit(f"no geometry on OSM relation {rel_id}")
    return coords


def project_chainage(coords, lat, lon):
    best = (1e18, 0.0)
    acc = 0.0
    for i in range(len(coords) - 1):
        a, b = coords[i], coords[i + 1]
        seg = hav(a, b) or 1e-9

        def xy(p, o=a):
            x = (p[1] - o[1]) * math.cos(math.radians(o[0])) * 111320.0
            y = (p[0] - o[0]) * 110540.0
            return x, y

        bx, by = xy(b, a)
        px, py = xy((lat, lon), a)
        lab2 = bx * bx + by * by or 1e-9
        t = max(0.0, min(1.0, (px * bx + py * by) / lab2))
        dist = math.hypot(px - t * bx, py - t * by)
        ch = acc + t * seg
        if dist < best[0]:
            best = (dist, ch)
        acc += seg
    return best  # metres off alignment, chainage metres


def clip_shape(coords, start_ch, end_ch, step=25.0):
    """Return points along coords between chainages start_ch and end_ch (metres)."""
    if end_ch < start_ch:
        start_ch, end_ch = end_ch, start_ch
        coords = list(reversed(coords))
        # recompute total and flip
        total = sum(hav(coords[i], coords[i + 1]) for i in range(len(coords) - 1))
        # After reverse, old end becomes 0; map original start/end:
        # easier: just walk with flipped request already swapped, start at 0 relative.
        # We swapped so start_ch <= end_ch but they still refer to the original
        # orientation. Recompute by walking the reversed line from 0.
        # Actually after reverse, chainage 0 is the old end. Convert:
        # new_ch = total_original - old_ch. Let's do it cleanly below.
    # Walk original coords (already ordered so start_ch <= end_ch after possible
    # re-call). We'll implement a linear walk:
    out = []
    acc = 0.0
    # sample at vertices and every `step` metres inside the window
    for i in range(len(coords) - 1):
        a, b = coords[i], coords[i + 1]
        seg = hav(a, b)
        a_ch, b_ch = acc, acc + seg
        if b_ch < start_ch - 1e-6:
            acc = b_ch
            continue
        if a_ch > end_ch + 1e-6:
            break
        # include a if inside
        if a_ch >= start_ch - 1e-6 and a_ch <= end_ch + 1e-6:
            if not out or hav(out[-1], a) > 0.3:
                out.append(a)
        # interpolate interior samples and the window edges
        for target in [start_ch, end_ch]:
            if a_ch < target - 1e-6 <= b_ch:
                t = 0 if seg == 0 else (target - a_ch) / seg
                pt = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                if not out or hav(out[-1], pt) > 0.3:
                    out.append(pt)
        if seg >= step:
            t0 = max(0.0, (start_ch - a_ch) / seg) if seg else 0
            t1 = min(1.0, (end_ch - a_ch) / seg) if seg else 1
            n = max(0, int((t1 - t0) * seg / step))
            for k in range(1, n):
                t = t0 + (t1 - t0) * k / n
                pt = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                if not out or hav(out[-1], pt) > 0.3:
                    out.append(pt)
        if b_ch >= start_ch - 1e-6 and b_ch <= end_ch + 1e-6:
            if not out or hav(out[-1], b) > 0.3:
                out.append(b)
        acc = b_ch
    if len(out) < 2:
        raise SystemExit("clipped shape too short")
    return out


# ---------------------------------------------------------------------------
# stations / shapes
# ---------------------------------------------------------------------------

def line_stops(group):
    if group == "L7_9":
        return STATIONS["lines"]["L7"] + STATIONS["lines"]["L9"]
    if group == "L7_from_dahisar":
        # Dahisar (East) red platform then Line 7 towards Gundavali
        return [STATIONS["lines"]["L9"][0]] + list(reversed(STATIONS["lines"]["L7"]))
    if group in STATIONS["lines"]:
        return STATIONS["lines"][group]
    raise SystemExit(f"unknown station group {group}")


def slice_stops(group, from_id, to_id):
    stops = line_stops(group if group else "L2A")
    ids = [s["stop_id"] for s in stops]
    i, j = ids.index(from_id), ids.index(to_id)
    if i <= j:
        return stops[i : j + 1]
    return list(reversed(stops[j : i + 1]))


# Resolve coordinates once
STOP_XY = {}
for group, rows in STATIONS["lines"].items():
    for s in rows:
        STOP_XY[s["stop_id"]] = node_ll(s["osm_node"])

# Parent coords = centroid of children
PARENTS = {p["stop_id"]: p for p in STATIONS.get("parents") or []}
for p in PARENTS.values():
    xs = [STOP_XY[c] for c in p["children"] if c in STOP_XY]
    STOP_XY[p["stop_id"]] = (
        sum(x[0] for x in xs) / len(xs),
        sum(x[1] for x in xs) / len(xs),
    )


# Line 3: parent station + one platform per direction + open exits (entrances).
L3_PLATFORM = {}  # (station_stop_id, direction_id) -> platform stop_id
L3_PARENT_IDS = set()
L3_EXTRA_STOPS = []  # dicts: stop_id, name, loc_type, parent, code, wheelchair, platform_code
L3_ENTRANCE_NOTES = []


def build_line3_hierarchy():
    """Promote each Line 3 stop to a parent station with platforms and exits."""
    for s in STATIONS["lines"]["L3"]:
        code = s["stop_code"]
        parent_id = s["stop_id"]
        L3_PARENT_IDS.add(parent_id)
        detail_path = DATA / "source" / "mmrcl" / "station-detail" / f"{code}.json"
        if not detail_path.is_file():
            raise SystemExit(f"missing Line 3 station-detail {detail_path}")
        detail = json.loads(detail_path.read_text())
        try:
            off_lat, off_lon = float(detail["latitude"]), float(detail["longitude"])
        except (TypeError, ValueError, KeyError):
            off_lat = off_lon = None
        osm_xy = STOP_XY[parent_id]
        if off_lat is not None and is_wgs84_mumbai(off_lat, off_lon):
            parent_xy = (off_lat, off_lon)
            parent_src = "mmrcl_station_detail"
        else:
            parent_xy = osm_xy
            parent_src = "osm_station"
        STOP_XY[parent_id] = parent_xy
        p_sb, p_nb = f"{parent_id}_SB", f"{parent_id}_NB"
        STOP_XY[p_sb] = osm_xy
        STOP_XY[p_nb] = osm_xy
        L3_PLATFORM[(parent_id, 0)] = p_sb
        L3_PLATFORM[(parent_id, 1)] = p_nb

        gates = detail.get("gates") or []
        plats = detail.get("platforms") or []
        open_gates = [g for g in gates if str(g.get("status") or "").lower() == "open"]
        closed_gates = [g for g in gates if str(g.get("status") or "").lower() != "open"]
        if closed_gates:
            L3_ENTRANCE_NOTES.append(
                f"{code}: closed official gates omitted: "
                + ", ".join(g.get("gate_name") or "?" for g in closed_gates)
            )
        has_divyang = any(g.get("divyang_friendly") for g in open_gates)
        parent_wh = "1" if has_divyang else "0"

        def plat_towards(p):
            tw = p.get("train_towards") or {}
            return tw.get("afc_station_code") or tw.get("code")

        cuffe_plats = [p for p in plats if plat_towards(p) == "CUP"]
        aarey_plats = [p for p in plats if plat_towards(p) == "ARYJ"]
        if not cuffe_plats and not aarey_plats:
            cuffe_plats = [p for p in plats if "1" in (p.get("platform_name") or "")]
            aarey_plats = [p for p in plats if "2" in (p.get("platform_name") or "")]
        cuffe_p = cuffe_plats[0] if cuffe_plats else {"platform_name": "Platform towards Cuffe Parade"}
        aarey_p = aarey_plats[0] if aarey_plats else {"platform_name": "Platform towards Aarey JVLR"}
        if len(plats) > 2:
            L3_ENTRANCE_NOTES.append(
                f"{code}: official API lists {len(plats)} platforms "
                + "; ".join(
                    f"{p.get('platform_name')} towards {(p.get('train_towards') or {}).get('name')}"
                    for p in plats
                )
                + " — feed includes one platform per direction."
            )
        sb_name = cuffe_p.get("platform_name") or "Platform towards Cuffe Parade"
        nb_name = aarey_p.get("platform_name") or "Platform towards Aarey JVLR"
        sb_code = re.sub(r"[^0-9A-Za-z]+", "", (sb_name or "").replace("Platform No.", "").strip()) or "1"
        nb_code = re.sub(r"[^0-9A-Za-z]+", "", (nb_name or "").replace("Platform No.", "").strip()) or "2"

        L3_EXTRA_STOPS.append({
            "stop_id": parent_id, "name": s["name"], "loc_type": 1, "parent": "",
            "code": code, "wheelchair": parent_wh, "platform_code": "",
            "source": parent_src,
        })
        L3_EXTRA_STOPS.append({
            "stop_id": p_sb, "name": f"{s['name']} {sb_name}", "loc_type": 0,
            "parent": parent_id, "code": "", "wheelchair": parent_wh,
            "platform_code": sb_code,
        })
        L3_EXTRA_STOPS.append({
            "stop_id": p_nb, "name": f"{s['name']} {nb_name}", "loc_type": 0,
            "parent": parent_id, "code": "", "wheelchair": parent_wh,
            "platform_code": nb_code,
        })

        nearby_osm = []
        for e in OSM_ENTRANCES:
            dd = hav(parent_xy, (float(e["lat"]), float(e["lon"])))
            if dd <= 250:
                nearby_osm.append((dd, e))
        nearby_osm.sort(key=lambda x: x[0])
        used_ent = set()
        for g in open_gates:
            gname = (g.get("gate_name") or "").strip() or "Exit"
            lat = lon = source = None
            try:
                gla = float(g.get("gate_latitude") or 0)
                glo = float(g.get("gate_longitude") or 0)
                if is_wgs84_mumbai(gla, glo):
                    lat, lon, source = gla, glo, "mmrcl_station_detail"
                elif gla != 0 and glo != 0:
                    clat, clon = utm_to_wgs84(gla, glo, zone=43)
                    if is_wgs84_mumbai(clat, clon) and hav((clat, clon), parent_xy) <= 400:
                        lat, lon, source = clat, clon, "mmrcl_station_detail_utm43n"
                    else:
                        L3_ENTRANCE_NOTES.append(
                            f"{code}: open gate {gname!r} official coords look projected "
                            f"({gla}, {glo}) and UTM 43N conversion was not near the station"
                        )
            except (TypeError, ValueError):
                pass
            if lat is None:
                for dd, e in nearby_osm:
                    if e["id"] in used_ent:
                        continue
                    tags = e.get("tags") or {}
                    oname = tags.get("name") or tags.get("ref") or ""
                    if match_osm_gate(gname, oname):
                        lat, lon, source = float(e["lat"]), float(e["lon"]), f"osm_entrance/{e['id']}"
                        used_ent.add(e["id"])
                        break
            dests = official_gate_destinations(g)
            dest_label = ", ".join(dests) if dests else ""
            if lat is None:
                L3_ENTRANCE_NOTES.append(
                    f"{code}: open gate {gname!r} omitted — no MMRCL coordinates and no matching OSM entrance"
                    + (f"; leads to {dest_label}" if dest_label else "; no destination given")
                )
                continue
            eid = f"{parent_id}_E_{gate_slug(gname)}"
            base, n = eid, 2
            existing = {r["stop_id"] for r in L3_EXTRA_STOPS}
            while eid in existing:
                eid = f"{base}_{n}"
                n += 1
            STOP_XY[eid] = (lat, lon)
            stop_name, stop_desc = exit_name_and_desc(gname, dests)
            L3_EXTRA_STOPS.append({
                "stop_id": eid, "name": stop_name, "loc_type": 2,
                "parent": parent_id, "code": gname,
                "wheelchair": "1" if g.get("divyang_friendly") else "2",
                "platform_code": "", "desc": stop_desc,
            })
            L3_ENTRANCE_NOTES.append(
                f"{code}: Exit {gname} included from {source} at {lat:.6f},{lon:.6f} "
                f"divyang={bool(g.get('divyang_friendly'))}"
                + (f"; leads to {dest_label}" if dest_label else "; no destination given")
            )


build_line3_hierarchy()

# Station-level amenities from station-detail station_facilities.
# facility_class / facility_type follow the MBTA experimental GTFS-Facilities
# schema (https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md).
# Types not in that enum are recorded as "other" with the official name.
L3_AMENITY_MAP = {
    "First Aid Assistance": (6, "other"),
    "Separate Toilets": (6, "other"),
    "Extra Wide Automatic Flag Gates": (4, "other"),
    "Group Ticketing": (4, "other"),
    "Ticket vending & Card recharge": (4, "fare-vending-machine"),
    "Customer care": (5, "other"),
    "Drinking water facility": (6, "other"),
    "Public Wifi Available": (6, "other"),
    "Female CISF Staff": (5, "other"),
    "Parking Facilities": (3, "parking-area"),
}
# Station-wide flags or on-board features, not a station facility:
L3_AMENITY_SKIP = {
    "Differently Abled Friendly",
    "Reserved Spaces for wheelchair in train",
}


def line3_facilities():
    """Build experimental GTFS-Facilities rows for Line 3 parent stations."""
    facilities, properties = [], []
    for s in STATIONS["lines"]["L3"]:
        code = s["stop_code"]
        parent_id = s["stop_id"]
        station_name = s["name"]
        detail = json.loads((DATA / "source" / "mmrcl" / "station-detail" / f"{code}.json").read_text())
        seq = 0

        def add_fac(ftype, fclass, short, long_name, desc, wheelchair, fcode=""):
            nonlocal seq
            seq += 1
            fid = f"fac_{parent_id}_{seq:03d}"
            facilities.append((
                fid, fcode or "", fclass, ftype, parent_id,
                short, long_name, desc or "", "", "", wheelchair,
            ))
            return fid

        for item in detail.get("lifts") or []:
            raw_type = (item.get("lift_type") or "").strip().lower()
            if raw_type == "lift":
                ftype, fclass, kind = "elevator", 1, "Elevator"
            elif raw_type == "escalator":
                ftype, fclass, kind = "escalator", 1, "Escalator"
            else:
                ftype, fclass, kind = "other", 0, item.get("lift_type") or "Equipment"
            fcode = tidy_official(item.get("code") or "")
            loc = tidy_official(item.get("description_location") or "")
            place = tidy_official(item.get("available_outside_inside") or "")
            short = fcode or kind
            long_name = f"{station_name} {kind}" + (f" {fcode}" if fcode else "")
            if loc:
                long_name += f" ({loc})"
            desc_parts = [part for part in (loc, place) if part]
            wh = "1" if item.get("divyang_friendly") else "2"
            fid = add_fac(ftype, fclass, short, long_name, "; ".join(desc_parts), wh, fcode)
            if desc_parts:
                properties.append((fid, "note", "; ".join(desc_parts)))

        for kind in detail.get("station_facilities") or []:
            for det in kind.get("detail_list") or []:
                name = tidy_official(det.get("facility_name") or "")
                if not name or name in L3_AMENITY_SKIP:
                    continue
                fclass, ftype = L3_AMENITY_MAP.get(name, (6, "other"))
                long_name = f"{station_name}: {name}"
                add_fac(ftype, fclass, name, long_name, "", "0")

    definitions = [(
        "note",
        "Additional notes or information about the facility, such as the official location description.",
        "Text",
    )]
    return facilities, properties, definitions


def route_def(route_id):
    for r in NETWORK["routes"]:
        if r["route_id"] == route_id:
            return r
    raise KeyError(route_id)


def shape_for_direction(route_id, direction_id, stops):
    rd = route_def(route_id)
    rels = rd["osm_relations"][str(direction_id)]
    if isinstance(rels, list):
        # stitch several relations in listed order (Line 7/9 through)
        coords = []
        for rid in rels:
            part = relation_shape(rid)
            if not coords:
                coords = part
            else:
                # drop overlapping first point if close
                if hav(coords[-1], part[0]) < 80:
                    coords.extend(part[1:])
                elif hav(coords[-1], part[-1]) < 80:
                    coords.extend(reversed(part[:-1]))
                else:
                    coords.extend(part)
    else:
        coords = relation_shape(rels)
    # chainage of first and last stop
    first_ll, last_ll = STOP_XY[stops[0]["stop_id"]], STOP_XY[stops[-1]["stop_id"]]
    _, ch0 = project_chainage(coords, *first_ll)
    _, ch1 = project_chainage(coords, *last_ll)
    # If the relation is oriented opposite the stop list, reverse it
    if ch1 < ch0:
        coords = list(reversed(coords))
        _, ch0 = project_chainage(coords, *first_ll)
        _, ch1 = project_chainage(coords, *last_ll)
    # pad a few metres so the first/last stops sit on the polyline
    return clip_shape(coords, max(0.0, ch0 - 5), ch1 + 5)


def stop_chainages(stops, shape):
    out = []
    for s in stops:
        _, ch = project_chainage(shape, *STOP_XY[s["stop_id"]])
        out.append(ch)
    # ensure strictly increasing by a centimetre if needed
    for i in range(1, len(out)):
        if out[i] <= out[i - 1]:
            out[i] = out[i - 1] + 0.01
    return out


# ---------------------------------------------------------------------------
# times
# ---------------------------------------------------------------------------

def parse_hms(s):
    h, m, sec = map(int, s.split(":"))
    return h * 3600 + m * 60 + sec


def fmt_hms(sec):
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def stop_times_for(shape_chainages, start_sec):
    """Estimated times: official/OSM along-track km at SPEED_KMH. Arrival = departure."""
    t = []
    ch0 = shape_chainages[0]
    prev = start_sec - 1
    for ch in shape_chainages:
        km = (ch - ch0) / 1000.0
        sec = start_sec + km / SPEED_KMH * 3600.0
        sec = max(prev + 1, int(round(sec)))
        t.append(sec)
        prev = sec
    return t


def fitted_offpeak_headway(first, last, peak_windows, peak_hw, target_trips_both_ways):
    """Pick an off-peak headway (seconds) so both directions ≈ official weekday trips."""
    start, end = parse_hms(first), parse_hms(last)
    peak = [(parse_hms(a), parse_hms(b)) for a, b in peak_windows]
    def peak_overlap(a, b):
        tot = 0
        for p0, p1 in peak:
            tot += max(0, min(b, p1) - max(a, p0))
        return tot
    peak_secs = peak_overlap(start, end)
    off_secs = (end - start) - peak_secs
    # trips per direction target
    per_dir = target_trips_both_ways / 2.0
    peak_trips = peak_secs / peak_hw if peak_hw else 0
    remain = max(1.0, per_dir - peak_trips)
    return max(60, int(round(off_secs / remain)))


def iterate_windows(first, last, peak_windows, peak_hw, off_hw):
    """Yield (start, end, headway) covering [first, last)."""
    start, end = parse_hms(first), parse_hms(last)
    peaks = sorted((parse_hms(a), parse_hms(b)) for a, b in peak_windows)
    cuts = [start, end]
    for a, b in peaks:
        if start < a < end:
            cuts.append(a)
        if start < b < end:
            cuts.append(b)
    cuts = sorted(set(cuts))
    for a, b in zip(cuts, cuts[1:]):
        mid = (a + b) / 2
        in_peak = any(p0 <= mid < p1 for p0, p1 in peaks)
        yield fmt_hms(a), fmt_hms(b), peak_hw if in_peak else off_hw


# ---------------------------------------------------------------------------
# fares
# ---------------------------------------------------------------------------

def slab_fare(km, slabs):
    if km <= 0:
        return None
    for limit, fare in slabs:
        if km <= limit:
            return fare
    return slabs[-1][1]


def near_edge(km, slabs):
    for limit, _ in slabs[:-1]:
        if abs(km - limit) <= NEAR_EDGE_KM:
            return True
    return False


def load_line1_pairs():
    p = DATA / "fares" / "raw" / "line1" / "line1_pairs.json"
    raw = json.loads(p.read_text())
    # map calculator ids 1..12 to stop_ids in L1 order
    l1 = STATIONS["lines"]["L1"]
    id_to_stop = {i + 1: l1[i]["stop_id"] for i in range(12)}
    out = {}
    for key, val in raw.items():
        a, b = map(int, key.split("-"))
        fare = int(float(val["fare"]))
        sa, sb = id_to_stop[a], id_to_stop[b]
        out[(sa, sb)] = fare
        out[(sb, sa)] = fare
    return out


def load_line3_chainage():
    ch = {}
    for row in LINE3_OFFICIAL:
        ch["L3_" + row["code"]] = float(row["official_km_from_ARYJ"])
    return ch


def mmmocl_osm_km(stop_a, stop_b, chainage_maps):
    """Along-track km on a single corridor, or None if different corridors."""
    for cmap in chainage_maps:
        if stop_a in cmap and stop_b in cmap:
            return abs(cmap[stop_a] - cmap[stop_b]) / 1000.0
    return None


# ---------------------------------------------------------------------------
# writers
# ---------------------------------------------------------------------------

def write_gtfs(name, rows, headers):
    path = OUT / name
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        for row in rows:
            w.writerow(row)
    return path


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    REL.mkdir(parents=True, exist_ok=True)

    # ---- agencies / routes / networks
    agencies = [
        (a["agency_id"], a["agency_name"], a["agency_url"], NETWORK["timezone"], NETWORK["lang"])
        for a in NETWORK["agencies"]
    ]
    routes, route_networks = [], []
    for r in NETWORK["routes"]:
        routes.append((
            r["route_id"], r["agency_id"], r["route_short_name"], r["route_long_name"],
            1, r["route_color"], r["route_text_color"],
        ))
        route_networks.append((r["network_id"], r["route_id"]))
    networks = [(n["network_id"], n["network_name"]) for n in NETWORK["networks"]]

    # ---- shapes and representative chainages
    shapes = []  # (shape_id, seq, lat, lon)
    shape_id_of = {}  # (route_id, direction_id, tuple(stop_ids)) -> shape_id
    shape_ch_of = {}

    def ensure_shape(route_id, direction_id, stops):
        key = (route_id, direction_id, tuple(s["stop_id"] for s in stops))
        if key in shape_id_of:
            return shape_id_of[key], shape_ch_of[key]
        # Direction 1: reverse a matching direction-0 shape so chainage stays monotonic.
        if direction_id == 1:
            rev = list(reversed(stops))
            k0 = (route_id, 0, tuple(s["stop_id"] for s in rev))
            if k0 not in shape_id_of:
                ensure_shape(route_id, 0, rev)
            sid0, ch0 = shape_id_of[k0], shape_ch_of[k0]
            sid = f"shp_{route_id}_d{direction_id}_{stops[0]['stop_id']}_{stops[-1]['stop_id']}"
            pts = [(float(lat), float(lon)) for _sid, _seq, lat, lon in shapes if _sid == sid0]
            pts = list(reversed(pts))
            # If the short id shp_ROUTE_1 is free and this is a canonical pattern, keep a short id
            short = f"shp_{route_id}_1"
            if not any(s[0] == short for s in shapes):
                sid = short if sid0.endswith("_0") or sid0 == f"shp_{route_id}_0" else sid
            for i, (lat, lon) in enumerate(pts, 1):
                shapes.append((sid, i, f"{lat:.6f}", f"{lon:.6f}"))
            total = 0.0
            ch = [0.0]
            for i in range(1, len(pts)):
                total += hav(pts[i - 1], pts[i])
                ch_pt = total
                # map stop chainages as total - original (reversed)
            ch = [ (ch0[-1] - c) for c in reversed(ch0) ]
            shape_id_of[key] = sid
            shape_ch_of[key] = ch
            return sid, ch
        sid = f"shp_{route_id}_d{direction_id}_{stops[0]['stop_id']}_{stops[-1]['stop_id']}"
        # reuse a shorter id if possible
        short = f"shp_{route_id}_{direction_id}"
        # unique
        if any(s[0] == short for s in shapes) and shape_id_of:
            pass
        else:
            # only use short id for the full canonical pattern of that route+dir
            canon = {
                "L1": "L1", "L2A": "L2A", "L2B": "L2B", "L3": "L3",
                "L7": "L7_from_dahisar", "L9": "L9", "L7_9": "L7_9",
            }
        used_short = False
        if not any(s[0] == short for s in shapes):
            # check whether this is the default full stop list for the route
            defaults = {
                "L1": line_stops("L1"),
                "L2A": line_stops("L2A"),
                "L2B": line_stops("L2B"),
                "L3": line_stops("L3"),
                "L7": line_stops("L7_from_dahisar"),
                "L9": line_stops("L9"),
                "L7_9": line_stops("L7_9"),
            }
            def_stops = defaults.get(route_id)
            if def_stops:
                ids = [s["stop_id"] for s in stops]
                dids = [s["stop_id"] for s in def_stops]
                if ids == dids or ids == list(reversed(dids)):
                    sid = short
                    used_short = True
        pts = shape_for_direction(route_id, direction_id, stops)
        for i, (lat, lon) in enumerate(pts, 1):
            shapes.append((sid, i, f"{lat:.6f}", f"{lon:.6f}"))
        ch = stop_chainages(stops, pts)
        shape_id_of[key] = sid
        shape_ch_of[key] = ch
        return sid, ch

    # Precompute MMMOCL corridor chainages (OSM metres) from a full-line shape
    def corridor_chainage(group, route_for_shape):
        stops = line_stops(group)
        # direction 0 as listed
        sid, ch = ensure_shape(route_for_shape, 0, stops)
        return {s["stop_id"]: c for s, c in zip(stops, ch)}

    ch_l2a = corridor_chainage("L2A", "L2A")
    ch_l7 = corridor_chainage("L7", "L7")  # uses L7_from_dahisar default? wait
    # Fix: Line 7 canonical stops should be L7 only (Gundavali–Ovaripada) for distance
    # Recompute L7 on its own stop list with L7 relation (dir 0 is Gundavali→Dahisar in OSM
    # relation 13989914, but our L7 list is Gundavali→Ovaripada — that's fine).
    ch_l7 = {s["stop_id"]: c for s, c in zip(
        STATIONS["lines"]["L7"],
        stop_chainages(STATIONS["lines"]["L7"], shape_for_direction("L7", 0, STATIONS["lines"]["L7"])),
    )}
    # Also put a shape for L7 Gundavali–Ovaripada into the file
    ensure_shape("L7", 0, STATIONS["lines"]["L7"])
    ensure_shape("L7", 1, list(reversed(STATIONS["lines"]["L7"])))
    ch_l9 = corridor_chainage("L9", "L9")
    ch_l2b = corridor_chainage("L2B", "L2B")

    # ---- stops / areas
    stops_rows = []
    areas, stop_areas = [], []
    seen_stops = set()

    def add_stop(stop_id, name, loc_type, parent, code=None, wheelchair="", platform_code="", desc=""):
        if stop_id in seen_stops:
            return
        seen_stops.add(stop_id)
        lat, lon = STOP_XY[stop_id]
        stops_rows.append((
            stop_id, code or "", name, desc or "", f"{lat:.6f}", f"{lon:.6f}", loc_type, parent or "",
            wheelchair or "", platform_code or "",
        ))
        # fare area: parents and standalone platforms get an area; child platforms
        # and entrances share the parent area when one exists.
        area_id = parent or stop_id
        if loc_type == 1 or not parent:
            areas.append((area_id, name))
        stop_areas.append((stop_id, area_id))

    for p in PARENTS.values():
        add_stop(p["stop_id"], p["name"], 1, "", None)
    for group, rows in STATIONS["lines"].items():
        for s in rows:
            if s["stop_id"] in L3_PARENT_IDS:
                continue  # parent + platforms + entrances added below
            add_stop(
                s["stop_id"], s["name"], 0, s.get("parent_station") or "",
                s.get("stop_code") or "",
            )
    for rec in L3_EXTRA_STOPS:
        add_stop(
            rec["stop_id"], rec["name"], rec["loc_type"], rec["parent"],
            rec.get("code") or "", rec.get("wheelchair") or "", rec.get("platform_code") or "",
            rec.get("desc") or "",
        )

    # ---- transfers for official interchanges if the walk is short
    transfers = []
    WALK_MPS = 1.2
    for item in STATIONS.get("official_interchanges_to_consider") or []:
        a, b = item["a"], item["b"]
        if a not in STOP_XY or b not in STOP_XY:
            continue
        dist = hav(STOP_XY[a], STOP_XY[b])
        if dist > 500:
            continue
        secs = max(180, int(round(dist / WALK_MPS)))
        transfers.append((a, b, 2, secs))
        transfers.append((b, a, 2, secs))

    # ---- calendar / trips / stop_times / frequencies
    calendars = []
    for sid, days in TIMETABLE["services"].items():
        calendars.append((
            sid, days["monday"], days["tuesday"], days["wednesday"], days["thursday"],
            days["friday"], days["saturday"], days["sunday"], FEED_START, FEED_END,
        ))

    trips, stop_times, frequencies = [], [], []

    def add_trip(trip_id, route_id, service_id, headsign, direction_id, shape_id, stops, start_hms):
        trips.append((route_id, service_id, trip_id, headsign, direction_id, shape_id))
        key = (route_id, direction_id, tuple(s["stop_id"] for s in stops))
        # shape chainage may be stored under this exact key
        if key in shape_ch_of:
            ch = shape_ch_of[key]
        else:
            sid, ch = ensure_shape(route_id, direction_id, stops)
            shape_id = sid
            # rewrite last trip shape if it changed — shouldn't
        secs = stop_times_for(ch, parse_hms(start_hms))
        # Cap between-stop speed at 80 km/h so a broken chainage cannot emit a 1-second hop.
        prev_xy = None
        for seq, (s, sec) in enumerate(zip(stops, secs), 1):
            xy = STOP_XY[s["stop_id"]]
            if prev_xy is not None:
                min_sec = int(round(hav(prev_xy, xy) / 1000.0 / 80.0 * 3600.0))
                sec = max(sec, parse_hms(stop_times[-1][1]) + max(1, min_sec))
            clock = fmt_hms(sec)
            stop_times.append((trip_id, clock, clock, s["stop_id"], seq))
            prev_xy = xy

    def pattern_stops(pat, direction_id):
        if pat.get("from_stop") and pat.get("to_stop") and pat["id"].startswith("l2a_"):
            # slice L2A
            base = STATIONS["lines"]["L2A"]
            ids = [s["stop_id"] for s in base]
            a, b = ids.index(pat["from_stop"]), ids.index(pat["to_stop"])
            lo, hi = min(a, b), max(a, b)
            seg = base[lo : hi + 1]
            # direction 0 is from_stop → to_stop as listed in the pattern
            if direction_id == 0:
                if ids[0:1] and seg[0]["stop_id"] != pat["from_stop"]:
                    seg = list(reversed(seg))
            else:
                if seg[0]["stop_id"] != pat["to_stop"]:
                    seg = list(reversed(seg))
            return seg
        group = pat.get("station_group") or pat["route_id"]
        stops = line_stops(group)
        if direction_id == 1:
            stops = list(reversed(stops))
        if any(s["stop_id"] in L3_PARENT_IDS for s in stops):
            mapped = []
            for s in stops:
                pid = L3_PLATFORM.get((s["stop_id"], direction_id))
                if pid:
                    mapped.append({**s, "stop_id": pid, "parent_station": s["stop_id"]})
                else:
                    mapped.append(s)
            stops = mapped
        return stops

    for pat in TIMETABLE["patterns"]:
        for d in (0, 1):
            first = (pat.get("first") or {}).get(str(d))
            last = (pat.get("last") or {}).get(str(d))
            if not first:
                continue
            stops = pattern_stops(pat, d)
            headsign = pat[f"direction_{d}_headsign"]
            shape_id, _ = ensure_shape(pat["route_id"], d, stops)
            freqs = pat.get("frequencies")
            if freqs:
                peak_hw = freqs["peak_headway_secs"]
                windows = freqs["peak_windows_unconfirmed"]
                if freqs["mode"] == "peak_offpeak_fitted_to_trip_count":
                    off_hw = fitted_offpeak_headway(
                        first, last or first, windows, peak_hw, freqs["weekday_trips_official"],
                    )
                    # store for docs
                    freqs["offpeak_headway_secs_fitted"] = off_hw
                else:
                    off_hw = freqs["offpeak_headway_secs"]
                trip_id = f"{pat['id']}_d{d}_rep"
                add_trip(trip_id, pat["route_id"], pat["service_id"], headsign, d, shape_id, stops, first)
                end_time = last or first
                for ws, we, hw in iterate_windows(first, end_time, windows, peak_hw, off_hw):
                    if parse_hms(we) <= parse_hms(ws):
                        continue
                    frequencies.append((trip_id, ws, we, hw, 0))
            else:
                # first (and last if different)
                add_trip(f"{pat['id']}_d{d}_first", pat["route_id"], pat["service_id"],
                         headsign, d, shape_id, stops, first)
                if last and last != first:
                    add_trip(f"{pat['id']}_d{d}_last", pat["route_id"], pat["service_id"],
                             headsign, d, shape_id, stops, last)

    # ---- Fares v2
    rider = [("adult", "Adult", 1, "")]
    media = [
        ("paper_qr", "Paper QR ticket (single journey)", 1),
        ("smart_card", "Smart card", 2),
        ("ncmc_card", "Mumbai1 (NCMC) card", 2),
        ("metroconnect3", "MetroConnect3 app", 4),
        ("mumbai_one_app", "Mumbai One ticketing app", 4),
        ("mobile_qr", "Mobile QR ticket (Paytm, PhonePe or WhatsApp)", 4),
    ]
    # which media apply to which network (same SJT price)
    media_of = {
        "mmople_line1": ["paper_qr", "smart_card", "mobile_qr"],
        "mmmocl_2a79": ["paper_qr", "ncmc_card", "mumbai_one_app", "mobile_qr"],
        "mmmocl_2b": ["paper_qr", "ncmc_card", "mumbai_one_app", "mobile_qr"],
        "mmrcl_line3": ["paper_qr", "metroconnect3"],
    }

    products = []  # may have duplicate product_id with different media (allowed)
    used_product = set()
    def product(pid, name, media_id, amount):
        products.append((pid, name, "adult", media_id, f"{amount:.2f}", "INR"))
        used_product.add((pid, media_id))

    def ensure_products(network_id, amount):
        pid = f"sjt_{network_id}_{amount}"
        name = f"Single journey ₹{amount}"
        for mid in media_of[network_id]:
            if (pid, mid) not in used_product:
                product(pid, name, mid, amount)
        return pid

    leg_rules = []  # rule_id optional; we omit and use from/to/network/product
    flagged = []

    # Line 1 official matrix
    line1_pairs = load_line1_pairs()
    for (a, b), fare in sorted(line1_pairs.items()):
        # area is the stop (no parents on Line 1)
        pid = ensure_products("mmople_line1", fare)
        leg_rules.append(("mmople_line1", a, b, pid))

    # Line 3 official chainage + inferred slabs (verified against official calculator)
    ch3 = load_line3_chainage()
    l3_ids = [s["stop_id"] for s in STATIONS["lines"]["L3"]]
    for a in l3_ids:
        for b in l3_ids:
            if a == b:
                continue
            km = abs(ch3[a] - ch3[b])
            fare = slab_fare(km, LINE3_SLABS)
            pid = ensure_products("mmrcl_line3", fare)
            leg_rules.append(("mmrcl_line3", a, b, pid))
            if near_edge(km, LINE3_SLABS):
                flagged.append(("L3", a, b, round(km, 3), fare))

    # MMMOCL 2A / 7 / 9 intra-corridor slabs, cross-corridor via Dahisar East (sum)
    def area_id(stop_id):
        # child platforms share the parent area
        for p in PARENTS.values():
            if stop_id in p["children"]:
                return p["stop_id"]
        return stop_id

    group_2a = [s["stop_id"] for s in STATIONS["lines"]["L2A"]]
    group_red = [s["stop_id"] for s in STATIONS["lines"]["L7"]] + [s["stop_id"] for s in STATIONS["lines"]["L9"]]
    # unique area-level ids for red (Dahisar child + L7 + L9 others)
    def fare_mmmocl(a, b):
        km = mmmocl_osm_km(a, b, [ch_l2a, {**ch_l7, **ch_l9}])
        # ch_l7 and ch_l9 are not in the same coordinate system, so only use
        # combined map when both stops are in the same cmap. mmmocl_osm_km already
        # tries each map separately. For L7+L9 through, build a joined red chainage:
        return km

    # Joined red-line chainage: L7 metres, then L9 continuing after Dahisar East
    # Place Dahisar East at the end of L7 using the L7 relation (it includes Dahisar).
    l7_plus = STATIONS["lines"]["L7"] + [STATIONS["lines"]["L9"][0]]
    # shape Gundavali→Dahisar using L7 dir 0 (relation includes Dahisar)
    # Our L7 dir 0 shape was built on Gundavali–Ovaripada only. Build one to Dahisar:
    red_stops = STATIONS["lines"]["L7"] + STATIONS["lines"]["L9"]
    # Use L7_9 direction 0 shape (Gundavali → Kashigaon)
    sid_red, ch_red_list = ensure_shape("L7_9", 0, red_stops)
    ch_red = {s["stop_id"]: c for s, c in zip(red_stops, ch_red_list)}

    def intra_or_via(a, b):
        # same corridor?
        for cmap, label in ((ch_l2a, "2A"), (ch_red, "red"), (ch_l2b, "2B")):
            if a in cmap and b in cmap:
                km = abs(cmap[a] - cmap[b]) / 1000.0
                return slab_fare(km, MMMOCL_SLABS), km, label
        # 2A ↔ red via Dahisar East (official calculator prices this as the sum)
        if (a in ch_l2a and b in ch_red) or (a in ch_red and b in ch_l2a):
            da = "L2A_DAHISAR_EAST" if a in ch_l2a else "L9_DAHISAR_EAST"
            db = "L2A_DAHISAR_EAST" if b in ch_l2a else "L9_DAHISAR_EAST"
            # both sides use their Dahisar child; areas are the same parent
            fare_a, km_a, _ = intra_or_via(a, da if a in ch_l2a else db)
            fare_b, km_b, _ = intra_or_via(b, db if b in ch_red or b in ch_l2a else da)
            # careful: if a on 2A, da = L2A_DAHISAR_EAST; if b on red, db = L9_DAHISAR_EAST
            if a in ch_l2a:
                fa, ka, _ = intra_or_via(a, "L2A_DAHISAR_EAST")
                fb, kb, _ = intra_or_via(b, "L9_DAHISAR_EAST")
            else:
                fa, ka, _ = intra_or_via(a, "L9_DAHISAR_EAST")
                fb, kb, _ = intra_or_via(b, "L2A_DAHISAR_EAST")
            return fa + fb, (ka or 0) + (kb or 0), "via_dahisar"
        return None, None, None

    # rewrite intra_or_via more clearly
    def pair_fare_mmmocl(a, b):
        if a == b:
            return 0, 0.0, "same"
        for cmap in (ch_l2a, ch_red, ch_l2b):
            if a in cmap and b in cmap:
                km = abs(cmap[a] - cmap[b]) / 1000.0
                return slab_fare(km, MMMOCL_SLABS), km, "corridor"
        if (a in ch_l2a and b in ch_red) or (a in ch_red and b in ch_l2a):
            a2, b2 = (a, b) if a in ch_l2a else (b, a)
            fa, ka, _ = pair_fare_mmmocl(a2, "L2A_DAHISAR_EAST")
            fb, kb, _ = pair_fare_mmmocl(b2, "L9_DAHISAR_EAST")
            return fa + fb, ka + kb, "via_dahisar"
        return None, None, None

    def emit_mmmocl(network_id, ids):
        for a in ids:
            for b in ids:
                if a == b:
                    continue
                fare, km, how = pair_fare_mmmocl(a, b)
                if fare is None:
                    continue
                # use parent areas so L2A and L9 Dahisar share an area
                aa, bb = area_id(a), area_id(b)
                if aa == bb:
                    continue
                pid = ensure_products(network_id, fare)
                # avoid duplicate area pairs
                key = (network_id, aa, bb)
                if any(r[0] == network_id and r[1] == aa and r[2] == bb for r in leg_rules):
                    continue
                leg_rules.append((network_id, aa, bb, pid))
                if how == "corridor" and km is not None and near_edge(km, MMMOCL_SLABS):
                    flagged.append((network_id, a, b, round(km, 3), fare))

    emit_mmmocl("mmmocl_2a79", group_2a + group_red)
    emit_mmmocl("mmmocl_2b", [s["stop_id"] for s in STATIONS["lines"]["L2B"]])

    join_rules = [
        ("mmople_line1", "mmople_line1"),
        ("mmmocl_2a79", "mmmocl_2a79"),
        ("mmmocl_2b", "mmmocl_2b"),
        ("mmrcl_line3", "mmrcl_line3"),
    ]

    # ---- attributions / feed_info
    feed_info = [(
        "TracksideTransport (community-maintained, unofficial)",
        "https://github.com/TracksideTransport/Mumbai-Metro-GTFS",
        "en", FEED_START, FEED_END, FEED_VERSION,
        "https://github.com/TracksideTransport/Mumbai-Metro-GTFS",
    )]
    attributions = [
        ("ttx", "TracksideTransport (community-maintained, unofficial)", 1, 0, 0,
         "https://github.com/TracksideTransport/Mumbai-Metro-GTFS"),
        ("osm", "(c) OpenStreetMap contributors, ODbL 1.0 (stop coordinates, shapes.txt)", 1, 0, 0,
         "https://www.openstreetmap.org/copyright"),
        ("mmopl", "Mumbai Metro One Private Limited (operator; Line 1 timetable and official fare calculator on reliancemumbaimetro.com, retrieved 29 Nov 2026)", 0, 1, 0,
         "https://www.reliancemumbaimetro.com/"),
        ("mmmocl", "Maha Mumbai Metro Operation Corporation Limited (operator; Network Under Operation, Train Time Table, Fare Table / fare calculator and Fare Media pages on mmmocl.co.in, retrieved 29 Nov 2026)", 0, 1, 0,
         "https://www.mmmocl.co.in/"),
        ("mmrcl", "Mumbai Metro Rail Corporation Limited (operator; official website and public portal.mmrcl.com JSON used by mmrcl.com for Line 3 stations, colour, fares and press releases, retrieved 29 Nov 2026)", 0, 1, 0,
         "https://mmrcl.com/"),
        ("wikipedia_colors", "Wikipedia contributors, Module:Adjacent stations/Mumbai Metro, revision 1378696473 (5 Oct 2026), CC BY-SA 4.0 — Line 1 colour #00AEEF only (no official hex was found on the operator site)", 1, 0, 0,
         "https://en.wikipedia.org/w/index.php?title=Module:Adjacent_stations/Mumbai_Metro&oldid=1378696473"),
    ]

    # Snap platform coordinates to the nearest used shape (OSM track), so
    # offset platform nodes are not tens of metres off the alignment.
    used_now = {row[5] for row in trips}
    shape_pts = {}
    for sid, seq, lat, lon in shapes:
        if sid in used_now:
            shape_pts.setdefault(sid, []).append((float(lat), float(lon)))

    def snap(lat, lon):
        best = (1e18, lat, lon)
        for pts in shape_pts.values():
            off, _ch = project_chainage(pts, lat, lon)
            # recover the projected point by walking chainage
            acc = 0.0
            proj = pts[0]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                seg = hav(a, b) or 1e-9
                if acc + seg >= _ch or i == len(pts) - 2:
                    t = 0 if seg == 0 else min(1.0, max(0.0, (_ch - acc) / seg))
                    proj = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                    break
                acc += seg
            if off < best[0]:
                best = (off, proj[0], proj[1])
        return best[1], best[2]

    new_rows = []
    for row in stops_rows:
        stop_id, code, name, desc, lat, lon, loc_type, parent, wh, pcode = row
        # Snap only boarding platforms onto the track. Parents keep official
        # (or OSM) station coordinates; entrances keep gate coordinates.
        if loc_type == 0:
            nlat, nlon = snap(float(lat), float(lon))
            STOP_XY[stop_id] = (nlat, nlon)
            row = (stop_id, code, name, desc, f"{nlat:.6f}", f"{nlon:.6f}", loc_type, parent, wh, pcode)
        new_rows.append(row)
    stops_rows = new_rows
    # Recompute non-Line-3 parent centroids from snapped children (Dahisar East).
    for p in PARENTS.values():
        xs = [STOP_XY[c] for c in p["children"] if c in STOP_XY]
        if xs:
            STOP_XY[p["stop_id"]] = (sum(x[0] for x in xs) / len(xs), sum(x[1] for x in xs) / len(xs))
            plat, plon = STOP_XY[p["stop_id"]]
            stops_rows = [
                (sid, code, name, desc, f"{plat:.6f}", f"{plon:.6f}", loc, par, wh, pcode) if sid == p["stop_id"] else
                (sid, code, name, desc, la, lo, loc, par, wh, pcode)
                for sid, code, name, desc, la, lo, loc, par, wh, pcode in stops_rows
            ]

    # ---- write
    write_gtfs("agency.txt", agencies,
               ["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"])
    write_gtfs("routes.txt", routes,
               ["route_id", "agency_id", "route_short_name", "route_long_name", "route_type", "route_color", "route_text_color"])
    write_gtfs("stops.txt", stops_rows,
               ["stop_id", "stop_code", "stop_name", "stop_desc", "stop_lat", "stop_lon", "location_type", "parent_station", "wheelchair_boarding", "platform_code"])
    used_shapes = {row[5] for row in trips}
    shapes = [s for s in shapes if s[0] in used_shapes]
    write_gtfs("shapes.txt", shapes,
               ["shape_id", "shape_pt_sequence", "shape_pt_lat", "shape_pt_lon"])
    write_gtfs("calendar.txt", calendars,
               ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"])
    write_gtfs("trips.txt", trips,
               ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id", "shape_id"])
    write_gtfs("stop_times.txt", stop_times,
               ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"])
    write_gtfs("frequencies.txt", frequencies,
               ["trip_id", "start_time", "end_time", "headway_secs", "exact_times"])
    if transfers:
        write_gtfs("transfers.txt", transfers,
                   ["from_stop_id", "to_stop_id", "transfer_type", "min_transfer_time"])
    write_gtfs("networks.txt", networks, ["network_id", "network_name"])
    write_gtfs("route_networks.txt", route_networks, ["network_id", "route_id"])
    write_gtfs("areas.txt", areas, ["area_id", "area_name"])
    write_gtfs("stop_areas.txt", stop_areas, ["stop_id", "area_id"])
    write_gtfs("rider_categories.txt", rider,
               ["rider_category_id", "rider_category_name", "is_default_fare_category", "eligibility_url"])
    write_gtfs("fare_media.txt", media, ["fare_media_id", "fare_media_name", "fare_media_type"])
    write_gtfs("fare_products.txt", products,
               ["fare_product_id", "fare_product_name", "rider_category_id", "fare_media_id", "amount", "currency"])
    write_gtfs("fare_leg_rules.txt", leg_rules,
               ["network_id", "from_area_id", "to_area_id", "fare_product_id"])
    write_gtfs("fare_leg_join_rules.txt", join_rules, ["from_network_id", "to_network_id"])
    write_gtfs("feed_info.txt", feed_info,
               ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date", "feed_version", "feed_contact_url"])
    write_gtfs("attributions.txt", attributions,
               ["attribution_id", "organization_name", "is_producer", "is_operator", "is_authority", "attribution_url"])

    # Experimental GTFS-Facilities extension (not in the official Schedule spec).
    facilities, fac_props, fac_defs = line3_facilities()
    write_gtfs("facilities.txt", facilities,
               ["facility_id", "facility_code", "facility_class", "facility_type", "stop_id",
                "facility_short_name", "facility_long_name", "facility_desc",
                "facility_lat", "facility_lon", "wheelchair_facility"])
    write_gtfs("facilities_properties.txt", fac_props,
               ["facility_id", "property_id", "value"])
    write_gtfs("facilities_properties_definitions.txt", fac_defs,
               ["property_id", "definition", "possible_values"])

    # also root attributions.txt (same as suburban repos)
    (ROOT / "attributions.txt").write_text((OUT / "attributions.txt").read_text())

    # flagged fares
    flag_path = DATA / "fares" / "near_slab_edge.csv"
    with flag_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["network", "from_stop_id", "to_stop_id", "km", "fare"])
        for row in flagged:
            w.writerow(row)

    # zip
    zip_path = REL / "mumbai-metro-gtfs.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.glob("*.txt")):
            z.write(p, p.name)
    # also a copy at repo root, like Pune Metro
    root_zip = ROOT / "mumbai-metro-gtfs.zip"
    root_zip.write_bytes(zip_path.read_bytes())

    notes_path = DATA / "source" / "mmrcl" / "entrance-notes.txt"
    notes_path.write_text("\n".join(L3_ENTRANCE_NOTES) + "\n", encoding="utf-8")
    n_ent = sum(1 for r in stops_rows if r[6] == 2)
    n_omit = sum(1 for n in L3_ENTRANCE_NOTES if "omitted — no MMRCL" in n)
    n_closed = sum(1 for n in L3_ENTRANCE_NOTES if "closed official gates omitted" in n)
    print(f"stops {len(stops_rows)} trips {len(trips)} stop_times {len(stop_times)} "
          f"frequencies {len(frequencies)} shapes {len({s[0] for s in shapes})} "
          f"leg_rules {len(leg_rules)} products {len({p[0] for p in products})} "
          f"transfers {len(transfers)} flagged {len(flagged)} "
          f"l3_entrances {n_ent} open_omitted {n_omit} stations_with_closed {n_closed} "
          f"facilities {len(facilities)} fac_props {len(fac_props)}")
    print("wrote", zip_path)


if __name__ == "__main__":
    main()
