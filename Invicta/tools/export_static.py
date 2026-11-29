"""Export a read-only static copy of the app for web hosting (Cloudflare Pages).

    python tools/export_static.py                 writes ./site
    python tools/export_static.py --out dist      writes ./dist

It runs the same build and scan as the local app, then writes:

    index.html, static/      the browser app, with a small shim so it reads files
                             instead of the local /api and /file endpoints
    api/all.json             the model, scan and progress (what /api/all returns)
    api/models/<uid>.json    each building's exact plan, loaded when the building opens
    api/report.md            the scan report
    file/<path>              only the source files the app links to, and only from
                             the allowed folders below (never game code or the website)
    _headers                 Cloudflare Pages headers

Exit code 1 when the scan finds errors, so a CI build can stop on them.
Needs Python 3.8+ and Shapely (pip install -r Invicta/requirements.txt).
"""

import argparse
import json
import os
import re
import shutil
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP)

from atlaslib.sources import find_root  # noqa: E402
from atlaslib.server import build, SERVE_EXT, WEB  # noqa: E402
from atlaslib.report import report_md  # noqa: E402
from atlaslib import fabric as FB  # noqa: E402

# Only files under these folders may be published. Everything else the model
# mentions (for example Game/Tools/...) is listed in the app but not copied.
ALLOWED = (
    "Docs/1_Canon_Source/Invicta/",
    "Docs/2_Design_Docs/",
    "Invicta/data/",
    "Game/Docs/02_Canon_Errata.md",
    "Game/Docs/Invicta_Ship_Reference.md",
    "Game/Docs/Invicta_Drones.md",
    "Game/Docs/Port_of_Arrivals_Precincts.md",
    "Game/Docs/Canal_Gardens_Precincts.md",
    "Game/Docs/Strike_Hangars_Precincts.md",
    "Game/Docs/Cruiser_Docks_Precincts.md",
    "Game/Docs/Flight_Control_Precincts.md",
    "Game/Docs/Pilots_Quarter_Precincts.md",
    "Game/Docs/Atrium_Plaza_Precincts.md",
    "Game/Docs/geometry_revB/",
    "Game/Docs/art/blueprints/",
    "Game/Docs/art/emblems/",
)
MAX_FILE_MIB = 20  # Cloudflare Pages limit is 25 MiB per file
MAX_FILES = 18000  # and 20,000 files per site
NEVER = ("Website/", "Game/Tools/", "Game/ArcaneDrift/", "Game/Data/")

SHIM = """<script>
/* Static web copy: read the exported files instead of the local server. */
window.ADXI_STATIC = true;
(function () {
  var f = window.fetch.bind(window);
  window.fetch = function (u, o) {
    if (u === "/api/all") u = "api/all.json";
    else if (u === "/api/report.md") u = "api/report.md";
    return f(u, o);
  };
  function fix(a) {
    var h = a.getAttribute("href") || "";
    if (h.indexOf("/file?path=") === 0) {
      var p = decodeURIComponent(h.slice(11));
      a.setAttribute("href", PUBLISHED[p] ? "file/" + p.split("/").map(encodeURIComponent).join("/") : "#");
      if (!PUBLISHED[p]) { a.title = "Not in the web copy"; a.removeAttribute("target"); a.classList.add("muted"); }
    } else if (h === "/api/report.md") a.setAttribute("href", "api/report.md");
  }
  new MutationObserver(function () {
    document.querySelectorAll('a[href^="/file?path="], a[href="/api/report.md"]').forEach(fix);
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
</script>
"""


def referenced_paths(obj, out):
    if isinstance(obj, dict):
        for v in obj.values():
            referenced_paths(v, out)
    elif isinstance(obj, list):
        for v in obj:
            referenced_paths(v, out)
    elif isinstance(obj, str) and re.match(r"^(Docs|Game|Invicta)/[^\n]+\.[A-Za-z0-9]+$", obj):
        out.add(obj)


def allowed(rel):
    if any(rel.startswith(n) for n in NEVER):
        return False
    return any(rel == a or (a.endswith("/") and rel.startswith(a)) for a in ALLOWED)


def _publish_model(job):
    """One plan -> api/models/<uid>.json with its fabric. Returns (uid, [levels, elements]) for the index."""
    src, out_dir = job
    with open(src, encoding="utf-8") as f:
        m = json.load(f)
    uid = m.get("building_uid") or os.path.basename(src)[:-5]
    with open(os.path.join(out_dir, uid + ".json"), "w", encoding="utf-8") as f:
        json.dump(FB.with_fabric(m), f, ensure_ascii=False, separators=(",", ":"))
    return uid, [len(m.get("levels", [])), len(m.get("elements", []))]


def _sqmi(km2):
    return "%s sq mi (%s km²)" % (format(round(km2 * 0.386102, 1), ",g"), format(km2, ",g"))


