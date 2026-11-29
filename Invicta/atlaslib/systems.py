"""City systems layers for a deck (Jordan, 28 Nov 2026: "run the audit and add those four data layers").

Four layers, worked out with exact geometry (Shapely) from the deck's design data and the thresholds in
data/standards.json "systems":

  capacity    beds for residents and visitors (from the room plans), floor area by use, arrivals throughput
  structure   ring frames, keel girders, sky columns, structural sectors with movement joints, heavy loads
  utilities   air pressure zones, substations and their reach, dual feeds, mains, risers, the flight data net
  walk        5 and 10 minute walks (400 m and 750 m) from every home to daily needs, without crossing hangar
              aprons, freight roads or berths

build(model, n) returns the layers as plain data (coordinates in ship km, rounded to 0.1 m). It never
changes the design files. tools/systems_layers.py writes the result to data/systems/D<n>.json and writes the
audit report. Everything this module places (sky columns, joints, substation sites, pedestrian bridges) is
'proposed': it is the engineering layer for Jordan to check, not canon.
"""

import hashlib
import json
import math
import os
import re

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

from . import geometry as G

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(APP_DIR, "data")
SCHEMA = "invicta-atlas/systems@1"
SPINE_R_KM = 0.8   # Spine Atrium shaft, 1.6 km across (canon). Left alone: nothing is placed in it.


def spec():
    with open(os.path.join(DATA_DIR, "standards.json"), encoding="utf-8") as f:
        return json.load(f)["systems"]


def rx(words):
    return re.compile(words, re.I)


def r4(v):
    return round(float(v), 4)


def ring(geom, tol=0.002):
    """A (multi)polygon as a list of polygons, each [outer ring, hole, hole ...], each ring [[x, y], ...],
    simplified to 2 m."""
    out = []
    if geom.is_empty:
        return out
    for g in getattr(geom, "geoms", [geom]):
        if g.geom_type != "Polygon" or g.area < 1e-6:
            continue
        s = g.simplify(tol, preserve_topology=True)
        rings = [s.exterior] + [h for h in s.interiors if Polygon(h).area > 1e-6]
        out.append([[[r4(x), r4(y)] for x, y in list(r.coords)[:-1]] for r in rings])
    return out


def line(ls):
    return [[r4(x), r4(y)] for x, y in ls.coords]


# ---------------------------------------------------------------------------------------- collect

# roads, and openings that are not buildings (hull gates, open truck parks): they stay at deck level
ROAD = re.compile(r"road|street|boulevard|concourse|lane|taxiway|apron|promenade|cross-line|keelway|cruiser gate|truck park", re.I)
SHARED_ROOM = re.compile(r"corridor|lobby|stair|lift|landing|toilet|washroom|entrance|hall\b|concourse|core", re.I)


def inputs_hash(n):
    """A fingerprint of everything the layers are made from, so the scan can tell when they are out of date."""
    h = hashlib.sha256()
    for base in (os.path.join(DATA_DIR, "decks", "D%d" % n),):
        for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            with open(os.path.join(base, name), "rb") as f:
                h.update(name.encode() + f.read())
    with open(os.path.join(DATA_DIR, "standards.json"), "rb") as f:
        h.update(json.dumps(json.load(f).get("systems"), sort_keys=True).encode())
    with open(__file__, "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:16]


NUM_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10, "twelve": 12}
IN_BUILDING_SUB = re.compile(r"(transformer bays?|switch room|substation)\b", re.I)
BUNKS_SAID = re.compile(r"\b(\d+|" + "|".join(NUM_WORDS) + r")\s+bunks?\b", re.I)


