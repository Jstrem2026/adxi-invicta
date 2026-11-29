"""Write exact image prompts for the Deck 5 shared and one-off designs that still need concept art.

    python tools/concepts/design_prompts.py 5 OUT.json

Every prompt is built only from the building data (footprint, height, storeys, shape, look, purpose, floors) of one
representative building per design: for a shared design, the building whose storeys match the design's usual storeys
and whose footprint is nearest the median. Hull-door buildings (gates, berths, airlocks, locks, hangars) within 60 m of the hull are drawn open to space through large
doors or force fields; all others sit inside the enclosed deck under the daylight-panel ceiling (Jordan, 28 Nov 2026).
"""
import json
import math
import os
import re
import statistics
import sys

APP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(APP, "data")
sys.path.insert(0, APP)
from atlaslib import geometry as G  # noqa: E402
from atlaslib.loader import Loader  # noqa: E402

CODE = {"port-of-arrivals": "PA", "strike-hangars": "SH", "pilots-quarter": "PQ", "cruiser-docks": "CD",
        "flight-control": "FC", "atrium-plaza": "AP"}
HULL_M = 60
HULL_DOOR = re.compile(r"\b(Gate|Berths?|Airlocks?|Lock|Hangars?)\b")  # hull-door buildings open to space
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def ft(m):
    return "{:,}".format(int(round(m * 3.28084)))


def mt(m):
    return "{:,}".format(int(round(m)))


def word(n):
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def storeys(floors):
    """(above, below) from the floors text, or (None, None) for open ground."""
    f = (floors or "").lower()
    a = re.search(r"(\d+) above", f)
    b = re.search(r"(\d+) below", f)
    return (int(a.group(1)) if a else None, int(b.group(1)) if b else 0)


def hull_gap_m(b, outline):
    xs = [q[0] for o in b["outline_km"] for q in o] if b.get("outline_km") else b["rect_km"][:2]
    ys = [q[1] for o in b["outline_km"] for q in o] if b.get("outline_km") else b["rect_km"][2:]
    gap = 1e9
    for x in (min(xs), (min(xs) + max(xs)) / 2, max(xs)):
        hw = G.half_width_at(outline, x)
        if hw:
            gap = min(gap, (hw - max(ys)) * 1000, (min(ys) + hw) * 1000)
    return gap


def shape_text(b):
    s = (b.get("shape") or "").lower()
    w, d = b["size_m"]
    long_, short = max(w, d), min(w, d)
    r = long_ / short if short else 1
    out = "a %s ft long by %s ft wide footprint (%s x %s m), about %s to 1" % (ft(long_), ft(short), mt(long_), mt(short),
                                                                                ("%.1f" % r).rstrip("0").rstrip("."))
    if "courtyard" in s or b.get("holes_km"):
        out += ", built round an open central courtyard"
    elif s.startswith("l"):
        out += ", L-shaped"
    elif s.startswith("u"):
        out += ", U-shaped"
    elif "curve" in s or "follows" in s and len(b.get("outline_km", [[]])[0]) > 6:
        out += ", with one long curved side following its block"
    elif len(b.get("outline_km", [[]])[0]) > 6:
        out += ", a rectangle with rounded or curved corners where it follows its block"
    else:
        out += ", a plain rectangle"
    return out


