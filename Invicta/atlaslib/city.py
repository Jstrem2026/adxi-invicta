"""How a deck works as a city (Jordan, 29 Nov 2026: "Analyze everything on Deck 5 to insure it works and functions
like a realistic city with the addition of science fiction technology").

The systems layers (atlaslib/systems.py) check homes: every home has its daily needs within a 5 and 10 minute walk.
This adds the checks a real city also makes for the places people work and for emergencies:

  workplaces   every building people work in has a pod stop, somewhere to buy food and a first aid point within a
               5-minute walk (1,312 ft, 400 m), measured on the same walking grid as the homes;
  response     every building is within reach of a fire appliance (1 mi, 1.6 km, about a 4-minute run) and a
               medical responder (1.6 mi, 2.5 km), the reach distances the city planner already uses;
  pod stops    canon errata D11: one pod stop for every 500 x 500 m block pair the city is built on.

Thresholds live in data/standards.json ("systems" > "city"). Nothing here changes data: tools/city_review.py
writes the report and tools/city_build.py fills the gaps.
"""
import math
import re

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from . import systems as SY


def spec(D):
    return D.S["city"]


def walk_grid(D, bridges=()):
    """The walking grid the homes' walk test uses (same hazards, crossings, solids and bridges)."""
    W = D.S["walk"]
    hz_w = SY.rx(W["hazard_words"])
    hz = [x["shape"] for x in D.buildings
          if (x["kind"] in ("yard", "bays") and x["cat"] == "industry") or SY.is_bay(x)
          or (x["kind"] in ("transport", "yard") and hz_w.search(x["name"]))]
    hz += [s["shape"] for s in D.streets if hz_w.search(s["name"]) or re.search(r"^keelway", s["name"], re.I)]
    crossings = [s["shape"].buffer(0.005) for s in D.streets if not re.search(r"keelway", s["name"], re.I)]
    crossings += [x["shape"].buffer(0.03) for x in D.buildings
                  if x["cat"] == "transit" and re.search(r"station|stop|interchange", x["name"], re.I)]
    hazards = unary_union(hz).difference(unary_union(crossings)) if crossings else unary_union(hz)
    solid = unary_union([x["shape"] for x in D.buildings if x["kind"] not in ("park", "plaza") and not x["road"]
                         and not SY.is_bay(x) and x["shape"].area > 0]).difference(hazards)
    br = [LineString(b["line"]).buffer(0.008) for b in bridges]
    return SY.WalkGrid(D, hazards, solid, br)


def is_open_yard(x):
    """Open ground (blast berms, aprons, open bays, pits): under 200 m2 (2,153 sq ft) of enclosed rooms. Crews there are
    served from the buildings around it, so it is not checked as a workplace on its own."""
    return x["kind"] == "yard" and sum(r[1] * r[3] for r in (x.get("rooms") or []) if r[2] == "room") < 200


def is_workplace(x):
    """A building people work in: has a room plan, is not a home, a park, a road, a field of antennas or open ground."""
    if x["road"] or x["kind"] in ("park", "plaza") or x["cat"] in ("parks", "keelway"):
        return False
    if x.get("residents", 0) > 0 or not x.get("rooms") or is_open_yard(x):
        return False
    return True


def workplaces(D, bridges=()):
    C = spec(D)
    D.load_rooms()
    if not any("residents" in x for x in D.buildings):
        SY.beds(D)
    grid = walk_grid(D, bridges)
    needs = SY.needs_of(D)
    keys = C["work_needs"]
    lim = C["work_m"]
    dist = {k: grid.distance(SY._seeds(grid, D, needs, k), lim * 2.5) for k in keys}
    rows = []
    for x in D.buildings:
        if not is_workplace(x):
            continue
        cells = grid.cells_near(x["shape"])
        if not cells.any():
            cells = grid._raster(x["shape"].buffer(0.08)) & grid.ok
        row = {"uid": x["uid"], "name": x["name"], "district": x["district"], "precinct": x["precinct_name"],
               "d": {}, "missing": []}
        for k in keys:
            if k in needs[x["uid"]]:
                row["d"][k] = 0
                continue
            v = float(dist[k][cells].min()) if cells.any() else float("inf")
            row["d"][k] = None if math.isinf(v) else int(round(v))
            if math.isinf(v) or v > lim:
                row["missing"].append(k)
        # inside a hangar floor or apron: no street door; crews come and go through the hangar's own crew gates
        unmet = [k for k in keys if k not in needs[x["uid"]]]
        row["inside_hazard"] = not cells.any() or (bool(unmet) and all(row["d"][k] is None for k in unmet))
        rows.append(row)
    return rows, needs


