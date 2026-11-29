"""Fill the gaps the city review finds (Jordan, 29 Nov 2026: "Analyze everything on Deck 5 to insure it works and
functions like a realistic city with the addition of science fiction technology").

    python tools/city_build.py 5 stops       a pod stop with an automated food kiosk and a first aid point near every
                                             workplace that has no pod stop, food or first aid within a 5-minute walk
    python tools/city_build.py 5 emergency   emergency posts (a fire appliance, fire-and-rescue and medical responder
                                             drones, paramedics) until every building is within reach of both
    python tools/city_build.py 5 nurseries   day nursery rooms in spare ground-floor flats of the biggest home buildings,
                                             until there are places for the target share of under-fives
    python tools/city_build.py 5 fixups      the last workplaces: a staff room gains a first-aid point or canteen counter,
                                             a spare duplicate room becomes a pod stop
    python tools/city_build.py 5 drones      the canon deck drone depot beside the Atrium Plaza (Sheet S5), if missing
    add --dry to see what it would add.

Same rules as tools/systems_build.py (its Build class does the placing and saving): hull, deck outline, districts and
the Spine Atrium are never touched; nothing already designed moves; a new building never changes how a precinct is
cut into blocks, so every map code stays the same; backups go to backups/. Afterwards run, per district:
tools/design_rooms.py, tools/purposes.py, tools/rooms_doc.py, then tools/systems_layers.py, tools/city_review.py
and the scan.
"""
import argparse
import json
import os
import re
import sys

from shapely.geometry import Point
from shapely.ops import unary_union

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)
sys.path.insert(0, os.path.join(APP, "tools"))
import systems_build as SB  # noqa: E402
from atlaslib import city as C  # noqa: E402
from atlaslib import geometry as G  # noqa: E402
from atlaslib import systems as SY  # noqa: E402

TAG = "city review, 29 Nov 2026"
STOP_M = (48, 24)
POST_M = (64, 40)
DEPOT_M = (240, 120)


def bridges(n=5):
    p = os.path.join(APP, "data", "systems", "D%d.json" % n)
    return json.load(open(p, encoding="utf-8"))["walk"]["bridges"] if os.path.isfile(p) else []


_FULL = set()


def place(B, slug, p, size, tgt):
    """B.place, remembering precincts with no room left for a box this size (it searches the whole precinct)."""
    key = (slug, p["id"], tuple(sorted(size)))
    if key in _FULL:
        return None
    r = B.place(slug, p, size, tgt)
    if r is None:
        _FULL.add(key)
    return r


def add(B, slug, p, rect, name, kind, cat, purpose, note):
    b = B.add(slug, p, rect, name, kind, cat, purpose, note)
    for k in [k for k in _FULL if k[0] == slug and k[1] == p["id"]]:
        _FULL.discard(k)
    b["planner"] = TAG
    return b


def stops(B, rounds=3):
    S = C.spec(B.D)
    placed = []
    stuck = set()
    for rnd in range(rounds):
        rows, _ = C.workplaces(B.D, bridges(B.n))
        fails = [r for r in rows if r["missing"] and not r["inside_hazard"]]
        print("Round %d: %d workplaces miss a pod stop, food or first aid within %d m." % (rnd + 1, len(fails), S["work_m"]))
        if not fails:
            break
        new = 0
        size = lambda r: B.D.by_uid[r["uid"]]["shape"].area
        for r in sorted(fails, key=lambda r: -size(r)):
            x = B.D.by_uid[r["uid"]]
            if any(x["shape"].distance(s) <= 0.22 for s in placed):
                continue
            c = x["shape"].centroid
            for slug, p in B.precincts_near(c.x, c.y, 0.3):
                # aim at the nearest edge of the building, not its middle: a big hall's doors are on its edge
                tgt = x["shape"].exterior.interpolate(x["shape"].exterior.project(c)) if x["shape"].geom_type == "Polygon" else c
                rect = place(B, slug, p, STOP_M, (tgt.x, tgt.y))
                if rect and G.box_shape(rect).distance(x["shape"]) <= 0.25:
                    nm = "%s Pod Stop %d" % (p["name"], B.next_number("%s Pod Stop" % p["name"]))
                    add(B, slug, p, rect, nm, "transport", "transit",
                        "A pod stop for the workplaces of %s: a covered platform on the deck's pod network (canon errata D11), a "
                        "drone-stocked kiosk selling hot meals and drinks round the clock, a first aid point whose call button "
                        "sends the nearest medical responder drone, and parcel lockers. It puts transit, food and first aid "
                        "within a 5-minute walk of the buildings around it." % p["name"],
                        "workplace pod stop (city review: transit, food and first aid within a 5-minute walk of work)")
                    placed.append(G.box_shape(rect))
                    B.D.buildings.append(_fake(B, slug, p, rect, nm, "transport", "transit",
                                               [("Pod platform",), ("Automated food kiosk",), ("First aid point",)]))
                    new += 1
                    break
            else:
                print("  no land for a pod stop near %s (%s)" % (x["name"], x["uid"]))
                stuck.add(r["uid"])
        print("  placed %d" % new)
        if stuck:
            # packed precincts (the rack halls): the stop, a canteen and a first-aid room go into the big halls' ground floors
            convert(B, set(stuck), STOP_ROOMS, 0.25, "a pod stop at its kerb, a crew canteen and a first-aid room")
            stuck.clear()
            new += 1
        if not new:
            break


