"""Shared designs: many buildings, one design (Jordan, 29 Nov 2026: "More buildings should share the same design").

    python tools/shared_designs.py 5            show how Deck 5's buildings group into shared designs
    python tools/shared_designs.py 5 --write    tag every building with its shared design and write the list doc

A shared design is one standard building type, such as the standard fire station, works shed or garden. Every building
that uses it gets the same look and one concept image. Each building keeps its own footprint (it follows its block),
storeys and room plan. The rules are in data/shared_designs.json. The first rule that matches a building's name wins.
A building that no rule matches is its own one-off design. Writing adds the field "shared_design" (the design id) to
each matched building and nothing else. Running it again gives the same result, and removing the field undoes it.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)
RULES = os.path.join(APP, "data", "shared_designs.json")


def load_rules(n):
    cat = json.load(open(RULES, encoding="utf-8"))
    return [(d, [re.compile(m) for m in d["match"]]) for d in cat["decks"][str(n)]["designs"]]


def family(name):
    return re.sub(r"\s+([0-9]+|[A-Z])$", "", name).strip()


def classify(rules, b):
    for d, pats in rules:
        if d.get("kinds") and b.get("kind") not in d["kinds"]:
            continue
        if any(p.search(b["name"]) for p in pats):
            return None if d.get("one_off") else d
    return None


def run(n, write):
    rules = load_rules(n)
    concepts = json.load(open(os.path.join(APP, "data", "concepts.json"), encoding="utf-8")).get("buildings", {})
    rules = [(d, p) for d, p in rules]
    groups = collections.OrderedDict((d["id"], []) for d, _ in rules if not d.get("one_off"))
    one_off = collections.OrderedDict()
    files = []
    for f in sorted(glob.glob(os.path.join(APP, "data", "decks", "D%d" % n, "*.json"))):
        raw = open(f, encoding="utf-8").read()
        data = json.loads(raw)
        slug = os.path.basename(f)[:-5]
        changed = False
        for p in data["precincts"]:
            for b in p["buildings"]:
                uid = "D%d-%s-%s" % (n, slug, b["id"])
                d = classify(rules, b)
                row = (uid, data["district"], p["id"], b, bool(concepts.get(uid)))
                if d:
                    groups[d["id"]].append(row)
                    if b.get("shared_design") != d["id"]:
                        b["shared_design"] = d["id"]
                        changed = True
                else:
                    one_off.setdefault((data["district"], family(b["name"])), []).append(row)
                    if "shared_design" in b:
                        del b["shared_design"]
                        changed = True
        if changed:
            files.append((f, data))
    if write:
        for f, data in files:
            open(f, "w", encoding="utf-8", newline="\n").write(json.dumps(data, ensure_ascii=False) + "\n")
    return rules, groups, one_off, len(files)


def n0(v):
    return "{:,}".format(v)


def report(n, rules, groups, one_off):
    cat = json.load(open(RULES, encoding="utf-8"))
    deck = cat["decks"][str(n)]
    total = sum(len(v) for v in groups.values()) + sum(len(v) for v in one_off.values())
    used = [(d, groups[d["id"]]) for d, _ in rules if not d.get("one_off") and groups[d["id"]]]
    shared_n = sum(len(v) for _, v in used)
    need_shared = sum(1 for _, v in used if not any(r[4] for r in v))
    need_one = sum(1 for v in one_off.values() if not any(r[4] for r in v))
    o = ["# Deck %d %s: shared designs" % (n, deck["city"]), "",
         "Made by `Invicta/tools/shared_designs.py` from the rules in `Invicta/data/shared_designs.json`. Jordan, 29 Nov 2026: "
         "\"More buildings should share the same design.\" A shared design is one standard building type (look, structure and "
         "one concept image) used by many buildings. Each building keeps its own footprint, which follows its block, and its own "
         "storeys and room plan. Shared designs are canon, as all of Deck %d is (Jordan, 29 Nov 2026)." % n, "",
         "## Summary", "",
         "| | Count |", "|---|---|",
         "| Buildings and places on the deck | %s |" % n0(total),
         "| Using a shared design | %s, in %d shared designs |" % (n0(shared_n), len(used)),
         "| One-off designs (landmarks and special buildings) | %s |" % n0(len(one_off)),
         "| **Designs in all** | **%s** |" % n0(len(used) + len(one_off)),
         "| Designs that still need a concept image | %s (%d shared, %d one-off) |" % (n0(need_shared + need_one), need_shared, need_one), "",
         "A design \"has art\" when any building that uses it has a concept image. The site then shows that image on every "
         "building with the same design.", "",
         "## Shared designs", "",
         "| Design | Buildings | Has art | What it is | Buildings that use it |", "|---|---|---|---|---|"]
    for d, rows in used:
        by = collections.OrderedDict()
        for r in rows:
            by.setdefault(r[1], []).append(r[3]["id"])
        codes = "; ".join("%s %s" % (k, ", ".join(v)) for k, v in by.items())
        o.append("| %s | %d | %s | %s | %s |" % (d["name"], len(rows), "✅" if any(r[4] for r in rows) else "needs art", d["about"], codes))
    o += ["", "## One-off designs", "",
          "Landmarks and special buildings keep a design of their own. Repeats with the same name and a number (for example "
          "Gate 1 and Gate 2) still count once.", "",
          "| District | Design | Buildings | Has art |", "|---|---|---|---|"]
    for (dist, name), rows in sorted(one_off.items()):
        o.append("| %s | %s | %s | %s |" % (dist, name, ", ".join(r[3]["id"] for r in rows), "✅" if any(r[4] for r in rows) else "needs art"))
    return "\n".join(o) + "\n", total, len(used), shared_n, len(one_off), need_shared + need_one


def main():
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    rules, groups, one_off, nfiles = run(a.deck, a.write)
    text, total, nd, shared_n, n1, need = report(a.deck, rules, groups, one_off)
    print("Deck %d: %d buildings; %d use %d shared designs; %d one-off designs; %d designs in all; %d still need art."
          % (a.deck, total, shared_n, nd, n1, nd + n1, need))
    if a.write:
        city = json.load(open(RULES, encoding="utf-8"))["decks"][str(a.deck)]["city"]
        name = "%s_Shared_Designs.md" % city
        for d in (os.path.join(ROOT, "Game", "Docs"), os.path.join(ROOT, "Docs", "2_Design_Docs")):
            open(os.path.join(d, name), "w", encoding="utf-8", newline="\n").write(text)
        print("Tagged buildings in %d files; wrote Game/Docs/%s (and its mirror)." % (nfiles, name))


if __name__ == "__main__":
    main()
