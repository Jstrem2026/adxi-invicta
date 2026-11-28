"""Furniture for every room, worked out from the room plans (Jordan, 28 Nov 2026: "Furnish the rooms with any
three.js abilities").

Like the walls, doors and stairs (atlaslib/fabric.py), furniture is never written into a plan file. It is placed
in each room by fixed rules from data/furniture.json, the same way every time, when a plan is shown or exported
(model@2). A change to a room moves its furniture with it; a change to a rule changes every room it names.

How a room is furnished:
  1. The first rule whose words match the room's name (and its "about", where the rule asks) picks the furniture.
     A room no rule names is left empty, so nothing is invented for it.
  2. "wall" fills stand items against the room's walls (lockers, counters, toilet cubicles), back to the wall,
     never within 4 ft (1.2 m) of a door.
  3. "grid" fills set groups (a desk and chair, a table and four chairs, a pallet rack) in rows along the room's
     long side, inside a clear strip along every wall, so every door and walkway stays open.
  4. "center" puts one group in the middle (a teleport pad).
  5. Doors and walkways stay open (Jordan, 28 Nov 2026: a counter stood "right in front of the door"). Before anything is
     placed, each door gets a clear zone on both sides, 5 ft (1.52 m) deep (the ADA turning circle) and 1 ft (0.3 m)
     wider than the door each side, and the doors of a room are joined by 4 ft (1.22 m) wide aisles. Nothing is put
     in them. Afterwards every door of the room must be reachable from every other by a person, walking round the
     furniture; if not, the pieces in the way are taken out. check() tests the same rules for the scan.
  6. Nothing overlaps: every item is checked against the room's outline and everything already placed, with
     exact geometry (Shapely).
  7. A building gets at most MAX_ITEMS items; past that the big repeated rows (racks, seats, desks) are spaced
     further apart, so the 3D view stays smooth on phones.

Output: one "furniture" element per room and floor group, {"type": "furniture", "room": <room id>, "level"/"levels",
"items": [[item key, x, y, turn in degrees], ...]}, plus "furniture_catalog" (the items' parts and materials) so a
viewer or exporter can draw them. Every element is "derived": true.
"""
import json
import math
import os
import re

import numpy as np
import shapely
from shapely.geometry import Polygon

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "furniture.json")
MAX_ITEMS = 60000
DOOR_CLEAR = 1.2   # 4 ft: no wall item this close to a door
DOOR_DEPTH = 1.52  # 5 ft (60 in): clear floor in front of a door, on both sides (ADA turning space)
DOOR_SIDE = 0.3    # 1 ft beyond each side of the door
AISLE = 1.22       # 4 ft (48 in): aisle joining the doors of a room
PERSON = 0.25      # a walker's radius, as in web/walk.js


_cache = {"mtime": None, "data": None}


def load():
    try:
        mt = os.path.getmtime(DATA_FILE)
    except OSError:
        return None
    if _cache["mtime"] != mt:
        with open(DATA_FILE, encoding="utf-8") as f:
            d = json.load(f)
        d["groups"] = dict(d.get("groups", {}), **d.get("extra_groups", {}))
        for r in d["rules"]:
            r["_re"] = re.compile(r["match"], re.I)
            r["_about"] = re.compile(r["about"], re.I) if r.get("about") else None
        _cache.update(mtime=mt, data=d)
    return _cache["data"]


def applies(uid, d=None):
    d = d or load()
    return bool(d) and any(uid.startswith(x + "-") for x in d.get("districts", []))


def rule_for(e, d):
    out = bool(e.get("outdoor"))
    for r in d["rules"]:
        if bool(r.get("outdoor")) != out:
            continue
        if r["_re"].search(e.get("name") or "") and (not r["_about"] or r["_about"].search(e.get("about") or "")):
            return r
    return None


# ------------------------------------------------------------------ geometry helpers

def _rot(dx, dy, a):
    c, s = math.cos(a), math.sin(a)
    return dx * c - dy * s, dx * s + dy * c


