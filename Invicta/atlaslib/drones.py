"""The drone fleet (Jordan, 29 Nov 2026: "add them to the ship's data, with each one's job and where it's based").

data/drones.json holds the canon types, classes and stations plus the assumptions that make the fleet countable.
build(model) works out, every time the app loads:

  per type   its ship total and its count on each deck it is stationed on (shared by design population)
  per deck   the home bases on decks that have them: each base group's buildings and how many drones each holds

It never changes any file. The scanner checks the result (atlaslib/scanner.py, drone_checks).
"""

import json
import os
import re

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(APP_DIR, "data")
REL = "Invicta/data/drones.json"
IMG = "Invicta/data/concepts/drones/"
FT = 3.28084


def load():
    with open(os.path.join(DATA_DIR, "drones.json"), encoding="utf-8") as f:
        return json.load(f)


def split(total, weights):
    """Whole numbers that add up to total, in proportion to weights (largest remainder)."""
    s = float(sum(weights))
    if total <= 0 or s <= 0:
        return [0 for _ in weights]
    raw = [total * w / s for w in weights]
    out = [int(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: (out[i] - raw[i], i))[:total - sum(out)]:
        out[i] += 1
    return out


def size_text(m):
    l, w, h = m
    return "%s × %s × %s ft (%s × %s × %s m)" % (_n(l * FT), _n(w * FT), _n(h * FT), _g(l), _g(w), _g(h))


def _n(v):
    return "{:,}".format(int(round(v)))


def _g(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def _buildings(model, deck):
    out = []
    for did, ps in (model.get("precinct_sets") or {}).items():
        if ps.get("deck") != deck:
            continue
        district = did.split("-", 1)[1] if "-" in did else did
        for p in ps.get("precincts", []):
            for b in p.get("buildings", []):
                out.append((district, b))
    return out


def _match(rule, items):
    rx = re.compile(rule["name"]) if rule.get("name") else None
    cats = set(rule.get("category") or [])
    hits = []
    for district, b in items:
        if rule.get("district") and district != rule["district"]:
            continue
        if cats and b.get("category") not in cats:
            continue
        if rx and not rx.search(b.get("name", "")):
            continue
        hits.append(b)
    return sorted(hits, key=lambda b: b.get("uid", ""))


def build(model):
    D = load()
    pop = {int(k): v for k, v in D["design_population"].items() if not k.startswith("_")}
    classes = {c["key"]: c for c in D["classes"]}
    types, per_deck = [], {n: 0 for n in range(1, 9)}
    for t in D["types"]:
        decks = t["decks"]
        counts = split(t["complement"], [pop.get(n, 0) for n in decks])
        by_deck = {str(n): c for n, c in zip(decks, counts)}
        for n, c in zip(decks, counts):
            per_deck[n] += c
        types.append(dict(t, by_deck=by_deck, size_text=size_text(t["size_m"]),
                          image=IMG + t["key"] + ".webp", thumb=IMG + t["key"] + "-thumb.webp",
                          canon_image="Docs/1_Canon_Source/Invicta/blueprints/drones/%s.jpg" % t["key"],
                          class_name=classes.get(t["class"], {}).get("name", t["class"])))
    bases, missing, building_index = {}, [], {}
    for deck_s, rules in (D.get("bases") or {}).items():
        if deck_s.startswith("_"):
            continue
        deck = int(deck_s)
        items = _buildings(model, deck)
        deck_out = {}
        for t in types:
            groups = rules.get(t["key"])
            total = t["by_deck"].get(deck_s, 0)
            if not groups:
                continue
            found = [(g, _match(g, items)) for g in groups]
            for g, hits in found:
                if not hits:
                    missing.append({"deck": deck, "type": t["key"], "type_name": t["name"], "label": g["label"]})
            live = [(g, hits) for g, hits in found if hits]
            shares = split(total, [int(round(g["share"] * 1000)) for g, _ in live]) if live else []
            out = []
            for (g, hits), n in zip(live, shares):
                each = split(n, [1] * len(hits))
                rows = [{"uid": b["uid"], "name": b["name"], "count": c} for b, c in zip(hits, each)]
                for r in rows:
                    building_index.setdefault(r["uid"], []).append({"type": t["key"], "name": t["name"], "count": r["count"],
                                                                   "group": g["label"]})
                out.append({"label": g["label"], "status": g.get("status", "assumption"), "share": g["share"],
                            "count": n, "buildings": rows})
            deck_out[t["key"]] = {"count": total, "groups": out}
        bases[deck_s] = deck_out
    repair = {}
    for deck_s, rules in (D.get("repair") or {}).items():
        items = _buildings(model, int(deck_s))
        repair[deck_s] = [{"label": r["label"], "buildings": [{"uid": b["uid"], "name": b["name"]} for b in _match(r, items)]}
                          for r in rules]
    class_totals = {}
    for t in types:
        class_totals[t["class"]] = class_totals.get(t["class"], 0) + t["complement"]
    return {
        "file": REL, "note": D.get("note", ""), "command": D.get("command", ""), "split_rule": D.get("split_rule", ""),
        "size_rule": D.get("size_rule", ""), "counts_status": D.get("counts_status", "assumption"), "approved": D.get("approved", ""), "classes": D["classes"], "class_totals": class_totals,
        "design_population": {str(k): v for k, v in pop.items()}, "types": types,
        "per_deck": {str(k): v for k, v in per_deck.items()}, "bases": bases, "repair": repair,
        "missing_bases": missing, "by_building": building_index,
    }
