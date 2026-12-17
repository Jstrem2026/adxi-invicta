// Export Invicta buildings to Unreal Engine: one .glb per building plus a placements.json per district.
//
// The geometry is made by the app's own 3D view (web/view3d.js, Simple look), so what Unreal shows is exactly
// what the website shows: every level, room, wall with its doorways, door, window, stair and lift.
//
// Usage (reads the published site, https://invicta.arcanedrift.net, with this checkout's web/view3d.js swapped in;
// --url http://127.0.0.1:8765 reads a local `python atlas.py` instead, which is slow to build its index):
//   node tools/unreal/export_unreal.mjs D5/port-of-arrivals --out <folder>
//   options: --only P2-01,P2-02   export just these building ids
//            --furniture         include furnished rooms (heavy)
//
// Frames:
//   Ship frame  x km from the prow (toward the stern), y km across the beam (port negative), z up.
//   Unreal      centimetres, origin at the ship centre (x 17 km, centreline, 2.05 km above the keel),
//               +X bow, +Y starboard, +Z up: the same rule as Game/Tools/InvictaGraybox/invicta_geometry.py.
// Each .glb is in metres with its origin at the lot's bow-port corner on the deck floor, laid out as glTF
// +X toward the bow, +Y up, +Z toward starboard (a true, unmirrored model). Unreal's glTF import swaps Y and Z,
// so in Unreal it reads +X bow, +Y starboard, +Z up with no rotation. placements.json gives each Unreal location in cm.
// (The app's 3D view draws plan y as world z, a mirror image; the export undoes that with x -> -x.)
import { chromium } from "playwright-core";
import fs from "node:fs";
import path from "node:path";

const KM_TO_CM = 100000, SHIP_CENTRE_X_KM = 17.0, SHIP_CENTRE_Z_KM = 2.05;
// Floor elevations above the keel in metres, canon data sheets S1-S8 (as in invicta_geometry.py DECKS).
const DECK_FLOOR_M = { 1: 3540, 2: 3100, 3: 2660, 4: 2220, 5: 1560, 6: 1120, 7: 680, 8: 240 };

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const target = args.find((a) => !a.startsWith("--") && !args[args.indexOf(a) - 1]?.startsWith("--")) || "D5/port-of-arrivals";
const url = opt("--url", "https://invicta.arcanedrift.net/");
const out = path.resolve(opt("--out", path.join("unreal_export", target)));
const only = (opt("--only", "") || "").split(",").filter(Boolean);
const furniture = args.includes("--furniture");
const [deckTag, slug] = target.split("/");
const deck = Number(deckTag.replace(/\D/g, ""));
fs.mkdirSync(out, { recursive: true });

const ueCm = (xKm, yKm, zKm) => [(SHIP_CENTRE_X_KM - xKm) * KM_TO_CM, yKm * KM_TO_CM, (zKm - SHIP_CENTRE_Z_KM) * KM_TO_CM];
const floorKm = DECK_FLOOR_M[deck] / 1000;

const exe = [
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
].find((p) => fs.existsSync(p));
const browser = await chromium.launch({ executablePath: exe, headless: true, args: ["--enable-unsafe-webgpu"] });
const page = await browser.newPage();
page.on("pageerror", (e) => console.error("page error:", e.message));
// Always use this checkout's 3D code (it has the export hook), whatever the site serves.
const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"));
await page.route(/\/static\/view3d\.js/, (r) => r.fulfill({ contentType: "text/javascript", body: fs.readFileSync(path.join(here, "..", "..", "web", "view3d.js"), "utf8") }));
await page.goto(url, { waitUntil: "load" });
await page.waitForFunction(() => typeof IX !== "undefined" && IX.buildings && Object.keys(IX.buildings).length > 0 && window.adxi3D && window.adxi3D.buildForExport, null, { timeout: 300000 });

// The district's buildings and precincts, as the app indexes them.
const district = await page.evaluate(([deck, slug]) => {
  const ps = Object.values(IX.precincts).filter((p) => String(p.uid || "").startsWith(`D${deck}-${slug}-`));
  return ps.map((p) => ({ uid: p.uid, id: p.id, name: p.name, bbox_km: p.bbox_km, shape_km: p.shape_km || null,
    streets: (p.streets || []).filter((s) => s.rect_km).map((s) => ({ id: s.id, name: s.name, rect_km: s.rect_km, width_m: s.width_m })),
    buildings: (p.buildings || []).map((b) => b.uid) }));
}, [deck, slug]);
if (!district.length) { console.error(`No precincts found for ${target}`); process.exit(1); }

const placements = { schema: "invicta-unreal/placements@1", source: url, deck, district: slug, exported: new Date().toISOString(),
  frame: "Unreal cm: origin ship centre (x 17 km, centreline, 2.05 km above keel); +X bow, +Y starboard, +Z up",
  deck_floor_z_cm: (floorKm - SHIP_CENTRE_Z_KM) * KM_TO_CM, precincts: [], buildings: [] };

