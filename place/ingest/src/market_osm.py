"""Market boundaries and alleys cut out of one OpenStreetMap extract of South Korea."""
from __future__ import annotations

import json
import math
import os
import shutil
import tempfile
from collections import defaultdict
from datetime import datetime
from urllib.request import Request, urlopen

from . import place_client
from .market_stores import BUILDING_RADIUS_M, STREET_RADIUS_M, check_failures

# One weekly file instead of a query per market: the public Overpass server blocks the caller's
# address for that much regular use.
EXTRACT_URL = "https://download.geofabrik.de/asia/south-korea-latest.osm.pbf"
CELL_DEGREES = .01  # Wider than any market radius, so a way only needs the cells next to its own.
NEAREST_BOUNDARY_MAX_M = 100
DERIVED_MARGIN_M = 20
BUFFER_ARC_STEP_DEGREES = .5  # Chord error below 0.2mm at the 20m buffer radius.
USER_AGENT = "CommercePlatform-place-ingest/1.0 (market geometry; OSM attribution)"
ALLEY_HIGHWAYS = {"footway", "pedestrian", "service", "living_street", "residential"}
BACKGROUND_HIGHWAYS = {"primary", "secondary", "tertiary", "trunk"}


def download_extract(path):
    with urlopen(Request(EXTRACT_URL, headers={"User-Agent": USER_AGENT}), timeout=120) as response:
        with open(path, "wb") as out:
            shutil.copyfileobj(response, out)
        expected = int(response.headers["Content-Length"])
    # A connection cut halfway ends the copy without an error.
    if os.path.getsize(path) != expected:
        raise ValueError(f"Extract is {os.path.getsize(path)} bytes, expected {expected}")


def read_extract(path, areas):
    """Per area key, every marketplace and listed highway with a segment inside the area's circle.

    areas maps a key to (center, radius). Elements have the shape of Overpass `out body geom`,
    which is what place stores as the original and reads back.
    """
    import osmium  # Only this job needs it; the other jobs of the image start without loading it.

    cells = defaultdict(list)
    for key, (center, _) in areas.items():
        cells[math.floor(center[0]/CELL_DEGREES), math.floor(center[1]/CELL_DEGREES)].append(key)

    def cells_beside(values):
        return range(math.floor(min(values)/CELL_DEGREES)-1, math.floor(max(values)/CELL_DEGREES)+2)

    def areas_touching(lines):
        if not any(lines):  # A way without nodes, or a relation without ways.
            return []
        rows = cells_beside([lat for line in lines for lat, _ in line])
        columns = cells_beside([lon for line in lines for _, lon in line])
        near = [key for row in rows for column in columns for key in cells.get((row, column), ())]
        return [key for key in near if any(
            segment_distance(areas[key][0], a, b) <= areas[key][1] for line in lines for a, b in zip(line, line[1:]))]

    with osmium.io.Reader(path) as reader:
        timestamp = reader.header().get("osmosis_replication_timestamp")
    relations = [
        {"type": "relation", "id": r.id, "tags": dict(r.tags),
         "members": [{"type": {"n": "node", "w": "way", "r": "relation"}[m.type], "ref": m.ref, "role": m.role}
                     for m in r.members]}
        for r in osmium.FileProcessor(path, osmium.osm.RELATION)
        .with_filter(osmium.filter.TagFilter(("amenity", "marketplace")))]
    members = {m["ref"]: None for r in relations for m in r["members"] if m["type"] == "way"}

    highways = ALLEY_HIGHWAYS | BACKGROUND_HIGHWAYS
    found = {key: [] for key in areas}
    # The node index lives in a file: in memory it takes over 1GB for this extract.
    ways = (osmium.FileProcessor(path, osmium.osm.NODE | osmium.osm.WAY)
            .with_locations(f"sparse_file_array,{path}.nodes")
            .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)))
    for w in ways:
        wanted = w.tags.get("highway") in highways or w.tags.get("amenity") == "marketplace"
        if not wanted and w.id not in members:
            continue
        line = [(n.lat, n.lon) for n in w.nodes]
        points = [{"lat": lat, "lon": lon} for lat, lon in line]
        if w.id in members:
            members[w.id] = points
        if wanted:
            for key in areas_touching([line]):
                found[key].append({"type": "way", "id": w.id, "nodes": [n.ref for n in w.nodes],
                                   "geometry": points, "tags": dict(w.tags)})
    for r in relations:
        for m in r["members"]:
            if m["type"] == "way" and members[m["ref"]]:
                m["geometry"] = members[m["ref"]]
        for key in areas_touching([geometry(m) for m in r["members"] if "geometry" in m]):
            found[key].append(r)
    return {key: {"source": EXTRACT_URL, "timestamp": timestamp, "elements": elements}
            for key, elements in found.items()}