def deck_brief(data):
    """api/decks.md: every deck and district with its purpose, from the canon data sheets.
    The Discord assistants read it first (functions/api/discord.js), so broad questions get a quick answer."""
    out = ["# Decks and districts (canon data sheets; areas US first, metric in brackets)"]
    for d in data["model"]["decks"]:
        out.append("\n## Deck %s %s: %s" % (d["n"], d["name"], d.get("role", "")))
        if d.get("summary"):
            out.append(d["summary"])
        bits = ["City assistant: %s" % d["governor"]] if d.get("governor") else []
        if d.get("landmark"):
            bits.append("Landmark: %s" % d["landmark"])
        if d.get("population"):
            bits.append("Design population: {:,.0f}".format(d["population"]))
        out.append(". ".join(bits) + ".")
        for x in d["districts"]:
            line = "- %s%s: %s." % (x["name"], " (plaza)" if x.get("is_plaza") else "", x.get("what") or "purpose not stated")
            if x.get("area_km2"):
                line += " %s" % _sqmi(x["area_km2"])
            if x.get("people"):
                line += ", {:,.0f} people".format(x["people"])
            if x.get("workers"):
                line += ". Workers: %s" % x["workers"]
            line += ". Design: %s." % (x.get("design_status") or "not designed yet")
            if x.get("precinct_set"):
                line += " Data: %s" % x["precinct_set"]
            out.append(line)
    return "\n".join(out) + "\n"


def map_codes(data):
    """api/codes.json: every map code down to the building (D5F3P2B5A4) and the place it names, worked out
    the same way as the app's designation() in web/app.js. The Discord assistants look codes up here."""
    out = {}
    decks = {str(d["n"]): d for d in data["model"]["decks"]}
    fnum = {}
    for n, d in decks.items():
        out["D%s" % n] = "Deck %s %s (%s)" % (n, d["name"], d.get("role", ""))
        for i, x in enumerate(d["districts"], 1):
            fnum[x["id"]] = (n, i)
            out["D%sF%d" % (n, i)] = "Deck %s %s, district %d: %s (%s). Design: %s." % (
                n, d["name"], i, x["name"], x.get("what", ""), x.get("design_status") or "not designed yet")
    for did, ps in data["model"]["precinct_sets"].items():
        if did not in fnum:
            continue
        n, f = fnum[did]
        dname = ps.get("district")
        for pr in ps.get("precincts", []):
            pnum = str(pr.get("id", "")).lstrip("P")
            pc = "D%sF%dP%s" % (n, f, pnum)
            where = "Deck %s, %s, precinct %s %s" % (n, dname, pr.get("id"), pr.get("name"))
            out[pc] = "%s (frames %s, lanes %s). Data: %s" % (where, pr.get("frames", ""), pr.get("lanes", ""), ps.get("file", ""))
            by_id = {b.get("id"): b for b in pr.get("buildings", [])}
            for blk in pr.get("blocks", []):
                m = re.search(r"(\d+)", blk.get("name") or "")
                if not m:
                    continue
                bc = "%sB%s" % (pc, m.group(1))
                ids = [c.get("uid") or c.get("id") if isinstance(c, dict) else c for c in blk.get("contents", [])]
                out[bc] = "%s, %s (grid id %s, frames F%s to F%s, lanes %s to %s), holds: %s" % (
                    where, blk.get("name"), blk.get("id"), blk.get("frame"), blk.get("frame_end"), blk.get("lane"),
                    blk.get("lane_end"), ", ".join("%s %s" % (i, by_id[i].get("name", "")) if i in by_id else str(i) for i in ids) or "nothing yet")
                for k, i in enumerate(ids, 1):
                    b = by_id.get(i)
                    if not b or (b.get("blocks") or [None])[0] != blk.get("id"):
                        continue
                    plan = "Invicta/data/models/%s.json" % b.get("uid")
                    has = os.path.isfile(os.path.join(APP, "data", "models", "%s.json" % b.get("uid")))
                    out["%sA%d" % (bc, k)] = "%s, %s, building %d: %s %s (%s, %s). %s" % (
                        where, blk.get("name"), k, b.get("id"), b.get("name", ""), b.get("status", "?"), b.get("category", "?"),
                        ("Plan with levels and rooms: " + plan) if has else "No room plan yet.") + " Building uid: %s." % b.get("uid")
    return out


