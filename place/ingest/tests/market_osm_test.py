"""Hand-built geometry and extracts with a fake transport; no OSM/place network access."""
import copy
import io
import json
import os
import tempfile
from datetime import datetime
from unittest.mock import patch

import osmium
import pytest

from src import market_osm as osm

CENTER = [37.5, 127.0]
POLYGON = [[37.4995,126.9995], [37.4995,127.0005], [37.5005,127.0005], [37.5005,126.9995], [37.4995,126.9995]]


def way(sid, points, **tags):
    return {"type": "way", "id": sid, "tags": tags,
            "geometry": [{"lat": p[0], "lon": p[1]} for p in points]}


def response(*elements):
    return {"version": 0.6, "generator": "offline", "osm3s": {"copyright": "keep me"}, "elements": list(elements)}


def state(mid=1, kind="STREET", points=()):
    return {"market": {"id": mid, "latitude": CENTER[0], "longitude": CENTER[1], "marketType": kind},
            "stores": [{"source": {"membership": {"status": "IN"}, "judgedBy": None}, "display": {
                "membership": {"status": "IN"}, "coordinate": {"latitude": p[0], "longitude": p[1]}}} for p in points]}


def test_boundary_selection_containing_before_nearest_and_far_none():
    near = [[p[0]+.0008,p[1]] for p in POLYGON]
    far = [[p[0]+.01,p[1]] for p in POLYGON]
    assert osm.select_boundary([way(1,near,amenity="marketplace"),way(2,POLYGON,amenity="marketplace")],CENTER)["osmId"] == "way/2"
    assert osm.select_boundary([way(1,near,amenity="marketplace")],CENTER)["osmId"] == "way/1"
    assert osm.select_boundary([way(1,far,amenity="marketplace")],CENTER) is None
    assert osm.select_boundary([way(1,POLYGON[:-1],amenity="marketplace")],CENTER) is None


def test_relation_joins_reversed_outer_ways_and_rejects_holes_or_islands():
    relation = {"type": "relation", "id": 12, "tags": {"amenity": "marketplace"}, "members": [
        {**way(1,POLYGON[:3]), "role": "outer"}, {**way(2,POLYGON[2:][::-1]), "role": "outer"}]}
    assert osm.select_boundary([relation], CENTER)["osmId"] == "relation/12"
    assert osm.select_boundary([{**relation,"members": relation["members"]+[{"type":"way","role":"inner"}]}], CENTER) is None
    assert osm.select_boundary([{**relation,"members": relation["members"]+[way(3,POLYGON)]}], CENTER) is None


def test_derived_hull_has_twenty_meter_margin_and_requires_three_noncollinear_points():
    result = osm.derived_boundary(POLYGON[:-1]+POLYGON[:1])
    assert result["source"] == "DERIVED" and result["osmId"] is None
    assert result["polygon"][0] == result["polygon"][-1]
    for p in POLYGON[:-1]:
        assert osm.contains(p,result["polygon"])
        assert min(osm.segment_distance(p,a,b) for a,b in zip(result["polygon"],result["polygon"][1:])) == pytest.approx(20,abs=.001)
    assert osm.derived_boundary(POLYGON[:2]) is None
    assert osm.derived_boundary([CENTER,CENTER,[37.501,127]]) is None
    assert osm.derived_boundary([[37.5,127],[37.501,127],[37.502,127]]) is None


def test_derived_thin_triangle_round_buffer_stays_within_twenty_meters_of_hull():
    # A ~176m-long, 1.1m-high street-market hull has two acute corners.
    # Intersecting offset edges produces kilometer-long miters at those corners.
    stores = [[37.5,127],[37.5,127.002],[37.50001,127.001]]
    boundary = osm.derived_boundary(stores)["polygon"]
    assert boundary[0] == boundary[-1]
    assert all(osm.contains(p,boundary) for p in stores)
    edges = list(zip(stores,stores[1:]+stores[:1]))
    for p in boundary:
        assert min(osm.segment_distance(p,a,b) for a,b in edges) <= 20.001
    for p in stores:
        assert min(osm.segment_distance(p,a,b) for a,b in zip(boundary,boundary[1:])) == pytest.approx(20,abs=.001)


def test_polygon_filter_keeps_crossing_unnamed_paths_and_complete_raw():
    crossing = [[37.5,126.99],[37.5,127.01]]
    payload = response(way(1,POLYGON,amenity="marketplace"),way(2,crossing,highway="footway"),
                       way(3,[[37.51,127],[37.52,127]],highway="service"),
                       way(4,crossing,highway="primary",name="큰길"))
    original = copy.deepcopy(payload)
    command = osm.prepare(payload,CENTER,300)
    assert command["paths"] == [{"osmWayId":2,"name":None,"geometry":crossing}]
    assert command["raw"] == {"boundary":original,"paths":original,"roads":original}
    assert payload == original


def test_no_boundary_radius_filter_uses_segment_distance_and_derived_fallback():
    payload = response(way(2,[[37.5,126.99],[37.5,127.01]],highway="residential"),
                       way(3,[[37.51,127],[37.52,127]],highway="service"))
    command = osm.prepare(payload,CENTER,150)
    assert command["boundary"] is None and len(command["paths"]) == 1
    assert osm.prepare(payload,CENTER,150,POLYGON[:-1])["boundary"]["source"] == "DERIVED"


