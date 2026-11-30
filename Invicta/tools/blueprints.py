"""Precinct and district blueprints, drawn from the design data (Jordan, 30 Nov 2026: "complete deck 5 with full
documentation, blueprints, blueprint images").

    python tools/blueprints.py 5                 list what would be drawn
    python tools/blueprints.py 5 --write         draw SVG + PNG blueprints and link them from the data and the docs

One true-scale blueprint per precinct and one overview per district, in the style of the Port of Arrivals blueprints:
true top view, bow right, port up, 500 m frame lines (F..) and lanes (A..Y), streets, city blocks, every building
outline (courtyards, L and U shapes) with its code, and a schedule of buildings (storeys, height, footprint) in US
units with metric alongside. Everything is drawn from `data/decks/D<n>/*.json` through the app loader, so nothing is
invented; re-run after any layout change and the drawings follow.

Additive only: districts that already link hand-made blueprints (the Port of Arrivals) are left alone. Writing adds
`blueprint` / `blueprint_svg` to each precinct and `overview_blueprint` to the district file, and one image line under
each precinct heading of the district's design doc (and its mirror in Docs/2_Design_Docs/). Running it again
redraws the images and changes nothing else. PNGs are rendered with the pre-installed Playwright Chromium.
"""
import argparse
import html
import json
import os
import re
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)
sys.path.insert(0, APP)

from atlaslib.loader import Loader  # noqa: E402
from atlaslib import geometry as G  # noqa: E402
from atlaslib.categories import CATEGORIES, categorize  # noqa: E402

ART = "Game/Docs/art/blueprints"
BG, GRID, LINE, DIM, TXT, ACC = "#0b2a4a", "#123a63", "#e9f3ff", "#1d4f86", "#7fb0de", "#ffd36b"
CAT = {c[0]: c for c in CATEGORIES}
FT = G.M_TO_FT


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")


def esc(s):
    return html.escape(str(s), quote=True)


def ft_m(m):
    return "%s ft (%s m)" % ("{:,.0f}".format(m * FT), "{:,.0f}".format(m) if m >= 10 else "{:,.1f}".format(m))


def storeys(b):
    f = str(b.get("floors") or "")
    up = re.search(r"(\d+)\s+above", f)
    dn = re.search(r"(\d+)\s+below", f)
    if not up and not dn:
        return "—"
    s = "%s" % (up.group(1) if up else "0")
    return s + (" + %s below" % dn.group(1) if dn else "")


def polys(geom):
    if geom is None or geom.is_empty:
        return []
    return list(geom.geoms) if hasattr(geom, "geoms") else [geom]


