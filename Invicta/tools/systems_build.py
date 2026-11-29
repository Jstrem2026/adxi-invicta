"""Deck systems build (Jordan, 28 Nov 2026: "build everything on deck 5 and tell me when its ready").

Adds what the systems audit (tools/systems_layers.py) finds missing, as new 'proposed' buildings:

    python tools/systems_build.py 5 homes        towers in the Pilots' Quarter homes precincts until there are
                                                 beds for the population target (needs room plans to count beds,
                                                 so run design_rooms after it and run it again until it adds none)
    python tools/systems_build.py 5 shafts       a service shaft in every precinct that has none
    python tools/systems_build.py 5 power        district substations until every spot has one within 0.62 mi (1 km)
                                                 and a second within 1.24 mi (2 km)
    python tools/systems_build.py 5 hubs         neighbourhood hubs (grocer, café, pharmacy, pod stop, police post,
                                                 fire post, clinic, civic desk) and schools near homes that miss them
    add --dry to see what it would add.

Rules it keeps: hull, deck outline, districts and the Spine Atrium are never touched; nothing already designed is
moved, resized or removed; a new building never lands where it would change how a precinct is cut into blocks, so
every existing map code stays the same (atlaslib/planner.place_rect). Every new building gets a category, a purpose
and the 'systems build' tag. The data files are backed up in backups/ first. Afterwards run, per district:
tools/design_rooms.py, tools/purposes.py, tools/rooms_doc.py, then tools/systems_layers.py and the scan.
"""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import sys

import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)
sys.path.insert(0, APP)
sys.path.insert(0, os.path.join(APP, "tools"))
from atlaslib import planner as PL  # noqa: E402
from atlaslib import geometry as G  # noqa: E402
from atlaslib import systems as SY  # noqa: E402
from atlaslib.loader import Loader  # noqa: E402
from city_planner import add_doc_rows  # noqa: E402

TAG = "systems build, 28 Nov 2026"
DECKS = os.path.join(APP, "data", "decks")


def dump_like(raw, data):
    m = re.match(r'\{\n( +)"', raw)
    if m:
        txt = json.dumps(data, ensure_ascii=False, indent=len(m.group(1)))
    elif raw.startswith('{"schema": '):
        txt = json.dumps(data, ensure_ascii=False, separators=(", ", ": "))
    else:
        txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return txt + ("\n" if raw.endswith("\n") else "")