def test_fetched_at_is_a_local_date_time_without_offset():
    fetched = osm.prepare(response(), CENTER, 300)["fetchedAt"]
    assert datetime.fromisoformat(fetched).tzinfo is None and "+" not in fetched


def test_existing_store_projection_only_uses_in_display_coordinates():
    sample = state(points=POLYGON[:-1])
    source = {"membership": {"status": "OUT"}, "judgedBy": None}
    sample["stores"] += [{"source":source,"display":{"membership":{"status":"OUT"},"coordinate":{"latitude":0,"longitude":0}}},
                          {"source":source,"display":{"membership":{"status":"IN"},"coordinate":None}}]
    assert osm.in_store_points(sample) == POLYGON[:-1]


def test_derived_boundary_does_not_grow_when_the_job_runs_again():
    # Shops continue every 11m past the ingested market, so each 20m margin reaches one more of them.
    stores = [{"source": {"membership": {"status": "IN" if i < 3 else "OUT"}, "judgedBy": None},
               "display": {"membership": {"status": "IN" if i < 3 else "OUT"},
                           "coordinate": {"latitude": 37.5+i*.0001, "longitude": 127+(i%2)*.0001}}} for i in range(12)]
    def rerun():
        polygon = osm.derived_boundary(osm.in_store_points({"stores": stores}))["polygon"]
        for row in stores:  # What place does after every write.
            point = [row["display"]["coordinate"][axis] for axis in ("latitude","longitude")]
            row["source"]["judgedBy"] = "BOUNDARY"
            row["display"]["membership"] = {"status": "IN" if osm.contains(point, polygon) else "OUT"}
        return polygon
    first = rerun()
    assert sum(row["display"]["membership"]["status"] == "IN" for row in stores) > 3
    assert rerun() == first


def test_operator_decision_shapes_the_derived_boundary():
    row = {"source": {"membership": {"status": "OUT"}, "judgedBy": "OVERRIDE"},
           "display": {"membership": {"status": "IN"}, "coordinate": {"latitude": 37.5, "longitude": 127.0}}}
    assert osm.in_store_points({"stores": [row]}) == [[37.5,127.0]]


def extract(ways, relations=()):
    """Bytes of a real .osm.pbf. ways: (id, points, tags); relations: (id, members, tags)."""
    header = osmium.io.Header()
    header.set("osmosis_replication_timestamp", "2026-12-27T21:21:36Z")
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "sample.osm.pbf")
        with osmium.SimpleWriter(path, header=header) as writer:
            refs = {}
            for point in (tuple(p) for _, points, _ in ways for p in points):
                if point not in refs:
                    refs[point] = len(refs) + 1
                    writer.add_node(osmium.osm.mutable.Node(id=refs[point], location=(point[1], point[0])))
            for sid, points, tags in ways:
                writer.add_way(osmium.osm.mutable.Way(id=sid, nodes=[refs[tuple(p)] for p in points], tags=tags))
            for sid, members, tags in relations:
                writer.add_relation(osmium.osm.mutable.Relation(id=sid, members=members, tags=tags))
        with open(path, "rb") as f:
            return f.read()


def served(body, length=None):
    response = io.BytesIO(body)
    response.headers = {"Content-Length": str(len(body) if length is None else length)}
    return response


def read(body, areas):
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "extract.osm.pbf")
        with open(path, "wb") as f:
            f.write(body)
        return osm.read_extract(path, areas)


STREET = [[37.5,126.999],[37.5,127.001]]


def test_extract_keeps_every_source_field_of_the_elements_around_a_market():
    payload = read(extract([(2,STREET,{"highway":"footway","name":"먹자골목","surface":"asphalt"})]), {"1": (CENTER,300)})["1"]
    assert payload == {"source": osm.EXTRACT_URL, "timestamp": "2026-12-27T21:21:36Z", "elements": [
        {"type":"way","id":2,"nodes":[1,2],"tags":{"highway":"footway","name":"먹자골목","surface":"asphalt"},
         "geometry":[{"lat":37.5,"lon":126.999},{"lat":37.5,"lon":127.001}]}]}


def test_extract_finds_ways_across_cell_borders_on_every_side():
    # CENTER sits on the corner of four cells.
    d = 100/111_195
    lines = {1: [[37.5+d,126.9999],[37.5+d,126.9998]], 2: [[37.5-d,126.9999],[37.5-d,126.9998]],
             3: [[37.5+d,127.0001],[37.5+d,127.0002]], 4: [[37.5-d,127.0001],[37.5-d,127.0002]]}
    body = extract([(sid,line,{"highway":"service"}) for sid, line in lines.items()])
    corners = {f"{lat},{lng}": ([lat,lng],300) for lat in (37.4999,37.5001) for lng in (126.9999,127.0001)}
    assert {key: [e["id"] for e in payload["elements"]] for key, payload in read(body, corners).items()} == {
        key: [1,2,3,4] for key in corners}