class Sheet:
    """A blueprint sheet: plan area on the left, schedule on the right, title block along the bottom."""

    def __init__(self, bbox, plan_w=2600, margin=120):
        x0, x1, y0, y1 = bbox
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.k = plan_w / (x1 - x0)                       # px per km
        self.plan_w, self.plan_h = plan_w, (y1 - y0) * self.k
        self.m = margin
        self.out = []

    # bow right, port up: x from the prow grows toward the stern, so the bow (small x) is on the right
    def X(self, x):
        return self.m + (self.x1 - x) * self.k

    def Y(self, y):
        return self.m + (y - self.y0) * self.k

    def path(self, poly):
        d = []
        for ring in [poly.exterior] + list(poly.interiors):
            pts = list(ring.coords)
            d.append("M" + " L".join("%.1f %.1f" % (self.X(x), self.Y(y)) for x, y in pts) + " Z")
        return " ".join(d)

    def add(self, s):
        self.out.append(s)

    def text(self, x, y, s, size=18, fill=TXT, anchor="start", weight="normal", extra=""):
        self.add('<text x="%.1f" y="%.1f" fill="%s" font-size="%s" text-anchor="%s" font-weight="%s" %s>%s</text>'
                 % (x, y, fill, size, anchor, weight, extra, esc(s)))

    def grid(self, shape_bbox):
        x0, x1, y0, y1 = self.x0, self.x1, self.y0, self.y1
        f0, f1 = int(x0 / 0.5), int(x1 / 0.5) + 1
        for f in range(f0, f1 + 1):
            x = f * 0.5
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                X = self.X(x)
                self.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2" stroke-dasharray="6 6"/>'
                         % (X, self.Y(y0), X, self.Y(y1), DIM))
                self.text(X, self.m - 14, "F%d" % f, 20, anchor="middle")
                self.text(X, self.Y(y1) + 30, "F%d" % f, 20, anchor="middle")
        for i, lane in enumerate(G.LANES):
            lo, hi = (i - 12) * 0.5 - 0.25, (i - 12) * 0.5 + 0.25
            for edge in (lo, hi):
                if y0 + 1e-9 < edge < y1 - 1e-9:
                    Y = self.Y(edge)
                    self.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" stroke-dasharray="2 8"/>'
                             % (self.X(x1), Y, self.X(x0), Y, DIM))
            c = (lo + hi) / 2
            if y0 <= c <= y1:
                self.text(self.m - 16, self.Y(c) + 7, lane, 20, anchor="end")
                self.text(self.X(x0) + 16, self.Y(c) + 7, lane, 20)

    def scale_bar(self, x, y):
        # pick a round length in feet near a sixth of the plan width, and show metres under it
        target_m = (self.x1 - self.x0) * 1000 / 6
        steps = [100, 250, 500, 1000, 1500, 2000, 2500, 5000, 10000, 20000]
        ft = min(steps, key=lambda s: abs(s / FT - target_m))
        w = ft / FT / 1000 * self.k
        for i in range(4):
            self.add('<rect x="%.1f" y="%.1f" width="%.1f" height="12" fill="%s" stroke="%s"/>'
                     % (x + i * w / 4, y, w / 4, LINE if i % 2 == 0 else BG, LINE))
        self.text(x, y - 10, "0", 16)
        self.text(x + w, y - 10, "{:,} ft".format(ft), 16, anchor="middle")
        self.text(x + w, y + 34, "%s m" % "{:,.0f}".format(ft / FT), 16, anchor="middle")
        return w

    def compass(self, x, y):
        self.add('<path d="M%.1f %.1f l40 0 l-12 -10 M%.1f %.1f l-12 10" stroke="%s" stroke-width="3" fill="none"/>'
                 % (x, y, x + 40, y, LINE))
        self.text(x + 50, y + 7, "BOW", 18, LINE, weight="bold")
        self.add('<path d="M%.1f %.1f l0 -40 l-10 12 M%.1f %.1f l10 12" stroke="%s" stroke-width="3" fill="none"/>'
                 % (x + 130, y + 14, x + 130, y - 26, LINE))
        self.text(x + 142, y - 14, "PORT", 18, LINE, weight="bold")


def draw_buildings(sh, buildings, labels=True, min_label_px=26):
    for b in buildings:
        try:
            g = G.building_shape(b)
        except Exception:
            continue
        cat = CAT.get(b.get("category") or categorize(b), CAT["industry"])
        road = b.get("kind") == "transport"
        for p in polys(g):
            sh.add('<path d="%s" fill="%s" fill-opacity="%s" fill-rule="evenodd" stroke="%s" stroke-width="%s"/>'
                   % (sh.path(p), cat[2], ".38" if not road else ".5", LINE if not road else "#9aa3ad",
                      "2" if not road else "1"))
        if labels and not g.is_empty:
            pt = g.representative_point()
            x0, y0, x1, y1 = g.bounds
            wpx = (x1 - x0) * sh.k
            hpx = (y1 - y0) * sh.k
            if min(wpx, hpx) >= min_label_px:
                size = max(11, min(22, int(min(wpx / 5.5, hpx / 1.6))))
                sh.text(sh.X(pt.x), sh.Y(pt.y) + size / 3, b["id"].split("-", 1)[-1] if "-" in b["id"] else b["id"],
                        size, LINE, "middle", "bold")