def _fake(B, slug, p, rect, name, kind, cat, rooms):
    """A stand-in for a just-placed building, so the next round's checks see it before its rooms are designed."""
    uid = "D%d-%s-%s" % (B.n, slug, B.files[slug]["added"][-1]["id"])
    x = {"b": B.files[slug]["added"][-1], "uid": uid, "id": uid.rsplit("-", 1)[1], "name": name,
         "precinct": "D%d-%s-%s" % (B.n, slug, p["id"]), "precinct_name": p["name"], "district": B.files[slug]["data"]["district"],
         "cat": cat, "kind": kind, "shape": G.box_shape(rect), "road": False,
         "rooms": [(r[0], 100.0, "room", 1, "") for r in rooms], "residents": 0}
    B.D.by_uid[uid] = x
    return x


def emergency(B):
    S = C.spec(B.D)
    rows, fire, med = C.response(B.D)
    fails = [r for r in rows if r["missing"]]
    print("%d buildings out of reach (fire %.1f km, medical %.1f km)." % (len(fails), S["fire_reach_km"], S["medical_reach_km"]))
    posts, unplaced = [], []
    reach = min(S["fire_reach_km"], S["medical_reach_km"])
    while fails:
        # serve the building farthest from cover first, from a post as close to it as land allows
        r = max(fails, key=lambda r: max(r["fire_km"] - S["fire_reach_km"], r["medical_km"] - S["medical_reach_km"]))
        x = B.D.by_uid[r["uid"]]
        c = x["shape"].centroid
        done = False
        for slug, p in B.precincts_near(c.x, c.y, reach * 0.8):
            rect = place(B, slug, p, POST_M, (c.x, c.y))
            if rect and G.box_shape(rect).distance(x["shape"]) <= reach * 0.8:
                nm = "%s Emergency Post %d" % (p["name"], B.next_number("%s Emergency Post" % p["name"]))
                add(B, slug, p, rect, nm, "building", "fire",
                    "An emergency post for %s: a fire appliance and its crew, a paramedic crew, and racks of fire-and-rescue and "
                    "medical responder drones (canon Sheet S5 stationed drones) that launch through the roof and fly straight to a "
                    "call under the deck ceiling. It brings every building around it within a 4-minute fire run and a medical "
                    "responder's reach; casualties are stabilised here and sent on to the Quarter Hospital or by teleport to the "
                    "hospitals of Deck 2 Halcyon." % p["name"],
                    "emergency post (city review: every building within reach of fire and medical response)")
                posts.append(G.box_shape(rect))
                done = True
                break
        if not done:
            print("  no land for an emergency post near %s (%s)" % (x["name"], x["uid"]))
            fails.remove(r)
            unplaced.append(r)
            continue
        P = posts[-1]
        keep = []
        for f in fails:
            sh = B.D.by_uid[f["uid"]]["shape"]
            d = sh.distance(P)
            f["fire_km"], f["medical_km"] = min(f["fire_km"], d), min(f["medical_km"], d)
            if f["fire_km"] > S["fire_reach_km"] or f["medical_km"] > S["medical_reach_km"]:
                keep.append(f)
        fails = keep
    print("  placed %d emergency posts" % len(posts))
    if fails_left := [f for f in rows if f["missing"] and any(f["uid"] == g["uid"] for g in unplaced)]:
        inbuilt(B, fails_left, posts)


STOP_ROOMS = [("Pod stop", "A covered pod stop at the hall's kerb door, on the deck's pod network (canon errata D11), so crews ride "
               "straight to the Keelway and home."),
              ("Crew canteen", "A canteen with hot food round the clock for the crews of this hall and its neighbours, stocked by hauler drones."),
              ("First-aid room", "A couch, first-aid kit, defibrillator and an emergency call point that sends the nearest medical responder drone.")]