def test_extract_selects_by_segment_distance_and_tag():
    passing = [[37.5,126.95],[37.5,127.05]]  # Both ends lie several cells away; the segment crosses the center.
    at_200m = [[37.5+200/111_195,126.999],[37.5+200/111_195,127.001]]
    at_301m = [[37.5+301/111_195,126.999],[37.5+301/111_195,127.001]]
    body = extract([(1,passing,{"highway":"primary"}), (2,at_200m,{"highway":"service"}), (3,at_301m,{"highway":"service"}),
                    (4,STREET,{"highway":"steps"}), (5,STREET,{"building":"yes"}), (6,POLYGON,{"amenity":"marketplace"})])
    found = read(body, {"street": (CENTER,300), "building": (CENTER,150), "far": ([35.1,129.0],300)})
    assert {key: [e["id"] for e in payload["elements"]] for key, payload in found.items()} == {
        "street": [1,2,6], "building": [1,6], "far": []}


def test_marketplace_relation_takes_geometry_from_untagged_member_ways():
    body = extract([(1,POLYGON[:3],{}), (2,POLYGON[2:],{})], [(12,[("w",1,"outer"),("w",2,"outer")],{"amenity":"marketplace"})])
    elements = read(body, {"1": (CENTER,300)})["1"]["elements"]
    assert [(e["type"],e["id"]) for e in elements] == [("relation",12)]
    assert osm.select_boundary(elements, CENTER) == {"polygon": POLYGON, "source": "OSM", "osmId": "relation/12"}


def test_elements_without_any_line_are_ignored():
    body = extract([(1,[],{"highway":"service"}), (2,STREET,{"highway":"service"})],
                   [(12,[("n",1,"label")],{"amenity":"marketplace"})])
    assert [e["id"] for e in read(body, {"1": (CENTER,300)})["1"]["elements"]] == [2]


def run(attractions, state_of, body, length=None):
    events = []
    with patch.object(osm.place_client,"fetch_market_attractions",return_value=[{"contentId":cid} for cid in attractions]), \
         patch.object(osm.place_client,"market_state",side_effect=state_of), \
         patch.object(osm.place_client,"_request",side_effect=lambda *args: events.append(args)), \
         patch.object(osm,"urlopen",side_effect=lambda *_, **__: served(body, length)) as transport:
        try:
            return osm.run(), events, transport.call_count
        except ValueError as exc:
            return exc, events, transport.call_count


def test_run_downloads_once_and_writes_each_market_then_rejudges_it():
    states = {"1": state(1,points=POLYGON[:3]), "2": state(2,"BUILDING",POLYGON[:-1]), "3": None}
    summary, events, downloads = run(states, states.get, extract([(7,STREET,{"highway":"footway"})]))
    assert downloads == 1
    assert summary == {"markets":2,"failedMarkets":0,"elements":2,"errors":[]}
    assert [event[:2] for event in events] == [
        ("PUT","/internal/markets/1/osm"), ("POST","/internal/markets/1/rejudge"),
        ("PUT","/internal/markets/2/osm"), ("POST","/internal/markets/2/rejudge")]
    command = events[0][2]
    assert set(command) == {"fetchedAt","raw","boundary","paths"} and command["boundary"]["source"] == "DERIVED"
    assert command["paths"] == [{"osmWayId":7,"name":None,"geometry":STREET}]


def test_cut_off_download_writes_nothing():
    body = extract([(7,STREET,{"highway":"footway"})])
    error, events, _ = run(["1"], lambda _: state(), body, length=len(body)+1)
    assert f"Extract is {len(body)} bytes, expected {len(body)+1}" in str(error) and events == []


@pytest.mark.parametrize("count,allowed", [(20,True),(19,False)])
def test_markets_without_any_street_count_as_failures_and_keep_their_stored_alleys(count, allowed, capsys):
    def state_of(cid):
        found = state(int(cid))
        if cid == "0":  # Nothing of the extract lies around this one.
            found["market"].update(latitude=35.1, longitude=129.0)
        return found
    result, events, _ = run([str(i) for i in range(count)], state_of, extract([(7,STREET,{"highway":"footway"})]))
    assert '"errors": ["0: NoElements"]' in capsys.readouterr().out
    if allowed:
        assert result["failedMarkets"] == 1 and len(events) == (count-1)*2
        assert not any("/internal/markets/0/" in event[1] for event in events)
    else:
        assert "Market failure ratio 1/19" in str(result) and events == []


@pytest.mark.parametrize("states,ratio", [
    ({}, "0/0"), ({"1": None}, "0/0"),
    # Attractions place has not ingested do not dilute the ratio.
    ({**{f"new{i}": None for i in range(30)}, "1": state(), "2": OSError("offline")}, "1/2")])
def test_unreadable_place_stops_before_the_download(states, ratio):
    def state_of(cid):
        if isinstance(states[cid], Exception):
            raise states[cid]
        return states[cid]
    error, events, downloads = run(states, state_of, b"")
    assert f"Market failure ratio {ratio}" in str(error) and events == [] and downloads == 0