class Build:
    def __init__(self, n, dry=False):
        self.n, self.dry = n, dry
        self.files = {}
        for name in sorted(os.listdir(os.path.join(DECKS, "D%d" % n))):
            path = os.path.join(DECKS, "D%d" % n, name)
            raw = open(path, encoding="utf-8").read()
            self.files[name[:-5]] = {"path": path, "raw": raw, "data": json.loads(raw), "added": []}
        self.model = Loader(ROOT).model()
        self.D = SY.Deck(self.model, n)
        # keep every new building 330 ft (100 m) inside the deck's net outline, and out of the Spine Atrium
        self.outside = box(-5, -12, 45, 12).difference(self.D.outline.buffer(-0.1)).union(self.D.spine.buffer(0.05))

    def precinct_at(self, x, y):
        pt = Point(x, y)
        for slug, f in self.files.items():
            for p in f["data"]["precincts"]:
                if PL.precinct_shape(p).contains(pt):
                    return slug, p
        return None, None

    def precincts_near(self, x, y, km):
        pt = Point(x, y)
        out = []
        for slug, f in self.files.items():
            for p in f["data"]["precincts"]:
                d = PL.precinct_shape(p).intersection(self.D.outline).distance(pt)
                if d <= km:
                    out.append((d, slug, p))
        return [(s, p) for d, s, p in sorted(out, key=lambda t: t[0])]

    def mine(self, slug, p):
        return [b for b in self.files[slug]["added"] if b["_precinct"] == p["id"]]

    def place(self, slug, p, size_m, target, clear_km=0.03):
        extra = [dict(b) for b in self.mine(slug, p)]
        taken = [self.outside] + [G.box_shape(b["rect_km"]).buffer(0.0) for b in extra]
        return PL.place_rect(p, size_m, target, taken, clear_km=clear_km, step_km=0.01, extra=extra)

    def next_id(self, slug, p):
        nums = [int(b["id"].split("-")[1]) for b in p["buildings"] if re.match(r"P\d+-\d+$", b["id"])]
        nums += [int(b["id"].split("-")[1]) for b in self.mine(slug, p)]
        return "%s-%02d" % (p["id"], max(nums + [0]) + 1)

    def next_number(self, base):
        """The next free number for a family of numbered buildings across the deck (Substation 7, Hub 3)."""
        pat = re.compile(r"^%s (\d+)$" % re.escape(base))
        nums = [int(m.group(1)) for f in self.files.values() for p in f["data"]["precincts"] for b in p["buildings"]
                for m in [pat.match(b["name"])] if m]
        nums += [int(m.group(1)) for f in self.files.values() for b in f["added"] for m in [pat.match(b["name"])] if m]
        return max(nums + [0]) + 1

    def add(self, slug, p, rect, name, kind, category, purpose, notes):
        w, h = round((rect[1] - rect[0]) * 1000), round((rect[3] - rect[2]) * 1000)
        b = {"id": self.next_id(slug, p), "name": name, "size_text": PL._size_text(w, h), "size_m": [w, h], "rect_km": rect,
             "notes": notes, "status": "proposed", "kind": kind, "category": category, "purpose": purpose,
             "planner": TAG, "_precinct": p["id"]}
        self.files[slug]["added"].append(b)
        print("  + %-16s %-6s %-40s %s at %s" % (slug, b["id"], name, b["size_text"], G.address(self.n, (rect[0] + rect[1]) / 2, (rect[2] + rect[3]) / 2)))
        return b

    def save(self):
        if self.dry:
            return 0
        stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
        bk = os.path.join(APP, "backups")
        os.makedirs(bk, exist_ok=True)
        total = 0
        for slug, f in self.files.items():
            if not f["added"]:
                continue
            shutil.copy2(f["path"], os.path.join(bk, "D%d-%s-before-systems-build-%s.json" % (self.n, slug, stamp)))
            d = f["data"]
            props = []
            for b in f["added"]:
                pid = b.pop("_precinct")
                p = next(q for q in d["precincts"] if q["id"] == pid)
                p["buildings"].append(b)
                props.append({"precinct": pid, "building": b})
            d["updated"] = datetime.date.today().isoformat()
            open(f["path"], "w", encoding="utf-8", newline="\n").write(dump_like(f["raw"], d))
            doc = os.path.join(ROOT, d["doc"])
            if os.path.isfile(doc):
                text = add_doc_rows(open(doc, encoding="utf-8").read(), props, d)
                text = text.replace("**Proposed** by the city planner · ", "**Proposed** by the systems build · ")
                for out in (doc, doc.replace(os.path.join("Game", "Docs"), os.path.join("Docs", "2_Design_Docs"))):
                    open(out, "w", encoding="utf-8", newline="\n").write(text)
            total += len(f["added"])
            print("Saved %d new buildings in %s (backup in backups/)" % (len(f["added"]), os.path.relpath(f["path"], APP)))
        return total


# ------------------------------------------------------------------ homes

HOME_SITES = [
    # (district, precinct, family name or None for '<precinct> Crew Towers', beds a tower adds, who lives there)
    ("pilots-quarter", "P5", None, 3000, "pilots, deck crews and their families"),
    ("pilots-quarter", "P3", None, 3000, "pilots, deck crews and their families"),
    ("cruiser-docks", "P5", None, 3000, "cruiser crews and dockworkers and their families"),
    ("cruiser-docks", "P6", None, 3000, "dockworkers, loaders and inspectors and their families"),
    ("port-of-arrivals", "P8", None, 3000, "port crews, porters, customs officers and their families"),
    ("port-of-arrivals", "P7", None, 3000, "port crews, porters, customs officers and their families"),
    ("strike-hangars", "P1", None, 3000, "strike deck crews, mechanics and armorers and their families"),
    ("strike-hangars", "P8", None, 3000, "strike wing officers and launch controllers and their families"),
]