IN_ROOMS = [("Emergency post drone bay", "Fire-and-rescue and medical responder drones on chargers under a roof hatch, with a "
             "rescue cart, breathing sets and a trauma kit; they launch in seconds and fly straight to a call anywhere in the halls around."),
            ("Emergency post crew room", "The emergency post's fire and paramedic crew wait, rest and keep their kit here, "
             "sent out by the deck's Rescue Coordination Centre.")]


def inbuilt(B, fails, posts):
    """Where a packed precinct (the rack halls) has no land for a post, put one in a big building's ground floor: two of
    its many identical support rooms become an emergency post's drone bay and crew room."""
    S = C.spec(B.D)
    reach = min(S["fire_reach_km"], S["medical_reach_km"])
    todo = set()
    for f in fails:
        d = min([B.D.by_uid[f["uid"]]["shape"].distance(P) for P in posts] + [99])
        if min(f["fire_km"], d) > S["fire_reach_km"] or min(f["medical_km"], d) > S["medical_reach_km"]:
            todo.add(f["uid"])
    convert(B, todo, IN_ROOMS, reach, "an emergency post (drone bay and crew room)")


def convert(B, todo, new_rooms, reach, what):
    """Turn some of a building's many identical ground-floor rooms into new_rooms, in the hosts that cover the most of
    todo (building uids) within reach (km). Writes the plans and the building's interior note."""
    import collections
    import datetime
    import re
    import shutil
    hosts = []
    while todo:
        best = None
        for uid in sorted(todo):
            path = os.path.join(APP, "data", "models", uid + ".json")
            if not os.path.isfile(path):
                continue
            m = json.load(open(path, encoding="utf-8"))
            cnt = collections.Counter(e.get("name") for e in m["elements"] if e.get("type") == "room" and e.get("level") == "L1")
            fill = [n for n, k in cnt.items() if k >= 10 and not str(n).startswith(("Emergency post", "Pod stop", "Crew canteen", "First-aid"))]
            if not fill:
                continue
            sh = B.D.by_uid[uid]["shape"]
            cov = {u for u in todo if B.D.by_uid[u]["shape"].distance(sh) <= reach}
            if best is None or len(cov) > len(best[0]):
                best = (cov, uid, path, m, fill[0])
        if not best:
            print("  no host for %s: %s" % (what, ", ".join(sorted(todo))))
            break
        cov, uid, path, m, fill = best
        rooms = [e for e in m["elements"] if e.get("type") == "room" and e.get("level") == "L1" and e.get("name") == fill]
        for e, (nm, ab) in zip(rooms[:len(new_rooms)], new_rooms):
            e["was"], e["name"], e["about"], e["planner"] = e["name"], nm, ab, TAG
        hosts.append((uid, path, m, what))
        todo -= cov
        print("  + %s inside %s (%s), covers %d" % (what, B.D.by_uid[uid]["name"], uid, len(cov)))
        B.D.by_uid[uid]["rooms"] = SY.rooms_from_model(m)
    if B.dry or not hosts:
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    bk = os.path.join(APP, "backups")
    for uid, path, m, _w in hosts:
        raw = open(path, encoding="utf-8").read()
        shutil.copy2(path, os.path.join(bk, "%s-before-city-review-%s.json" % (uid, stamp)))
        m["updated"] = datetime.date.today().isoformat()
        open(path, "w", encoding="utf-8", newline="\n").write(SB.dump_like(raw, m))
    for slug, f in B.files.items():
        hit = False
        for p in f["data"]["precincts"]:
            for b in p["buildings"]:
                if "D%d-%s-%s" % (B.n, slug, b["id"]) in {h[0] for h in hosts if h[3] == what}:
                    note = " Ground floor also holds (city review, 29 Nov 2026, proposed): %s." % what
                    if note not in b.get("interior", ""):
                        b["interior"] = b.get("interior", "") + note
                    hit = True
        if hit:
            shutil.copy2(f["path"], os.path.join(bk, "D%d-%s-before-city-review-%s.json" % (B.n, slug, stamp)))
            open(f["path"], "w", encoding="utf-8", newline="\n").write(SB.dump_like(f["raw"], f["data"]))
            f["raw"] = open(f["path"], encoding="utf-8").read()


