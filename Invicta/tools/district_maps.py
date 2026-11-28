"""Status maps for the Discord assistants (Jordan, 28 Nov 2026: "posts a map image of a district, colored by
status (green for built, yellow for proposed, grey for open ground), along with any concept art already made").

Called by export_static.py at publish time. Writes, for every district with precinct data and every precinct in it:
    api/maps/D5F3.png, api/maps/D5F3P2.png   the map (true top view: bow right, port up)
    api/maps/index.json                      {code: {title, png, counts, concepts: [{url, title, building}]}}
"Built" here means the building's footprint is canon (Jordan approved); "proposed" covers proposed and assumption.
Open ground is precinct land with no building on it. Needs Pillow (pip install pillow); without it, no maps.
"""
import json
import os

GREEN, YELLOW, GREY = (60, 176, 67), (242, 194, 48), (128, 134, 142)
BG, LINE, TEXT = (24, 26, 31), (235, 235, 235), (240, 240, 240)
WIDTH = 1600
FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf",
         "/System/Library/Fonts/Supplemental/Arial.ttf")


def _font(size):
    from PIL import ImageFont
    for f in FONTS:
        if os.path.isfile(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size=size)


def _color(b):
    s = b.get("status")
    return GREEN if s == "canon" else YELLOW if s in ("proposed", "assumption") else GREY


def _rings(b):
    """Outer rings and holes of a building footprint, in ship km."""
    if b.get("outline_km"):
        return b["outline_km"], b.get("holes_km") or []
    r = b.get("rect_km")
    if not r:
        return [], []
    return [[[r[0], r[2]], [r[1], r[2]], [r[1], r[3]], [r[0], r[3]]]], b.get("holes_km") or []


def _render(path, title, precincts, label_buildings):
    from PIL import Image, ImageDraw
    pts = [q for p in precincts for q in (p.get("shape_km") or [])]
    if not pts:
        return None
    x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts)
    y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    pad, top, foot = 30, 70, 70
    s = (WIDTH - 2 * pad) / max(x1 - x0, 1e-6)
    h = int((y1 - y0) * s) + top + foot + pad
    if h > 2400:  # very tall: fit the height instead
        s = (2400 - top - foot - pad) / max(y1 - y0, 1e-6)
        h = 2400
    w = int((x1 - x0) * s) + 2 * pad
    # Bow right, port up: x runs from the prow (0) toward the stern, so it is mirrored; port (negative y) is up.
    P = lambda q: (pad + (x1 - q[0]) * s, top + (q[1] - y0) * s)
    img = Image.new("RGB", (max(w, 900), h), BG)
    d = ImageDraw.Draw(img)
    counts = {"built": 0, "proposed": 0}
    for p in precincts:
        shape = [P(q) for q in p.get("shape_km") or []]
        if len(shape) >= 3:
            d.polygon(shape, fill=GREY)
        for cx, cy, r in p.get("exclude_circles_km", []):  # the canon plaza circle is not this precinct's land
            a, b = P((cx + r, cy - r)), P((cx - r, cy + r))
            d.ellipse([a[0], a[1], b[0], b[1]], fill=BG)
    for p in precincts:
        for b in p.get("buildings", []):
            outer, holes = _rings(b)
            col = _color(b)
            if col == GREEN:
                counts["built"] += 1
            elif col == YELLOW:
                counts["proposed"] += 1
            for ring in outer:
                if len(ring) >= 3:
                    d.polygon([P(q) for q in ring], fill=col, outline=BG)
            for ring in holes:
                if len(ring) >= 3:
                    d.polygon([P(q) for q in ring], fill=GREY)
    small = _font(13)
    for p in precincts:
        shape = [P(q) for q in p.get("shape_km") or []]
        if len(shape) >= 3:
            d.line(shape + [shape[0]], fill=LINE, width=2)
        if label_buildings:
            for b in p.get("buildings", []):
                r = b.get("rect_km")
                if r and (r[1] - r[0]) * s > 40 and (r[3] - r[2]) * s > 14:
                    c = P(((r[0] + r[1]) / 2, (r[2] + r[3]) / 2))
                    d.text(c, b.get("id", ""), fill=(20, 20, 20), font=small, anchor="mm")
    big = _font(22)
    for p in precincts:
        bx = p.get("bbox_km")
        if bx and not label_buildings:
            c = P(((bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2))
            d.text(c, "%s %s" % (p.get("id"), p.get("name", "")), fill=TEXT, font=big, anchor="mm", stroke_width=3, stroke_fill=BG)
    d.text((pad, 22), title, fill=TEXT, font=_font(28))
    y = h - foot + 22
    x = pad
    legend = [(GREEN, "Built (canon) %d" % counts["built"]), (YELLOW, "Proposed %d" % counts["proposed"]), (GREY, "Open ground")]
    for col, label in legend:
        d.rectangle([x, y, x + 26, y + 26], fill=col)
        d.text((x + 36, y + 13), label, fill=TEXT, font=_font(20), anchor="lm")
        x += 60 + d.textlength(label, font=_font(20))
    d.text((img.width - pad, y + 13), "Bow right, port up", fill=(170, 170, 170), font=_font(16), anchor="rm")
    img.save(path, optimize=True)
    return counts


def write_maps(data, out, published):
    """Writes the maps and api/maps/index.json. Returns how many maps were made."""
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow is not installed, so no district maps (pip install pillow).")
        return 0
    folder = os.path.join(out, "api", "maps")
    os.makedirs(folder, exist_ok=True)
    concepts = (data.get("concepts") or {}).get("buildings") or {}
    fnum = {}
    for d in data["model"]["decks"]:
        for i, x in enumerate(d["districts"], 1):
            fnum[x["id"]] = (d["n"], i, d["name"])
    index = {}

    def art(precincts):
        found = []
        for p in precincts:
            for b in p.get("buildings", []):
                for c in concepts.get(b.get("uid"), []):
                    if c.get("file") in published:
                        found.append({"url": "file/" + c["file"], "title": c.get("title") or "", "building": "%s %s" % (b.get("id"), b.get("name", ""))})
        return found

    for did, ps in sorted(data["model"]["precinct_sets"].items()):
        if did not in fnum:
            continue
        n, f, city = fnum[did]
        code = "D%sF%d" % (n, f)
        precincts = ps.get("precincts", [])
        title = "Deck %s %s · %s" % (n, city, ps.get("district"))
        counts = _render(os.path.join(folder, code + ".png"), title, precincts, False)
        if counts is not None:
            index[code] = {"title": title, "png": "api/maps/%s.png" % code, "counts": counts, "concepts": art(precincts)}
        for p in precincts:
            pc = "%sP%s" % (code, str(p.get("id", "")).lstrip("P"))
            t = "%s · %s %s" % (title, p.get("id"), p.get("name", ""))
            counts = _render(os.path.join(folder, pc + ".png"), t, [p], True)
            if counts is not None:
                index[pc] = {"title": t, "png": "api/maps/%s.png" % pc, "counts": counts, "concepts": art([p])}
    with open(os.path.join(folder, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, separators=(",", ":"))
    return len(index)