def homes(B):
    tgt = SY.spec()["deck_targets"][str(B.n)]["residents"]
    SY.beds(B.D)
    have = sum(x["residents"] for x in B.D.buildings)
    pending = [x for x in B.D.buildings if re.search(r"Crew Towers \d+$", x["name"]) and not x.get("rooms")]
    have += 3000 * len(pending)   # towers placed but not designed yet count at a typical tower's beds
    margin = int(tgt * 1.02)      # 2% over the target
    print("Residents' beds %d (with %d towers not designed yet) for a target of %d." % (have, len(pending), tgt))
    short = margin - have
    sites = []
    for slug, pid, base, per, who in HOME_SITES:
        p = next(q for q in B.files[slug]["data"]["precincts"] if q["id"] == pid)
        shp = PL.precinct_shape(p).intersection(B.D.outline.buffer(-0.15))
        x0, y0, x1, y1 = shp.bounds
        pts = [(x, y) for x in np.arange(x0 + 0.08, x1, 0.2) for y in np.arange(y0 + 0.08, y1, 0.2) if shp.contains(Point(x, y))]
        sites.append([slug, p, base or "%s Crew Towers" % p["name"], per, who, pts])
    while short > 0:
        progress = False
        for site in sites:
            slug, p, base, per, who, pts = site
            if short <= 0:
                break
            while pts:
                t = pts.pop(0)
                r = B.place(slug, p, (100, 60), t)
                if r:
                    B.add(slug, p, r, "%s %d" % (base, B.next_number(base)), "building", "homes",
                          "A residential tower in %s for %s, with family flats, one-bedroom and studio flats round a lobby garden. "
                          "Added so Aerion has beds for its 180,000 residents; the neighbourhood hub, a school and a park are a short walk away."
                          % (p["name"], who),
                          "residential tower (systems build: homes for the population target)")
                    short -= per
                    progress = True
                    break
        if not progress:
            print("No more free land for towers; still short by about %d beds." % short)
            break


# ------------------------------------------------------------------ service shafts

def shafts(B):
    for slug, f in B.files.items():
        for p in f["data"]["precincts"]:
            if any(re.search(r"service shaft", b["name"], re.I) for b in p["buildings"]):
                continue
            shp = PL.precinct_shape(p).intersection(B.D.floor)
            c = shp.representative_point()
            r = B.place(slug, p, (60, 50), (c.x, c.y))
            if not r:
                print("  no room for a service shaft in %s %s" % (slug, p["id"]))
                continue
            B.add(slug, p, r, "%s Service Shaft" % p["name"], "utility", "utilities",
                  "The %s's service shaft: goods and crew lifts down 197 ft (60 m) to the service layer, and the risers that carry its "
                  "water, recycled greywater and waste down to the treatment plants on Decks 6 and 8." % p["name"],
                  "service shaft and water risers (systems build)")


# ------------------------------------------------------------------ substations

def _sub_points(B):
    sub_w = re.compile(r"utility plant|substation|power", re.I)
    B.D.load_rooms()
    pts = [x["shape"].centroid for x in B.D.buildings
           if (x["cat"] == "utilities" and sub_w.search(x["name"]))
           or any(SY.IN_BUILDING_SUB.match(r[0]) for r in (x.get("rooms") or []))]
    pts += [Point((b["rect_km"][0] + b["rect_km"][1]) / 2, (b["rect_km"][2] + b["rect_km"][3]) / 2)
            for f in B.files.values() for b in f["added"] if "Substation" in b["name"]]
    return pts