def geometry(row):
    points = [[float(p["lat"]), float(p["lon"])] for p in row.get("geometry", [])]
    if any(not math.isfinite(v) for p in points for v in p):
        raise ValueError("Invalid OSM coordinate")
    return points


def ring(element):
    if element["type"] == "way":
        points = geometry(element)
    else:
        members = element.get("members", [])
        # The contract accepts one flat polygon: never silently fill inner holes
        # or discard islands. Such relations remain intact in raw for editing.
        if any(m.get("role") == "inner" for m in members):
            return None
        pieces = [geometry(m) for m in members if m.get("type") == "way" and m.get("role", "") in ("", "outer")]
        if not pieces or any(len(p) < 2 for p in pieces):
            return None
        points = pieces.pop(0)
        while pieces:
            if points[0] == points[-1]:
                return None
            for i, piece in enumerate(pieces):
                if points[-1] == piece[-1]:
                    piece = piece[::-1]
                if points[-1] == piece[0]:
                    points += piece[1:]
                    pieces.pop(i)
                    break
            else:
                return None
    return points if len(points) >= 4 and points[0] == points[-1] and len(set(map(tuple, points))) >= 3 else None


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def on_segment(p, a, b):
    return abs(cross(a, b, p)) < 1e-12 and all(min(a[i], b[i])-1e-12 <= p[i] <= max(a[i], b[i])+1e-12 for i in (0, 1))


def contains(p, polygon):
    inside = False
    for a, b in zip(polygon, polygon[1:]):
        if on_segment(p, a, b):
            return True
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:
            inside = not inside
    return inside


def projected(p, origin):
    return ((p[1]-origin[1])*111_195*math.cos(math.radians(origin[0])), (p[0]-origin[0])*111_195)


def segment_distance(p, a, b):
    a, b = projected(a, p), projected(b, p)
    dx, dy = b[0]-a[0], b[1]-a[1]
    t = max(0, min(1, -(a[0]*dx+a[1]*dy)/(dx*dx+dy*dy))) if dx or dy else 0
    return math.hypot(a[0]+t*dx, a[1]+t*dy)


def select_boundary(elements, center):
    candidates = []
    for e in elements:
        if e.get("type") not in {"way", "relation"} or e.get("tags", {}).get("amenity") != "marketplace":
            continue
        polygon = ring(e)
        if polygon:
            distance = 0 if contains(center, polygon) else min(segment_distance(center, a, b) for a, b in zip(polygon, polygon[1:]))
            candidates.append((distance, f'{e["type"]}/{e["id"]}', polygon))
    if not candidates:
        return None
    distance, osm_id, polygon = min(candidates)
    return {"polygon": polygon, "source": "OSM", "osmId": osm_id} if distance <= NEAREST_BOUNDARY_MAX_M else None