def draw_streets(sh, streets, labels=True):
    for st in streets:
        r = st.get("rect_km")
        if not r:
            continue
        x0, x1, y0, y1 = r
        sh.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#4a4f57" fill-opacity=".85" stroke="#9aa3ad" stroke-width="1"/>'
               % (sh.X(x1), sh.Y(y0), (x1 - x0) * sh.k, (y1 - y0) * sh.k))
        if labels:
            wpx, hpx = (x1 - x0) * sh.k, (y1 - y0) * sh.k
            cx, cy = sh.X((x0 + x1) / 2), sh.Y((y0 + y1) / 2)
            if wpx >= hpx and wpx > 160:
                sh.text(cx, cy - max(8, hpx / 2) - 6, st["name"], 15, "#cfd8e2", "middle", extra='font-style="italic"')
            elif hpx > 160:
                sh.text(cx, cy, st["name"], 15, "#cfd8e2", "middle",
                        extra='font-style="italic" transform="rotate(-90 %.1f %.1f) translate(0 %.1f)"' % (cx, cy, -max(8, wpx / 2) - 6))


def frame(sh, w, h, title, subtitle, rows, notes):
    """Wrap the drawing: border, title block, legend."""
    head = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'font-family="DejaVu Sans Mono, Consolas, monospace">' % (w, h, w, h),
            '<rect width="%d" height="%d" fill="%s"/>' % (w, h, BG),
            '<defs><pattern id="g" width="13" height="13" patternUnits="userSpaceOnUse"><path d="M13 0H0V13" fill="none" '
            'stroke="%s" stroke-width=".5"/></pattern></defs>' % GRID,
            '<rect x="20" y="20" width="%d" height="%d" fill="none" stroke="%s" stroke-width="3"/>' % (w - 40, h - 40, LINE),
            '<rect x="30" y="30" width="%d" height="%d" fill="none" stroke="%s" stroke-width="1"/>' % (w - 60, h - 60, LINE)]
    return head, (title, subtitle, rows, notes)


def schedule(sh, x, y, w, buildings, max_rows):
    """Table of buildings to the right of the plan."""
    sh.text(x, y, "BUILDING SCHEDULE", 22, LINE, weight="bold")
    y += 14
    sh.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>' % (x, y, x + w, y, LINE))
    y += 26
    cols = [(0, "CODE"), (95, "NAME"), (w - 300, "STOREYS"), (w - 190, "HEIGHT"), (w - 8, "")]
    for cx, t in cols[:-1]:
        sh.text(x + cx, y, t, 14, TXT, weight="bold")
    y += 8
    rows = [b for b in buildings if b.get("kind") != "transport"]
    shown = rows[:max_rows]
    lh = 21
    for b in shown:
        y += lh
        cat = CAT.get(b.get("category") or categorize(b), CAT["industry"])
        sh.add('<rect x="%.1f" y="%.1f" width="10" height="10" fill="%s" stroke="%s"/>' % (x - 16, y - 10, cat[2], LINE))
        code = b["id"]
        name = b["name"] if len(b["name"]) <= 34 else b["name"][:33] + "…"
        h = b.get("height_m")
        sh.text(x, y, code, 14, LINE)
        sh.text(x + 95, y, name, 14, LINE)
        sh.text(x + w - 300, y, storeys(b), 14, LINE)
        sh.text(x + w - 190, y, ("%s ft (%s m)" % ("{:,.0f}".format(float(h) * FT), "{:g}".format(float(h)))) if h else "—", 14, LINE)
    if len(rows) > len(shown):
        y += lh
        sh.text(x, y, "… and %d more; full list in the design doc." % (len(rows) - len(shown)), 14, TXT)
    return y