def pick(group, typical):
    group = [b for b in group if b.get("concept_render")] or group  # one with a 3D massing render to match
    same = [b for b in group if (b.get("floors") or "") == typical] or group
    areas = sorted(b["size_m"][0] * b["size_m"][1] for b in same)
    med = areas[len(areas) // 2]
    return min(same, key=lambda b: abs(b["size_m"][0] * b["size_m"][1] - med))


def levels_text(b):
    """Floor-to-floor heights from the building's own room plan (data/models/<uid>.json)."""
    f = os.path.join(DATA, "models", b["uid"] + ".json")
    if not os.path.exists(f):
        return ""
    lv = [l for l in json.load(open(f, encoding="utf-8")).get("levels", []) if l.get("z_m", 0) >= 0 and l.get("height_m")]
    if not lv:
        return ""
    parts = []
    for l in lv:
        h = l["height_m"]
        txt = "%s ft (%s m)" % (("%.1f" % (h * 3.28084)).rstrip("0").rstrip("."), ("%.1f" % h).rstrip("0").rstrip("."))
        if parts and parts[-1][0] == txt:
            parts[-1][1] += 1
        else:
            parts.append([txt, 1])
    return "; floor-to-floor heights from its plan, bottom to top: " + ", ".join(
        ("%s x %d" % (t, n)) if n > 1 else t for t, n in parts)


def scale_text(b):
    S = json.load(open(os.path.join(DATA, "standards.json"), encoding="utf-8"))["building"]
    d = S["doors"]
    return ("True human scale from our building standards: an average person is 6 ft (1.83 m) tall; doors are 3 ft x 6 ft 8 in "
            "(0.91 x %.2f m), double entrance doors 6 x 8 ft; window sills 3 ft and window heads 7 ft above each floor; "
            "a 3 to 4 ft parapet round a flat roof%s. Size every door, window and floor band from these numbers." % (
                d["height_m"], levels_text(b)))


def prompt(design, b, edge):
    w, d = b["size_m"]
    h = b.get("height_m") or 0
    up, down = storeys(b.get("floors"))
    p = ["Generate one image, 16:9 landscape, photoreal architectural concept render.",
         "Subject: %s on Deck 5 (Aerion, the Hangar City) of the starship Invicta. %s" % (design, (b.get("purpose") or "").strip())]
    geo = "Exact geometry, follow it precisely: %s" % shape_text(b)
    if up:
        if h and h / up > 8:
            geo += "; one tall hall volume with exactly %s internal floor levels (%s), so from outside it reads as a single tall " \
                   "hall, not a stack of storeys" % (word(up), up)
        else:
            geo += ("; exactly one storey above the deck, a single low level" if up == 1 else
                    "; STOREY COUNT IS THE MOST IMPORTANT RULE: exactly %s storeys above the deck everywhere (ground floor + %s upper floors), "
                    "so every facade shows exactly %s rows of windows, never more or fewer, all at one roof line" % (word(up), up - 1, up))
        if h:
            geo += "; total height %s ft (%s m), so it is low and wide, far wider than it is tall" % (ft(h), mt(h)) if h * 3 < max(w, d) else \
                "; total height %s ft (%s m)" % (ft(h), mt(h))
        geo += "; flat roof"
        if down:
            geo += "; %s basement level below the deck, not visible" % word(down)
    else:
        geo += "; %s" % (b.get("floors") or "open ground").replace("(", "").replace(")", "")
        if h:
            geo += ", nothing on it taller than %s ft (%s m)" % (ft(h), mt(h))
    p.append(geo + ".")
    if b.get("look"):
        p.append("Look: %s" % b["look"].strip())
    p.append(scale_text(b))
    p.append("Camera: elevated three-quarter aerial view from about 45 degrees, the whole footprint in frame with a little "
             "street around it." + ("" if edge else " Keep a thin band of the deck's daylight-panel ceiling visible at the top of the frame."))
    if edge:
        p.append("Setting: it stands at the hull edge of the deck. The hull wall beside it opens to outer space through huge "
                 "open hull doors or a faint blue force field, showing black space and stars. Inside, a flat steel deck floor, "
                 "warm work lights. Empty berths and bays. Dry deck, no water.")
    else:
        p.append("Setting: inside a fully enclosed city deck under a flat ceiling of soft white daylight panels about "
                 "2,000 ft (600 m) overhead; no sky, no sun, no clouds, no horizon. Neighbouring low buildings and empty streets around "
                 "it. Dry deck, no water.")
    p.append("Clean steel, glass and warm light. The scene is empty: no people, no spacecraft, no vehicles, no drones, so the building itself reads clearly.")
    p.append("Canon rule: no columns, pillars or support beams anywhere between the deck floor and the ceiling (void ore needs none).")
    p.append("Do not add: people, spacecraft, ships, vehicles, drones, extra storeys, towers, domes, spires, open sky, water, boats, any text, letters, numbers, signs, logos.")
    return " ".join(p)


def main():
    deck = sys.argv[1]
    out = sys.argv[2]
    m = Loader(os.path.dirname(APP)).model()
    outline = [tuple(q) for q in next(d for d in m["decks"] if str(d["n"]) == deck)["outline_net"]]
    rules = json.load(open(os.path.join(DATA, "shared_designs.json"), encoding="utf-8"))["decks"][deck]
    names = {r["id"]: r["name"] for r in rules["designs"]}
    concepts = json.load(open(os.path.join(DATA, "concepts.json"), encoding="utf-8")).get("buildings", {})
    groups = {}
    folder = os.path.join(DATA, "decks", "D" + deck)
    for f in sorted(os.listdir(folder)):
        dist = f[:-5]
        for p in json.load(open(os.path.join(folder, f), encoding="utf-8"))["precincts"]:
            for b in p["buildings"]:
                if not b.get("size_m"):
                    continue
                b = dict(b, uid="D%s-%s-%s" % (deck, dist, b["id"]), code="%s %s" % (CODE[dist], b["id"]))
                key = b.get("shared_design") or ("one-off:" + b["uid"])
                groups.setdefault(key, []).append(b)
    items = []
    for key, g in groups.items():
        if any(concepts.get(b["uid"]) for b in g):
            continue
        typical = statistics.mode([b.get("floors") or "" for b in g])
        b = pick(g, typical)
        design = names.get(key, b["name"]) if not key.startswith("one-off:") else b["name"]
        edge = hull_gap_m(b, outline) <= HULL_M and bool(HULL_DOOR.search(design + " " + b["name"])) and "Hall" not in b["name"]
        items.append({"design": design, "key": key, "rep": b["uid"], "rep_name": b["name"], "codes": b["code"],
                      "count": len(g), "edge": edge, "size_m": b["size_m"], "height_m": b.get("height_m"),
                      "floors": b.get("floors"), "render": b.get("concept_render"), "prompt": prompt(design, b, edge)})
    items.sort(key=lambda i: (-i["count"], i["design"]))
    for n, it in enumerate(items, 1):
        it["n"] = n
    json.dump(items, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("%d designs need art; %d at the hull edge." % (len(items), sum(i["edge"] for i in items)))


if __name__ == "__main__":
    main()
