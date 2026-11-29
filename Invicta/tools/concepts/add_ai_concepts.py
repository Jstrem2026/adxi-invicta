"""Add AI concept images (made in Gemini from the Deck 5 concept image list) to the buildings they cover.

    python tools/concepts/add_ai_concepts.py MANIFEST.json

MANIFEST is a list of {"n": image number, "name": design name, "codes": "PA P1-02, SH P3-04", "src": path to PNG/JPG, "by": who made it (optional),
"prompt": the prompt used}. Each image is shrunk to 1280 x 720 WebP (800 x 450 for smaller screen grabs; quality 72, about 40-160 KB) and written to
Invicta/data/concepts/D5/<n>-<slug>.webp. Every building the image covers gets an entry in data/concepts.json
(keyed by building uid, so the site, the map codes and the Discord assistants all find it). Re-running replaces
an image's own entries and never touches concept art added by people.
"""
import json
import os
import re
import sys

from PIL import Image

APP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(APP, "data")
DISTRICTS = {"PA": "port-of-arrivals", "SH": "strike-hangars", "PQ": "pilots-quarter",
             "CD": "cruiser-docks", "FC": "flight-control", "AP": "atrium-plaza"}
BY = "Gemini (AI), from the building data"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def uids(codes):
    out = []
    for code in re.split(r"[,;]\s*", codes.strip()):
        m = re.match(r"^([A-Z]{2}) (P\d+-\d+[a-z]?)$", code.strip())
        if m and m.group(1) in DISTRICTS:
            out.append("D5-%s-%s" % (DISTRICTS[m.group(1)], m.group(2)))
    return out


def known_uids():
    have = set()
    for f in os.listdir(os.path.join(DATA, "decks", "D5")):
        d = json.load(open(os.path.join(DATA, "decks", "D5", f), encoding="utf-8"))
        for p in d["precincts"]:
            for b in p["buildings"]:
                have.add("D5-%s-%s" % (f[:-5], b["id"]))
    return have


def main():
    items = json.load(open(sys.argv[1], encoding="utf-8"))
    path = os.path.join(DATA, "concepts.json")
    concepts = json.load(open(path, encoding="utf-8"))
    blds = concepts.setdefault("buildings", {})
    have = known_uids()
    out_dir = os.path.join(DATA, "concepts", "D5")
    os.makedirs(out_dir, exist_ok=True)
    added = missing = 0
    for it in items:
        name = "%03d-%s.webp" % (it["n"], slug(it["name"]))
        rel = "Invicta/data/concepts/D5/" + name
        im = Image.open(it["src"]).convert("RGB")
        W, H = (1280, 720) if im.width >= 1280 else (800, 450)  # never upscale small screen grabs
        k = max(W / im.width, H / im.height)  # cover W x H, crop the overflow evenly
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        l, t = (im.width - W) // 2, (im.height - H) // 2
        im.crop((l, t, l + W, t + H)).save(os.path.join(out_dir, name), "WEBP", quality=72, method=6)
        for uid in uids(it["codes"]):
            if uid not in have:
                missing += 1
                print("  not on the map (skipped):", uid)
                continue
            lst = [c for c in blds.get(uid, []) if c.get("file") != rel]
            lst.insert(0, {"file": rel, "title": "%s concept" % it["name"], "by": it.get("by", BY), "added": it.get("added", ""),
                           "status": "concept", "image_no": it["n"], "ai": True})
            blds[uid] = lst
            added += 1
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(concepts, indent=2, ensure_ascii=False) + "\n")
    print("%d images, %d building links added, %d codes not found" % (len(items), added, missing))


if __name__ == "__main__":
    main()