def progress_brief(data, planned):
    """The second half of api/decks.md: for each district with precinct plans, its precincts, buildings by
    status, room plans, and every open scan item, including accepted ones with Jordan's note on what is left."""
    out = ["\n# What is designed and what is left (scan of the design data, published with the site)"]
    open_ = [i for i in data.get("issues", []) if not i.get("known")]
    cnt = lambda sev: sum(1 for i in open_ if i["severity"] == sev)
    out.append("- Scan totals (the numbers on the site's Issues page): %d errors, %d warnings, %d waiting on Jordan, %d not designed yet (gaps)."
               " The not-designed-yet items are listed below as Open (gap), together with items already accepted (with a Note)." % (
                   cnt("error"), cnt("warning"), cnt("decision"), cnt("gap")))
    for lv in (data.get("progress") or {}).get("levels", []):
        out.append("- %s: %s%s (%s). %s" % (lv["level"], lv["have"], " of %s" % lv["of"] if lv.get("of") else "", lv["state"], lv.get("note", "")))
    by_entity = {}
    for i in data.get("issues", []):
        by_entity.setdefault(str(i.get("entity") or ""), []).append(i)
    for did, ps in sorted(data["model"]["precinct_sets"].items()):
        out.append("\n## %s (Deck %s), %s" % (ps.get("district"), ps.get("deck"), ps.get("status", "")))
        for i in by_entity.get(did, []):
            out.append("- Open (%s): %s. %s%s" % (i["severity"], i["title"], i.get("detail", ""),
                                                 (" Note: " + i["known"]) if i.get("known") else ""))
        for pr in ps.get("precincts", []):
            bs = pr.get("buildings", [])
            st = {}
            for b in bs:
                st[b.get("status", "?")] = st.get(b.get("status", "?"), 0) + 1
            rooms = sum(1 for b in bs if b.get("uid") in planned)
            out.append("- %s %s: %d buildings (%s), %d with room plans." % (
                pr.get("id"), pr.get("name"), len(bs), ", ".join("%d %s" % (n, k) for k, n in sorted(st.items())) or "none", rooms))
            waiting = [b.get("name", b.get("id")) for b in bs if b.get("status") in ("proposed", "assumption")]
            if waiting:
                out.append("  - Not yet approved by Jordan (proposed): %s." % ", ".join(waiting))
            for i in by_entity.get(pr.get("uid"), []):
                out.append("  - Open (%s): %s. %s%s" % (i["severity"], i["title"], i.get("detail", ""),
                                                      (" Note: " + i["known"]) if i.get("known") else ""))
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Export the static web copy")
    ap.add_argument("--out", default=os.path.join(APP, "site"))
    ap.add_argument("--root", help="ArcaneDrift folder (default: the folder above this app)")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    root = os.path.abspath(a.root or find_root(APP) or "")
    if not os.path.isdir(os.path.join(root, "Docs")):
        sys.exit("Could not find the ArcaneDrift folder (one holding Docs). Use --root.")
    out = os.path.abspath(a.out)
    if os.path.isdir(out):  # empty it (keep the folder itself)
        for n in os.listdir(out):
            p = os.path.join(out, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(os.path.join(out, "api"), exist_ok=True)

    data = build(root)
    cp = os.path.join(APP, "data", "concepts.json")  # concept art per building
    if os.path.isfile(cp):
        with open(cp, encoding="utf-8") as f:
            data["concepts"] = json.load(f)
    # Exact plans per building. Each is its own file (api/models/<uid>.json), loaded when a building opens:
    # inlined they made all.json larger than the 25 MiB a Cloudflare Pages file may be (27 Nov 2026).
    # all.json keeps a small index (levels and parts per plan) for the building panel.
    md = os.path.join(APP, "data", "models")
    os.makedirs(os.path.join(out, "api", "models"), exist_ok=True)
    if os.path.isdir(md):
        names = sorted(n for n in os.listdir(md) if n.endswith(".json"))
        jobs = [(os.path.join(md, n), os.path.join(out, "api", "models")) for n in names]
        # Published with its fabric (walls, doors, windows, stairs, slabs) worked out from the rooms
        # (atlaslib/fabric.py, plan step 3); the plan file itself is unchanged. Side by side on every processor.
        try:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor() as ex:
                done = list(ex.map(_publish_model, jobs, chunksize=8))
        except Exception:  # noqa: BLE001  (no helper processes here: one by one)
            done = [_publish_model(j) for j in jobs]
        data["model_index"] = {uid: idx for uid, idx in done}
    data["model"]["root"] = "(web copy)"  # never publish a local disk path
    data["static_export"] = True

    refs = set()
    referenced_paths(data, refs)
    published, skipped = {}, []
    for rel in sorted(refs):
        src = os.path.join(root, *rel.split("/"))
        ext = os.path.splitext(rel)[1].lower()
        if allowed(rel) and ext in SERVE_EXT and os.path.isfile(src):
            dst = os.path.join(out, "file", *rel.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            published[rel] = 1
        else:
            skipped.append(rel)

    with open(os.path.join(out, "api", "all.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    with open(os.path.join(out, "api", "report.md"), "w", encoding="utf-8") as f:
        f.write(report_md(data))
    with open(os.path.join(out, "api", "codes.json"), "w", encoding="utf-8") as f:
        json.dump(map_codes(data), f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "api", "decks.md"), "w", encoding="utf-8") as f:
        f.write(deck_brief(data))
        f.write(progress_brief(data, set((data.get("model_index") or {}).keys())))

    # Status maps per district and precinct for the Discord assistants (tools/district_maps.py; needs Pillow).
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from district_maps import write_maps
    print("District maps:", write_maps(data, out, published))

    shutil.copytree(WEB, os.path.join(out, "static"))
    with open(os.path.join(WEB, "index.html"), encoding="utf-8") as f:
        html = f.read()
    html = html.replace('"/static/', '"static/')
    shim = "<script>var PUBLISHED = %s;</script>\n%s" % (json.dumps(published), SHIM)
    html = html.replace('<script src="static/app.js">', shim + '<script src="static/app.js">', 1)
    html = html.replace('<button id="rescan"', '<button id="rescan" hidden', 1)
    # Site-only extras that need the Cloudflare functions: the Claude chat (/api/chat)
    # and the shared helpers chat (/api/room). The local app has neither.
    # Jordan's private review page (needs /api/review and the ADMIN_KEY secret).
    if os.path.isfile(os.path.join(WEB, "review.html")):
        shutil.copy2(os.path.join(WEB, "review.html"), os.path.join(out, "review.html"))
    for extra in ("status", "concepts", "chat", "room"):
        if os.path.isfile(os.path.join(WEB, extra + ".css")):
            html = html.replace("</head>", '<link rel="stylesheet" href="static/%s.css">\n</head>' % extra, 1)
        if os.path.isfile(os.path.join(WEB, extra + ".js")):
            html = html.replace("</body>", '<script src="static/%s.js"></script>\n</body>' % extra, 1)
    # Cache-busting: a new version tag on every build, so browsers always load the latest scripts.
    import hashlib
    ver = hashlib.sha1(("%s" % os.path.getmtime(WEB) + "".join(sorted(os.listdir(WEB)))).encode()).hexdigest()[:8]
    ver = hashlib.sha1((ver + json.dumps(published) + str(len(html))).encode() + b"".join(open(os.path.join(WEB, n), "rb").read() for n in sorted(os.listdir(WEB)) if n.endswith((".js", ".css")))).hexdigest()[:10]
    html = re.sub(r'((?:src|href)="static/[^"?]+\.(?:js|css))"', lambda m: m.group(1) + '?v=%s"' % ver, html)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    with open(os.path.join(out, "_headers"), "w", encoding="utf-8") as f:
        f.write("/*\n  X-Content-Type-Options: nosniff\n"
                "  Referrer-Policy: no-referrer\n\n/api/*\n  Cache-Control: no-cache\n")

    c = {}
    for i in data["issues"]:
        if not i["known"]:
            c[i["severity"]] = c.get(i["severity"], 0) + 1
    size = sum(os.path.getsize(os.path.join(d, n)) for d, _, ns in os.walk(out) for n in ns)
    print("Static copy written to %s (%d source files, %.1f MB)." % (out, len(published), size / 1e6))
    if skipped:
        print("Not published (outside the allowed folders or missing): %s" % ", ".join(skipped))
    print("Scan: %d errors, %d warnings, %d waiting on Jordan, %d not designed yet." % (
        c.get("error", 0), c.get("warning", 0), c.get("decision", 0), c.get("gap", 0)))
    # Cloudflare Pages takes files up to 25 MiB and at most 20,000 files. Stop here, with a clear message,
    # well before either limit, so a publish never fails half-way (27 Nov 2026).
    big = [(os.path.getsize(os.path.join(d, n)), os.path.relpath(os.path.join(d, n), out))
           for d, _, ns in os.walk(out) for n in ns]
    nfiles = len(big)
    big = sorted((s, r) for s, r in big if s > MAX_FILE_MIB * 1048576)
    if big or nfiles > MAX_FILES:
        for s, r in big:
            print("TOO BIG TO PUBLISH: %s is %.1f MiB (limit here %d MiB, Cloudflare's %d MiB). Split it into smaller files."
                  % (r, s / 1048576, MAX_FILE_MIB, 25))
        if nfiles > MAX_FILES:
            print("TOO MANY FILES TO PUBLISH: %d (limit here %d, Cloudflare's 20,000)." % (nfiles, MAX_FILES))
        sys.exit(2)
    print("Size check: %d files, largest %.1f MiB (limit %d MiB)." % (
        nfiles, max((os.path.getsize(os.path.join(d, n)) for d, _, ns in os.walk(out) for n in ns), default=0) / 1048576, MAX_FILE_MIB))
    sys.exit(1 if c.get("error") else 0)


if __name__ == "__main__":
    main()
