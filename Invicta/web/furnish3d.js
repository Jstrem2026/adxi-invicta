/* ADXI: Invicta: furniture in the 3D view (Jordan, 28 Nov 2026: "Furnish the rooms with any three.js abilities").
   The furniture itself is worked out from the rooms by atlaslib/furnish.py from the rules in data/furniture.json and
   arrives with the plan ("furniture" elements and "furniture_catalog"). This file only draws it:
   - every item is modelled once (its parts: boxes and cylinders) and repeated with instancing, one draw call per
     material and shape on each floor, so a building with tens of thousands of desks, beds and racks stays smooth;
   - each floor's furniture sits in that floor's group, so the "Show up to" floor cut hides it with the floor;
   - the "Furniture" button in the 3D bar shows or hides it all;
   - in Walk mode furniture is solid (web/walk.js asks for obstacles()), so you walk round desks, beds and racks. */
(function () {
  "use strict";
  const SLAB = 0.3;   // the floor slab: furniture stands on top of it

  function levelsOf(e) { return e.levels || [e.level]; }

  // Every part of every item on one floor, as instance matrices (column-major, 16 numbers each), grouped by
  // "material|shape". Worked out directly: a turn about the vertical, then the part's offset and size.
  function partsFor(THREE, cat, els, z0) {
    const by = new Map();
    for (const e of els) for (const [key, x, y, rot] of e.items) {
      const it = cat.items[key];
      if (!it) continue;
      const f = -rot * Math.PI / 180, c = Math.cos(f), s = Math.sin(f);   // plan turns counter-clockwise; the scene's y is up
      for (const p of it.parts) {
        const [shape, w, d, h, px, py, pz, mat] = p;
        const sx = Math.max(w, 0.01), sy = Math.max(h, 0.01), sz = Math.max(shape === "c" ? w : d, 0.01);
        const tx = x + px * c + py * s, tz = y - px * s + py * c, ty = z0 + pz + h / 2;
        const k = mat + "|" + shape;
        let arr = by.get(k);
        if (!arr) by.set(k, (arr = []));
        arr.push(c * sx, 0, -s * sx, 0, 0, sy, 0, 0, s * sz, 0, c * sz, 0, tx, ty, tz, 1);
      }
    }
    return by;
  }

  const geos = {};
  function geo(THREE, shape) {
    if (!geos[shape]) geos[shape] = shape === "c" ? new THREE.CylinderGeometry(0.5, 0.5, 1, 16) : new THREE.BoxGeometry(1, 1, 1);
    return geos[shape];
  }

  function materials(THREE, cat) {
    const out = {};
    for (const [k, v] of Object.entries(cat.materials || {})) {
      const mat = new THREE.MeshStandardMaterial({ color: new THREE.Color(v.color), roughness: v.rough == null ? 0.8 : v.rough, metalness: v.metal || 0 });
      mat.name = k;   // web/look3d.js picks this material's surface (timber, fabric, wear) by its name
      if (v.glow) { mat.emissive = new THREE.Color(v.glow); mat.emissiveIntensity = 0.6; }
      out[k] = mat;
    }
    return out;
  }

  // Add the furniture of a plan to its floor groups (levelGroups: [THREE.Group with userData.id]). Returns the
  // groups made, so the viewer can show or hide them.
  function build(THREE, model, levelGroups) {
    const cat = model && model.furniture_catalog;
    if (!cat) return { groups: [], items: 0 };
    const mats = materials(THREE, cat), byId = {}, made = [];
    for (const lg of levelGroups) byId[lg.userData.id] = lg;
    const perLevel = {};
    for (const e of model.elements || []) if (e.type === "furniture") for (const lv of levelsOf(e)) (perLevel[lv] = perLevel[lv] || []).push(e);
    let items = 0;
    for (const l of model.levels || []) {
      const els = perLevel[l.id], lg = byId[l.id];
      if (!els || !lg) continue;
      const fg = new THREE.Group();
      fg.userData = { furniture: true };
      for (const [k, list] of partsFor(THREE, cat, els, l.z_m + SLAB)) {
        const [mat, shape] = k.split("|");
        const im = new THREE.InstancedMesh(geo(THREE, shape), mats[mat] || mats.metal, list.length / 16);
        im.instanceMatrix.array.set(list);
        im.instanceMatrix.needsUpdate = true;
        im.computeBoundingSphere();
        fg.add(im);
      }
      for (const e of els) items += e.items.length;
      lg.add(fg);
      made.push(fg);
    }
    return { groups: made, items };
  }

  // Footprints people bump into, per floor: each item's parts below head height (a tree's trunk, not its crown).
  // [{level, ax, ay, bx, by, t}] wall-like segments round each footprint, for web/walk.js.
  function obstacles(model) {
    const cat = model && model.furniture_catalog, out = {};
    if (!cat) return out;
    const foot = {};
    for (const [key, it] of Object.entries(cat.items)) {
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, hi = 0;
      for (const p of it.parts) {
        const [shape, w, d, h, px, py, pz] = p;
        if (pz > 1.0) continue;   // above knee height to head: crowns, shelves over a desk
        const dd = shape === "c" ? w : d;
        x0 = Math.min(x0, px - w / 2); x1 = Math.max(x1, px + w / 2); y0 = Math.min(y0, py - dd / 2); y1 = Math.max(y1, py + dd / 2);
        hi = Math.max(hi, pz + h);
      }
      // chairs and low things you step round easily are left out, so rows of desks stay walkable
      foot[key] = isFinite(x0) && hi > 0.5 && (x1 - x0) * (y1 - y0) > 0.3 ? [x0, x1, y0, y1] : null;
    }
    for (const e of model.elements || []) {
      if (e.type !== "furniture") continue;
      for (const lv of levelsOf(e)) {
        const segs = (out[lv] = out[lv] || []);
        for (const [key, x, y, rot] of e.items) {
          const f = foot[key];
          if (!f) continue;
          const a = rot * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
          const P = [[f[0], f[2]], [f[1], f[2]], [f[1], f[3]], [f[0], f[3]]].map(([u, v]) => [x + u * c - v * s, y + u * s + v * c]);
          for (let i = 0; i < 4; i++) { const A = P[i], B = P[(i + 1) % 4]; segs.push({ ax: A[0], ay: A[1], bx: B[0], by: B[1], t: 0.02, furniture: true }); }
        }
      }
    }
    return out;
  }

  // Remembered on this device: furniture shown or hidden.
  const KEY = "adxi.furniture";
  function on() { try { return localStorage.getItem(KEY) !== "off"; } catch (e) { return true; } }
  function set(v) { try { localStorage.setItem(KEY, v ? "on" : "off"); } catch (e) { /* private mode */ } }

  window.adxiFurnish = { build, obstacles, on, set };
})();