def drones(B):
    if any(x["name"] == "Aerion Drone Depot" for x in B.D.buildings):
        print("The deck drone depot is already there.")
        return
    c = B.D.spine.centroid
    rim = 0.8 + 1.0   # the Spine Atrium (0.8 km) and the plaza ring round it: "beside the Atrium Plaza"
    best = None
    for slug, p in B.precincts_near(c.x, c.y, 3.5):
        for ang in range(0, 360, 15):
            import math
            t = (c.x + rim * math.cos(math.radians(ang)), c.y + rim * math.sin(math.radians(ang)))
            rect = B.place(slug, p, DEPOT_M, t)
            if rect:
                d = G.box_shape(rect).distance(B.D.spine)
                if best is None or d < best[0]:
                    best = (d, slug, p, rect)
        if best:
            break
    if not best:
        print("  no land for the deck drone depot near the Atrium Plaza")
        return
    d, slug, p, rect = best
    add(B, slug, p, rect, "Aerion Drone Depot", "building", "utilities",
        "The deck's drone depot with its repair bay (canon Sheet S5: 'drone depot beside the Atrium Plaza, with repair bay'). "
        "Aerion's working drones (builders, cleaners, medical responders, fire and rescue, haulers) are parked, charged, "
        "repaired and sent out from here. The haulers carry food, parcels and stores from the freight halls to every kiosk, "
        "shop and home; Vector, the deck's city assistant, runs them from the control room.",
        "canon deck drone depot (Sheet S5), placed by the city review")


NURSERY = ("Nursery room", "A day nursery room for about 12 babies and toddlers of the families in this building and the "
           "streets around, with cots, a play corner and a door to the garden; open round the clock for parents on shift.")