def rooms_of(uid):
    p = os.path.join(DATA_DIR, "models", uid + ".json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        m = json.load(f)
    return rooms_from_model(m)


def rooms_from_model(m):
    out = []
    for e in m.get("elements", []):
        if e.get("type") not in ("room", "zone") or not e.get("outline_m"):
            continue
        try:
            a = Polygon(e["outline_m"]).area
        except (ValueError, TypeError):
            a = 0.0
        # a room repeated on several floors is stored once with its list of levels
        n = len(e["levels"]) if isinstance(e.get("levels"), list) and e["levels"] else 1
        out.append((e.get("name", ""), abs(a), e.get("type"), n, e.get("about", "")))
    return out


class Deck:
    def __init__(self, model, n):
        self.n = n
        self.S = spec()
        self.deck = next(d for d in model["decks"] if d["n"] == n)
        self.outline = Polygon(self.deck["outline_net"]).buffer(0)
        plaza = next((x for x in self.deck["districts"] if x.get("is_plaza") and x.get("circle_km")), None)
        self.spine = Point(plaza["circle_km"][0], plaza["circle_km"][1]).buffer(SPINE_R_KM, 128) if plaza else Polygon()
        self.floor = self.outline.difference(self.spine)
        self.buildings, self.streets, self.precincts, self.blocks = [], [], [], []
        for did, ps in sorted(model["precinct_sets"].items()):
            if ps.get("deck") != n:
                continue
            for p in ps["precincts"]:
                shp = Polygon(p["shape_km"]).buffer(0)
                for c in p.get("exclude_circles_km", []):
                    shp = shp.difference(Point(c[0], c[1]).buffer(c[2], 64))
                self.precincts.append({"uid": p["uid"], "id": p["id"], "name": p["name"], "district": ps["district"],
                                       "district_id": did, "shape": shp})
                for blk in p.get("blocks", []):
                    poly = Polygon(blk["part_km"]).buffer(0) if blk.get("part_km") else box(*_bx(blk["cell_km"]))
                    self.blocks.append({"id": blk["id"], "precinct": p["uid"], "shape": poly, "contents": blk.get("contents", [])})
                for s in p.get("streets", []):
                    if s.get("rect_km"):
                        self.streets.append({"name": s["name"], "width_m": s.get("width_m"), "rect": s["rect_km"],
                                             "shape": G.box_shape(s["rect_km"]), "precinct": p["uid"]})
                for b in p["buildings"]:
                    if not b.get("rect_km"):
                        continue
                    self.buildings.append({"b": b, "uid": b["uid"], "id": b["id"], "name": b["name"], "precinct": p["uid"],
                                           "precinct_name": p["name"], "district": ps["district"], "district_id": did,
                                           "cat": b.get("category"), "kind": b.get("kind"), "shape": G.building_shape(b),
                                           "road": b.get("kind") == "transport" and bool(ROAD.search(b["name"]))})
        self.by_uid = {x["uid"]: x for x in self.buildings}
        self._rooms_loaded = False

    def load_rooms(self):
        if self._rooms_loaded:
            return
        for x in self.buildings:
            x["rooms"] = rooms_of(x["uid"])
        self._rooms_loaded = True


def is_bay(x):
    """Berths, hangar bays and launch bays (not a road drawn as several pieces)."""
    return bool(x["b"].get("bays_km")) and not x["road"] and x["kind"] != "transport"


def _bx(r):
    return (r[0], r[2], r[1], r[3])


# ---------------------------------------------------------------------------------------- capacity

def beds(D):
    """Beds per building from the room plans, with the occupancy rules in standards.json."""
    C = D.S["capacity"]
    rules = [(rx(r[0]), r[1], r[2], r[3] if len(r) > 3 else None) for r in C["occupancy"]]
    transient_bld = rx(C["transient_buildings"])
    duty_cat = set(C.get("duty_bed_categories", []))
    D.load_rooms()
    for x in D.buildings:
        res = tra = duty = 0.0
        dwell = shared = total = 0.0
        for name, a1, typ, nlev, about in x.get("rooms") or []:
            a = a1 * nlev
            total += a
            nm = re.sub(r"\s*\d+$", "", name).strip()
            hit = None
            for pat, per, who, k in rules:
                m = pat.search(nm)
                if m:
                    hit = (m, per, who, k)
                    break
            if hit:
                m, per, who, k = hit
                said = BUNKS_SAID.search(about or "") if per == "per_area" else None
                if said:
                    # the room's own description says how many bunks it holds
                    w = said.group(1).lower()
                    cnt = (int(w) if w.isdigit() else NUM_WORDS[w]) * nlev
                elif per == "per_area":
                    cnt = max(1, int(a1 // k)) * nlev
                elif per == "from_name":
                    cnt = int(m.group(m.lastindex or 1)) * nlev
                else:
                    cnt = per * nlev
                if who == "resident" and transient_bld.search(x["name"]):
                    who = "transient"
                if who == "resident" and x["cat"] in duty_cat:
                    duty += cnt
                    continue
                if who == "resident":
                    res += cnt
                    dwell += a
                else:
                    tra += cnt
            elif re.search(r"upper floor", nm, re.I) and re.search(r"home|house", nm, re.I):
                dwell += a
            elif SHARED_ROOM.search(nm):
                shared += a
        x["residents"] = int(round(res))
        x["transient_beds"] = int(round(tra))
        x["duty_beds"] = int(round(duty))
        fa = x["b"].get("floor_area_m2") or round(total)
        x["fa"] = fa
        if dwell and total:
            own = max(total - shared, 1e-9)
            x["res_gfa_m2"] = round(min(fa, (dwell + shared * dwell / own) * (fa / total)))
        else:
            x["res_gfa_m2"] = 0


# the halls an arriving person passes through: intake, health screening, border and customs, bags, welcome, transit stays
PROCESS_BLD = re.compile(r"^(arrivals terminal|transfer hall|hall of arrivals|port health|customs & border|greeters' hall|"
                         r"visitor centre|baggage hall|transit lounges|.*border post)", re.I)
# the arrivals line for people: health screening and border control are where the queue forms
PROCESS_ROOM = re.compile(r"screening booths|screening lanes|family screening|passport control|immigration|border control", re.I)


def capacity(D):
    S, C = D.S, D.S["capacity"]
    tgt = S["deck_targets"].get(str(D.n), {})
    beds(D)
    res = sum(x["residents"] for x in D.buildings)
    tra = sum(x["transient_beds"] for x in D.buildings)
    res_gfa = sum(x["res_gfa_m2"] for x in D.buildings)
    by_cat = {}
    for x in D.buildings:
        by_cat[x["cat"]] = by_cat.get(x["cat"], 0) + (x.get("fa", 0))
    # arrivals: the port's processing buildings and their desks, booths, lanes and gates
    proc, positions, proc_list = 0.0, 0, []
    for x in D.buildings:
        if x["district_id"].endswith("port-of-arrivals") and PROCESS_BLD.search(x["name"]) and x["kind"] != "transport":
            fa = x.get("fa", 0)
            proc += fa
            pos = 0
            for name, a, typ, nlev, _ab in x.get("rooms") or []:
                if PROCESS_ROOM.search(name):
                    pos += max(1, int(a // 30)) * nlev   # one booth or lane with its queue per 323 sq ft (30 m²)
            positions += pos
            proc_list.append({"uid": x["uid"], "name": x["name"], "floor_area_m2": round(fa), "positions": pos})
    stay = sum(x.get("fa", 0) for x in D.buildings if x["transient_beds"] and x["district_id"].endswith("port-of-arrivals"))
    per_hr = positions * C["processing_position_pax_per_hour"]
    want_res = tgt.get("residents", 0)
    want_gfa = want_res * C["residential_gfa_m2_per_resident"]
    want_tr = tgt.get("daily_transients", 0)
    lo, hi = (want_tr * C["staging_gfa_m2_per_peak_transient"][0], want_tr * C["staging_gfa_m2_per_peak_transient"][1])
    precincts = []
    for p in D.precincts:
        xs = [x for x in D.buildings if x["precinct"] == p["uid"]]
        precincts.append({"uid": p["uid"], "name": p["name"], "district": p["district"],
                          "area_km2": round(p["shape"].area, 3),
                          "residents": sum(x["residents"] for x in xs), "transient_beds": sum(x["transient_beds"] for x in xs),
                          "floor_area_m2": round(sum(x.get("fa", 0) for x in xs)),
                          "res_gfa_m2": sum(x["res_gfa_m2"] for x in xs)})
    # heights: what is still missing one, and how tall things are against the 600 m ceiling
    no_h = [x for x in D.buildings if x["b"].get("height_m") is None]
    clear = D.deck.get("clear_m") or 0
    tallest = sorted(D.buildings, key=lambda x: -(x["b"].get("height_m") or 0))[:5]
    checks = {
        "residents": {"have": res, "want": want_res, "ok": res >= want_res},
        "res_gfa": {"have_m2": res_gfa, "want_m2": want_gfa, "ok": res_gfa >= want_gfa,
                    "m2_per_resident": round(res_gfa / res, 1) if res else None},
        "arrivals_gfa": {"have_m2": round(proc + stay), "want_m2": [lo, hi], "ok": proc + stay >= lo,
                         "processing_m2": round(proc), "visitor_stay_m2": round(stay)},
        "arrivals_per_hour": {"have": per_hr, "want": C["arrivals_per_hour"], "ok": per_hr >= C["arrivals_per_hour"][0],
                              "positions": positions},
        "transient_beds": {"have": tra},
        "duty_beds": {"have": sum(x["duty_beds"] for x in D.buildings)},
        "heights": {"missing": len([x for x in no_h if not x["road"]]), "roads_at_deck_level": len([x for x in no_h if x["road"]]),
                    "missing_list": [{"uid": x["uid"], "name": x["name"]} for x in no_h if not x["road"]],
                    "tallest": [{"uid": x["uid"], "name": x["name"], "height_m": x["b"].get("height_m")} for x in tallest],
                    "ceiling_m": clear, "ok": not [x for x in no_h if not x["road"]]},
    }
    houses = [{"uid": x["uid"], "residents": x["residents"], "transient_beds": x["transient_beds"]}
              for x in D.buildings if x["residents"] or x["transient_beds"]]
    return {"targets": tgt, "checks": checks, "floor_area_by_category_m2": {k: round(v) for k, v in sorted(by_cat.items())},
            "processing": proc_list, "precincts": precincts, "homes": houses}


# ---------------------------------------------------------------------------------------- structure

def structure(D):
    T = D.S["structure"]
    fl = D.floor
    minx, miny, maxx, maxy = D.outline.bounds
    frames = [k for k in range(0, 69) if minx <= k * 0.5 <= maxx]
    frame_lines = []
    for k in frames:
        seg = LineString([(k * 0.5, -7), (k * 0.5, 7)]).intersection(D.outline)
        for g in getattr(seg, "geoms", [seg]):
            if g.length > 0:
                frame_lines.append({"frame": "F%d" % k, "line": line(g)})
    keels = []
    for y in T["keel_girder_y_km"]:
        seg = LineString([(minx - 1, y), (maxx + 1, y)]).intersection(D.outline)
        for g in getattr(seg, "geoms", [seg]):
            if g.length > 0:
                keels.append({"y_km": y, "line": line(g)})
    solid = [x for x in D.buildings if not x["road"] and x["kind"] not in ("park", "plaza")]

    # Movement joints on a 1 km grid: try both frame parities and both lane parities, keep the one that cuts the
    # fewest buildings (by count, then by length). Lane boundaries sit at (i - 12) * 0.5 +- 0.25 km.
    def crossings(xs, ys):
        n, cut = 0, 0.0
        for x in solid:
            s = x["shape"]
            bx = s.bounds
            for X in xs:
                if bx[0] + 1e-6 < X < bx[2] - 1e-6:
                    n += 1
                    cut += s.intersection(LineString([(X, bx[1] - 1), (X, bx[3] + 1)])).length
            for Y in ys:
                if bx[1] + 1e-6 < Y < bx[3] - 1e-6:
                    n += 1
                    cut += s.intersection(LineString([(bx[0] - 1, Y), (bx[2] + 1, Y)])).length
        return n, cut

    best = None
    for px in (0, 1):
        xs = [k * 0.5 for k in range(0, 69) if k % 2 == px and minx < k * 0.5 < maxx]
        nx = crossings(xs, [])
        if best is None or nx < best[0]:
            best = (nx, xs)
    xs = best[1]
    besty = None
    for py in (0, 1):
        ys = [(i - 12) * 0.5 + 0.25 for i in range(-1, 25) if i % 2 == py and miny < (i - 12) * 0.5 + 0.25 < maxy]
        ny = crossings([], ys)
        if besty is None or ny < besty[0]:
            besty = (ny, ys)
    ys = besty[1]
    joints = []
    for X in xs:
        seg = LineString([(X, -7), (X, 7)]).intersection(fl)
        for g in getattr(seg, "geoms", [seg]):
            if g.length > 0:
                joints.append({"at": "F%d" % round(X / 0.5), "line": line(g)})
    for Y in ys:
        seg = LineString([(minx - 1, Y), (maxx + 1, Y)]).intersection(fl)
        for g in getattr(seg, "geoms", [seg]):
            if g.length > 0:
                joints.append({"at": "lane line %s|%s" % (G.lane_at(Y - 0.01), G.lane_at(Y + 0.01)), "line": line(g)})
    # sectors: the 1 km cells between joints, clipped to the deck floor
    gx = [minx - 0.001] + xs + [maxx + 0.001]
    gy = [miny - 0.001] + ys + [maxy + 0.001]
    sectors = []
    for i in range(len(gx) - 1):
        for j in range(len(gy) - 1):
            cell = box(gx[i], gy[j], gx[i + 1], gy[j + 1]).intersection(fl)
            if cell.area > 1e-4:
                sectors.append({"id": "S%s%s" % (G.frame_at((gx[i] + gx[i + 1]) / 2), G.lane_at((gy[j] + gy[j + 1]) / 2)),
                                "cell": [r4(gx[i]), r4(gx[i + 1]), r4(gy[j]), r4(gy[j + 1])], "area_km2": round(cell.area, 3)})
    # A building on a joint line: a small one (under 0.02 km², about 5 acres) has the joint jog round it along
    # its walls; a bigger one gets its own movement joint through the building on that line.
    cross, jogs = [], []
    for x in solid:
        bx = x["shape"].bounds
        at = ["F%d" % round(X / 0.5) for X in xs if bx[0] + 1e-6 < X < bx[2] - 1e-6]
        at += ["lane line %s|%s" % (G.lane_at(Y - 0.01), G.lane_at(Y + 0.01)) for Y in ys if bx[1] + 1e-6 < Y < bx[3] - 1e-6]
        if at:
            (jogs if x["shape"].area < 0.02 else cross).append({"uid": x["uid"], "name": x["name"], "joints": at})
    # flexible couplings: every street (and the mains under it) where it crosses a joint
    couplings = []
    jl = unary_union([LineString(j["line"]) for j in joints])
    for s in D.streets:
        hit = s["shape"].intersection(jl)
        for g in getattr(hit, "geoms", [hit]):
            if not g.is_empty:
                c = g.centroid
                couplings.append([r4(c.x), r4(c.y)])
    # sky columns: one per km² (canon), 40 m across, on a ring frame at the middle of each 1 km sector,
    # moved along the frame (then along the lane line) to the nearest spot clear of buildings and streets
    blocked = unary_union([x["shape"] for x in solid] + [s["shape"] for s in D.streets]).buffer(0.025)
    bprep = prep(blocked)
    fprep = prep(fl.buffer(-0.03))
    cols = []
    rcol = T["sky_column_diameter_m"] / 2000.0
    for sct in sectors:
        if sct["area_km2"] < 0.5:
            continue
        x0, x1, y0, y1 = sct["cell"]
        cx = round(((x0 + x1) / 2) / 0.5) * 0.5
        if not (x0 < cx < x1):
            cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        spot, inside = None, None
        for d in [i * 0.01 for i in range(0, 46)]:
            for (px, py) in ((cx, cy + d), (cx, cy - d), (cx + d, cy), (cx - d, cy)):
                pt = Point(px, py)
                if not (x0 < px < x1 and y0 < py < y1) or not fprep.contains(pt):
                    continue
                if inside is None:
                    inside = (px, py)
                if not bprep.intersects(pt.buffer(rcol)):
                    spot = (px, py)
                    break
            if spot:
                break
        where, through = spot or inside, None
        if where is None:
            continue
        if spot is None:
            hit = [x for x in solid if x["shape"].contains(Point(*where))]
            through = hit[0]["uid"] if hit else None
        cols.append({"id": "SC-%s" % sct["id"][1:], "at": [r4(where[0]), r4(where[1]), ], "address": G.address(D.n, *where),
                     "on_frame": abs(where[0] / 0.5 - round(where[0] / 0.5)) < 1e-6, "through": through})
    colpts = [Point(c["at"]) for c in cols]
    colu = unary_union([p.buffer(T["column_tie_reach_m"] / 1000.0) for p in colpts]) if colpts else Polygon()
    frame_l = unary_union([LineString(f["line"]) for f in frame_lines] + [LineString(k["line"]) for k in keels])
    heavy_w, heavy_k = rx(T["heavy_load_words"]), set(T["heavy_load_kinds"])
    heavy, tall, girders = [], [], []
    for x in solid:
        h = x["b"].get("height_m") or 0
        on_frame = x["shape"].intersects(frame_l)
        near_col = x["shape"].intersects(colu)
        if x["kind"] in heavy_k or heavy_w.search(x["name"]) or is_bay(x):
            via = "ring frame or keel girder" if on_frame else ("sky column" if near_col else None)
            if via is None:
                # a transfer girder under the slab carries it to the nearest ring frame (at most 820 ft (250 m))
                c = x["shape"].centroid
                k = round(c.x / 0.5)
                ls = LineString([(c.x, c.y), (k * 0.5, c.y)])
                girders.append({"uid": x["uid"], "frame": "F%d" % k, "length_m": round(ls.length * 1000), "line": line(ls)})
                via = "transfer girder to F%d (%s)" % (k, G.fmt_len_m(ls.length * 1000))
            heavy.append({"uid": x["uid"], "name": x["name"], "via": via, "ok": True})
        if h > T["tall_building_m"]:
            ok = on_frame or near_col
            tall.append({"uid": x["uid"], "name": x["name"], "height_m": h, "on_frame": on_frame, "near_column": near_col, "ok": ok})
    return {"frames": frame_lines, "keel_girders": keels, "joints": joints, "sectors": sectors, "sky_columns": cols,
            "crossing_joints": cross, "joint_jogs": jogs, "couplings": couplings, "heavy_loads": heavy,
            "transfer_girders": girders, "tall": tall,
            "checks": {"sky_columns": {"have": len(cols), "want": round(D.floor.area), "ok": abs(len(cols) - D.floor.area) <= 0.1 * D.floor.area,
                                       "clear": sum(1 for c in cols if not c["through"])},
                       "heavy_on_frames": {"have": len(heavy) - len(girders), "of": len(heavy), "girders": len(girders), "ok": all(h["ok"] for h in heavy)},
                       "tall_tied": {"have": sum(1 for t in tall if t["ok"]), "of": len(tall), "ok": all(t["ok"] for t in tall)},
                       "sectors": {"count": len(sectors), "size_m": 1000},
                       "buildings_on_joints": {"count": len(cross), "jogs": len(jogs)},
                       "couplings": {"count": len(couplings)}}}


# ---------------------------------------------------------------------------------------- utilities

def utilities(D, cap):
    U, S = D.S["utilities"], D.S
    neg, neutral = set(U["negative_pressure_categories"]), set(U["neutral_categories"])
    zone_of = {}
    blocks = []
    for blk in D.blocks:
        votes = {}
        for ct in blk["contents"]:
            x = D.by_uid.get(_uid_in(blk["precinct"], ct["id"]))
            if not x:
                continue
            c = x["cat"]
            if x["kind"] in ("yard", "bays", "hangar") or c in neg:
                z = "negative"
            elif c in neutral:
                z = "neutral"
            else:
                z = "positive"
            votes[z] = votes.get(z, 0) + x["shape"].area * ct.get("share", 1)
        z = max(votes, key=votes.get) if votes else "positive"
        zone_of[blk["id"]] = z
        blocks.append({"id": blk["id"], "zone": z, "shape": ring(blk["shape"])})
    negu = unary_union([b["shape"] for b in D.blocks if zone_of[b["id"]] == "negative"])
    posu = unary_union([b["shape"] for b in D.blocks if zone_of[b["id"]] == "positive"])
    band = negu.buffer(0.06).intersection(posu.buffer(0.06)) if not negu.is_empty and not posu.is_empty else Polygon()
    locks = []
    for s in D.streets:
        hit = s["shape"].intersection(band)
        if not hit.is_empty and hit.area > 1e-6:
            c = hit.centroid
            locks.append({"street": s["name"], "at": [r4(c.x), r4(c.y)]})
    # substations: the precinct utility plants and any substation, with their reach
    sub_w = re.compile(r"utility plant|substation|power", re.I)
    subs = [x for x in D.buildings if x["cat"] == "utilities" and sub_w.search(x["name"])]
    # big buildings with their own designed transformer bay or switch room act as substations too
    D.load_rooms()
    seen = {x["uid"] for x in subs}
    for x in D.buildings:
        if x["uid"] not in seen and any(IN_BUILDING_SUB.match(r[0]) for r in (x.get("rooms") or [])):
            x["sub_in_building"] = True
            subs.append(x)
    reach = U["substation_reach_km"]
    spts = [(x, x["shape"].centroid) for x in subs]
    # where the deck floor is all hangars, berths and aprons, the substations go down in the 60 m (197 ft) service layer
    # under the floor (canon S0); sites sit on the structural grid (a frame line where two lanes meet)
    spts += [({"uid": "D%d-SL-%02d" % (D.n, i + 1), "name": "Service Layer Substation %d" % (i + 1), "service_layer": True}, p)
             for i, p in enumerate(service_layer_sites(D, [p for _, p in spts], U["substation_reach_km"]))]
    # exact reach: the floor beyond 1 km of every substation, and the floor with no second substation within 2 km
    reach_u = unary_union([p.buffer(reach, 128) for _, p in spts]) if spts else Polygon()
    gap_shape = D.floor.difference(reach_u)
    pairs = []
    for i in range(len(spts)):
        for j in range(i + 1, len(spts)):
            if spts[i][1].distance(spts[j][1]) < 4 * reach:
                pairs.append(spts[i][1].buffer(2 * reach, 128).intersection(spts[j][1].buffer(2 * reach, 128)))
    two = unary_union(pairs) if pairs else Polygon()
    n1_shape = D.floor.difference(two).difference(gap_shape)
    # loads: every building feeds from its nearest substation
    tgt = S["deck_targets"].get(str(D.n), {})
    people_total = max(1, sum(x["residents"] + x["transient_beds"] for x in D.buildings))
    ind_fa = max(1, sum(x.get("fa", 0) for x in D.buildings if x["cat"] == "industry"))
    peak = tgt.get("peak_occupants", people_total)
    civ_mw = U["power_civic_mw"]
    ind_mw = sum(U["power_industrial_mw"]) / 2
    air = sum(U["air_l_per_s_per_person"]) / 2
    loads = {x["uid"]: {"uid": x["uid"], "name": x["name"], "people": 0.0, "mw": 0.0, "air_m3_s": 0.0, "water_m3_d": 0.0,
                        "buildings": 0} for x, _ in spts}
    feed_of = {}
    for x in D.buildings:
        if not spts:
            break
        c = x["shape"].centroid
        s = min(spts, key=lambda q: q[1].distance(c))[0]
        feed_of[x["uid"]] = s["uid"]
        L = loads[s["uid"]]
        ppl = (x["residents"] + x["transient_beds"]) * peak / people_total
        L["people"] += ppl
        L["buildings"] += 1
        L["mw"] += civ_mw * ppl / peak
        if x["cat"] == "industry":
            fa = x.get("fa", 0)
            L["mw"] += ind_mw * fa / ind_fa
            L["water_m3_d"] += U["washdown_m3_per_day"] * fa / ind_fa
        L["air_m3_s"] += ppl * air / 1000.0
        L["water_m3_d"] += ppl * U["water_l_per_person_day"] / 1000.0
    for L in loads.values():
        for k in ("people", "mw", "air_m3_s", "water_m3_d"):
            L[k] = round(L[k], 1)
    # dual feeds for the buildings that must never lose power
    crit_w = rx(U["critical_words"])
    dual = []
    for x in D.buildings:
        if x["road"] or not crit_w.search(x["name"]) or len(spts) < 2:
            continue
        c = x["shape"].centroid
        two = sorted(spts, key=lambda q: q[1].distance(c))[:2]
        if two[0][0]["uid"] == x["uid"]:
            two = sorted(spts, key=lambda q: q[1].distance(c))[1:3]
        dual.append({"uid": x["uid"], "name": x["name"], "from": [t[0]["uid"] for t in two],
                     "lines": [[[r4(c.x), r4(c.y)], [r4(t[1].x), r4(t[1].y)]] for t in two],
                     "far_km": round(max(t[1].distance(c) for t in two), 2)})
    # mains under the streets; none may run through a berth, bay or launch apron
    hazard = unary_union([x["shape"] for x in D.buildings if not x["road"] and (is_bay(x) or re.search(r"launch|berth", x["name"], re.I))])
    mains, bad_mains = [], []
    for s in D.streets:
        r = s["rect"]
        w = s.get("width_m") or 0
        ls = LineString([(r[0], (r[2] + r[3]) / 2), (r[1], (r[2] + r[3]) / 2)]) if r[1] - r[0] >= r[3] - r[2] else \
            LineString([((r[0] + r[1]) / 2, r[2]), ((r[0] + r[1]) / 2, r[3])])
        trunk = w >= 40 or bool(re.search(r"keelway|boulevard|road", s["name"], re.I))
        mains.append({"street": s["name"], "trunk": trunk, "line": line(ls)})
        if not hazard.is_empty and ls.intersects(hazard) and ls.intersection(hazard).length > 0.005:
            bad_mains.append(s["name"])
    risers = [{"uid": x["uid"], "name": x["name"], "at": [r4(x["shape"].centroid.x), r4(x["shape"].centroid.y)]}
              for x in D.buildings if re.search(r"service shaft", x["name"], re.I)]
    mil_w = rx(U["military_data_words"])
    mil = [{"uid": x["uid"], "name": x["name"], "at": [r4(x["shape"].centroid.x), r4(x["shape"].centroid.y)]}
           for x in D.buildings if not x["road"] and mil_w.search(x["name"])]
    has_riser = {D.by_uid[r["uid"]]["precinct"] for r in risers}
    no_riser = [p["uid"] for p in D.precincts if p["uid"] not in has_riser]
    total_air = peak * air / 1000.0
    total_water = peak * U["water_l_per_person_day"] / 1000.0
    return {"zones": blocks, "pressure_lines": ring(band, 0.004), "air_locks": locks,
            "substations": [{"uid": x["uid"], "name": x["name"], "at": [r4(p.x), r4(p.y)], "in_building": bool(x.get("sub_in_building")), "service_layer": bool(x.get("service_layer"))} for x, p in spts],
            "reach_gaps": ring(gap_shape, 0.01), "single_feed": ring(n1_shape, 0.01),
            "loads": sorted(loads.values(), key=lambda L: -L["mw"]), "feed_of": feed_of, "dual_feeds": dual,
            "mains": mains, "risers": risers, "flight_data": mil,
            "totals": {"air_m3_s": round(total_air), "air_range_m3_s": [peak * a / 1000.0 for a in U["air_l_per_s_per_person"]],
                       "water_m3_d": round(total_water), "washdown_m3_d": U["washdown_m3_per_day"],
                       "power_mw": [civ_mw + U["power_industrial_mw"][0], civ_mw + U["power_industrial_mw"][1]],
                       "canon_deck_draw": D.deck.get("systems")},
            "checks": {"substation_reach": {"gap_km2": round(gap_shape.area, 2), "ok": gap_shape.area < 0.01},
                       "n_plus_1": {"single_feed_km2": round(n1_shape.area, 2), "ok": n1_shape.area < 0.01},
                       "substations": {"count": len(spts)},
                       "air_locks": {"count": len(locks)},
                       "mains_clear_of_berths": {"bad": bad_mains, "ok": not bad_mains},
                       "risers_per_precinct": {"missing": no_riser, "ok": not no_riser},
                       "dual_feeds": {"count": len(dual), "max_km": max([d["far_km"] for d in dual] or [0])}}}


def service_layer_sites(D, have, reach):
    """Greedy sites in the service layer so every spot has a substation within reach and a second within 2 x reach."""
    import shapely
    fl = D.floor
    x0, y0, x1, y1 = fl.bounds
    g = np.array([(x, y) for x in np.arange(x0 + 0.05, x1, 0.1) for y in np.arange(y0 + 0.05, y1, 0.1)])
    P = g[shapely.contains_xy(fl, g[:, 0], g[:, 1])]
    c = np.array([(x, y) for x in np.arange(math.ceil(x0 * 2) / 2, x1, 0.5) for y in np.arange(math.floor(y0 * 2) / 2 + 0.25, y1, 0.5)])
    c = c[shapely.contains_xy(fl.difference(D.spine), c[:, 0], c[:, 1])]
    H = np.array([(p.x, p.y) for p in have]) if have else np.zeros((0, 2))
    def near(A, B, r):
        return (((A[:, None, :] - B[None, :, :]) ** 2).sum(-1) <= r * r)
    n1 = near(P, H, reach).sum(1) if len(H) else np.zeros(len(P), int)
    n2 = near(P, H, 2 * reach).sum(1) if len(H) else np.zeros(len(P), int)
    # plan with circles 5% smaller so no sliver opens between the 330 ft (100 m) sample points
    reach = reach * 0.95
    C1, C2 = near(c, P, reach), near(c, P, 2 * reach)
    out = []
    for stage in (1, 2):
        while True:
            bad = (n1 < 1) if stage == 1 else (n2 < 2)
            if not bad.any():
                break
            score = (C1 if stage == 1 else C2)[:, bad].sum(1)
            i = int(np.argmax(score))
            if score[i] <= 0:
                break
            out.append(Point(float(c[i, 0]), float(c[i, 1])))
            n1 = n1 + C1[i]
            n2 = n2 + C2[i]
    return out


def _uid_in(precinct_uid, bid):
    return "%s-%s" % (precinct_uid.rsplit("-", 1)[0], bid)


# ---------------------------------------------------------------------------------------- walk

STEPS = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1),
         (2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]


class WalkGrid:
    """Walking distances on a 25 m grid of the deck floor (16 directions, so straight-line error is under 3%).
    People walk on streets, plazas, parks and open ground, and go round buildings. Hangar aprons, berths,
    freight roads and taxiways are hazards: a walk may not cross them (Jordan, 28 Nov 2026), unless a
    pedestrian bridge is given in `bridges`."""

    def __init__(self, D, hazards, solid, bridges=()):
        self.g = D.S["walk"]["grid_m"] / 1000.0
        minx, miny, maxx, maxy = D.floor.bounds
        self.x0, self.y0 = minx, miny
        self.nx = int(math.ceil((maxx - minx) / self.g)) + 1
        self.ny = int(math.ceil((maxy - miny) / self.g)) + 1
        self.ok = self._raster(D.floor)
        self.ok &= ~self._raster(solid)
        self.ok &= ~self._raster(hazards)
        for br in bridges:
            self.ok |= self._raster(br) & self._raster(D.floor)

    def _raster(self, geom):
        m = np.zeros((self.ny, self.nx), dtype=bool)
        if geom is None or geom.is_empty:
            return m
        import shapely
        xs = self.x0 + np.arange(self.nx) * self.g
        ys = self.y0 + np.arange(self.ny) * self.g
        XX, YY = np.meshgrid(xs, ys)
        pr = prep(geom)
        bx = geom.bounds
        sel = (XX >= bx[0]) & (XX <= bx[2]) & (YY >= bx[1]) & (YY <= bx[3])
        idx = np.nonzero(sel)
        if len(idx[0]):
            pts = shapely.points(XX[idx], YY[idx])
            m[idx] = shapely.contains_xy(geom, XX[idx], YY[idx]) if hasattr(shapely, "contains_xy") else np.array([pr.contains(p) for p in pts])
        return m

    def cells_near(self, geom, d_km=0.04):
        """Walkable cells within d of a building: its doors open onto these."""
        return self._raster(geom.buffer(d_km)) & self.ok

    def distance(self, seeds, limit_m):
        g = self.g * 1000.0
        D = np.full(self.ok.shape, np.inf, dtype=np.float32)
        D[seeds] = 0.0
        ok = self.ok
        for _ in range(int(limit_m / g * 1.6) + 4):
            prev = D.copy()
            for dx, dy in STEPS:
                c = g * math.hypot(dx, dy)
                sh = np.full_like(D, np.inf)
                ys0, ys1 = max(0, dy), D.shape[0] + min(0, dy)
                xs0, xs1 = max(0, dx), D.shape[1] + min(0, dx)
                sh[ys0:ys1, xs0:xs1] = D[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx] + c
                if abs(dx) == 2 or abs(dy) == 2:   # a knight's step must not cut the corner of a wall
                    sdx, sdy = int(math.copysign(1, dx)) if abs(dx) == 2 else 0, int(math.copysign(1, dy)) if abs(dy) == 2 else 0
                    mid = np.zeros_like(ok)
                    a0, a1 = max(0, sdy), D.shape[0] + min(0, sdy)
                    b0, b1 = max(0, sdx), D.shape[1] + min(0, sdx)
                    mid[a0:a1, b0:b1] = ok[a0 - sdy:a1 - sdy, b0 - sdx:b1 - sdx]
                    sh[~mid] = np.inf
                elif abs(dx) == 1 and abs(dy) == 1:
                    m1 = np.zeros_like(ok)
                    m1[:, max(0, dx):D.shape[1] + min(0, dx)] = ok[:, max(0, -dx):D.shape[1] + min(0, -dx)]
                    m2 = np.zeros_like(ok)
                    m2[max(0, dy):D.shape[0] + min(0, dy), :] = ok[max(0, -dy):D.shape[0] + min(0, -dy), :]
                    sh[~(m1 & m2)] = np.inf
                sh[~ok] = np.inf   # nobody stands inside a wall, even halfway through a pass
                np.minimum(D, sh, out=D)
            D[~ok] = np.inf
            D[seeds] = 0.0
            D[D > limit_m * 1.05] = np.inf
            if np.array_equal(prev, D):
                break
        return D


def needs_of(D):
    """Which daily needs each building meets, from its category, kind, name and room names."""
    W = D.S["walk"]
    out = {}
    for x in D.buildings:
        got = set()
        text = x["name"] + " " + " ".join(r[0] for r in (x.get("rooms") or []))
        for key, nd in W["needs"].items():
            if x["cat"] in nd.get("categories", []) or x["kind"] in nd.get("kinds", []):
                got.add(key)
            elif nd.get("words") and re.search(nd["words"], text, re.I):
                if key == "transit" and x["cat"] not in ("transit", "keelway") and not re.search(nd["words"], x["name"], re.I) \
                        and not any(re.match(r"pod stop", r[0], re.I) for r in (x.get("rooms") or [])):
                    continue   # a lift inside a building is not a transit stop; a pod stop at its kerb is
                got.add(key)
        out[x["uid"]] = got
    return out


def walk(D, bridges=None):
    W = D.S["walk"]
    D.load_rooms()
    hz_w = rx(W["hazard_words"])
    hz = [x["shape"] for x in D.buildings
          if (x["kind"] in ("yard", "bays") and x["cat"] == "industry") or is_bay(x)
          or (x["kind"] in ("transport", "yard") and hz_w.search(x["name"]))]
    hz += [s["shape"] for s in D.streets if hz_w.search(s["name"]) or re.search(r"^keelway", s["name"], re.I)]
    # the Keelway can be crossed where a street or a station meets it
    crossings = [s["shape"].buffer(0.005) for s in D.streets if not re.search(r"keelway", s["name"], re.I)]
    crossings += [x["shape"].buffer(0.03) for x in D.buildings if x["cat"] == "transit" and re.search(r"station|stop|interchange", x["name"], re.I)]
    hazards = unary_union(hz).difference(unary_union(crossings)) if crossings else unary_union(hz)
    walkable_kinds = ("park", "plaza")
    solid = unary_union([x["shape"] for x in D.buildings if x["kind"] not in walkable_kinds and not x["road"]
                         and not is_bay(x) and x["shape"].area > 0])
    solid = solid.difference(hazards)
    bridges = bridges or []
    br_geoms = [LineString(b["line"]).buffer(0.008) for b in bridges]
    grid = WalkGrid(D, hazards, solid, br_geoms)
    open_grid = WalkGrid(D, Polygon(), solid, br_geoms)   # the same walk if every hazard could be crossed
    needs = needs_of(D)
    homes = [x for x in D.buildings if x.get("residents", 0) > 0]
    keys = W["near_needs"] + W["far_needs"]
    near = set(W["near_needs"])
    dist = {k: grid.distance(_seeds(grid, D, needs, k), W["far_m"]) for k in keys}
    dist_open = {k: open_grid.distance(_seeds(open_grid, D, needs, k), W["far_m"]) for k in keys}
    result = []
    for h in homes:
        cells = grid.cells_near(h["shape"])
        if not cells.any():
            cells = grid._raster(h["shape"].buffer(0.08)) & grid.ok
        row = {"uid": h["uid"], "name": h["name"], "residents": h["residents"], "d": {}, "missing": [], "blocked_by_hazard": []}
        for k in keys:
            lim = W["near_m"] if k in near else W["far_m"]
            if k in needs[h["uid"]]:
                row["d"][k] = 0
                continue
            v = float(dist[k][cells].min()) if cells.any() else float("inf")
            row["d"][k] = None if math.isinf(v) else int(round(v))
            if math.isinf(v) or v > lim:
                row["missing"].append(k)
                ocells = open_grid.cells_near(h["shape"])
                vo = float(dist_open[k][ocells].min()) if ocells.any() else float("inf")
                if vo <= lim:
                    row["blocked_by_hazard"].append(k)
        row["ok"] = not row["missing"]
        result.append(row)
    # dead zones: homes missing a 5-minute need, merged into areas
    dead = unary_union([D.by_uid[r["uid"]]["shape"].buffer(0.05) for r in result if set(r["missing"]) & near])
    services = []
    for x in D.buildings:
        got = sorted(needs[x["uid"]])
        if got and not x["road"]:
            c = x["shape"].representative_point()
            services.append({"uid": x["uid"], "needs": got, "at": [r4(c.x), r4(c.y)]})
    miss_count = {k: sum(1 for r in result if k in r["missing"]) for k in keys}
    res_missing = {k: sum(r["residents"] for r in result if k in r["missing"]) for k in keys}
    return {"homes": result, "services": services, "dead_zones": ring(dead, 0.01), "bridges": bridges,
            "hazards": ring(hazards, 0.004),
            "checks": {"homes": len(result), "homes_ok": sum(1 for r in result if r["ok"]),
                       "residents_ok": sum(r["residents"] for r in result if r["ok"]),
                       "residents": sum(r["residents"] for r in result),
                       "missing_by_need": miss_count, "residents_missing_by_need": res_missing,
                       "blocked_by_hazard": sum(1 for r in result if r["blocked_by_hazard"]),
                       "ok": all(r["ok"] for r in result)}}


def _seeds(grid, D, needs, key):
    s = np.zeros(grid.ok.shape, dtype=bool)
    geoms = [x["shape"] for x in D.buildings if key in needs[x["uid"]]]
    if geoms:
        s |= grid.cells_near(unary_union(geoms))
    return s


# ---------------------------------------------------------------------------------------- flight clearance

def flight(D):
    """Nothing may stand in a berth, bay or launch apron, or in front of a hull door; nothing may come within
    197 ft (60 m) of the ceiling (the service layer and the craft that hover under it)."""
    clear = D.deck.get("clear_m") or 0
    zones = []
    for x in D.buildings:
        b = x["b"]
        if x["road"] or x["kind"] == "transport":
            continue
        for r in (b.get("bays_km") or []) + (b.get("doors_km") or []):
            zones.append((x["uid"], G.box_shape(r)))
    bad = []
    for x in D.buildings:
        if x["road"] or is_bay(x):
            continue
        for uid, z in zones:
            if uid == x["uid"]:
                continue
            ov = x["shape"].intersection(z).area
            if ov > 1e-6:
                bad.append({"uid": x["uid"], "name": x["name"], "in": uid, "m2": round(ov * 1e6)})
    high = [{"uid": x["uid"], "name": x["name"], "height_m": x["b"].get("height_m")} for x in D.buildings
            if (x["b"].get("height_m") or 0) > clear - 60]
    return {"in_berths": bad, "too_high": high,
            "checks": {"in_berths": {"count": len(bad), "ok": not bad}, "too_high": {"count": len(high), "ok": not high},
                       "ceiling_m": clear}}


# ---------------------------------------------------------------------------------------- all

def build(model, n, bridges=None, with_walk=True):
    D = Deck(model, n)
    cap = capacity(D)
    st = structure(D)
    ut = utilities(D, cap)
    wk = walk(D, bridges) if with_walk else None
    fl = flight(D)
    out = {"schema": SCHEMA, "deck": n, "name": D.deck.get("name"), "status": "proposed",
           "made_by": "Invicta/tools/systems_layers.py (atlaslib/systems.py)", "inputs": inputs_hash(n),
           "spec": "data/standards.json systems", "capacity": cap, "structure": st, "utilities": ut, "walk": wk, "flight": fl}
    return out, D