def responders(D):
    """Fire appliances and medical responders: who covers each building, as the crow flies (drones fly straight
    under the 600 m ceiling; appliances use the streets, so the fire reach is kept short)."""
    C = spec(D)
    D.load_rooms()
    fire_w = re.compile(C["fire_words"], re.I)
    med_w = re.compile(C["medical_words"], re.I)
    fire, med = [], []
    for x in D.buildings:
        text = x["name"] + " " + " ".join(r[0] for r in (x.get("rooms") or []))
        if x["cat"] == "fire" or fire_w.search(text):
            fire.append(x)
        if x["cat"] == "medical" or med_w.search(text):
            med.append(x)
    return fire, med


def response(D):
    C = spec(D)
    fire, med = responders(D)
    F = unary_union([x["shape"] for x in fire])
    M = unary_union([x["shape"] for x in med])
    rows = []
    for x in D.buildings:
        if x["road"] or x["shape"].area <= 0:
            continue
        df, dm = x["shape"].distance(F) if fire else 99, x["shape"].distance(M) if med else 99
        miss = []
        if df > C["fire_reach_km"]:
            miss.append("fire")
        if dm > C["medical_reach_km"]:
            miss.append("medical")
        rows.append({"uid": x["uid"], "name": x["name"], "district": x["district"], "fire_km": round(df, 2),
                     "medical_km": round(dm, 2), "missing": miss})
    return rows, fire, med


def pod_cells(D):
    """Canon D11: one pod stop per 500 x 500 m block pair. The deck floor is cut into 1 km x 500 m cells (two frame
    bays by one lane); a built cell (a quarter or more covered by buildings) needs a pod stop, station or rank in it or
    within 820 ft (250 m) of it."""
    C = spec(D)
    stops = [x for x in D.buildings if x["cat"] == "transit" and re.search(C["stop_words"], x["name"], re.I)]
    stops += [x for x in D.buildings if any(re.match(r"pod stop", r[0], re.I) for r in (x.get("rooms") or []))]
    S = unary_union([x["shape"] for x in stops])
    built = unary_union([x["shape"] for x in D.buildings if not x["road"] and x["shape"].area > 0])
    minx, miny, maxx, maxy = D.floor.bounds
    cells = []
    x0 = math.floor(minx)
    while x0 < maxx:
        y0 = math.floor(miny * 2) / 2.0
        while y0 < maxy:
            c = box(x0, y0, x0 + 1.0, y0 + 0.5).intersection(D.floor)
            if c.area > 0.05:
                share = c.intersection(built).area / c.area
                if share >= C["pod_built_share"]:
                    cells.append({"cell": [x0, x0 + 1.0, y0, y0 + 0.5], "has_stop": c.distance(S) <= C["pod_cell_reach_km"]})
            y0 += 0.5
        x0 += 1.0
    return cells, stops


NURSERY_ROOM = re.compile(r"^(nursery room|baby room|toddler room|playroom|childcare room|creche|crèche)", re.I)


def nursery_rooms(D):
    """Rooms for day care of under-fives (a nursery school class counts; a residents' playroom in a tower does not)."""
    D.load_rooms()
    n = 0
    for x in D.buildings:
        for r in x.get("rooms") or []:
            if NURSERY_ROOM.match(r[0]) and not (r[0].lower().startswith("playroom") and x["cat"] == "homes"):
                n += r[3]
    return n


def school_seats(D, per_room):
    """Classroom seats in the schools for children (not the flight, navigation or survival schools for adults)."""
    D.load_rooms()
    kids = re.compile(r"primary|secondary|neighbourhood school|homes school", re.I)
    rooms = 0
    for x in D.buildings:
        if x["cat"] == "schools" and kids.search(x["name"]):
            rooms += sum(r[3] for r in (x.get("rooms") or []) if re.match(r"classroom", r[0], re.I))
    return rooms, rooms * per_room


def hospital_beds(D):
    """Beds from the hospital and clinic plans: a ward bay holds 4, a single room 1, intensive care 1 per 20 m2."""
    D.load_rooms()
    beds = 0
    for x in D.buildings:
        if x["cat"] != "medical":
            continue
        for r in x.get("rooms") or []:
            if re.match(r"ward bay", r[0], re.I):
                beds += 4 * r[3]
            elif re.match(r"single room|patient room|recovery bed", r[0], re.I):
                beds += r[3]
            elif re.match(r"intensive care", r[0], re.I):
                beds += int(r[1] / 20) * r[3]
    return beds