def power(B, force=False):
    if not force:
        # The deck floor has no land to spare under hangars, berths and aprons, so substation sites are worked out in the
        # 60 m service layer under the floor by atlaslib/systems.py (service_layer_sites). Nothing is added on the deck.
        print("Substations are placed in the service layer by the systems layers; nothing to add on the deck floor.")
        return
    fl = B.D.floor
    x0, y0, x1, y1 = fl.bounds
    grid = np.array([(x, y) for x in np.arange(x0 + 0.05, x1, 0.1) for y in np.arange(y0 + 0.05, y1, 0.1)])
    import shapely
    inside = shapely.contains_xy(fl, grid[:, 0], grid[:, 1])
    P = grid[inside]
    cand = np.array([(x, y) for x in np.arange(x0 + 0.25, x1, 0.25) for y in np.arange(y0 + 0.25, y1, 0.25)])
    cand = cand[shapely.contains_xy(fl.buffer(-0.12), cand[:, 0], cand[:, 1])]
    failed = set()
    for stage, radius, need_n in (("reach", 1.0, 1), ("second feed", 2.0, 2)):
        for _ in range(400):
            S = np.array([(p.x, p.y) for p in _sub_points(B)])
            d = np.sqrt(((P[:, None, :] - S[None, :, :]) ** 2).sum(-1))
            cnt = (d <= radius).sum(1)
            bad = P[cnt < need_n]
            if len(bad) < 3:   # under 0.03 km² left
                break
            dc = np.sqrt(((cand[:, None, :] - bad[None, :, :]) ** 2).sum(-1))
            score = (dc <= (1.0 if stage == "reach" else 2.0)).sum(1).astype(float)
            for i in failed:
                score[i] = -1
            order = np.argsort(-score)
            done = False
            for i in order[:40]:
                if score[i] <= 0:
                    break
                tx, ty = cand[i]
                for slug, p in B.precincts_near(tx, ty, 0.3):
                    r = B.place(slug, p, (60, 40), (tx, ty))
                    if r and math.hypot((r[0] + r[1]) / 2 - tx, (r[2] + r[3]) / 2 - ty) < 0.45:
                        num = B.next_number("Substation")
                        B.add(slug, p, r, "%s Substation %d" % (p["name"], num), "utility", "utilities",
                              "A district substation on Aerion's ring bus: two transformers (one spare, N+1) feed every street within "
                              "0.62 mi (1 km), with an emergency busbar for life support, fire and police. Added so no part of %s is "
                              "out of reach of power." % p["name"],
                              "district substation, N+1 (systems build)")
                        done = True
                        break
                if done:
                    break
                failed.add(int(i))
            if not done:
                print("  %s: no more land near the gaps (%d grid points left)." % (stage, len(bad)))
                break


# ------------------------------------------------------------------ hubs and schools

def hubs(B):
    S = SY.spec()["walk"]
    B.D.load_rooms()
    SY.beds(B.D)
    W = SY.walk(B.D)
    near = set(S["near_needs"])
    hub_needs = {"food", "cafe", "first_aid", "transit", "clinic", "civic", "fire", "police"}
    fails = [h for h in W["homes"] if set(h["missing"]) & hub_needs]
    school_fails = [h for h in W["homes"] if "school" in h["missing"]]
    print("Homes missing a hub need: %d; missing a school: %d." % (len(fails), len(school_fails)))
    placed = []   # (shape, kind)

    def covered(h, kind, km):
        shp = B.D.by_uid[h["uid"]]["shape"]
        return any(k == kind and shp.distance(s) <= km for s, k in placed)

    for kind, lst, sizes, base, km in (("hub", fails, ((64, 48),), "Neighbourhood Hub", 0.25),
                                        ("school", school_fails, ((96, 72),), "Neighbourhood School", 0.55)):
        for h in sorted(lst, key=lambda h: -h["residents"]):
            if covered(h, kind, km):
                continue
            x = B.D.by_uid[h["uid"]]
            c = x["shape"].centroid
            ok = False
            tries = [(slug, p, size) for size in sizes for slug, p in B.precincts_near(c.x, c.y, km)]
            for slug, p, size in tries:
                r = B.place(slug, p, size, (c.x, c.y))
                if r and G.box_shape(r).distance(x["shape"]) <= km:
                    num = B.next_number("%s %s" % (p["name"], base))
                    nm = "%s %s %d" % (p["name"], base, num)
                    if kind == "hub":
                        B.add(slug, p, r, nm, "building", "shops",
                              "A neighbourhood hub for the homes of %s: a grocer and food hall, a café, a pharmacy with first aid, a pod stop, "
                              "a police post, a fire post with a rescue appliance, a family clinic and the city's civic desk, all within a "
                              "5-minute walk of the homes around it." % p["name"],
                              "neighbourhood hub (systems build: daily needs within a 5-minute walk)")
                    else:
                        B.add(slug, p, r, nm, "building", "schools",
                              "A neighbourhood school for the children of %s, from nursery to 16, round a sunny playground, within a "
                              "10-minute walk of every home near it." % p["name"],
                              "neighbourhood school (systems build: a school within a 10-minute walk)")
                    placed.append((G.box_shape(r), kind))
                    ok = True
                    break
            if not ok:
                print("  no land for a %s near %s" % (kind, h["name"]))


