"""Fill gaps in a deck's building specs from the designs that already exist (Deck 5 audit, 30 Nov 2026).

    python tools/fill_specs.py 5          # report only
    python tools/fill_specs.py 5 --write  # fill the gaps

Additive only: a field that already has a value is never changed.
  floor_area_m2   summed from the building's room model (data/models/<uid>.json): every room's area on every
                  level it covers, the same rule tools/design_rooms.py uses.
  structure, entrances, capacity, services
                  taken from the building's room program (tools/room_programs/<district>.py), with {people},
                  {floors}, {height}, {area} worked out from the building's own numbers, exactly as
                  tools/design_rooms.py writes them when it designs a building.
Anything it cannot fill is listed, so nothing is made up.

    python tools/fill_specs.py 5 --sync-capacity [--write]

Brings the people numbers in each building's capacity text into line with its room plan (the plan is the design):
beds counted by atlaslib/systems.py with the occupancy rules in standards.json, the same count the systems audit
uses. "About N residents" and "About N bunks" get the plan's number; a building whose plan has flats but whose text
does not mention residents gets a sentence added. Every change is listed.
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, APP)

import design_rooms as DR  # noqa: E402
import plan_geometry as G  # noqa: E402

TEXT = ("structure", "entrances", "capacity", "services")
KINDS = ("building", "utility")


def model_floor_area(uid):
    path = os.path.join(APP, "data", "models", uid + ".json")
    if not os.path.isfile(path):
        return None
    m = json.load(open(path, encoding="utf-8"))
    total = 0.0
    for e in m.get("elements", []):
        if e.get("type") != "room" or not e.get("outline_m"):
            continue
        n = 1 if e.get("full_height") else len(e.get("levels") or [e.get("level")])
        total += abs(G.area(e["outline_m"])) * n
    return int(round(total)) or None


def text_for(b, uid, prog, key):
    v = prog.get(key)
    if not v:
        return None
    area = b.get("floor_area_m2") or 0
    per = prog.get("m2_per_person", 25)
    above = int(re.match(r"(\d+)", b.get("floors") or "1").group(1)) if re.match(r"(\d+)", b.get("floors") or "") else 1
    ctx = {"name": b["name"], "floors": above, "height": DR.both(b.get("height_m") or 0), "area": DR.sqft(area),
           "foot": "", "rooms": "",
           "people": "{:,}".format(int(round(area / per, -1 if area / per > 100 else 0)))}
    rng = random.Random(DR.seed_for(uid) + sum(map(ord, key)))
    return DR.pick(rng, v).format(**ctx)


def n0(v):
    v = int(round(v, -1 if v > 100 else 0))
    return "{:,}".format(v)


def sync_capacity(deck, write):
    from atlaslib.loader import Loader
    from atlaslib import systems as S
    D = S.Deck(Loader(APP).model(), int(deck))
    S.beds(D)
    by_uid = {x["uid"]: x for x in D.buildings}
    folder = os.path.join(APP, "data", "decks", "D%s" % deck)
    changes = []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(folder, fn)
        raw = open(path, encoding="utf-8").read()
        data = json.loads(raw)
        changed = False
        for p in data["precincts"]:
            for b in p["buildings"]:
                x = by_uid.get("D%s-%s-%s" % (deck, fn[:-5], b["id"]))
                cap = b.get("capacity") or ""
                if not x or not cap or x["b"].get("design_status") == "locked":
                    continue
                new = cap
                res, beds = x["residents"], x["residents"] + x["transient_beds"] + x["duty_beds"]
                m = re.search(r"About ([\d,]+) residents", cap)
                if m and res:
                    have = int(m.group(1).replace(",", ""))
                    if abs(have - res) > max(10, 0.05 * res):
                        new = cap.replace(m.group(0), "About %s residents" % n0(res))
                m = re.search(r"About ([\d,]+) bunks", cap)
                if m and beds:
                    have = int(m.group(1).replace(",", ""))
                    if abs(have - beds) > max(10, 0.05 * beds):
                        new = cap.replace(m.group(0), "About %s bunks" % n0(beds))
                m = re.match(r"About ([\d,]+) rooms\.$", cap)
                if m and x["transient_beds"] and x["b"].get("category") == "homes":
                    cabins = sum(nlev for name, a, typ, nlev, ab in x.get("rooms") or [] if re.match(r"bunk room", name, re.I))
                    if cabins:
                        new = "About %s two-bunk cabins (%s bunks)." % (n0(cabins), n0(x["transient_beds"]))
                if res and "resident" not in new and new == cap and cap.rstrip().endswith("."):
                    new = cap.rstrip() + " Its flats house about %s residents." % n0(res)
                if new != cap:
                    changes.append("%s %s: %r -> %r" % (x["uid"], b["name"], cap, new))
                    b["capacity"] = new
                    changed = True
        if write and changed:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(DR.dump_like(raw, data))
    for c in changes:
        print("  ", c)
    print("%d capacity text(s) %s." % (len(changes), "synced" if write else "would change"))


def main():
    deck = sys.argv[1]
    if "--sync-capacity" in sys.argv:
        return sync_capacity(deck, "--write" in sys.argv)
    write = "--write" in sys.argv
    folder = os.path.join(APP, "data", "decks", "D%s" % deck)
    filled, left = [], []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".json"):
            continue
        slug = fn[:-5]
        path = os.path.join(folder, fn)
        raw = open(path, encoding="utf-8").read()
        data = json.loads(raw)
        try:
            progs = DR.load_programs(slug)
        except ImportError:
            progs = []
        changed = False
        for p in data["precincts"]:
            for b in p["buildings"]:
                if b.get("kind") not in KINDS:
                    continue
                uid = "D%s-%s-%s" % (deck, slug, b["id"])
                if not b.get("floor_area_m2"):
                    a = model_floor_area(uid)
                    if a:
                        b["floor_area_m2"] = a
                        filled.append("%s floor_area_m2 = %s" % (uid, a))
                        changed = True
                    else:
                        left.append("%s %s: floor_area_m2 (no room model)" % (uid, b["name"]))
                need = [k for k in TEXT if not b.get(k)]
                if not need:
                    continue
                prog = DR.find_program(progs, b, data.get("district")) if progs else None
                for k in need:
                    t = text_for(b, uid, prog, k) if prog else None
                    if t:
                        b[k] = t
                        filled.append("%s %s = %s" % (uid, k, t))
                        changed = True
                    else:
                        left.append("%s %s: %s (no program text)" % (uid, b["name"], k))
        if write and changed:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(DR.dump_like(raw, data))
    for line in filled:
        print("  filled", line)
    for line in left:
        print("  still missing", line)
    print("%d value(s) %s, %d still missing." % (len(filled), "filled" if write else "can be filled", len(left)))


if __name__ == "__main__":
    main()
