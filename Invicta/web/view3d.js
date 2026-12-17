/* ADXI: Invicta: 3D view, built from the same stored data as the 2D plans.
   - A building with a plan (Invicta/data/models/<uid>.json): every level, room, core, mass, wall and door,
     stacked at its stored floor height. Colours and finishes come from the building's "look" text.
   - A building without a plan: its footprint as a plain grey box, at its stored height if it has one,
     otherwise a flat placeholder. Grey and dashed means "not designed yet". Nothing is invented.
   - An area (precinct or block): the ground, streets and every building in it.
   Controls: Orbit (drag to turn, wheel or pinch to zoom, right-drag to pan) or Walk (W A S D or arrows to move,
   drag to look, Q / E to change level). Three.js is loaded from esm.sh the first time 3D is opened. */
(function () {
  "use strict";
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const FT = 3.28084;
  const isMetric = () => localStorage.getItem("adxi.units") === "metric";
  const len = (m) => isMetric() ? `${Math.round(m * 10) / 10} m` : `${Math.round(m * FT).toLocaleString()} ft (${Math.round(m)} m)`;
  let THREE = null, Orbit = null;
  let T = null;   // the look in use (web/look3d.js): Realistic, Balanced or Simple
  let FURN = false;   // furnish the rooms (web/furnish3d.js): one building at a time, so precinct views stay light
  // Fast mode (Jordan, 28 Nov 2026: "I want everything FAST. I dont care about textures and things that bog it down. ...
  // Disable the walk-through."): the 3D view is a light reference model, Orbit only. No Walk, no textures, shadows,
  // glow or trim (the Simple look), no furniture drawn (it stays in the data). Nothing is deleted: to bring it all
  // back, set FAST_DEFAULT to false, or in one browser run localStorage.setItem("adxi.fast", "off") and reload.
  const FAST_DEFAULT = true;
  const FAST = (() => { try { const v = localStorage.getItem("adxi.fast"); if (v === "off") return false; if (v === "on") return true; } catch (e) { /* private mode */ } return FAST_DEFAULT; })();
  const LOOK = () => (FAST ? null : window.adxiLook);
  const isGround = (b) => !!(window.adxiWalk && window.adxiWalk.isGround(b));

  async function lib() {
    if (THREE) return;
    THREE = await import("https://esm.sh/three@0.170.0");
    Orbit = (await import("https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js")).OrbitControls;
  }

  // ---- Finishes from the building's "look" text. Only words that are actually written there are used.
  const FINISH = [
    [/\bvoid ore/i, "void ore", 0x2b3442],
    [/\bglass|glazed|glazing|curtain wall/i, "glass", 0xa9d6ee],
    [/\bsandstone/i, "sandstone", 0xd9c39a],
    [/\blimestone|travertine/i, "limestone", 0xe5dccb],
    [/\bmarble/i, "marble", 0xf1eee8],
    [/\bstone/i, "stone", 0xcdbfa6],
    [/\bconcrete/i, "concrete", 0xb7b7b2],
    [/\bbrick/i, "brick", 0xa65a3f],
    [/\btimber|wood/i, "timber", 0xa87a4f],
    [/\bbrass|bronze|gold/i, "brass", 0xc9a45c],
    [/\btitanium|steel|metal|alumin/i, "metal", 0x9aa4ad],
    [/\bwhite\b/i, "white", 0xf2f2ee],
    [/\bcopper/i, "copper", 0xb87333],
  ];
  function finishes(look) {
    const t = String(look || "");
    const hits = FINISH.filter(([re]) => re.test(t));
    const walls = hits.find(([, n]) => n !== "glass" && n !== "brass" && n !== "copper");
    const trim = hits.find(([, n]) => n === "brass" || n === "copper" || n === "metal");
    return {
      names: hits.map(([, n]) => n),
      wall: walls ? walls[2] : 0xd8dde3,
      glass: hits.some(([, n]) => n === "glass"),
      trim: trim ? trim[2] : 0x8a96a3,
      greenRoof: /green roof|roof garden|garden roof|planted roof/i.test(t),
      fromLook: hits.length > 0,
    };
  }

  // ---- Building geometry. Ship frame: x km from the prow (toward the stern), y km across (starboard +).
  // Scene: X = ship x in metres, Z = ship y in metres, Y = up. Model frame: metres from the building's bow-port corner.
  function polyShape(pts, holes) {
    const s = new THREE.Shape();
    pts.forEach((p, i) => (i ? s.lineTo(p[0], p[1]) : s.moveTo(p[0], p[1])));
    s.closePath();
    for (const hl of holes || []) {            // courtyards and other open space inside the outline
      const hp = new THREE.Path();
      hl.forEach((p, i) => (i ? hp.lineTo(p[0], p[1]) : hp.moveTo(p[0], p[1])));
      hp.closePath();
      s.holes.push(hp);
    }
    return s;
  }
  function inPoly(q, pts) {
    let inside = false;
    for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
      const [xi, yi] = pts[i], [xj, yj] = pts[j];
      if ((yi > q[1]) !== (yj > q[1]) && q[0] < ((xj - xi) * (q[1] - yi)) / (yj - yi || 1e-12) + xi) inside = !inside;
    }
    return inside;
  }
  function prism(pts, z0, h, mat, edges, holes) {
    // Extrude a plan outline (x, y metres) from height z0 up by h. Shape is drawn in X/Y then laid flat.
    const geo = new THREE.ExtrudeGeometry(polyShape(pts, holes), { depth: Math.max(h, 0.05), bevelEnabled: false });
    geo.rotateX(Math.PI / 2);         // shape y -> scene z, extrusion -> down
    geo.translate(0, z0 + Math.max(h, 0.05), 0);
    const g = new THREE.Group();
    g.add(new THREE.Mesh(geo, mat));
    if (edges) g.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), edges));
    return g;
  }
  function wallBox(line, z0, h, t, mat) {
    const [a, b] = [line[0], line[line.length - 1]];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const m = new THREE.Mesh(new THREE.BoxGeometry(L, h, t), mat);
    m.position.set((a[0] + b[0]) / 2, z0 + h / 2, (a[1] + b[1]) / 2);
    m.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]);
    return m;
  }

  // Many boxes in one draw call (walls, doors, window panes, stair treads): each item is
  // {a: [x, y], b: [x, y], z, h, t} — a box from a to b, t thick, from height z up by h.
  function boxes(items, mat) {
    if (!items.length) return null;
    const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, items.length);
    const o = new THREE.Object3D();
    items.forEach((it, i) => {
      const dx = it.b[0] - it.a[0], dy = it.b[1] - it.a[1];
      o.position.set((it.a[0] + it.b[0]) / 2, it.z + it.h / 2, (it.a[1] + it.b[1]) / 2);
      o.rotation.set(0, -Math.atan2(dy, dx), 0);
      o.scale.set(Math.max(Math.hypot(dx, dy), 0.01), Math.max(it.h, 0.01), Math.max(it.t, 0.01));
      o.updateMatrix();
      im.setMatrixAt(i, o.matrix);
    });
    im.instanceMatrix.needsUpdate = true;
    return im;
  }
  // Sloping boxes (stair slabs, handrails) in one draw call: each item is {p: [x, y, z], q: [x, y, z], w, h} — a box
  // whose top edge runs from p to q (plan x, y and height z), w wide across and h deep, measured straight down.
  function slopes(items, mat) {
    if (!items.length) return null;
    const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, items.length);
    const o = new THREE.Object3D();
    o.rotation.order = "YZX";
    items.forEach((it, i) => {
      const dx = it.q[0] - it.p[0], dy = it.q[1] - it.p[1], dz = it.q[2] - it.p[2], run = Math.hypot(dx, dy) || 1e-6;
      const pitch = Math.atan2(dz, run);
      o.position.set((it.p[0] + it.q[0]) / 2, (it.p[2] + it.q[2]) / 2 - it.h / 2, (it.p[1] + it.q[1]) / 2);
      o.rotation.set(0, -Math.atan2(dy, dx), pitch);
      o.scale.set(Math.hypot(run, dz), Math.max(it.h * Math.cos(pitch), 0.01), Math.max(it.w, 0.01));
      o.updateMatrix();
      im.setMatrixAt(i, o.matrix);
    });
    im.instanceMatrix.needsUpdate = true;
    return im;
  }

  // A half-turn stair (plan step 3; rebuilt 28 Nov 2026 after Jordan: "fucked up stairs. fix them"): two flights side
  // by side in the stair's outline, a half landing at the far end, and a landing at the foot and the top. A tall
  // floor's stair makes several half-turns ("turns"), one above the other. Built like a real concrete stair:
  // - each flight is one sloping concrete slab, 10 in (0.25 m) thick, with the steps on top (no saw-tooth underside);
  // - landings are slabs as thick as the flights; where a landing stands free of the core walls, square columns carry
  //   it down to the floor;
  // - a handrail 36 in (0.914 m) above the nosings runs the whole flight; against a wall it is fixed to the wall, and on
  //   an open side (the well between the flights, a side open to the core, the end of the half landing, the stairwell
  //   at the top floor) it sits on a 42 in (1.067 m) guard of balusters 4 in (0.1 m) apart (data/standards.json);
  // - the floor above has a hole the size of the stair (atlaslib/fabric.py), so the upper flight rises into it.
  // Returns {treads: [box], slabs: [slope], rails: [slope], posts: [box]} in the plan's metres.
  const WAIST = 0.25, HAND = 0.914, GUARD = 1.067, BAL = 0.1;
  function stairParts(e, z0) {
    const o = e.outline_m, out = { treads: [], slabs: [], rails: [], posts: [] };
    const u = [o[1][0] - o[0][0], o[1][1] - o[0][1]], v = [o[3][0] - o[0][0], o[3][1] - o[0][1]];
    const Lu = Math.hypot(...u), Lv = Math.hypot(...v);
    if (!Lu || !Lv) return out;
    const uu = [u[0] / Lu, u[1] / Lu], vv = [v[0] / Lv, v[1] / Lv];
    const at = (s, t) => [o[0][0] + uu[0] * s + vv[0] * t, o[0][1] + uu[1] * s + vv[1] * t];
    const P3 = (s, t, z) => { const q = at(s, t); return [q[0], q[1], z]; };
    const r = e.riser_m, tr = e.tread_m, land = e.landing_m;
    const turns = e.turns || 1, perTurn = Math.ceil(e.risers / turns);
    const w = Math.min(e.flight_width_m, Lv / 2);
    // a guard along a line: balusters 4 in apart under a rail; zA / zB the walking surface at each end
    const guard = (sa, ta, za, sb, tb, zb, hgt) => {
      const L = Math.hypot(sb - sa, tb - ta), n = Math.max(1, Math.round(L / BAL));
      out.rails.push({ p: P3(sa, ta, za + hgt), q: P3(sb, tb, zb + hgt), w: 0.05, h: 0.05 });       // top rail
      out.rails.push({ p: P3(sa, ta, za + 0.1), q: P3(sb, tb, zb + 0.1), w: 0.03, h: 0.03 });       // bottom rail
      for (let k = 0; k <= n; k++) {
        const f = k / n, s = sa + (sb - sa) * f, t = ta + (tb - ta) * f, z = za + (zb - za) * f;
        out.posts.push({ a: at(s - 0.008, t), b: at(s + 0.008, t), z, h: hgt, t: 0.016 });
      }
    };
    let i = 0, zTurn = z0;
    for (let tn = 0; tn < turns && i < e.risers; tn++) {
      const n = Math.min(perTurn, e.risers - i), per = Math.ceil(n / 2), back = n - per;
      const zHalf = zTurn + per * r, zTop = zTurn + n * r;
      // flight 1 runs along u from the foot landing (s = land) up to the half landing; flight 2 comes back
      const flights = [
        { m: per, s0: land, dir: 1, t: w / 2, z: zTurn, inner: w, outer: 0, open: false },
        { m: back, s0: Lu - land, dir: -1, t: Lv - w / 2, z: zHalf, inner: Lv - w, outer: Lv, open: !!e.open_side },
      ];
      for (const F of flights) {
        if (F.m < 1) continue;
        const run = (F.m - 1) * tr, sEnd = F.s0 + F.dir * run;
        // the steps: the top of each tread down to the slab's top line (each step a solid block, riser in front)
        for (let k = 0; k < F.m - 1; k++) {
          const sa = F.s0 + F.dir * k * tr, sb = sa + F.dir * tr, top = F.z + (k + 1) * r;
          out.treads.push({ a: at(Math.min(sa, sb), F.t), b: at(Math.max(sa, sb), F.t), z: F.z + k * r, h: r, t: w });
        }
        // the sloping slab under the steps, from the landing below to the landing above
        out.slabs.push({ p: P3(F.s0, F.t, F.z), q: P3(sEnd, F.t, F.z + (F.m - 1) * r), w, h: WAIST });
        // handrail line: 36 in above the nosings, from the first nosing to the last
        const zn0 = F.z + r, zn1 = F.z + (F.m - 1) * r;
        const s1 = F.s0 + F.dir * Math.max(0, run - tr);
        // well side: a guard; outer side: a guard if open, else a rail fixed to the core wall
        const ti = F.inner + (F.dir > 0 ? -0.03 : 0.03), to = F.outer + (F.dir > 0 ? 0.06 : -0.06);
        guard(F.s0, ti, zn0, s1, ti, zn1, HAND);
        if (F.open) guard(F.s0, F.outer - 0.03, zn0, s1, F.outer - 0.03, zn1, HAND);
        else out.rails.push({ p: P3(F.s0 - F.dir * 0.3, to, zn0 + HAND - r), q: P3(s1 + F.dir * 0.3, to, zn1 + HAND), w: 0.05, h: 0.05 });
      }
      // half landing (as thick as the flights), with a guard round its open sides and columns under its free corners
      out.treads.push({ a: at(Lu - land, Lv / 2), b: at(Lu, Lv / 2), z: zHalf - WAIST, h: WAIST, t: Lv });
      // the well guard turns round at the half landing
      guard(Lu - land, w - 0.03, zHalf, Lu - land, Lv - w + 0.03, zHalf, HAND);
      if (e.open_end) {
        guard(Lu - 0.03, 0.03, zHalf, Lu - 0.03, Lv - 0.03, zHalf, GUARD);
        for (const tt of [0.15, Lv - 0.15]) out.posts.push({ a: at(Lu - 0.3, tt), b: at(Lu, tt), z: z0, h: zHalf - WAIST - z0, t: 0.3 });
      }
      if (e.open_side) guard(Lu - land, Lv - 0.03, zHalf, Lu, Lv - 0.03, zHalf, GUARD);
      // the landing at the end of the turn: the upper floor on the last turn; between turns, one more landing
      out.treads.push({ a: at(0, Lv / 2), b: at(land, Lv / 2), z: zTop - WAIST, h: WAIST, t: Lv });
      if (tn < turns - 1 && e.open_start) for (const tt of [0.15, Lv - 0.15]) out.posts.push({ a: at(0, tt), b: at(0.3, tt), z: z0, h: zTop - WAIST - z0, t: 0.3 });
      // an odd number of risers gives the return flight one step fewer: carry the landing out to meet its top step
      const reach = Lu - land - (back - 1) * tr;
      if (back >= 1 && reach > land + 0.01) out.treads.push({ a: at(land, Lv - w / 2), b: at(Math.min(Lu, reach), Lv - w / 2), z: zTop - WAIST, h: WAIST, t: w });
      i += n; zTurn = zTop;
    }
    // the top floor: a 42 in guard round the open edges of the stairwell (from atlaslib/fabric.py's guard lines)
    const z1 = z0 + e.risers * r;
    for (const g of e.guards || []) {
      if (g.level !== e.to_level) continue;
      const A = g.line_m[0], B = g.line_m[1];
      const s = (p) => (p[0] - o[0][0]) * uu[0] + (p[1] - o[0][1]) * uu[1], t = (p) => (p[0] - o[0][0]) * vv[0] + (p[1] - o[0][1]) * vv[1];
      guard(s(A), t(A), z1, s(B), t(B), z1, GUARD);
    }
    return out;
  }

  function buildBuilding(b, model, origin) {
    const g = new THREE.Group();
    const r = b.rect_km;
    g.position.set((r[0] - origin[0]) * 1000, 0, (r[2] - origin[1]) * 1000);
    const f = finishes(b.look);
    const info = { levels: [], designed: !!(model && model.levels && model.levels.length), finishes: f };
    if (!info.designed && isGround(b)) {
      // A road, street or lane (Jordan, 28 Nov 2026: "what is this thing I'm walking through?"): not a building but
      // paving, drawn flat on the deck in its map colour with a kerb line, and walked on (web/walk.js names it).
      const cat = window.adxiCat ? window.adxiCat(b) : null;
      const mat = T.simple || !LOOK() ? new THREE.MeshStandardMaterial({ color: cat ? new THREE.Color(cat.fill) : 0x4a4f57, roughness: 1 })
        : LOOK().surface(THREE, new THREE.MeshStandardMaterial({ color: cat ? new THREE.Color(cat.fill) : 0x4a4f57 }), "paving", T);
      const loc = (q) => [(q[0] - r[0]) * 1000, (q[1] - r[2]) * 1000];
      const parts = b.outline_km && !b.bays_km ? b.outline_km.map((o) => o.map(loc)) : (b.bays_km || [r]).map((q) => [[q[0], q[2]], [q[1], q[2]], [q[1], q[3]], [q[0], q[3]]].map(loc));
      for (const pts of parts) g.add(prism(pts, -0.03, 0.06, mat, new THREE.LineBasicMaterial({ color: 0xd8dde2 })));
      info.ground = true;
      return { group: g, info };
    }
    if (!info.designed) {
      // Not designed: its footprint (shaped outline with courtyards, or its box), in its map colour, dashed edges.
      const Lm = (r[1] - r[0]) * 1000, Wm = (r[3] - r[2]) * 1000;
      const h = typeof b.height_m === "number" ? b.height_m : 3;
      const cat = window.adxiCat ? window.adxiCat(b) : null;
      const mat = new THREE.MeshStandardMaterial({ color: cat ? new THREE.Color(cat.fill) : 0x6b7480, transparent: true, opacity: 0.55, roughness: 1 });
      const line = new THREE.LineDashedMaterial({ color: 0xb8c2cc, dashSize: Math.max(Lm, Wm) / 40, gapSize: Math.max(Lm, Wm) / 60 });
      const loc = (q) => [(q[0] - r[0]) * 1000, (q[1] - r[2]) * 1000];
      const parts = b.outline_km && !b.bays_km ? b.outline_km.map((o) => o.map(loc)) : (b.bays_km || [r]).map((q) => [[q[0], q[2]], [q[1], q[2]], [q[1], q[3]], [q[0], q[3]]].map(loc));
      const holes = (b.holes_km || []).map((o) => o.map(loc));
      for (const pts of parts) {
        const mine = holes.filter((hl) => inPoly(hl[0], pts));
        const box = prism(pts, 0, h, mat, line, mine);
        box.children[1].computeLineDistances();
        g.add(box);
      }
      info.placeholderHeight = typeof b.height_m !== "number";
      return { group: g, info };
    }
    const lv = model.levels.slice().sort((a, c) => a.z_m - c.z_m);
    const byId = Object.fromEntries(lv.map((l) => [l.id, l]));
    const matWall = new THREE.MeshStandardMaterial({ color: f.wall, roughness: 0.75, metalness: 0.05, side: THREE.DoubleSide });
    const matRoom = new THREE.MeshStandardMaterial({ color: f.wall, roughness: 0.8, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
    const matGlass = (LOOK() && LOOK().glassMaterial(THREE, T)) || new THREE.MeshStandardMaterial({ color: 0xa9d6ee, roughness: 0.1, metalness: 0.4, transparent: true, opacity: 0.35, side: THREE.DoubleSide });
    const matCore = new THREE.MeshStandardMaterial({ color: 0xe0a24a, roughness: 0.7 });
    const matSlab = new THREE.MeshStandardMaterial({ color: 0x8d949c, roughness: 0.9 });
    const matDoor = new THREE.MeshStandardMaterial({ color: 0x5fd39a, roughness: 0.6, transparent: true, opacity: 0.35, depthWrite: false });
    // Door frames, in the legend's door green; entrances brighter and lit, with a sign band over them, so they read from the street.
    const matFrame = new THREE.MeshStandardMaterial({ color: 0x3fbf7f, roughness: 0.6 });
    const matEntrance = new THREE.MeshStandardMaterial({ color: 0x3dff9a, emissive: 0x1d9c5a, emissiveIntensity: 0.9, roughness: 0.4 });
    const matLift = (LOOK() && LOOK().liftMaterial(THREE, T)) || new THREE.MeshStandardMaterial({ color: 0xe0a24a, roughness: 0.4, transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide });
    const matFix = new THREE.MeshStandardMaterial({ color: 0xc8d2dc, roughness: 0.9 });
    const matRoof = new THREE.MeshStandardMaterial({ color: f.greenRoof ? new THREE.Color(0x5f8f4e) : new THREE.Color(f.wall).multiplyScalar(0.82), roughness: 0.95 });
    const matYard = new THREE.MeshStandardMaterial({ color: 0x3e4955, roughness: 1 });
    const matGreen = new THREE.MeshStandardMaterial({ color: 0x4f7a45, roughness: 1 });
    const edge = new THREE.LineBasicMaterial({ color: 0x1b2633, transparent: true, opacity: 0.45 });
    const matRail = new THREE.MeshStandardMaterial({ color: 0x2b323a, roughness: 0.4, metalness: 0.6 });
    // lifts (Jordan, 28 Nov 2026: "that should look and work like an elevator"): concrete shaft, steel doors and cab
    const matLiftShaft = new THREE.MeshStandardMaterial({ color: 0xb9b4aa, roughness: 0.85 });
    const matLiftDoor = new THREE.MeshStandardMaterial({ color: 0xc9ced4, roughness: 0.25, metalness: 0.85 });
    const matLiftCab = new THREE.MeshStandardMaterial({ color: 0x9aa2ab, roughness: 0.35, metalness: 0.7, side: THREE.DoubleSide });
    const matLiftPanel = new THREE.MeshStandardMaterial({ color: 0x1d2630, emissive: 0x3fa9ff, emissiveIntensity: 0.8, roughness: 0.4 });
    matRoom.opacity = 0.85;
    // Material names (Unreal export, 17 Dec 2026): the Unreal importer swaps each one for a real material by this name.
    for (const [n, m] of Object.entries({ Wall: matWall, Room: matRoom, Glass: matGlass, Core: matCore, Slab: matSlab, Door: matDoor, Frame: matFrame,
      Entrance: matEntrance, Lift: matLift, Fixture: matFix, Roof: matRoof, Yard: matYard, Green: matGreen, Rail: matRail,
      LiftShaft: matLiftShaft, LiftDoor: matLiftDoor, LiftCab: matLiftCab, LiftPanel: matLiftPanel })) if (m && !m.name) m.name = n;
    // Realistic and Balanced looks: textured, physically based versions of the same materials (web/look3d.js)
    if (LOOK()) LOOK().dress(THREE, { wall: matWall, room: matRoom, glass: matGlass, core: matCore, slab: matSlab, frame: matFrame, entrance: matEntrance,
      lift: matLift, fix: matFix, roof: matRoof, yard: matYard, green: matGreen, rail: matRail,
      liftShaft: matLiftShaft, liftDoor: matLiftDoor, liftCab: matLiftCab, liftPanel: matLiftPanel }, f, T);
    const roomMat = matRoom, massMat = f.glass ? matGlass : matRoom;
    const fab = !!model.fabric;  // walls, doors, windows, stairs and slabs worked out from the rooms
    // Walls with their doorways cut out (the same walls Walk mode bumps into, web/walk.js).
    const cut = fab && window.adxiWalk ? window.adxiWalk.cutWalls(model) : {};
    // A lift: its shaft walls (static), and the parts that move: the cab, and two sliding door leaves on every floor.
    // Returns a rig whose set(z, at, open) moves them; web/walk.js runs the lifts and the viewer calls set() each frame.
    function liftRig(e, lg, byId, key) {
      const o = e.outline_m, ls = e.levels.map((id) => byId[id]).filter(Boolean).sort((a, c) => a.z_m - c.z_m);
      const cx = o.reduce((a, p) => a + p[0], 0) / o.length, cy = o.reduce((a, p) => a + p[1], 0) / o.length;
      const D = e.door_m, dh = e.door_height_m || 2.134, T_ = 0.15;
      const z0 = ls[0].z_m, zTop = ls[ls.length - 1].z_m + ls[ls.length - 1].height_m;
      const inward = (A, B) => { const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2, L = Math.hypot(cx - mx, cy - my) || 1; return [(cx - mx) / L, (cy - my) / L]; };
      const shaft = [], panels = [];
      let front = null;
      for (let i = 0; i < o.length; i++) {
        const A = o[i], B = o[(i + 1) % o.length], n = inward(A, B);
        const a = [A[0] + n[0] * T_ / 2, A[1] + n[1] * T_ / 2], b2 = [B[0] + n[0] * T_ / 2, B[1] + n[1] * T_ / 2];
        const onEdge = D && D.every((p) => Math.abs((B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])) / (Math.hypot(B[0] - A[0], B[1] - A[1]) || 1) < 0.05);
        if (!onEdge) { shaft.push({ a, b: b2, z: z0, h: zTop - z0, t: T_ }); continue; }
        front = { A, B, n };
      }
      const G = new THREE.Group();
      G.userData = { lift: key };
      const leaves = [];
      if (front && D) {
        const { A, B, n } = front, L = Math.hypot(B[0] - A[0], B[1] - A[1]), ux = (B[0] - A[0]) / L, uy = (B[1] - A[1]) / L;
        const pos = (p) => (p[0] - A[0]) * ux + (p[1] - A[1]) * uy, d0 = Math.min(pos(D[0]), pos(D[1])), d1 = Math.max(pos(D[0]), pos(D[1]));
        const at = (u, off) => [A[0] + ux * u + n[0] * off, A[1] + uy * u + n[1] * off];
        for (const [k, l] of ls.entries()) {
          const zf = l.z_m + 0.3, h = l.height_m;
          shaft.push({ a: at(0, T_ / 2), b: at(d0, T_ / 2), z: l.z_m, h, t: T_ }, { a: at(d1, T_ / 2), b: at(L, T_ / 2), z: l.z_m, h, t: T_ });
          shaft.push({ a: at(d0, T_ / 2), b: at(d1, T_ / 2), z: zf + dh, h: h - 0.3 - dh, t: T_ });                       // over the doors
          shaft.push({ a: at(d0 - 0.06, -0.02), b: at(d1 + 0.06, -0.02), z: zf + dh, h: 0.08, t: 0.06 });                  // steel head trim
          // the call button beside the doors, 42 in up, lit
          panels.push({ a: at(d1 + 0.18, -0.03), b: at(d1 + 0.3, -0.03), z: zf + 0.95, h: 0.22, t: 0.03 });
          // two leaves meeting in the middle; each slides back over the wall beside it as the doors open
          const half = (d1 - d0) / 2;
          leaves.push({ k, z: zf, h: dh, base: [at(d0, T_ / 2), at(d0 + half, T_ / 2)], dir: [-ux * half, -uy * half] });
          leaves.push({ k, z: zf, h: dh, base: [at(d0 + half, T_ / 2), at(d1, T_ / 2)], dir: [ux * half, uy * half] });
        }
      }
      const sm = boxes(shaft, matLiftShaft), pm = boxes(panels, matLiftPanel);
      if (sm) lg.add(sm);
      if (pm) lg.add(pm);
      // the cab: floor, ceiling, back and side walls, a handrail and the floor panel, all as one moving group
      const cab = new THREE.Group();
      const inner = o.map((p) => [cx + (p[0] - cx) * 0.86, cy + (p[1] - cy) * 0.86]);
      const parts = [];
      for (let i = 0; i < inner.length; i++) {
        const A = inner[i], B = inner[(i + 1) % inner.length];
        const isFront = front && Math.hypot((A[0] + B[0]) / 2 - (front.A[0] + front.B[0]) / 2, (A[1] + B[1]) / 2 - (front.A[1] + front.B[1]) / 2) < 0.6;
        if (!isFront) parts.push({ a: [A[0] - cx, A[1] - cy], b: [B[0] - cx, B[1] - cy], z: 0, h: 2.4, t: 0.05 });
      }
      const cabFloor = prism(inner.map((p) => [p[0] - cx, p[1] - cy]), -0.12, 0.12, matLiftCab, null);
      const cabRoof = prism(inner.map((p) => [p[0] - cx, p[1] - cy]), 2.4, 0.08, matLiftCab, null);
      const walls = boxes(parts, matLiftCab);
      cab.add(cabFloor, cabRoof);
      if (walls) cab.add(walls);
      if (front) {   // the floor panel on the wall beside the doors, inside
        const { n } = front, mx = (front.A[0] + front.B[0]) / 2 - cx, my = (front.A[1] + front.B[1]) / 2 - cy;
        const pn = boxes([{ a: [mx * 0.8 + n[0] * 0.15 + (front.B[0] - front.A[0]) * 0.32, my * 0.8 + n[1] * 0.15 + (front.B[1] - front.A[1]) * 0.32],
          b: [mx * 0.8 + n[0] * 0.15 + (front.B[0] - front.A[0]) * 0.38, my * 0.8 + n[1] * 0.15 + (front.B[1] - front.A[1]) * 0.38], z: 0.9, h: 0.5, t: 0.04 }], matLiftPanel);
        if (pn) cab.add(pn);
      }
      cab.position.set(cx, ls[0].z_m + 0.3, cy);
      G.add(cab);
      const lm = leaves.length ? new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), matLiftDoor, leaves.length) : null;
      if (lm) G.add(lm);
      lg.add(G);
      const tops = ls.map((l) => l.z_m + 0.3), o3 = new THREE.Object3D();
      let last = "";
      const set = (z, at, open) => {
        const sig = z.toFixed(3) + "|" + at + "|" + open.toFixed(2);
        if (sig === last) return;
        last = sig;
        cab.position.y = z;
        if (!lm) return;
        leaves.forEach((lv2, i) => {
          const f = lv2.k === at ? open : 0, a = lv2.base[0], b3 = lv2.base[1];
          const ax = a[0] + lv2.dir[0] * f, ay = a[1] + lv2.dir[1] * f, bx = b3[0] + lv2.dir[0] * f, by = b3[1] + lv2.dir[1] * f;
          o3.position.set((ax + bx) / 2, lv2.z + lv2.h / 2, (ay + by) / 2);
          o3.rotation.set(0, -Math.atan2(by - ay, bx - ax), 0);
          o3.scale.set(Math.max(Math.hypot(bx - ax, by - ay), 0.01), lv2.h, 0.05);
          o3.updateMatrix();
          lm.setMatrixAt(i, o3.matrix);
        });
        lm.instanceMatrix.needsUpdate = true;
        lm.computeBoundingSphere();
      };
      set(tops[0], 0, 0);
      return { key, set, tops };
    }
    info.entrances = 0;
    const liftEls = [];
    for (const l of lv) {
      const lg = new THREE.Group();
      lg.userData = { id: l.id, name: l.name, z: l.z_m, h: l.height_m };
      const on = (e) => (e.levels || [e.level]).includes(l.id);
      const els = (model.elements || []).filter(on);
      if (fab) {
        // A building with its fabric: floors, walls, doors, window panes and stairs instead of room volumes.
        const wallIt = [], frameIt = [], entIt = [], paneIt = [], treadIt = [], railIt = [], stairSlab = [], stairRail = [];
        const fl = l.z_m + 0.3, c = cut[l.id] || { walls: [], gaps: [] };
        for (const s of c.walls) wallIt.push({ a: [s.ax, s.ay], b: [s.bx, s.by], z: fl, h: Math.max((s.h || l.height_m) - 0.3, 0.1), t: s.t });
        for (const gp of c.gaps) {
          const d = gp.door, wallTop = Math.max((gp.wallH || l.height_m) - 0.3, 0.1), dh = Math.min(d.h, wallTop);
          const A = [gp.ax, gp.ay], B = [gp.bx, gp.by], L = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1;
          const ux = (B[0] - A[0]) / L, uy = (B[1] - A[1]) / L, at = (u) => [A[0] + ux * u, A[1] + uy * u];
          if (wallTop - dh > 0.05) wallIt.push({ a: A, b: B, z: fl + dh, h: wallTop - dh, t: gp.t });   // wall over the doorway
          if (d.kind !== "door") continue;                                                              // an opening: just the gap
          const ent = /entrance|outside/i.test(d.name), list = ent ? entIt : frameIt, fw = ent ? 0.15 : 0.08, depth = gp.t + 0.06;
          // the frame sits round the opening, on the wall, so the doorway keeps its full width and height
          list.push({ a: at(-fw), b: A, z: fl, h: dh, t: depth }, { a: B, b: at(L + fw), z: fl, h: dh, t: depth });   // jambs
          list.push({ a: at(-fw), b: at(L + fw), z: fl + dh, h: Math.min(fw, Math.max(wallTop - dh, 0.01)), t: depth });  // head
          if (ent) {
            entIt.push({ a: at(-0.3), b: at(L + 0.3), z: fl + dh + 0.1, h: Math.min(0.5, Math.max(wallTop - dh - 0.15, 0.1)), t: gp.t + 0.2 });  // lit sign band
            entIt.push({ a: A, b: B, z: fl - 0.28, h: 0.3, t: gp.t + 1.2 });                                   // threshold step
            // a canopy over the street side, 10 ft (3 m) deep, so the way in shows from the street and from above
            const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2, slabs = els.filter((e) => e.type === "slab");
            const indoors = (x, y) => slabs.some((e) => inPoly([x, y], e.outline_m) && !(e.holes_m || []).some((h) => inPoly([x, y], h)));
            const sg = indoors(mx - uy * 1.5, my + ux * 1.5) ? -1 : 1, nx = -uy * sg, ny = ux * sg;
            entIt.push({ a: [A[0] - ux * 0.6 + nx * 1.6, A[1] - uy * 0.6 + ny * 1.6], b: [B[0] + ux * 0.6 + nx * 1.6, B[1] + uy * 0.6 + ny * 1.6], z: fl + dh + 0.15, h: 0.15, t: 3 });
            info.entrances++;
            (info.entranceAt = info.entranceAt || []).push([mx + nx * 1.6, my + ny * 1.6]);
          }
        }
        // no window pane across a doorway: a pane whose middle is within its half-width (plus 4 in) of a door gap is left out
        const inDoorway = (pa, pb) => {
          const mx = (pa[0] + pb[0]) / 2, my = (pa[1] + pb[1]) / 2, half = Math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / 2 + 0.1;
          return c.gaps.some((gp) => {
            const dx = gp.bx - gp.ax, dy = gp.by - gp.ay, l2 = dx * dx + dy * dy || 1;
            const f = Math.max(0, Math.min(1, ((mx - gp.ax) * dx + (my - gp.ay) * dy) / l2));
            return Math.hypot(mx - gp.ax - dx * f, my - gp.ay - dy * f) < half;
          });
        };
        for (const e of els) {
          // stairwells, lift shafts and courtyards are holes; a sliver where two rooms almost meet is floor, not a seam
          if (e.type === "slab") lg.add(prism(e.outline_m, l.z_m, e.thickness_m || 0.3, matSlab, null, (e.holes_m || []).filter((h) => !window.adxiWalk || window.adxiWalk.holeWidth(h) >= 0.5)));
          else if (e.type === "windows") for (const q of e.lines_m) {
            const A = [q[0], q[1]], B = [q[2], q[3]], n = q[4], L = Math.hypot(B[0] - A[0], B[1] - A[1]);
            for (let i = 0; i < n; i++) {
              const s0 = n > 1 ? i * (L - e.pane_width_m) / (n - 1) : (L - e.pane_width_m) / 2, f0 = s0 / L, f1 = (s0 + e.pane_width_m) / L;
              const pa = [A[0] + (B[0] - A[0]) * f0, A[1] + (B[1] - A[1]) * f0], pb = [A[0] + (B[0] - A[0]) * f1, A[1] + (B[1] - A[1]) * f1];
              if (!inDoorway(pa, pb)) paneIt.push({ a: pa, b: pb, z: l.z_m + 0.3 + e.sill_m, h: e.head_m - e.sill_m, t: 0.36 });
            }
          }
          else if (e.type === "stair") {
            const sp = stairParts(e, l.z_m + 0.3);
            treadIt.push(...sp.treads, ...sp.posts.filter((x) => x.t > 0.1));
            railIt.push(...sp.posts.filter((x) => x.t <= 0.1));
            stairSlab.push(...sp.slabs); stairRail.push(...sp.rails);
          }
          else if (e.type === "lift" && e.levels && e.levels[0] === l.id) liftEls.push([e, lg]);
          else if (e.outdoor) lg.add(prism(e.outline_m, l.z_m - 0.02, 0.12, /garden|park|courtyard|green/i.test(e.name) ? matGreen : matYard, null));
          else if (e.type === "fixture" && e.outline_m) {
            // pads and markings flush with the floor, doors and gates full height, counters and machines waist high (web/walk.js)
            const fh = window.adxiWalk ? window.adxiWalk.fixtureHeight(e, l.height_m) : Math.min(e.height_m || 1.1, l.height_m);
            // A door named in the plan (an airlock's inner door, a craft door) is shown by the green door the fabric cuts in
            // the wall; drawing a second, free-standing frame put a dark steel portal in front of doorways (Jordan, 28 Nov
            // 2026: "are you still putting shit in front of doorways?"). So door fixtures are no longer drawn.
            if (window.adxiWalk && window.adxiWalk.isDoorFixture(e)) continue;
            const fr = false;
            if (fr) {   // a door standing open: jambs and a head, in steel
              for (const j of fr.jambs) lg.add(prism(j, l.z_m + 0.3, fh, matLiftDoor, edge));
              lg.add(prism(fr.head, l.z_m + 0.3 + fh - Math.min(0.6, fh * 0.1), Math.min(0.6, fh * 0.1), matLiftDoor, edge));
            } else lg.add(prism(e.outline_m, l.z_m + 0.3, fh, matFix, fh > 0.1 ? edge : null));
          }
        }
        for (const m of [boxes(wallIt, matWall), boxes(frameIt, matFrame), boxes(entIt, matEntrance), boxes(paneIt, matGlass), boxes(treadIt, matCore), boxes(railIt, matRail), slopes(stairSlab, matCore), slopes(stairRail, matRail)]) if (m) lg.add(m);
        if (LOOK()) LOOK().trim(THREE, lg, { level: l, els, walls: c.walls, treads: treadIt, byId }, T);   // baseboards, ceiling lights, lift frame, tread plates
        g.add(lg);
        info.levels.push(lg);
        continue;
      }
      for (const e of els) {
        if (e.type === "mass") {
          // A mass spans its levels; draw its part on this level so levels can be hidden one by one.
          lg.add(prism(e.outline_m, l.z_m, l.height_m, massMat, edge));
        } else if (e.outdoor) {
          // yards, aprons, gardens: flat ground, not a room
          lg.add(prism(e.outline_m, l.z_m - 0.02, 0.12, /garden|park|courtyard|green/i.test(e.name) ? matGreen : matYard, null));
        } else if ((e.type === "room" || e.type === "zone") && e.full_height) {
          // one tall hall through several levels: draw it once, from its lowest level to the top of its highest
          const ls = (e.levels || []).map((id) => byId[id]).filter(Boolean).sort((a, c) => a.z_m - c.z_m);
          if (ls[0] && ls[0].id === l.id) {
            const top = ls[ls.length - 1].z_m + ls[ls.length - 1].height_m;
            lg.add(prism(e.outline_m, l.z_m, 0.3, matSlab, null));
            lg.add(prism(e.outline_m, l.z_m + 0.3, top - l.z_m - 0.3, roomMat, edge));
          }
        } else if (e.type === "room" || e.type === "zone") {
          lg.add(prism(e.outline_m, l.z_m, 0.3, matSlab, null));                      // floor
          lg.add(prism(e.outline_m, l.z_m + 0.3, l.height_m - 0.3, roomMat, edge));   // room volume
        } else if (e.type === "core") {
          lg.add(prism(e.outline_m, l.z_m, l.height_m, matCore, edge));
        } else if (e.type === "fixture" && e.outline_m) {
          if (window.adxiWalk && window.adxiWalk.isDoorFixture(e)) continue;   // see above: no frames in front of doors
          const fh = window.adxiWalk ? window.adxiWalk.fixtureHeight(e, l.height_m) : Math.min(e.height_m || 1.1, l.height_m);
          lg.add(prism(e.outline_m, l.z_m + 0.3, fh, matFix, fh > 0.1 ? edge : null));
        } else if (e.type === "wall" && e.line_m) {
          lg.add(wallBox(e.line_m, l.z_m, e.height_m || l.height_m, e.thickness_m || 0.3, matWall));
        } else if ((e.type === "door" || e.type === "opening") && e.line_m) {
          lg.add(wallBox(e.line_m, l.z_m + 0.3, Math.min(e.height_m || 3, l.height_m), 0.5, matDoor));
        }
      }
      g.add(lg);
      info.levels.push(lg);
    }
    if (liftEls.length) info.lifts = liftEls.map(([e, lg]) => liftRig(e, lg, byId, (b.uid || b.id) + "|" + e.id));
    // Roof: on top of every element's highest level.
    const tops = {};
    for (const e of model.elements || []) {
      if (!e.outline_m || e.outdoor || !["room", "zone", "core", "mass"].includes(e.type)) continue;
      const ls = (e.levels || [e.level]).map((id) => byId[id]).filter(Boolean);
      if (!ls.length) continue;
      const top = ls.reduce((a, c) => (c.z_m + c.height_m > a.z_m + a.height_m ? c : a));
      if (top.z_m + top.height_m <= 0) continue;
      (tops[top.id] = tops[top.id] || []).push(e);
    }
    for (const [id, list] of Object.entries(tops)) {
      const l = byId[id];
      const rg = new THREE.Group(); rg.userData = { roofOf: id };
      for (const e of list) rg.add(prism(e.outline_m, l.z_m + l.height_m, 0.4, matRoof, null));
      info.levels.find((x) => x.userData.id === id).add(rg);
    }
    // Furniture in every room (Jordan, 28 Nov 2026), worked out by atlaslib/furnish.py, drawn by web/furnish3d.js.
    if (FURN && window.adxiFurnish && model.furniture_catalog) {
      info.furniture = window.adxiFurnish.build(THREE, model, info.levels);
      for (const fg of info.furniture.groups) fg.visible = window.adxiFurnish.on();
      if (LOOK()) LOOK().dressFurniture(THREE, info.furniture.groups, T);   // real surfaces, bevels, no shadow casting
    }
    // Lights the look text names (the Harbourmaster's "green and red navigation lights"), on the top level so the
    // level cut hides them with it.
    if (LOOK() && info.levels.length) {
      const topL = info.levels[info.levels.length - 1];
      info.navLights = LOOK().navLights(THREE, topL, model, b.look, T);
    }
    return { group: g, info };
  }

  // ---- What to show: one building, or every building in a precinct or block.
  function scope() {
    const h = location.hash.replace(/^#\/?/, "");
    const [kind, a, b] = h.split("/").map(decodeURIComponent);
    if (kind === "building" && IX.buildings[a]) return { kind, title: IX.buildings[a].name, buildings: [IX.buildings[a]], precinct: IX.precincts[IX.buildings[a].precinct_uid] };
    if ((kind === "precinct" || kind === "street") && IX.precincts[a]) { const p = IX.precincts[a]; return { kind: "precinct", title: `${p.id} ${p.name}`, buildings: p.buildings || [], precinct: p, area: p.bbox_km }; }
    if (kind === "block" && IX.precincts[a]) {
      const p = IX.precincts[a], blk = (p.blocks || []).find((q) => q.id === b);
      return { kind, title: blk ? blk.name || blk.id : b, buildings: (p.buildings || []).filter((x) => (x.blocks || [x.block]).includes(b)), precinct: p, area: blk && blk.cell_km };
    }
    return null;
  }

  // ---- The viewer window.
  let state = null;
  async function open() {
    const sc = scope();
    if (!sc) return;
    close();
    const ov = document.createElement("div");
    ov.className = "v3d";
    ov.innerHTML = `<div class="v3d-bar"><b>3D · ${esc(sc.title)}</b>
      <span class="v3d-modes"><button data-m="orbit" class="on" title="Drag to turn, scroll or pinch to zoom, right-drag to pan">Orbit</button><button data-m="walk" title="Walk as a person: W A S D or arrow keys to move, Shift to run, keys 1 / 5 / 0 for 1×, 5× or 10× speed, drag to look. Use the stairs, or stand in a lift and press E (up) or Q (down)">Walk</button></span>
      <label class="v3d-cut" hidden>Show up to <select></select></label>
      <button class="v3d-x" title="Close the 3D view">✕</button></div>
      <div class="v3d-stage"><div class="v3d-msg">Loading 3D…</div></div>
      <div class="v3d-key"></div>
      <div class="v3d-hud" hidden></div>
      <div class="v3d-walkpad" hidden><button data-k="f">▲</button><button data-k="l">◀</button><button data-k="b">▼</button><button data-k="r">▶</button><button data-k="run" class="v3d-run" title="Run (Shift)">Run</button><button data-s="1" class="v3d-run on" title="Normal pace (1)">1×</button><button data-s="5" class="v3d-run" title="5 times faster (5)">5×</button><button data-s="10" class="v3d-run" title="10 times faster (0)">10×</button><button data-k="u" title="In a lift: up a floor (E)">Lift ↑</button><button data-k="d" title="In a lift: down a floor (Q)">Lift ↓</button></div>`;
    document.body.append(ov);
    ov.querySelector(".v3d-x").onclick = close;
    if (FAST) ov.querySelector(".v3d-modes").hidden = true;   // fast mode: Orbit only, no Walk
    T = LOOK() ? LOOK().tier(LOOK().current()) : { simple: true };
    FURN = !FAST && sc.kind === "building";
    if (LOOK()) ov.querySelector(".v3d-x").before(LOOK().picker(() => open()));   // a new look rebuilds the view
    state = { ov, keys: {}, stop: false, speed: 1 };
    try { await lib(); } catch (e) { ov.querySelector(".v3d-msg").textContent = "Couldn't load the 3D library. Check the connection and try again."; return; }
    if (!T.simple) try { await LOOK().lib(); } catch (e) { T = { simple: true }; }   // no effects library: fall back to the Simple look
    if (!state || state.ov !== ov) return;
    ov.querySelector(".v3d-msg").remove();
    const stage = ov.querySelector(".v3d-stage");
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(devicePixelRatio, FAST ? 1.25 : 2));
    renderer.setSize(stage.clientWidth, stage.clientHeight);
    stage.append(renderer.domElement);
    const scene = new THREE.Scene();
    if (T.simple) {   // the Simple look: flat light (Realistic and Balanced light the scene in web/look3d.js)
      scene.background = new THREE.Color(0x0b1a2c);
      scene.add(new THREE.HemisphereLight(0xdfefff, 0x2a3440, 1.1));
      scene.add(new THREE.AmbientLight(0xffffff, 0.45));   // so ceilings, stair undersides and rooms indoors aren't black
      const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-400, 800, -300); scene.add(sun);
    }

    // Origin: the bow-port corner of the area (or of the building).
    const rects = sc.buildings.filter((b) => b.rect_km).map((b) => b.rect_km);
    const ar = sc.area || (rects.length ? [Math.min(...rects.map((r) => r[0])), Math.max(...rects.map((r) => r[1])), Math.min(...rects.map((r) => r[2])), Math.max(...rects.map((r) => r[3]))] : null);
    if (!ar) { stage.innerHTML = `<div class="v3d-msg">Nothing here has a footprint yet.</div>`; return; }
    const origin = [ar[0], ar[2]];
    const Lm = (ar[1] - ar[0]) * 1000, Wm = (ar[3] - ar[2]) * 1000;

    // Ground: the precinct or block area, and streets at their stored widths.
    const pad = sc.kind === "building" ? Math.max(Lm, Wm) * 0.25 : 0;
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(Lm + pad * 2, Wm + pad * 2), T.simple ? new THREE.MeshStandardMaterial({ color: 0x24303c, roughness: 1 })
      : LOOK().surface(THREE, new THREE.MeshStandardMaterial({ color: 0x5f6164 }), "paving", T));
    ground.rotation.x = -Math.PI / 2; ground.position.set(Lm / 2, -0.05, Wm / 2); scene.add(ground);
    const p = sc.precinct;
    if (p && p.shape_km && sc.kind !== "building") {
      const pts = p.shape_km.map((q) => [(q[0] - origin[0]) * 1000, (q[1] - origin[1]) * 1000]);
      scene.add(prism(pts, -0.04, 0.02, T.simple ? new THREE.MeshStandardMaterial({ color: 0x2c3a47, roughness: 1 }) : LOOK().surface(THREE, new THREE.MeshStandardMaterial({ color: 0x84858a }), "paving", T), new THREE.LineBasicMaterial({ color: 0x6fd0ff })));
    }
    for (const st of (p && p.streets) || []) {
      if (!st.rect_km) continue;
      const q = st.rect_km.map((v, i) => (v - origin[i < 2 ? 0 : 1]) * 1000);
      const x0 = Math.max(q[0], -pad), x1 = Math.min(q[1], Lm + pad), y0 = Math.max(q[2], -pad), y1 = Math.min(q[3], Wm + pad);
      if (x1 <= x0 || y1 <= y0) continue;
      const sc2 = window.adxiStreetCat ? window.adxiStreetCat(st) : null;
      const stMat = new THREE.MeshStandardMaterial({ color: sc2 ? new THREE.Color(sc2.fill) : 0x3b4450, roughness: 1 });
      scene.add(prism([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], -0.02, 0.03, T.simple ? stMat : LOOK().surface(THREE, stMat, "asphalt", T), null));
    }

    // Buildings.
    const built = [];
    for (const b of sc.buildings) {
      if (!b.rect_km) continue;
      const model = window.adxiGetModel ? await window.adxiGetModel(b.uid) : null;
      if (!state || state.ov !== ov) return;
      const r = buildBuilding(b, model, origin);
      scene.add(r.group);
      built.push({ b, model, ...r });
    }

    // Entrance markers for Orbit: a green pin over every way in, big enough to find from far off (hidden in Walk).
    const pins = new THREE.Group();
    const pinMat = new THREE.MeshBasicMaterial({ color: 0x3dff9a });
    for (const x of built) {
      const top = x.info.levels.reduce((h, l) => Math.max(h, l.userData.z + l.userData.h), 0);
      for (const [px, py] of x.info.entranceAt || []) {
        const pin = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 12), pinMat);
        pin.rotation.x = Math.PI;   // point down at the door
        pin.position.set(x.group.position.x + px, top + 1, x.group.position.z + py);
        pin.userData.base = top;
        pins.add(pin);
      }
    }
    scene.add(pins);

    // Level cut (one building with levels): hide the levels above the chosen one to look inside.
    const one = sc.kind === "building" && built[0] && built[0].info.levels.length ? built[0] : null;
    if (one) {
      const cut = ov.querySelector(".v3d-cut"), sel = cut.querySelector("select");
      cut.hidden = false;
      sel.innerHTML = `<option value="all">All levels</option>` + one.info.levels.slice().reverse().map((l) => `<option value="${esc(l.userData.id)}">${esc(String(l.userData.name || l.userData.id).split("·")[0].trim())}</option>`).join("");
      sel.onchange = () => {
        const z = sel.value === "all" ? Infinity : one.info.levels.find((l) => l.userData.id === sel.value).userData.z;
        one.info.levels.forEach((l) => { l.visible = l.userData.z <= z; l.children.forEach((c) => { if (c.userData.roofOf) c.visible = sel.value === "all" || l.userData.z < z; }); });
      };
    }

    // Furniture button: show or hide every room's furniture (remembered on this device).
    const furn = built.filter((x) => x.info.furniture && x.info.furniture.items);
    if (furn.length && window.adxiFurnish) {
      const fb = document.createElement("button");
      fb.className = "v3d-furn" + (window.adxiFurnish.on() ? " on" : "");
      const n = furn.reduce((k, x) => k + x.info.furniture.items, 0);
      fb.textContent = "Furniture";
      fb.title = `Show or hide the furniture in every room (${n.toLocaleString()} pieces, set out by the rules in data/furniture.json)`;
      fb.onclick = () => {
        const v = !window.adxiFurnish.on();
        window.adxiFurnish.set(v);
        fb.classList.toggle("on", v);
        for (const x of furn) for (const g of x.info.furniture.groups) g.visible = v;
      };
      ov.querySelector(".v3d-x").before(fb);
    }

    // Key: what the colours mean, and what is missing.
    const designed = built.filter((x) => x.info.designed), notDesigned = built.filter((x) => !x.info.designed && !x.info.ground);
    const roads = built.filter((x) => x.info.ground);
    const f = built[0] ? built[0].info.finishes : null;
    ov.querySelector(".v3d-key").innerHTML = [
      sc.kind === "building" && f ? (f.fromLook ? `Finishes from the Architecture "look": ${esc(f.names.join(", "))}.` : `No finishes in the Architecture "look" yet, so walls are plain grey.`) : "",
      designed.length ? `${T.simple ? `<span class="sw core"></span>stairs and lifts` : `<span class="sw core"></span>lifts (stairs are concrete)`} <span class="sw door"></span>doors${built.some((x) => x.info.entrances) ? ` <span class="sw entrance"></span>entrances (${built.reduce((n, x) => n + (x.info.entrances || 0), 0)})` : ""}` : "",
      notDesigned.length ? `Footprints are coloured by use, as on the map legend. <span class="sw none"></span>${notDesigned.length === built.length && sc.kind === "building" ? "No plan yet: footprint only" : `${notDesigned.length} of ${built.length - roads.length} buildings have no plan yet (footprint only)`}${notDesigned.some((x) => x.info.placeholderHeight) ? ", flat where no height is set" : ""}.` : "",
      roads.length ? `Roads, streets and lanes are paving (${roads.length}).` : "",
    ].filter(Boolean).join(" · ");

    // Camera and controls.
    const size = Math.max(Lm, Wm, 50);
    const camera = new THREE.PerspectiveCamera(50, stage.clientWidth / stage.clientHeight, 0.3, size * 20);
    camera.position.set(-size * 0.55, size * 0.6, Wm + size * 0.55);
    const orbit = new Orbit(camera, renderer.domElement);
    orbit.target.set(Lm / 2, 0, Wm / 2);
    orbit.maxPolarAngle = Math.PI * 0.495;
    orbit.update();
    // Realistic and Balanced: the deck's light, shadows, haze and finish (web/look3d.js)
    const look = T.simple ? null : LOOK().stage({ THREE, renderer, scene, camera, sc, area: [Lm, Wm], size, t: T, stage });
    if (look) look.shadows();
    // furniture is drawn only when the camera is near its building (walls hide it from farther off anyway)
    const furnNear = LOOK() ? LOOK().furnitureNear(THREE, built, T) : null;
    // Walk: a person on the floor (web/walk.js): walls and windows stop you, doors let you through, gravity holds
    // you down, stairs carry you up and down, lifts change floors. Orbit stays the free camera.
    let mode = "orbit", walker = null, liftNote = 0;
    state.walker = () => walker;
    state.scene = scene; state.camera = camera; state.renderer = renderer; state.orbit = orbit;   // for tests and screenshots
    const hud = ov.querySelector(".v3d-hud");
    const startWalk = () => {
      if (!walker && window.adxiWalk) walker = window.adxiWalk.make(built.map((x) => ({ b: x.b, model: x.model, gx: x.group.position.x, gz: x.group.position.z, furniture: !!x.info.furniture })));
      if (!walker) return;
      walker.start([-8, Wm / 2, Math.PI / 2]);
      camera.near = 0.05; camera.updateProjectionMatrix();   // close up to a wall without seeing through it
    };
    ov.querySelectorAll(".v3d-modes button").forEach((bt) => bt.onclick = () => {
      mode = bt.dataset.m;
      ov.querySelectorAll(".v3d-modes button").forEach((x) => x.classList.toggle("on", x === bt));
      orbit.enabled = mode === "orbit";
      ov.querySelector(".v3d-walkpad").hidden = hud.hidden = mode !== "walk";
      if (mode === "walk") startWalk();
      else { camera.near = 0.3; camera.updateProjectionMatrix(); camera.position.set(-size * 0.55, size * 0.6, Wm + size * 0.55); orbit.update(); }
    });
    // Walk: drag to look.
    let drag = null;
    renderer.domElement.addEventListener("pointerdown", (e) => { if (mode === "walk") drag = [e.clientX, e.clientY]; });
    addEventListener("pointerup", () => (drag = null));
    renderer.domElement.addEventListener("pointermove", (e) => {
      if (mode !== "walk" || !drag || !walker) return;
      const me = walker.me;
      me.yaw -= (e.clientX - drag[0]) * 0.005; me.pitch = Math.max(-1.4, Math.min(1.4, me.pitch - (e.clientY - drag[1]) * 0.005));
      drag = [e.clientX, e.clientY];
    });
    const lift = (d) => { if (walker && !walker.lift(d)) liftNote = performance.now(); };
    const setSpeed = (s) => { state.speed = s; ov.querySelectorAll(".v3d-walkpad button[data-s]").forEach((x) => x.classList.toggle("on", +x.dataset.s === s)); };
    ov.querySelectorAll(".v3d-walkpad button[data-s]").forEach((bt) => (bt.onclick = () => setSpeed(+bt.dataset.s)));
    state.onKey = (e, down) => {
      if (e.key === "Escape" && down) return close();
      if (e.key === "Shift") state.keys.shift = down;
      const k = { w: "f", arrowup: "f", s: "b", arrowdown: "b", a: "l", arrowleft: "l", d: "r", arrowright: "r" }[e.key.toLowerCase()];
      if (k) { state.keys[k] = down; e.preventDefault(); }
      if (down && !e.repeat && mode === "walk" && { "1": 1, "5": 5, "0": 10 }[e.key]) setSpeed({ "1": 1, "5": 5, "0": 10 }[e.key]);
      if (down && !e.repeat && mode === "walk" && e.key.toLowerCase() === "e") lift(1);
      if (down && !e.repeat && mode === "walk" && e.key.toLowerCase() === "q") lift(-1);
    };
    ov.querySelectorAll(".v3d-walkpad button").forEach((bt) => {
      const k = bt.dataset.k;
      if (!k) return;
      if (k === "u" || k === "d") { bt.onclick = () => lift(k === "u" ? 1 : -1); return; }
      if (k === "run") { bt.onclick = () => { state.runLock = !state.runLock; bt.classList.toggle("on", state.runLock); }; return; }
      bt.onpointerdown = () => (state.keys[k] = true);
      bt.onpointerup = bt.onpointerleave = bt.onpointercancel = () => (state.keys[k] = false);
    });
    // the lift's floor panel, shown while you stand in a cab: one lit button per floor it serves
    const panel = document.createElement("div");
    panel.className = "v3d-liftpanel";
    panel.hidden = true;
    hud.after(panel);
    let panelSig = "";
    const showPanel = () => {
      const pnl = walker.liftPanel();
      const sig = pnl ? pnl.key + "|" + pnl.at + "|" + pnl.target : "";
      if (sig === panelSig) return;
      panelSig = sig;
      panel.hidden = !pnl;
      if (!pnl) { panel.innerHTML = ""; return; }
      panel.innerHTML = `<div class="v3d-liftpanel-h">Lift · pick a floor</div>` + pnl.floors.map((f, i) => ({ f, i })).reverse().map(({ f, i }) =>
        `<button data-f="${i}" class="${i === pnl.target ? "go" : ""}${i === pnl.at && pnl.target === null ? " here" : ""}">${esc(f.replace(/^Level\s*/i, ""))}</button>`).join("");
      panel.querySelectorAll("button").forEach((bt) => (bt.onclick = () => walker.goFloor(+bt.dataset.f)));
    };
    const showHud = (now) => {
      showPanel();
      const L = walker.where(), inLift = walker.inLift(), call = walker.liftCall(), pnl = walker.liftPanel();
      const ground = L ? null : walker.ground && walker.ground();
      const where = L ? esc(String(L.name).split("·")[0].trim()) : "Outside" + (ground ? " · " + esc(ground) : "");
      const tip = inLift ? (pnl && pnl.moving ? `Going to ${esc(pnl.floors[pnl.target])}…` : "In the lift: pick a floor on the panel (or E up, Q down)")
        : call ? (call.here ? "The lift is here: step in" : "Lift called: the doors open when it arrives")
        : now - liftNote < 2500 ? "Step into a lift to use it, or walk up the stairs"
        : L ? "Walls and windows stop you. Walk through doors (green frames); take the stairs or a lift to change floors"
        : "Walk to a bright green entrance to go in";
      const html = `<b>${where}</b> · ${tip}`;
      if (hud.innerHTML !== html) hud.innerHTML = html;
    };
    // the walk tip sits just under the bar, which wraps to more rows on a phone
    const placeHud = () => { hud.style.top = ov.querySelector(".v3d-bar").offsetHeight + 12 + "px"; };
    placeHud();
    state.resize = () => { placeHud(); renderer.setSize(stage.clientWidth, stage.clientHeight); camera.aspect = stage.clientWidth / stage.clientHeight; camera.updateProjectionMatrix(); if (look) look.resize(); };
    addEventListener("resize", state.resize);
    let last = performance.now();
    const tick = (now) => {
      if (!state || state.ov !== ov) { if (look) look.dispose(); renderer.dispose(); return; }
      const dt = Math.min(0.1, (now - last) / 1000); last = now;
      if (walker) {   // the lifts: where each cab is and how far its doors are open (web/walk.js runs them)
        const st = walker.lifts();
        for (const x of built) for (const rg of x.info.lifts || []) { const q = st[rg.key]; if (q) rg.set(q.z, q.at, q.open); }
      }
      if (mode === "walk" && walker) {
        const k = state.keys, me = walker.step(dt, { f: k.f, b: k.b, l: k.l, r: k.r, run: k.shift || state.runLock, speed: state.speed });
        camera.position.set(me.x, walker.eye(), me.z);
        camera.lookAt(me.x + Math.sin(me.yaw) * Math.cos(me.pitch), walker.eye() + Math.sin(me.pitch), me.z + Math.cos(me.yaw) * Math.cos(me.pitch));
        showHud(now);
      } else orbit.update();
      pins.visible = mode !== "walk";
      if (pins.visible) for (const pin of pins.children) {
        const k = Math.max(1.5, camera.position.distanceTo(pin.position) / 45);   // about the same size on screen at any zoom
        pin.scale.set(k, k * 2.2, k);
        pin.position.y = pin.userData.base + k * 1.3;
      }
      if (furnNear) furnNear(camera);
      if (look) { look.follow(camera.position.x, camera.position.z, mode === "walk" && !!walker); look.render(); }   // shadows follow you in Walk
      else renderer.render(scene, camera);
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  function close() {
    if (!state) return;
    removeEventListener("resize", state.resize);
    state.ov.remove();
    state = null;
  }
  addEventListener("keydown", (e) => state && state.onKey && state.onKey(e, true));
  addEventListener("keyup", (e) => state && state.onKey && state.onKey(e, false));
  addEventListener("hashchange", close);

  // ---- The 3D button on building, block and precinct maps.
  function addButton() {
    const h = location.hash.replace(/^#\/?/, "");
    const kind = h.split("/")[0];
    const tools = document.querySelector(".mapwrap .maptools");
    if (!tools || tools.querySelector(".v3d-btn") || !["building", "block", "precinct", "street"].includes(kind)) return;
    const bt = document.createElement("button");
    bt.className = "v3d-btn";
    bt.textContent = "3D";
    bt.title = "See this in 3D, built from the stored plans and levels";
    bt.onclick = open;
    tools.prepend(bt);
  }
  new MutationObserver(addButton).observe(document.documentElement, { childList: true, subtree: true });
  // Export one building as a three.js group in the Simple look, with no viewer open (tools/unreal/export_unreal.mjs).
  // origin is [x_km, y_km]; furniture adds the furnished rooms. The 3D view itself is unchanged.
  async function buildForExport(b, model, origin, furniture) {
    await lib();
    const keepT = T, keepF = FURN;
    T = { simple: true }; FURN = !!furniture;
    try { return { THREE, ...buildBuilding(b, model, origin) }; } finally { T = keepT; FURN = keepF; }
  }
  window.adxi3D = { buildForExport, open, close, walker: () => state && state.walker && state.walker(), scene: () => state && state.scene, camera: () => state && state.camera, controls: () => state && state.orbit, orbit: () => state && state.orbit, renderer: () => state && state.renderer };
})();