# ------------------------------------------------------------------ ground-floor services

# Jordan, 29 Nov 2026 ("1 yes"): where no land is free, daily needs go into the ground floors of existing buildings.
GF_SERVICES = {
    # need: (room name, about, smallest room in m2)
    "fire": ("Fire post appliance bay", "A fire post on the street front: one rescue appliance, its crew room and kit store.", 110),
    "clinic": ("Family clinic", "A family doctor's clinic with consulting rooms for the homes around it.", 80),
    "school": ("Neighbourhood school classrooms", "Nursery and primary classrooms for the children who live nearby.", 120),
    "police": ("Police post", "A police post with a front desk, an interview room and a duty office.", 40),
    "food": ("Corner grocer", "A grocer and deli for everyday food shopping.", 40),
    "first_aid": ("Pharmacy and first aid", "A pharmacy with a first-aid room, open all day.", 35),
    "cafe": ("Café", "A neighbourhood café and meeting place, open early to late.", 35),
    "civic": ("Civic desk", "The city's civic desk: permits, housing and orientation for new residents.", 30),
    "transit": ("Pod stop", "A covered kerbside pod stop with a waiting room, on the city's transit pod network.", 25),
}
GF_ORDER = ["fire", "clinic", "school", "police", "food", "first_aid", "cafe", "civic", "transit"]
GF_SPARE = re.compile(r"^(one-bedroom flat|two-bedroom flat|three-bedroom flat|studio flat|flat\b|bunk rooms?\b|bedroom\b|quarter\b|"
                      r"crew suite|loft\b|terraced house|row house|garden court home|family home|courtyard home)", re.I)
GF_TAG = "ground-floor services (systems build, 29 Nov 2026)"
# spare shared rooms (one of many study rooms or quiet lounges, a plain shop unit) are used before homes
GF_SHARED = re.compile(r"^(shop|study room|quiet lounge|lounge|common room|toy shop|optician|hairdresser|repair shop)(\s+\d+)?$", re.I)


def _ground_rooms(model):
    out = []
    for e in model.get("elements", []):
        lv = e.get("levels")
        on_l1 = e.get("level") == "L1" or (isinstance(lv, list) and lv == ["L1"])
        nm = e.get("name", "")
        if e.get("type") == "room" and on_l1 and e.get("outline_m") and (GF_SPARE.match(nm) or GF_SHARED.match(nm)):
            try:
                a = abs(Polygon(e["outline_m"]).area)
            except (ValueError, TypeError):
                continue
            out.append((a, e))
    return sorted(out, key=lambda t: (not GF_SHARED.match(t[1].get("name", "")), -t[0]))


