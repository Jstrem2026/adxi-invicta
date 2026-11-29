"""Write the drone fleet design doc (Game/Docs/Invicta_Drones.md and its mirror in Docs/2_Design_Docs/) from
data/drones.json as atlaslib/drones.py works it out. Run it after changing drones.json or Deck 5 buildings:

    python Invicta/tools/drones_doc.py
"""

import os
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)

from atlaslib.loader import Loader  # noqa: E402
from atlaslib.sources import find_root  # noqa: E402


def n(v):
    return "{:,}".format(v)


def doc(dr):
    L = ["# Invicta drone fleet", "",
         "Game data: `Invicta/data/drones.json`, worked out by `Invicta/atlaslib/drones.py` and shown on the site's Drones tab. "
         "This doc is written by `Invicta/tools/drones_doc.py`; change the data, then run it again.", "",
         "Status: the classes (the Design Bible's four kinds, with Emergency split out by errata D4), the 16 types with their jobs, main cities and pictures, the class totals (errata D4) and the "
         "drones stationed on each deck (deck sheets S1 to S8) are ✅ canon. The split of each class between its types, the "
         "counts per deck, the sizes and the Deck 5 home bases were approved by Jordan on 29 Nov 2026 (✅ canon).", "",
         "## 1. Classes (canon, errata D4)", "", "| Class | Job | Drones |", "|---|---|---|"]
    for c in dr["classes"]:
        L.append("| %s | %s | %s |" % (c["name"], c["job"], n(c["complement"])))
    L += ["| **All** | | **%s** |" % n(sum(c["complement"] for c in dr["classes"])), "",
          "## 2. The 16 types", "",
          "Sizes are long × wide × tall, read off the reference images (approved by Jordan, 29 Nov 2026).", "",
          "| Type | Class | Job | Main city | Moves on | Size | Ship total |", "|---|---|---|---|---|---|---|"]
    for t in dr["types"]:
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (t["name"], t["class_name"], t["job"], t["main_city"], t["moves"],
                                                          t["size_text"], n(t["complement"])))
    L += ["", "Pictures: `Invicta/data/concepts/drones/<type>.webp` (full size from Jordan, 29 Nov 2026) are the same 16 "
          "reference images as the canon Blueprints (`Docs/1_Canon_Source/Invicta/blueprints/drones/`).", "",
          "## 3. Drones on each deck", "", dr["split_rule"], "",
          "| Type | " + " | ".join("Deck %d" % d for d in range(1, 9)) + " | Ship |", "|---|" + "---|" * 9]
    for t in dr["types"]:
        L.append("| %s | %s | %s |" % (t["name"], " | ".join(n(t["by_deck"][str(d)]) if str(d) in t["by_deck"] else "" for d in range(1, 9)),
                                       n(t["complement"])))
    L.append("| **All** | %s | **%s** |" % (" | ".join("**%s**" % n(dr["per_deck"][str(d)]) for d in range(1, 9)),
                                             n(sum(t["complement"] for t in dr["types"]))))
    for deck, B in sorted(dr["bases"].items()):
        L += ["", "## 4. Deck %s home bases" % deck, "",
              "Counted at %s people (Deck %s peak: 180,000 residents and about 25,000 daily arrivals)." % (n(dr["design_population"][deck]), deck), ""]
        for t in dr["types"]:
            if t["key"] not in B:
                continue
            b = B[t["key"]]
            L += ["### %s (%s)" % (t["name"], n(b["count"])), ""]
            for g in b["groups"]:
                L.append("- %s %s: %s drones in %d building%s: %s." % ("✅" if g["status"] == "canon" else "⚠️", g["label"], n(g["count"]),
                         len(g["buildings"]), "" if len(g["buildings"]) == 1 else "s",
                         ", ".join("%s %s (%s)" % (x["uid"].split("-")[-2] + "-" + x["uid"].split("-")[-1], x["name"], n(x["count"])) for x in g["buildings"])))
            for m in dr["missing_bases"]:
                if str(m["deck"]) == deck and m["type"] == t["key"]:
                    L.append("- Not built yet: %s. Its share is held by the bases above until it is." % m["label"])
            L.append("")
        rep = dr["repair"].get(deck) or []
        if rep:
            L += ["### Repairs", ""]
            for r in rep:
                L.append("- %s%s" % (r["label"], ": " + ", ".join(x["name"] for x in r["buildings"]) if r["buildings"] else " (not built yet)"))
    L += ["", "## 5. Who commands them (canon)", "", dr["command"], ""]
    return "\n".join(L)


def main():
    root = os.path.abspath(find_root(APP) or os.path.dirname(APP))
    m = Loader(root).model()
    text = doc(m["drones"])
    for rel in ("Game/Docs/Invicta_Drones.md", "Docs/2_Design_Docs/Invicta_Drones.md"):
        p = os.path.join(root, *rel.split("/"))
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("Wrote", rel)


if __name__ == "__main__":
    main()