def derived_boundary(points):
    """Convex hull + bounded 20m round buffer in a local metric projection."""
    points = sorted(set(map(tuple, points)))
    if len(points) < 3:
        return None
    origin = points[0]
    xy = sorted(projected(p, origin) for p in points)
    def half(rows):
        result = []
        for p in rows:
            while len(result) >= 2 and cross(result[-2], result[-1], p) <= 0:
                result.pop()
            result.append(p)
        return result
    hull = half(xy)[:-1] + half(xy[::-1])[:-1]
    if len(hull) < 3:
        return None
    normals = []
    for a, b in zip(hull, hull[1:]+hull[:1]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        normals.append(math.atan2(-dx, dy))
    polygon = []
    for i, vertex in enumerate(hull):
        start = normals[i-1]
        turn = (normals[i]-start) % math.tau
        steps = max(1, math.ceil(turn/math.radians(BUFFER_ARC_STEP_DEGREES)))
        # Include both adjacent outward normals. Connecting consecutive arcs
        # then preserves the straight hull edges at their exact 20m offset.
        for step in range(steps+1):
            angle = start+turn*step/steps
            x = vertex[0]+DERIVED_MARGIN_M*math.cos(angle)
            y = vertex[1]+DERIVED_MARGIN_M*math.sin(angle)
            polygon.append([origin[0]+y/111_195, origin[1]+x/(111_195*math.cos(math.radians(origin[0])))])
    return {"polygon": polygon+polygon[:1], "source": "DERIVED", "osmId": None}


def intersects(a, b, c, d):
    if any((on_segment(p, x, y)) for p, x, y in ((a,c,d), (b,c,d), (c,a,b), (d,a,b))):
        return True
    return cross(a,b,c)*cross(a,b,d) < 0 and cross(c,d,a)*cross(c,d,b) < 0


def prepare(payload, center, radius, store_points=()):
    boundary = select_boundary(payload["elements"], center) or derived_boundary(store_points)
    paths = []
    for e in payload["elements"]:
        if e.get("type") != "way" or e.get("tags", {}).get("highway") not in ALLEY_HIGHWAYS:
            continue
        points = geometry(e)
        if len(points) < 2:
            continue
        if boundary:
            polygon = boundary["polygon"]
            keep = any(contains(p, polygon) for p in points) or any(
                intersects(a,b,c,d) for a,b in zip(points, points[1:]) for c,d in zip(polygon, polygon[1:]))
        else:
            keep = any(segment_distance(center, a, b) <= radius for a,b in zip(points, points[1:]))
        if keep:
            paths.append({"osmWayId": e["id"], "name": e.get("tags", {}).get("name"), "geometry": points})
    # One combined provider response serves all three kinds. Keep its complete
    # envelope, tags, members and unselected elements in every raw slot.
    # place reads LocalDateTime: an offset suffix ("+00:00") makes it reject the whole body.
    return {"fetchedAt": datetime.now().replace(microsecond=0).isoformat(),
            "raw": {"boundary": payload, "paths": payload, "roads": payload},
            "boundary": boundary, "paths": paths}


def in_store_points(state):
    points = []
    for row in state.get("stores", []):
        display, source = row["display"], row["source"]
        # Shops a boundary took in must not shape the next one, or a derived boundary grows by its
        # margin on every run. An operator's decision still counts.
        judged = source if source["judgedBy"] == "BOUNDARY" else display
        if judged["membership"]["status"] != "IN":
            continue
        coordinate = display.get("coordinate") or {}
        lat, lng = coordinate.get("latitude"), coordinate.get("longitude")
        if lat is not None and lng is not None and all(math.isfinite(float(v)) for v in (lat, lng)):
            points.append([float(lat), float(lng)])
    return points


def run():
    """Read every ingested market, cut its surroundings out of the extract, then write.

    Nothing is written unless the failure gate passes, so a bad extract keeps the stored geometry.
    """
    markets, errors = {}, {}
    for attraction in place_client.fetch_market_attractions():
        content_id = str(attraction["contentId"])
        try:
            state = place_client.market_state(content_id)
            if state is None:  # Not yet ingested by market-stores.
                continue
            market = state["market"]
            center = [float(market["latitude"]), float(market["longitude"])]
            if not all(math.isfinite(v) for v in center):
                raise ValueError("Invalid market center")
            radius = BUILDING_RADIUS_M if market["marketType"] == "BUILDING" else STREET_RADIUS_M
            markets[content_id] = (market["id"], center, radius, in_store_points(state))
        except Exception as exc:
            errors[content_id] = type(exc).__name__
    total = len(markets) + len(errors)
    check_failures(total, len(errors), 0, 0)

    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "extract.osm.pbf")
        download_extract(path)
        payloads = read_extract(path, {cid: (center, radius) for cid, (_, center, radius, _) in markets.items()})
    # Every market has a street around it: an empty circle means the extract was misread, and writing
    # it would delete the market's stored alleys.
    errors.update({cid: "NoElements" for cid, payload in payloads.items() if not payload["elements"]})
    summary = {"markets": total - len(errors), "failedMarkets": len(errors),
               "elements": sum(len(payload["elements"]) for payload in payloads.values()),
               "errors": [f"{cid}: {name}" for cid, name in errors.items()]}
    # Printed before the gate so a failing run still shows which markets failed and why.
    print(f"[market-osm] {json.dumps(summary)}", flush=True)
    check_failures(total, len(errors), 0, 0)
    for content_id, (market_id, center, radius, store_points) in markets.items():
        if content_id in errors:
            continue
        command = prepare(payloads[content_id], center, radius, store_points)
        place_client._request("PUT", f"/internal/markets/{market_id}/osm", command)
        place_client._request("POST", f"/internal/markets/{market_id}/rejudge")
    print(f"[market-osm] written {summary['markets']}", flush=True)
    return summary