for (const p of district) {
  placements.precincts.push({ uid: p.uid, id: p.id, name: p.name, bbox_km: p.bbox_km, shape_km: p.shape_km, streets: p.streets.map((s) => ({ ...s,
    location_cm: ueCm(s.rect_km[0], s.rect_km[2], floorKm), size_cm: [(s.rect_km[1] - s.rect_km[0]) * KM_TO_CM, (s.rect_km[3] - s.rect_km[2]) * KM_TO_CM] })) });
  for (const uid of p.buildings) {
    const id = uid.split("-").slice(-2).join("-");
    if (only.length && !only.includes(id)) continue;
    const res = await page.evaluate(async ([uid, furniture]) => {
      const b = IX.buildings[uid];
      if (!b || !b.rect_km) return null;
      const model = window.adxiGetModel ? await window.adxiGetModel(uid).catch(() => null) : null;
      const built = await window.adxi3D.buildForExport(b, model, [b.rect_km[0], b.rect_km[2]], furniture);
      const THREE = built.THREE;
      const { GLTFExporter } = await import("https://esm.sh/three@0.170.0/examples/jsm/exporters/GLTFExporter.js");
      const { mergeGeometries, mergeVertices } = await import("https://esm.sh/three@0.170.0/examples/jsm/utils/BufferGeometryUtils.js");
      const g = built.group;
      g.position.set(0, 0, 0);
      g.traverse((o) => { o.visible = true; });
      g.updateMatrixWorld(true);
      // Bake every mesh into Unreal's frame and merge by material: plan x (toward the stern) -> -X (so +X is the bow),
      // plan y (starboard) stays +Z. That is a mirror, so each triangle's corner order is flipped back to face out.
      // One mesh per material keeps draw calls low.
      const M = new THREE.Matrix4().makeScale(-1, 1, 1);
      const byMat = new Map();
      const addGeom = (geo, mat, mirrored) => {
        geo = geo.index ? geo.toNonIndexed() : geo;
        if (mirrored) for (const k of Object.keys(geo.attributes)) {   // swap corners 2 and 3 of every triangle
          const a = geo.attributes[k], n = a.itemSize, arr = a.array;
          for (let t = 0; t + 2 < a.count; t += 3) for (let c = 0; c < n; c++) {
            const i1 = (t + 1) * n + c, i2 = (t + 2) * n + c, v = arr[i1]; arr[i1] = arr[i2]; arr[i2] = v;
          }
        }
        for (const k of Object.keys(geo.attributes)) if (!["position", "normal", "uv"].includes(k)) geo.deleteAttribute(k);
        if (!geo.attributes.normal) geo.computeVertexNormals();
        if (!geo.attributes.uv) geo.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
        const key = mat.name || mat.uuid;
        if (!byMat.has(key)) byMat.set(key, { mat, geos: [] });
        byMat.get(key).geos.push(geo);
      };
      g.traverse((o) => {
        if (!o.isMesh || o.isInstancedMesh) return;
        const mat = Array.isArray(o.material) ? o.material[0] : o.material;
        const T4 = new THREE.Matrix4().multiplyMatrices(M, o.matrixWorld);
        addGeom(o.geometry.clone().applyMatrix4(T4), mat, T4.determinant() < 0);
      });
      g.traverse((o) => {   // furniture and other instanced parts: one copy per instance, baked
        if (!o.isInstancedMesh) return;
        const im = new THREE.Matrix4();
        for (let i = 0; i < o.count; i++) {
          o.getMatrixAt(i, im);
          const T4 = new THREE.Matrix4().multiplyMatrices(M, new THREE.Matrix4().multiplyMatrices(o.matrixWorld, im));
          addGeom(o.geometry.clone().applyMatrix4(T4), Array.isArray(o.material) ? o.material[0] : o.material, T4.determinant() < 0);
        }
      });
      const scene = new THREE.Scene();
      let tris = 0;
      for (const [name, { mat, geos }] of byMat) {
        let merged = mergeGeometries(geos, false);
        if (!merged) continue;
        merged = mergeVertices(merged, 1e-4);   // shared corners: about a third of the file size
        tris += merged.attributes.position.count / 3;
        const m = new THREE.MeshStandardMaterial({ color: mat.color || 0xcccccc, roughness: mat.roughness ?? 0.8, metalness: mat.metalness ?? 0,
          transparent: !!mat.transparent, opacity: mat.opacity ?? 1, emissive: mat.emissive || 0x000000, side: THREE.DoubleSide });
        m.name = String(name).startsWith("M_") ? name : `M_${/^[0-9a-f-]{36}$/.test(name) ? "Misc" : name}`;
        const mesh = new THREE.Mesh(merged, m);
        mesh.name = m.name.slice(2);
        scene.add(mesh);
      }
      const glb = await new GLTFExporter().parseAsync(scene, { binary: true });
      const bytes = new Uint8Array(glb);
      let s = ""; for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
      const lv = (model && model.levels) || [];
      return { glb: btoa(s), tris, info: { designed: built.info.designed, ground: !!built.info.ground, finishes: built.info.finishes.names,
        wall_rgb: built.info.finishes.wall, glass: built.info.finishes.glass, levels: lv.map((l) => ({ id: l.id, name: l.name, z_m: l.z_m, height_m: l.height_m })) },
        b: { uid, id: b.id, name: b.name, code: b.code || null, status: b.status, kind: b.kind, category: b.category, rect_km: b.rect_km,
          height_m: b.height_m ?? null, look: b.look || null, purpose: b.purpose || null, shared_design: b.shared_design || null } };
    }, [uid, furniture]);
    if (!res) { console.warn(`skip ${uid} (no footprint)`); continue; }
    const file = `${uid}.glb`;
    fs.writeFileSync(path.join(out, file), Buffer.from(res.glb, "base64"));
    const r = res.b.rect_km;
    placements.buildings.push({ ...res.b, precinct: p.id, glb: file, triangles: res.tris, ...res.info,
      location_cm: ueCm(r[0], r[2], floorKm), size_cm: [(r[1] - r[0]) * KM_TO_CM, (r[3] - r[2]) * KM_TO_CM] });
    console.log(`${uid}  ${res.b.name}  ${res.tris.toLocaleString()} triangles`);
  }
}
fs.writeFileSync(path.join(out, "placements.json"), JSON.stringify(placements, null, 1));
console.log(`\n${placements.buildings.length} buildings -> ${out}`);
await browser.close();