def groundfloor(B, rounds=4):
    """Put the daily needs a home is missing into ground-floor rooms: in the home itself, or the nearest home
    building within 820 ft (250 m) that has spare ground-floor flats. Repeats until no home gains."""
    models = {}   # uid -> [path, raw, data, changed needs]
    S = SY.spec()["walk"]
    B.D.load_rooms()
    SY.beds(B.D)
    for rnd in range(rounds):
        W = SY.walk(B.D)
        fails = [h for h in W["homes"] if set(h["missing"]) & set(GF_SERVICES)]
        print("Round %d: %d home buildings miss a need (%d pass)." % (rnd + 1, len(fails), W["checks"]["homes_ok"]))
        if not fails:
            break
        hosts = []   # (shape, needs) changed this round
        gained = 0
        for h in sorted(fails, key=lambda h: -h["residents"]):
            x = B.D.by_uid[h["uid"]]
            want = [k for k in GF_ORDER if k in h["missing"]]
            # a host changed this round close by will likely cover it; check again next round
            want = [k for k in want if not any(k in nd and x["shape"].distance(sh) <= (0.2 if k in S["near_needs"] else 0.45)
                                               for sh, nd in hosts)]
            if not want:
                continue
            cands = sorted([y for y in B.D.buildings if y.get("residents", 0) > 0 and y["shape"].distance(x["shape"]) <= 0.25],
                           key=lambda y: (y["uid"] != x["uid"], y["shape"].distance(x["shape"])))
            for y in cands:
                if not want:
                    break
                path = os.path.join(APP, "data", "models", y["uid"] + ".json")
                if not os.path.isfile(path):
                    continue
                if y["uid"] not in models:
                    raw = open(path, encoding="utf-8").read()
                    models[y["uid"]] = [path, raw, json.loads(raw), []]
                m = models[y["uid"]]
                free = _ground_rooms(m[2])
                done = []
                for k in want:
                    name, about, need_a = GF_SERVICES[k]
                    pick = next(((a, e) for a, e in free if a >= need_a), None)
                    if not pick:
                        continue
                    free.remove(pick)
                    e = pick[1]
                    e["name"], e["about"], e["was"] = name, about, e.get("name")
                    e["planner"] = GF_TAG
                    done.append(k)
                if done:
                    m[3] += done
                    want = [k for k in want if k not in done]
                    hosts.append((y["shape"], set(done)))
                    y["rooms"] = SY.rooms_from_model(m[2])
                    gained += 1
        print("  %d buildings took new ground-floor services." % gained)
        if not gained:
            break
    if B.dry:
        for uid, m in models.items():
            print("  would change %s: %s" % (uid, ", ".join(m[3])))
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    bk = os.path.join(APP, "backups")
    os.makedirs(bk, exist_ok=True)
    changed = {}
    for uid, (path, raw, data, needs) in models.items():
        if not needs:
            continue
        shutil.copy2(path, os.path.join(bk, "%s-before-ground-floor-%s.json" % (uid, stamp)))
        data["updated"] = datetime.date.today().isoformat()
        open(path, "w", encoding="utf-8", newline="\n").write(dump_like(raw, data))
        changed[uid] = needs
    # the building's interior summary and notes say what its ground floor now holds
    for slug, f in B.files.items():
        hit = False
        for p in f["data"]["precincts"]:
            for b in p["buildings"]:
                uid = "D%d-%s-%s" % (B.n, slug, b["id"])
                if uid in changed:
                    # every service this step has ever put in the building, from its plan
                    names = sorted({e["name"] for e in models[uid][2]["elements"] if e.get("planner") == GF_TAG})
                    note = " Ground floor also holds (systems build, 29 Nov 2026, proposed): %s." % ", ".join(names)
                    b["interior"] = re.sub(r" Ground floor also holds \(systems build[^)]*\): [^.]*\.", "", b.get("interior", "")) + note
                    hit = True
        if hit:
            shutil.copy2(f["path"], os.path.join(bk, "D%d-%s-before-ground-floor-%s.json" % (B.n, slug, stamp)))
            open(f["path"], "w", encoding="utf-8", newline="\n").write(dump_like(f["raw"], f["data"]))
    print("Changed the ground floors of %d buildings (backups in backups/)." % len(changed))


# ------------------------------------------------------------------ empty blocks

# Jordan, 29 Nov 2026 ("Fix these: ... Empty blocks"): fill each empty city block with the kind of place its precinct
# already has, following the block's shape. (district, precinct): (family for big blocks, family for slivers)
BLOCK_FILL = {
    ("atrium-plaza", "P1"): ("Rim Garden", "Rim Garden"),
    ("atrium-plaza", "P2"): ("Plaza Pavilion", "Plaza Pavilion"),
    ("atrium-plaza", "P3"): ("Rim Garden", "Rim Garden"),
    ("cruiser-docks", "P6"): ("Dockside Shops", "Pocket Park"),
    ("pilots-quarter", "P4"): ("Neighbourhood Park", "Neighbourhood Park"),
    ("pilots-quarter", "P6"): ("Neighbourhood Park", "Neighbourhood Park"),
    ("strike-hangars", "P1"): ("Gate Yard", "Crew Garden"),
    ("strike-hangars", "P2"): ("Blast Berm", "Blast Berm"),
    ("strike-hangars", "P3"): ("Launch Apron", "Crew Garden"),
    ("strike-hangars", "P4"): ("Launch Apron", "Crew Garden"),
    ("strike-hangars", "P7"): ("Parts Shed", "Parts Shed"),
    ("strike-hangars", "P9"): ("Parts Shed", "Parts Shed"),
}
# Deck 6 (Jordan, 29 Nov 2026: fix every empty block). The Hex's leftover blocks between the cores become blast berms.
BLOCK_FILL_D6 = {
    ("air-plant", "P1"): ("Duct House", "Duct House"),
    ("core-plaza", "P2"): ("Rim Garden", "Rim Garden"),
    ("drift-root", "P3"): ("Works Shed", "Blast Berm"),
    ("reactor-halls", "P2"): ("Blast Berm", "Blast Berm"),
    ("reactor-halls", "P4"): ("Works Shed", "Blast Berm"),
    ("reactor-halls", "P6"): ("Works Shed", "Pocket Park"),
    ("systems-yards", "P1"): ("Pocket Park", "Pocket Park"),
    ("systems-yards", "P2"): ("Works Shed", "Works Shed"),
    ("systems-yards", "P4"): ("Parts Store", "Parts Store"),
    ("waterworks", "P1"): ("Works Shed", "Works Shed"),
}
SLIVER_KM2 = 0.01


