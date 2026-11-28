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
  5. Nothing overlaps: every item is checked against the room's outline and everything already placed, with
     exact geometry (Shapely).
  6. A building gets at most MAX_ITEMS items; past that the big repeated rows (racks, seats, desks) are spaced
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


_cache = {"mtime": None, "data": None}


def load():
    try:
        mt = os.path.getmtime(DATA_FILE)
    except OSError:
        return None
    if _cache["mtime"] != mt:
        d = json.load(open(DATA_FILE, encoding="utf-8"))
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


class Room:
    def __init__(self, P, doors):
        self.P = P
        self.inner = P.buffer(-0.05)
        shapely.prepare(self.inner)
        self.doors = doors
        self.placed = []
        self.items = []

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

def furnish(m, extra=None, d=None):
    """Furniture elements for plan m (extra: the fabric worked out for it, for the doors). Returns (elements, report)."""
    d = d or load()
    if not d:
        return [], {"items": 0, "rooms": 0}
    doors = {}
    for e in list(m.get("elements", [])) + list(extra or []):
        if e.get("type") in ("door", "opening") and e.get("line_m"):
            (x1, y1), (x2, y2) = e["line_m"][0], e["line_m"][-1]
            for lv in e.get("levels") or [e.get("level")]:
                doors.setdefault(lv, []).append(((x1 + x2) / 2, (y1 + y2) / 2))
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
            room = Room(P, dl)
            for spec in r["fill"]:
                if spec["type"] == "wall":
                    _wall(room, d, spec)
                elif spec["type"] == "center":
                    _center(room, d, spec)
                else:
                    _grid(room, d, spec, scale)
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