def legend(sh, x, y, used):
    sh.text(x, y, "COLOURS", 18, LINE, weight="bold")
    y += 10
    for i, c in enumerate([c for c in CATEGORIES if c[0] in used]):
        yy = y + 14 + (i // 2) * 26
        xx = x + (i % 2) * 300
        sh.add('<rect x="%.1f" y="%.1f" width="18" height="14" fill="%s" fill-opacity=".6" stroke="%s"/>' % (xx, yy, c[2], LINE))
        sh.text(xx + 26, yy + 12, c[1], 14, LINE)
    return y + 14 + ((len(used) + 1) // 2) * 26


def title_block(sh, x, y, w, lines, status):
    h = 26 * len(lines) + 40
    sh.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#05111f" stroke="%s" stroke-width="2"/>' % (x, y, w, h, LINE))
    yy = y + 36
    for i, (t, size) in enumerate(lines):
        sh.text(x + 18, yy, t, size, LINE if i == 0 else TXT, weight="bold" if i == 0 else "normal")
        yy += 26 if i else 34
    sh.text(x + w - 18, y + 36, status.upper(), 20, ACC, "end", "bold")
    return h


def precinct_sheet(deck, dist, ps, p, date):
    shape = G.shape([p["shape_km"]]) if p.get("shape_km") else G.shape([p["polygon_km"]])
    bx = list(p.get("bbox_km") or p["bounds_km"])
    pad = 0.06 * max(bx[1] - bx[0], bx[3] - bx[2])
    bbox = (bx[0] - pad, bx[1] + pad, bx[2] - pad, bx[3] + pad)
    sh = Sheet(bbox, plan_w=2500 if (bx[1] - bx[0]) >= (bx[3] - bx[2]) else 1900)
    sched_w = 1120
    W = int(sh.m * 2 + sh.plan_w + 60 + sched_w)
    nb = len([b for b in p["buildings"] if b.get("kind") != "transport"])
    H = int(max(sh.m + sh.plan_h + 360, sh.m + 120 + 21 * min(nb, 80) + 420))
    sh.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#g)"/>' % (sh.m, sh.m, sh.plan_w, sh.plan_h))
    sh.grid(bx)
    for poly in polys(shape):
        sh.add('<path d="%s" fill="#0f355c" stroke="%s" stroke-width="4"/>' % (sh.path(poly), LINE))
    for blk in p.get("blocks", []):
        part = blk.get("part_km")
        if part and len(part) >= 3:
            for poly in polys(G.shape([part])):
                sh.add('<path d="%s" fill="none" stroke="#3f7fc0" stroke-width="1.4" stroke-dasharray="10 5"/>' % sh.path(poly))
    draw_streets(sh, p.get("streets", []))
    draw_buildings(sh, p["buildings"])
    for blk in p.get("blocks", []):
        part = blk.get("part_km")
        if part and len(part) >= 3:
            c = G.shape([part]).representative_point()
            sh.text(sh.X(c.x), sh.Y(c.y) + 40, "%s · %s" % (blk["name"], blk["id"]), 12, "#6fa3d8", "middle")
    # right column
    rx = sh.m + sh.plan_w + 80
    yy = schedule(sh, rx, sh.m + 10, sched_w - 40, p["buildings"], 80)
    used = {b.get("category") or categorize(b) for b in p["buildings"]}
    yy = legend(sh, rx, yy + 50, used)
    # bottom: scale, compass, title block
    by = sh.m + sh.plan_h + 70
    sh.scale_bar(sh.m, by + 20)
    sh.compass(sh.m + 560, by + 26)
    x0, x1, y0, y1 = bx
    area = float(p.get("area_calc") or p.get("area_km2_stated") or 0)
    lines = [("DECK %s · %s · %s · %s %s" % (deck["n"], deck["name"].upper(), dist.upper(), p["id"], p["name"].upper()), 26),
             ("Frames %s, lanes %s · %s × %s · %s sq mi (%s km²)" % (
                 p.get("frames", ""), p.get("lanes", ""), ft_m((x1 - x0) * 1000), ft_m((y1 - y0) * 1000),
                 "{:.2f}".format(area * G.KM2_TO_SQMI), "{:.2f}".format(area)), 18),
             (p.get("role", "") if len(p.get("role", "")) <= 95 else p["role"][:94] + "…", 18),
             ("%d buildings and places · %d streets · %d blocks" % (nb, len(p.get("streets", [])), len(p.get("blocks", []))), 18),
             ("True top view, bow right, port up. Drawn %s from %s." % (date, ps["file"]), 16)]
    title_block(sh, rx - 40, max(yy + 30, H - 40 - (26 * len(lines) + 40) - 30), sched_w, lines, p.get("status", "proposed"))
    head, _ = frame(sh, W, H, None, None, None, None)
    return "\n".join(head + sh.out + ["</svg>"]) + "\n"


def district_sheet(deck, dist_rec, ps, date):
    shapes = [G.shape([p["shape_km"] if p.get("shape_km") else p["polygon_km"]]) for p in ps["precincts"]]
    xs = [s.bounds for s in shapes]
    bx = [min(b[0] for b in xs), max(b[2] for b in xs), min(b[1] for b in xs), max(b[3] for b in xs)]
    pad = 0.05 * max(bx[1] - bx[0], bx[3] - bx[2])
    sh = Sheet((bx[0] - pad, bx[1] + pad, bx[2] - pad, bx[3] + pad), plan_w=3000)
    W = int(sh.m * 2 + sh.plan_w + 60 + 1120)
    H = int(max(sh.m + sh.plan_h + 330, 1500))
    sh.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#g)"/>' % (sh.m, sh.m, sh.plan_w, sh.plan_h))
    sh.grid(bx)
    for s in shapes:
        for poly in polys(s):
            sh.add('<path d="%s" fill="#0f355c" stroke="%s" stroke-width="4"/>' % (sh.path(poly), LINE))
    allb = [b for p in ps["precincts"] for b in p["buildings"]]
    for p in ps["precincts"]:
        draw_streets(sh, p.get("streets", []), labels=False)
    draw_buildings(sh, allb, labels=False)
    for p, s in zip(ps["precincts"], shapes):
        c = s.representative_point()
        sh.add('<rect x="%.1f" y="%.1f" width="%d" height="64" rx="6" fill="#05111f" fill-opacity=".85" stroke="%s"/>'
               % (sh.X(c.x) - 170, sh.Y(c.y) - 40, 340, ACC))
        sh.text(sh.X(c.x), sh.Y(c.y) - 10, p["id"], 26, ACC, "middle", "bold")
        sh.text(sh.X(c.x), sh.Y(c.y) + 16, p["name"], 18, LINE, "middle")
    rx = sh.m + sh.plan_w + 80
    sh.text(rx, sh.m + 10, "PRECINCTS", 22, LINE, weight="bold")
    yy = sh.m + 50
    for p in ps["precincts"]:
        nb = len([b for b in p["buildings"] if b.get("kind") != "transport"])
        sh.text(rx, yy, "%s  %s" % (p["id"], p["name"]), 18, LINE, weight="bold")
        sh.text(rx, yy + 24, "%s, lanes %s · %s km² · %d buildings" % (p.get("frames", ""), p.get("lanes", ""), p.get("area_km2_stated") or "", nb), 14, TXT)
        role = p.get("role", "")
        sh.text(rx, yy + 46, role if len(role) <= 88 else role[:87] + "…", 14, TXT)
        yy += 80
    used = {b.get("category") or categorize(b) for b in allb}
    yy = legend(sh, rx, yy + 20, used)
    by = sh.m + sh.plan_h + 70
    sh.scale_bar(sh.m, by + 20)
    sh.compass(sh.m + 560, by + 26)
    nb = len([b for b in allb if b.get("kind") != "transport"])
    area = sum(float(p.get("area_calc") or p.get("area_km2_stated") or 0) for p in ps["precincts"])
    lines = [("DECK %s · %s · %s · OVERVIEW" % (deck["n"], deck["name"].upper(), ps["district"].upper()), 26),
             ("%d precincts · %d buildings and places · %s sq mi (%s km²)" % (len(ps["precincts"]), nb,
                                                                            "{:.2f}".format(area * G.KM2_TO_SQMI), "{:.2f}".format(area)), 18),
             ("True top view, bow right, port up. Drawn %s from %s." % (date, ps["file"]), 16)]
    title_block(sh, rx - 40, H - 40 - (26 * len(lines) + 40) - 30, 1120, lines, ps.get("status", "proposed"))
    head, _ = frame(sh, W, H, None, None, None, None)
    return "\n".join(head + sh.out + ["</svg>"]) + "\n"


def render_pngs(pairs):
    """Render each SVG to PNG with the Node Playwright Chromium (one browser for all sheets)."""
    import subprocess
    import tempfile
    js = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const pairs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const br = await chromium.launch();
  const pg = await br.newPage();
  for (const [svg, png] of pairs) {
    const txt = fs.readFileSync(svg, 'utf8');
    const m = txt.match(/width="([0-9]+)" height="([0-9]+)"/);
    const w = +m[1], h = +m[2];
    await pg.setViewportSize({ width: w, height: h });
    await pg.setContent('<html><body style="margin:0">' + txt + '</body></html>');
    await pg.screenshot({ path: png, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await br.close();
})();
"""
    with tempfile.TemporaryDirectory() as td:
        jf, lf = os.path.join(td, "render.js"), os.path.join(td, "pairs.json")
        open(jf, "w").write(js)
        json.dump(pairs, open(lf, "w"))
        env = dict(os.environ)
        npm_root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        env["NODE_PATH"] = os.pathsep.join(x for x in (env.get("NODE_PATH", ""), npm_root) if x)
        subprocess.run(["node", jf, lf], check=True, env=env)


def link_doc(doc_rel, images):
    """Put the overview under '## Layout' and one image line under each precinct heading ('## P1 · Name ...'); skip ones already linked."""
    out = []
    for base in ("Game/Docs", "Docs/2_Design_Docs"):
        path = os.path.join(ROOT, base, os.path.basename(doc_rel))
        if not os.path.exists(path):
            continue
        lines = open(path, encoding="utf-8").read().split("\n")
        res, changed = [], False
        for i, line in enumerate(lines):
            res.append(line)
            m = re.match(r"^## (P\d+) · (.+?) — ", line)
            img = None
            if line.strip() == "## Layout" and "overview" in images:
                img = "![District overview blueprint](%s)" % images["overview"]
            elif m and m.group(1) in images:
                img = "![%s %s blueprint](%s)" % (m.group(1), m.group(2), images[m.group(1)])
            if img:
                nxt = [l for l in lines[i + 1:i + 4] if l.strip()]
                if not nxt or "blueprint](" not in nxt[0]:
                    res += ["", img]
                    changed = True
        if changed:
            open(path, "w", encoding="utf-8", newline="\n").write("\n".join(res))
            out.append(path)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--only", help="district slug, e.g. pilots-quarter")
    a = ap.parse_args()
    import datetime
    date = datetime.date.today().strftime("%d %b %Y").lstrip("0")
    m = Loader(ROOT).model()
    deck = [d for d in m["decks"] if str(d["n"]) == str(a.deck)][0]
    dists = {d["id"]: d for d in deck["districts"]}
    pairs, plan = [], []
    for key, ps in sorted(m["precinct_sets"].items()):
        if not key.startswith("D%d-" % a.deck):
            continue
        dslug = key.split("-", 1)[1]
        if a.only and dslug != a.only:
            continue
        raw = json.load(open(os.path.join(ROOT, ps["file"]), encoding="utf-8"))
        if raw.get("overview_blueprint") and not raw.get("blueprints_by_tool"):
            print("%s: has hand-made blueprints, left alone." % ps["district"])
            continue
        folder = "%s/%s" % (ART, dslug)
        images = {}
        for p in ps["precincts"]:
            rel = "%s/%s-%s" % (folder, p["id"].lower(), slug(p["name"]))
            plan.append((rel, precinct_sheet(deck, ps["district"], ps, p, date)))
            images[p["id"]] = os.path.relpath(rel + ".png", "Game/Docs").replace(os.sep, "/")
            for rp in raw["precincts"]:
                if rp["id"] == p["id"]:
                    rp["blueprint"], rp["blueprint_svg"] = rel + ".png", rel + ".svg"
        ov = "%s/%s-precincts" % (folder, dslug)
        plan.append((ov, district_sheet(deck, dists.get(key), ps, date)))
        raw["overview_blueprint"] = ov + ".png"
        images["overview"] = os.path.relpath(ov + ".png", "Game/Docs").replace(os.sep, "/")
        raw["blueprints_by_tool"] = "tools/blueprints.py"
        print("%s: %d precinct blueprints + overview -> %s/" % (ps["district"], len(ps["precincts"]), folder))
        if a.write:
            os.makedirs(os.path.join(ROOT, folder), exist_ok=True)
            open(os.path.join(ROOT, ps["file"]), "w", encoding="utf-8", newline="\n").write(json.dumps(raw, ensure_ascii=False) + "\n")
            for path in link_doc(ps["doc"], images):
                print("  linked images in", os.path.relpath(path, ROOT))
    if a.write:
        for rel, svg in plan:
            open(os.path.join(ROOT, rel + ".svg"), "w", encoding="utf-8", newline="\n").write(svg)
            pairs.append((os.path.join(ROOT, rel + ".svg"), os.path.join(ROOT, rel + ".png")))
        render_pngs(pairs)
        print("Drew %d blueprints (SVG + PNG)." % len(pairs))


if __name__ == "__main__":
    main()