def blocks(B):
    from shapely.geometry import MultiPolygon
    sets = B.model["precinct_sets"]
    for (slug, pid), (big, small) in {5: BLOCK_FILL, 6: BLOCK_FILL_D6}.get(B.n, {}).items():
        ps = sets.get("D%d-%s" % (B.n, slug))
        lp = next(q for q in ps["precincts"] if q["id"] == pid)
        p = next(q for q in B.files[slug]["data"]["precincts"] if q["id"] == pid)
        for blk in lp.get("blocks") or []:
            if blk.get("contents"):
                continue
            pk = blk.get("part_km")
            shp = Polygon(pk[0] if isinstance(pk[0][0], list) else pk).buffer(0).intersection(B.D.outline)
            for st in lp.get("streets") or p.get("streets") or []:  # some blocks run under a street (D6-F54-M under the Keelway)
                r = st["rect_km"]
                shp = shp.difference(Polygon([(r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3])]))
            if isinstance(shp, MultiPolygon):
                shp = max(shp.geoms, key=lambda g: g.area)
            if shp.is_empty:
                continue
            fam = small if shp.area < SLIVER_KM2 else big
            # keep 33 ft (10 m) back from the streets round the block (16 ft, 5 m, on slivers)
            inner = shp.buffer(-0.005 if shp.area < SLIVER_KM2 else -0.01, join_style=2).simplify(0.001)
            if isinstance(inner, MultiPolygon):
                inner = max(inner.geoms, key=lambda g: g.area)
            if inner.is_empty or inner.area < 0.0004:
                inner = shp.buffer(-0.002, join_style=2)
            if isinstance(inner, MultiPolygon):
                inner = max(inner.geoms, key=lambda g: g.area)
            x0, y0, x1, y1 = inner.bounds
            rect = [round(x0, 4), round(x1, 4), round(y0, 4), round(y1, 4)]
            ref = next((b for q in B.files[slug]["data"]["precincts"] for b in q["buildings"] if b["name"].startswith(fam + " ")), None)
            num = B.next_number(fam)
            name = "%s %d" % (fam, num)
            purpose = (ref or {}).get("purpose", "").replace(re.sub(r" \d+$", "", ref["name"]) if ref else "", fam)
            purpose = purpose if purpose else "%s in %s." % (fam, p["name"])
            for q in B.files[slug]["data"]["precincts"]:
                if q["id"] != pid and q.get("name"):
                    purpose = purpose.replace("in the %s" % q["name"], "in the %s" % p["name"])
            b = B.add(slug, p, rect, name, ref.get("kind", "building"), ref.get("category"), purpose,
                      "%s (fills empty %s, Jordan, 29 Nov 2026)" % (ref.get("notes", fam.lower()), blk["id"]))
            b["outline_km"] = [[[round(x, 4), round(y, 4)] for x, y in list(inner.exterior.coords)[:-1]]]
            b["shape"] = "follows its block"
            b["status"] = "canon"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("step", choices=["homes", "shafts", "power", "hubs", "groundfloor", "blocks"])
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    B = Build(a.deck, a.dry)
    {"homes": homes, "shafts": shafts, "power": power, "hubs": hubs, "groundfloor": groundfloor, "blocks": blocks}[a.step](B)
    n = B.save()
    print("%d new buildings%s." % (n if not a.dry else sum(len(f["added"]) for f in B.files.values()), " (dry run)" if a.dry else ""))


if __name__ == "__main__":
    main()