def _rect(cx, cy, w, d, a):
    pts = [_rot(sx * w / 2, sy * d / 2, a) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [(cx + x, cy + y) for x, y in pts]


def _orientation(P):
    """Angle (radians) of the room's long side."""
    mrr = P.minimum_rotated_rectangle
    c = list(mrr.exterior.coords)
    e1 = (c[1][0] - c[0][0], c[1][1] - c[0][1])
    e2 = (c[2][0] - c[1][0], c[2][1] - c[1][1])
    e = e1 if math.hypot(*e1) >= math.hypot(*e2) else e2
    a = math.atan2(e[1], e[0])
    # keep angles in (-90, 90] so rows read the same way in every room
    if a <= -math.pi / 2:
        a += math.pi
    elif a > math.pi / 2:
        a -= math.pi
    return a


def door_zone(line, width=None):
    """The clear floor in front of a door, both sides: a rectangle along the door line."""
    (x1, y1), (x2, y2) = line[0], line[-1]
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1e-6:
        return None
    a = math.atan2(y2 - y1, x2 - x1)
    w = max(L, width or 0) + 2 * DOOR_SIDE
    return Polygon(_rect((x1 + x2) / 2, (y1 + y2) / 2, w, 2 * DOOR_DEPTH, a))


def _door_point(line, P):
    """A point just inside room P in front of the door (None when the door is not on this room)."""
    (x1, y1), (x2, y2) = line[0], line[-1]
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1e-6:
        return None
    mx, my, nx, ny = (x1 + x2) / 2, (y1 + y2) / 2, -(y2 - y1) / L, (x2 - x1) / L
    for k in (1, -1):
        q = shapely.Point(mx + nx * k * 0.75, my + ny * k * 0.75)
        if P.contains(q):
            return q
    return None


def room_doors(P, doors):
    """The doors of the level that open into room P: [(line, width, zone, point inside)]."""
    out = []
    edge = P.exterior.buffer(0.5)
    for line, width in doors:
        seg = shapely.LineString([line[0], line[-1]])
        if not seg.intersects(edge):
            continue
        pt = _door_point(line, P)
        z = door_zone(line, width)
        if pt is None or z is None:
            continue
        out.append((line, width, z, pt))
    return out


def _aisles(P, pts):
    """4 ft aisles joining the doors (a shortest tree of straight runs; a run that would leave the room goes by
    the middle of the room instead)."""
    if len(pts) < 2:
        return []
    mid = P.representative_point() if not P.centroid.within(P) else P.centroid
    room = P.buffer(0.05)
    inn, todo, out = [0], set(range(1, len(pts))), []
    while todo:
        best = min(((pts[i].distance(pts[j]), i, j) for i in inn for j in todo))
        _, i, j = best
        for path in ([pts[i], pts[j]], [pts[i], mid, pts[j]]):
            ln = shapely.LineString([(q.x, q.y) for q in path])
            if room.contains(ln):
                out.append(ln.buffer(AISLE / 2, cap_style="flat").intersection(P))
                break
        inn.append(j)
        todo.discard(j)
    return out


class Room:
    def __init__(self, P, doors, keep=()):
        self.P = P
        self.inner = P.buffer(-0.05)
        shapely.prepare(self.inner)
        self.doors = doors
        self.placed = [k for k in keep if not k.is_empty]
        self.items = []
        self.polys = []    # each item's footprint, in step with items

    def free(self, polys):
        """Which of the candidate footprints are clear of everything already placed."""
        if not self.placed:
            return np.ones(len(polys), dtype=bool)
        tree = shapely.STRtree(self.placed)
        hit = tree.query(polys, predicate="intersects")
        ok = np.ones(len(polys), dtype=bool)
        ok[np.unique(hit[0])] = False
        return ok

    def put(self, d, gname, cx, cy, a, poly):
        g = d["groups"][gname]
        for key, dx, dy, rot in g["members"]:
            x, y = _rot(dx, dy, a)
            self.items.append([key, round(cx + x, 2), round(cy + y, 2), int(round(math.degrees(a) + rot)) % 360])
        self.placed.append(poly)


def _grid(room, d, spec, scale):
    g = d["groups"].get(spec["group"])
    if not g:
        return
    gw, gd = g["size"]
    sx, sy = spec.get("spacing", [gw + 0.6, gd + 0.6])
    big = spec.get("max", 50) >= 200
    if big and scale > 1:
        sx, sy = sx * scale, sy * scale
    R = room.P.buffer(-spec.get("clear", 1.0))
    if R.is_empty or R.area < gw * gd:
        return
    shapely.prepare(R)
    a = _orientation(room.P)
    ca, sa = math.cos(a), math.sin(a)
    xy = np.array(R.exterior.coords) if R.geom_type == "Polygon" else np.vstack([np.array(p.exterior.coords) for p in R.geoms])
    u = xy[:, 0] * ca + xy[:, 1] * sa
    v = -xy[:, 0] * sa + xy[:, 1] * ca
    ou, ov = spec.get("offset", [0.0, 0.0])

    def rows(lo, hi, size, step, off):
        span = hi - lo - size
        if span < 0:
            return np.array([])
        n = int(span // step) + 1
        return lo + size / 2 + (span - (n - 1) * step) / 2 + off + np.arange(n) * step   # centred in the room
    us, vs = rows(u.min(), u.max(), gw, sx, ou), rows(v.min(), v.max(), gd, sy, ov)
    if not len(us) or not len(vs):
        return
    U, V = np.meshgrid(us, vs)
    U, V = U.ravel(), V.ravel()
    cx, cy = U * ca - V * sa, U * sa + V * ca
    # all four corners inside the clear region
    ok = np.ones(len(cx), dtype=bool)
    for sxn, syn in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        dx, dy = _rot(sxn * gw / 2, syn * gd / 2, a)
        ok &= shapely.contains_xy(R, cx + dx, cy + dy)
    idx = np.nonzero(ok)[0]
    if not len(idx):
        return
    polys = [Polygon(_rect(cx[i], cy[i], gw, gd, a)) for i in idx]
    free = room.free(polys)
    n, mx = 0, spec.get("max", 50)
    for k, i in enumerate(idx):
        if not free[k]:
            continue
        room.put(d, spec["group"], float(cx[i]), float(cy[i]), a, polys[k])
        n += 1
        if n >= mx:
            break


def _center(room, d, spec):
    g = d["groups"].get(spec["group"])
    if not g:
        return
    gw, gd = g["size"]
    p = room.P.representative_point() if not room.P.centroid.within(room.P) else room.P.centroid
    a = _orientation(room.P)
    poly = Polygon(_rect(p.x, p.y, gw, gd, a))
    if room.inner.contains(poly) and room.free([poly])[0]:
        room.put(d, spec["group"], p.x, p.y, a, poly)


def _wall(room, d, spec):
    it = d["items"].get(spec["item"])
    if not it:
        return
    w, dep = _size(it)
    every = max(spec.get("every", w + 0.2), w + 0.05)
    mx = spec.get("max", 10 ** 6)
    a_long = _orientation(room.P)
    ring = room.P.simplify(0.2)
    coords = list(ring.exterior.coords)
    ccw = ring.exterior.is_ccw
    n = 0
    cands = []
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L < w + 0.6:
            continue
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        side = spec.get("side")
        par = abs(math.cos(math.atan2(uy, ux) - a_long)) > 0.7
        if (side == "long" and not par) or (side == "short" and par):
            continue
        nx, ny = (-uy, ux) if ccw else (uy, -ux)      # inward
        rot = math.atan2(-nx, ny)                      # the item's front (+y) faces into the room
        k = int((L - 0.6 - w) // every) + 1
        start = (L - (k - 1) * every) / 2
        for j in range(k):
            s = start + j * every
            cx = x1 + ux * s + nx * (dep / 2 + 0.12)
            cy = y1 + uy * s + ny * (dep / 2 + 0.12)
            if any(math.hypot(cx - dx_, cy - dy_) < w / 2 + DOOR_CLEAR for dx_, dy_ in room.doors):
                continue
            cands.append((cx, cy, rot))
    if not cands:
        return
    polys = [Polygon(_rect(cx, cy, w, dep, r)) for cx, cy, r in cands]
    inside = shapely.contains(room.inner, polys)
    for (cx, cy, r), poly, ok in zip(cands, polys, inside):
        if not ok or not room.free([poly])[0]:
            continue
        room.items.append([spec["item"], round(cx, 2), round(cy, 2), int(round(math.degrees(r))) % 360])
        room.placed.append(poly)
        n += 1
        if n >= mx:
            break


_foot_cache = {}


def footprints(d):
    """Per item: (whole footprint box, the part people bump into or None). The bump part matches web/furnish3d.js:
    parts below 1.0 m, only for items over 0.5 m tall and 0.3 m² (chairs and low things are stepped round)."""
    key = id(d)
    if key in _foot_cache:
        return _foot_cache[key]
    out = {}
    for k, it in d["items"].items():
        X0 = Y0 = math.inf
        X1 = Y1 = -math.inf
        x0 = y0 = math.inf
        x1 = y1 = -math.inf
        hi = 0.0
        for p in it["parts"]:
            shape, w, dp, h, px, py, pz = p[:7]
            if shape == "c":
                dp = w
            X0, X1, Y0, Y1 = min(X0, px - w / 2), max(X1, px + w / 2), min(Y0, py - dp / 2), max(Y1, py + dp / 2)
            if pz > 1.0:
                continue
            x0, x1, y0, y1 = min(x0, px - w / 2), max(x1, px + w / 2), min(y0, py - dp / 2), max(y1, py + dp / 2)
            hi = max(hi, pz + h)
        bump = (x0, x1, y0, y1) if math.isfinite(x0) and hi > 0.5 and (x1 - x0) * (y1 - y0) > 0.3 else None
        out[k] = ((X0, X1, Y0, Y1), bump)
    _foot_cache.clear()
    _foot_cache[key] = out
    return out


def _box(b, x, y, rot):
    a = math.radians(rot)
    return Polygon([(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
                    for u, v in ((b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3]))])


def walk_check(P, items, rd, d):
    """Can a person get from every door of room P to every other, round the furniture? Returns the groups of door
    indexes that can't reach each other ([] when all is well), and the free floor."""
    if len(rd) < 2:
        return [], None
    fp = footprints(d)
    bumps = [_box(fp[k][1], x, y, r) for k, x, y, r in items if k in fp and fp[k][1]]
    free = P.buffer(-PERSON)
    if bumps:
        free = free.difference(shapely.union_all(bumps).buffer(PERSON))
    parts = list(free.geoms) if hasattr(free, "geoms") else [free]
    comp = []
    for _, _, _, pt in rd:
        c = next((n for n, g in enumerate(parts) if g.distance(pt) < 0.3), None)
        comp.append(c)
    groups = {}
    for i, c in enumerate(comp):
        groups.setdefault(c, []).append(i)
    return ([] if len(groups) == 1 else list(groups.values())), free


def _repair(P, room, rd, d):
    """Take out the pieces that cut a door off from the others, a straight 4 ft run at a time."""
    fp = footprints(d)
    for _ in range(6):
        groups, _ = walk_check(P, room.items, rd, d)
        if not groups:
            return
        a, b = groups[0], [i for g in groups[1:] for i in g]
        i, j = min(((i, j) for i in a for j in b), key=lambda ij: rd[ij[0]][3].distance(rd[ij[1]][3]))
        lane = shapely.LineString([(rd[i][3].x, rd[i][3].y), (rd[j][3].x, rd[j][3].y)]).buffer(AISLE / 2)
        keep = [n for n, (k, x, y, r) in enumerate(room.items) if not (k in fp and _box(fp[k][0], x, y, r).intersects(lane))]
        if len(keep) == len(room.items):
            return
        room.items = [room.items[n] for n in keep]


def _size(it):
    """Footprint (width, depth) of an item from its parts."""
    xs, ys = [], []
    for p in it["parts"]:
        _, w, dp, h, x, y = p[:6]
        if p[0] == "c":
            dp = w
        xs += [x - w / 2, x + w / 2]
        ys += [y - dp / 2, y + dp / 2]
    return max(xs) - min(xs), max(ys) - min(ys)


# ------------------------------------------------------------------ the building

def _door_lines(m, extra):
    out = {}
    for e in list(m.get("elements", [])) + list(extra or []):
        if e.get("type") in ("door", "opening") and e.get("line_m"):
            for lv in e.get("levels") or [e.get("level")]:
                out.setdefault(lv, []).append((e["line_m"], e.get("width_m")))
    return out


def check(m, extra, furn, d=None):
    """For the scan: furniture in a door's clear zone, and rooms where furniture cuts one door off from another.
    Returns ([room names with a blocked door], [room names cut in two])."""
    d = d or load()
    fp = footprints(d)
    lines = _door_lines(m, extra)
    byid = {e.get("id"): e for e in m.get("elements", [])}
    blocked, cut = [], []
    for f in furn:
        e = byid.get(f.get("room"))
        if not e:
            continue
        P = Polygon(e["outline_m"])
        if not P.is_valid:
            P = P.buffer(0)
        if P.geom_type != "Polygon":
            P = max(P.geoms, key=lambda g: g.area)
        lvs = f.get("levels") or [f.get("level")]
        rd = room_doors(P, [x for lv in lvs for x in lines.get(lv, [])])
        if not rd:
            continue
        zones = shapely.union_all([z for _, _, z, _ in rd])
        boxes = [_box(fp[k][0], x, y, r) for k, x, y, r in f["items"] if k in fp]
        if boxes and shapely.intersects(zones.buffer(-0.02), shapely.union_all(boxes)):
            blocked.append(e.get("name"))
        if walk_check(P, f["items"], rd, d)[0]:
            cut.append(e.get("name"))
    return blocked, cut


def furnish(m, extra=None, d=None):
    """Furniture elements for plan m (extra: the fabric worked out for it, for the doors). Returns (elements, report)."""
    d = d or load()
    if not d:
        return [], {"items": 0, "rooms": 0}
    doors, lines = {}, _door_lines(m, extra)
    for lv, ls in lines.items():
        doors[lv] = [((l[0][0] + l[-1][0]) / 2, (l[0][1] + l[-1][1]) / 2) for l, _ in ls]
    order = [l["id"] for l in sorted(m.get("levels", []), key=lambda l: l.get("z_m", 0))]
    rooms = []
    for e in m.get("elements", []):
        if e.get("type") not in ("room", "zone") or len(e.get("outline_m") or []) < 3:
            continue
        if e.get("type") == "zone" and not e.get("outdoor"):
            continue   # corridors and walkways stay clear
        r = rule_for(e, d)
        if not r or not r.get("fill"):
            continue
        lvs = e.get("levels") or [e.get("level")]
        if e.get("full_height") or e.get("outdoor"):
            lvs = sorted(lvs, key=lambda x: order.index(x) if x in order else 0)[:1]
        try:
            P = Polygon(e["outline_m"])
            if not P.is_valid:
                P = P.buffer(0)
            if P.geom_type != "Polygon":
                P = max(P.geoms, key=lambda g: g.area)
        except Exception:
            continue
        if P.area < 2.0:
            continue
        rooms.append((e, r, lvs, P))
    scale = 1.0
    for _ in range(4):
        out, total = [], 0
        for e, r, lvs, P in rooms:
            dl = [p for lv in lvs for p in doors.get(lv, [])]
            rd = room_doors(P, [x for lv in lvs for x in lines.get(lv, [])])
            room = Room(P, dl, [z for _, _, z, _ in rd] + _aisles(P, [pt for _, _, _, pt in rd]))
            for spec in r["fill"]:
                if spec["type"] == "wall":
                    _wall(room, d, spec)
                elif spec["type"] == "center":
                    _center(room, d, spec)
                else:
                    _grid(room, d, spec, scale)
            if room.items:
                _repair(P, room, rd, d)
            if not room.items:
                continue
            el = {"type": "furniture", "name": "Furniture", "room": e.get("id")}
            if len(lvs) == 1:
                el["level"] = lvs[0]
            else:
                el["levels"] = list(lvs)
            el["items"] = room.items
            el["derived"] = True
            out.append(el)
            total += len(room.items) * len(lvs)
        if total <= MAX_ITEMS:
            break
        scale *= math.sqrt(total / MAX_ITEMS) * 1.05
    return out, {"items": total, "rooms": len(out), "spacing_scale": round(scale, 2)}


def catalog(d=None, used=None):
    """The parts and materials of the items in use, for drawing them."""
    d = d or load()
    items = {k: {"name": v["name"], "size_text": v["size_text"], "parts": v["parts"]} for k, v in d["items"].items()
             if used is None or k in used}
    return {"rules": "data/furniture.json", "materials": d["materials"], "items": items}