def nurseries(B):
    """Day nurseries near home: enough nursery rooms for the target share of under-fives, put in spare ground-floor
    flats of the home buildings themselves (as the systems build did for shops and clinics)."""
    import datetime
    import re
    import shutil
    S = C.spec(B.D)
    tgt = B.D.S["deck_targets"][str(B.n)]["residents"]
    want = tgt * S["under_five_share"] * S["childcare_take_up"]
    have_rooms = C.nursery_rooms(B.D)
    have = have_rooms * S["children_per_nursery_room"]
    print("Nursery places: %d for about %d children (%d rooms)." % (have, want, have_rooms))
    need_rooms = int(-(-(want - have) // S["children_per_nursery_room"]))
    if need_rooms <= 0:
        return
    homes = sorted([x for x in B.D.buildings if x.get("residents", 0) > 0], key=lambda x: -x["residents"])
    total = sum(x["residents"] for x in homes)
    changed = []
    left = need_rooms
    for x in homes:
        if left <= 0:
            break
        n = min(left, max(1, round(need_rooms * x["residents"] / total)))
        path = os.path.join(APP, "data", "models", x["uid"] + ".json")
        if not os.path.isfile(path):
            continue
        raw = open(path, encoding="utf-8").read()
        m = json.loads(raw)
        free = [e for a, e in SB._ground_rooms(m) if SB.GF_SPARE.match(e.get("name", "")) and a >= 40]
        got = 0
        for e in free[:n]:
            e["was"], e["name"], e["about"], e["planner"] = e["name"], NURSERY[0], NURSERY[1], TAG
            got += 1
        if got:
            changed.append((x, path, raw, m, got))
            left -= got
    print("  %d nursery rooms in %d home buildings; %d still short." % (need_rooms - left, len(changed), max(0, left)))
    if B.dry:
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    bk = os.path.join(APP, "backups")
    for x, path, raw, m, got in changed:
        shutil.copy2(path, os.path.join(bk, "%s-before-city-review-%s.json" % (x["uid"], stamp)))
        m["updated"] = datetime.date.today().isoformat()
        open(path, "w", encoding="utf-8", newline="\n").write(SB.dump_like(raw, m))
    uids = {x["uid"]: sum(1 for e in m["elements"] if e.get("name") == NURSERY[0] and e.get("planner") == TAG)
            for x, _p, _r, m, _g in changed}
    for slug, f in B.files.items():
        hit = False
        for p in f["data"]["precincts"]:
            for b in p["buildings"]:
                uid = "D%d-%s-%s" % (B.n, slug, b["id"])
                if uid in uids:
                    note = " Ground floor also holds (city review, 29 Nov 2026, proposed): a day nursery (%d room%s)." % (uids[uid], "" if uids[uid] == 1 else "s")
                    b["interior"] = re.sub(r" Ground floor also holds \(city review[^)]*\): a day nursery \(\d+ rooms?\)\.", "", b.get("interior", "")) + note
                    hit = True
        if hit:
            shutil.copy2(f["path"], os.path.join(bk, "D%d-%s-before-city-review-%s.json" % (B.n, slug, stamp)))
            open(f["path"], "w", encoding="utf-8", newline="\n").write(SB.dump_like(f["raw"], f["data"]))


ADD_FIRST_AID = (" and first-aid point", " It also holds a first-aid cabinet, a defibrillator and an emergency call point that "
                 "sends the nearest medical responder drone.")
ADD_FOOD = (" and canteen", " A drone-stocked canteen counter here sells hot meals and drinks round the clock.")
HOST_ROOM = re.compile(r"crew|staff|rest|break|lounge|front desk|reception|office|control room|waiting|mess|keepers|ready", re.I)
KEEP_ROOM = re.compile(r"toilet|corridor|stair|lift|core|plant|shaft|lobby|entrance|cell|holding|airlock", re.I)


def fixups(B):
    """The last few workplaces with no room for a stop beside them: a staff room gains a first-aid point or a canteen
    counter (its own use stays), and a spare duplicate room becomes a pod stop at the kerb."""
    import datetime
    import shutil
    rows, _ = C.workplaces(B.D, bridges(B.n))
    fails = [r for r in rows if r["missing"] and not r["inside_hazard"]]
    print("%d workplaces still miss a need." % len(fails))
    changed = {}
    for r in fails:
        path = os.path.join(APP, "data", "models", r["uid"] + ".json")
        if not os.path.isfile(path):
            continue
        raw = open(path, encoding="utf-8").read()
        m = json.loads(raw)
        l1 = [e for e in m["elements"] if e.get("type") == "room" and e.get("outline_m")
              and (e.get("level") == "L1" or (isinstance(e.get("levels"), list) and "L1" in e["levels"]))]
        done = []
        for need in r["missing"]:
            if need in ("first_aid", "food"):
                add = ADD_FIRST_AID if need == "first_aid" else ADD_FOOD
                host = next((e for e in l1 if HOST_ROOM.search(e["name"]) and not KEEP_ROOM.search(e["name"])), None) \
                    or next((e for e in l1 if not KEEP_ROOM.search(e["name"])), None)
                if host:
                    host.setdefault("was", host["name"])
                    host["name"] += add[0]
                    host["about"] = host.get("about", "") + add[1]
                    host["planner"], host["status"] = TAG, "canon"
                    done.append(need)
            elif need == "transit":
                names = [e["name"] for e in l1]
                dup = next((e for e in l1 if names.count(e["name"]) >= 2 and not KEEP_ROOM.search(e["name"])), None)
                if dup:
                    dup["was"], dup["name"], dup["planner"], dup["status"] = dup["name"], STOP_ROOMS[0][0], TAG, "canon"
                    dup["about"] = STOP_ROOMS[0][1].replace("hall's", "building's")
                    done.append(need)
        if done:
            changed[r["uid"]] = (path, raw, m, done)
            print("  %s (%s): %s" % (r["name"], r["uid"], ", ".join(done)))
        else:
            print("  nothing to convert in %s (%s)" % (r["name"], r["uid"]))
    if B.dry or not changed:
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    bk = os.path.join(APP, "backups")
    for uid, (path, raw, m, done) in changed.items():
        shutil.copy2(path, os.path.join(bk, "%s-before-city-review-%s.json" % (uid, stamp)))
        m["updated"] = datetime.date.today().isoformat()
        open(path, "w", encoding="utf-8", newline="\n").write(SB.dump_like(raw, m))
    words = {"first_aid": "a first-aid point", "food": "a canteen counter", "transit": "a pod stop at its kerb"}
    for slug, f in B.files.items():
        hit = False
        for p in f["data"]["precincts"]:
            for b in p["buildings"]:
                uid = "D%d-%s-%s" % (B.n, slug, b["id"])
                if uid in changed:
                    what = " and ".join(words[k] for k in changed[uid][3])
                    b["interior"] = b.get("interior", "") + " Ground floor also holds (city review, 29 Nov 2026, canon): %s." % what
                    hit = True
        if hit:
            shutil.copy2(f["path"], os.path.join(bk, "D%d-%s-before-city-review-%s.json" % (B.n, slug, stamp)))
            open(f["path"], "w", encoding="utf-8", newline="\n").write(SB.dump_like(f["raw"], f["data"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("step", choices=["stops", "emergency", "drones", "nurseries", "fixups"])
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    B = SB.Build(a.deck, a.dry)
    B.D.load_rooms()
    SY.beds(B.D)
    {"stops": stops, "emergency": emergency, "drones": drones, "nurseries": nurseries, "fixups": fixups}[a.step](B)
    n = B.save()
    print("Added %d buildings." % (n or 0))


if __name__ == "__main__":
    main()
