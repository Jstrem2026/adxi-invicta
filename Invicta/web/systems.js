/* Systems layers on the 2D maps (Jordan, 28 Nov 2026: "add those four data layers").
   Data: Invicta/data/systems/D<n>.json, made by tools/systems_layers.py. Flat 2D overlays only, drawn on
   top of the map that is already there, so the maps stay fast. The file is fetched once, the first time
   a layer is ticked, and the ticks are remembered. */
"use strict";

const SYS = { data: {}, loading: {} };
const SYS_LAYERS = [
  ["structure", "Structure", "ring frames, keel girders, sky columns, movement joints"],
  ["air", "Air zones", "negative pressure (hangars, yards) and positive (homes, civic), air curtains"],
  ["power", "Power", "substations (hollow = under the floor, in the service layer), their 0.62 mi (1 km) reach, gaps, dual feeds"],
  ["water", "Water and data", "street mains, service shafts (risers), flight data net"],
  ["walk", "Walkability", "homes by 5 and 10 minute walk, hazards, dead zones, bridges"],
  ["capacity", "Capacity", "residents and visitor beds per precinct"],
];
function sysOn() { try { return new Set(JSON.parse(localStorage.getItem("adxi.sys") || "[]")); } catch (e) { return new Set(); } }
function sysSave(s) { try { localStorage.setItem("adxi.sys", JSON.stringify([...s])); } catch (e) {} }
function sysDeckOf() {
  const h = location.hash.replace(/^#\/?/, "");
  const [kind, a] = h.split("/").map(decodeURIComponent);
  if (kind === "deck") return String(a);
  if (kind === "district" && IX.districts[a]) return String(IX.districts[a].deck);
  if ((kind === "precinct" || kind === "block" || kind === "street") && IX.precincts[a]) return String(IX.precincts[a].deck);
  if (kind === "building" && IX.buildings[a]) return String(IX.precincts[IX.buildings[a].precinct_uid] ? IX.precincts[IX.buildings[a].precinct_uid].deck : "");
  return null;
}
function sysInfo(n) { return ((D.model || {}).systems || {})[n]; }

// The button beside "Fit" on maps of a deck that has systems layers.
function sysTools(n) {
  if (!sysInfo(String(n))) return "";
  const on = sysOn();
  const rows = SYS_LAYERS.map(([k, t, sub]) => `<label class="sys-row"><input type="checkbox" data-sys="${k}" ${on.has(k) ? "checked" : ""} onchange="sysToggle(this)"> <b>${t}</b><span class="small muted">${sub}</span></label>`).join("");
  return `<span class="sys-wrap"><button type="button" onclick="this.parentNode.classList.toggle('open')" title="Show the systems layers on this map">Systems${on.size ? " (" + on.size + ")" : ""}</button><span class="sys-box">${rows}<span class="small muted" id="sys-msg"></span></span></span>`;
}
function sysToggle(el) {
  const s = sysOn();
  el.checked ? s.add(el.dataset.sys) : s.delete(el.dataset.sys);
  sysSave(s);
  const b = el.closest(".sys-wrap").querySelector("button");
  if (b) b.textContent = "Systems" + (s.size ? " (" + s.size + ")" : "");
  sysDraw();
}
async function sysLoad(n) {
  if (SYS.data[n]) return SYS.data[n];
  const info = sysInfo(n);
  if (!info) return null;
  if (!SYS.loading[n]) SYS.loading[n] = fetch(fileSrc(info.file), { cache: "no-store" }).then(r => r.ok ? r.json() : null).catch(() => null);
  SYS.data[n] = await SYS.loading[n];
  return SYS.data[n];
}

// Called after every page is drawn (route() in app.js).
async function sysDraw() {
  const svg = document.getElementById("map");
  if (!svg) return;
  const old = svg.querySelector("#sys"); if (old) old.remove();
  const on = sysOn(), n = sysDeckOf();
  if (!on.size || !n || !sysInfo(n)) return;
  const msg = document.getElementById("sys-msg");
  if (msg && !SYS.data[n]) msg.textContent = "Loading the layers…";
  const L = await sysLoad(n);
  if (msg) msg.textContent = L ? "" : "The layers could not be loaded.";
  if (!L || document.getElementById("map") !== svg) return;
  const vb = svg.dataset.vb.split(",").map(Number);
  const fs = vb[2] / 70;
  let g = "";
  if (on.has("capacity")) g += sysCapacity(L, fs);
  if (on.has("air")) g += sysAir(L, fs);
  if (on.has("walk")) g += sysWalk(L, fs);
  if (on.has("structure")) g += sysStructure(L, fs);
  if (on.has("water")) g += sysWater(L, fs);
  if (on.has("power")) g += sysPower(L, fs);
  const NS = "http://www.w3.org/2000/svg";
  const layer = document.createElementNS(NS, "g");
  layer.id = "sys";
  layer.setAttribute("pointer-events", "none");
  layer.innerHTML = g;
  const rings = svg.querySelector("#rings");
  rings ? svg.insertBefore(layer, rings) : svg.appendChild(layer);
}

const sysLine = (pts, attrs) => `<polyline points="${pts.map(p => X(p[0]).toFixed(0) + "," + Y(p[1]).toFixed(0)).join(" ")}" fill="none" ${attrs}/>`;
// polygons as [outer ring, holes ...]; holes stay open (even-odd fill)
const sysPoly = (polys, attrs) => polys.map(rs => `<path fill-rule="evenodd" d="${rs.map(pathOf).join("")}" ${attrs}/>`).join("");
const sysDot = (p, r, attrs) => `<circle cx="${X(p[0]).toFixed(0)}" cy="${Y(p[1]).toFixed(0)}" r="${r.toFixed(0)}" ${attrs}/>`;

function sysStructure(L, fs) {
  const S = L.structure; let g = "";
  for (const f of S.frames) g += sysLine(f.line, `stroke="#9fb4c9" stroke-opacity=".35" stroke-width="${fs / 14}"`);
  for (const k of S.keel_girders) g += sysLine(k.line, `stroke="#cfe3f7" stroke-opacity=".7" stroke-width="${fs / 3}" stroke-dasharray="${fs} ${fs / 2}"`);
  for (const j of S.joints) g += sysLine(j.line, `stroke="#ff9f43" stroke-width="${fs / 7}" stroke-dasharray="${fs / 2} ${fs / 4}"`);
  for (const t of S.transfer_girders || []) g += sysLine(t.line, `stroke="#ff6bd6" stroke-width="${fs / 5}"`);
  for (const c of S.sky_columns) g += sysDot(c.at, Math.max(20, fs / 3), `fill="${c.through ? "#ff6bd6" : "#ffffff"}" stroke="#0b2140" stroke-width="${fs / 12}"`);
  return g;
}
function sysAir(L, fs) {
  const U = L.utilities; let g = "";
  const col = { negative: "#ff5c5c", positive: "#5fd39a", neutral: "#9fb4c9" };
  for (const z of U.zones) g += sysPoly(z.shape, `fill="${col[z.zone]}" fill-opacity=".28" stroke="none"`);
  g += sysPoly(U.pressure_lines, `fill="#ff9f43" fill-opacity=".75" stroke="none"`);
  for (const a of U.air_locks) g += `<rect x="${(X(a.at[0]) - fs / 3).toFixed(0)}" y="${(Y(a.at[1]) - fs / 3).toFixed(0)}" width="${(fs / 1.5).toFixed(0)}" height="${(fs / 1.5).toFixed(0)}" fill="#ffc266" stroke="#0b2140" stroke-width="${fs / 12}" transform="rotate(45 ${X(a.at[0]).toFixed(0)} ${Y(a.at[1]).toFixed(0)})"/>`;
  return g;
}
function sysPower(L, fs) {
  const U = L.utilities; let g = "";
  g += sysPoly(U.reach_gaps, `fill="#ff5c5c" fill-opacity=".22" stroke="#ff5c5c" stroke-width="${fs / 10}"`);
  g += sysPoly(U.single_feed, `fill="#ffc266" fill-opacity=".18" stroke="none"`);
  for (const d of U.dual_feeds) for (const ln of d.lines) g += sysLine(ln, `stroke="#ffe066" stroke-opacity=".6" stroke-width="${fs / 10}" stroke-dasharray="${fs / 3} ${fs / 4}"`);
  for (const s of U.substations) {
    g += sysDot(s.at, 1000, `fill="none" stroke="#ffe066" stroke-opacity=".45" stroke-width="${fs / 10}"`);
    // service-layer sites (under the floor) are hollow squares; deck substations are solid
    g += `<rect x="${(X(s.at[0]) - fs / 2).toFixed(0)}" y="${(Y(s.at[1]) - fs / 2).toFixed(0)}" width="${fs.toFixed(0)}" height="${fs.toFixed(0)}" fill="${s.service_layer ? "#0b2140" : "#ffe066"}" stroke="${s.service_layer ? "#ffe066" : "#0b2140"}" stroke-width="${fs / (s.service_layer ? 6 : 10)}"><title>${s.name}</title></rect>`;
  }
  return g;
}
function sysWater(L, fs) {
  const U = L.utilities; let g = "";
  for (const m of U.mains) g += sysLine(m.line, `stroke="#6fd0ff" stroke-opacity=".8" stroke-width="${m.trunk ? fs / 3.5 : fs / 9}"`);
  for (const r of U.risers) g += sysDot(r.at, fs / 2, `fill="#6fd0ff" stroke="#0b2140" stroke-width="${fs / 10}"`);
  for (const m of U.flight_data) g += sysDot(m.at, fs / 2.6, `fill="#b98cff" stroke="#0b2140" stroke-width="${fs / 12}"`);
  return g;
}
function sysWalk(L, fs) {
  const W = L.walk; if (!W) return ""; let g = "";
  g += sysPoly(W.hazards, `fill="#ff5c5c" fill-opacity=".25" stroke="none"`);
  g += sysPoly(W.dead_zones, `fill="none" stroke="#ff5c5c" stroke-width="${fs / 4}" stroke-dasharray="${fs / 2} ${fs / 4}"`);
  const near = new Set(["food", "cafe", "first_aid", "transit"]);
  for (const h of W.homes) {
    const b = IX.buildings[h.uid]; if (!b) continue;
    const bad = h.missing.some(k => near.has(k)) ? "#ff5c5c" : h.missing.length ? "#ffc266" : "#5fd39a";
    g += shapeEl(b, `fill="${bad}" fill-opacity=".65" stroke="${bad}" stroke-width="${fs / 6}"`);
  }
  for (const s of W.services) g += sysDot(s.at, fs / 3.5, `fill="#e8f1fb" stroke="#0b2140" stroke-width="${fs / 14}"`);
  for (const br of W.bridges || []) g += sysLine(br.line, `stroke="#ffffff" stroke-width="${fs / 2.5}"`);
  return g;
}
function sysCapacity(L, fs) {
  const C = L.capacity; let g = "";
  const max = Math.max(1, ...C.precincts.map(p => p.residents / Math.max(p.area_km2, 0.01)));
  for (const p of C.precincts) {
    const P = IX.precincts[p.uid]; if (!P) continue;
    const dens = p.residents / Math.max(p.area_km2, 0.01);
    g += `<path d="${pathOf(P.shape_km)}" fill="#ffc266" fill-opacity="${(0.08 + 0.55 * dens / max).toFixed(2)}" stroke="#ffc266" stroke-width="${fs / 10}"/>`;
    if (p.residents || p.transient_beds) {
      const bb = bboxOf(P.shape_km);
      g += label((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2, `${n0(p.residents)} residents${p.transient_beds ? " · " + n0(p.transient_beds) + " visitor beds" : ""}`, fs * 0.9, { fill: "#fff3d6" })
        .replace("<text ", `<text paint-order="stroke" stroke="#071425" stroke-width="${(fs / 5).toFixed(1)}" `);
    }
  }
  return g;
}

// The audit's pass/fail lines for the deck panel.
function sysPanel(n) {
  const info = sysInfo(String(n)); if (!info) return "";
  const s = info.summary || {}, c = s.capacity || {}, st = s.structure || {}, u = s.utilities || {}, w = s.walk || {}, f = s.flight || {};
  const ok = v => v ? '<span class="sev-ok">✓</span>' : '<span class="sev-warning">⚠</span>';
  const rows = [];
  if (c.residents) rows.push([ok(c.residents.ok), "Residents' beds", `${n0(c.residents.have)} of ${n0(c.residents.want)}`]);
  if (c.arrivals_per_hour) rows.push([ok(c.arrivals_per_hour.ok), "Arrivals per hour", `${n0(c.arrivals_per_hour.have)} (need ${n0(c.arrivals_per_hour.want[0])} to ${n0(c.arrivals_per_hour.want[1])})`]);
  if (c.heights) rows.push([ok(c.heights.ok), "Heights", c.heights.missing ? `${c.heights.missing} missing` : "all set"]);
  if (st.heavy_on_frames) rows.push([ok(st.heavy_on_frames.ok), "Heavy loads on structure", `${st.heavy_on_frames.of} (${st.heavy_on_frames.girders || 0} on transfer girders)`]);
  if (st.sky_columns) rows.push([ok(st.sky_columns.ok), "Sky columns", `${st.sky_columns.have}`]);
  if (u.substation_reach) rows.push([ok(u.substation_reach.ok), "Substation reach", u.substation_reach.ok ? "everywhere" : `${area(u.substation_reach.gap_km2)} out of reach`]);
  if (u.n_plus_1) rows.push([ok(u.n_plus_1.ok), "Second feed (N+1)", u.n_plus_1.ok ? "everywhere" : `${area(u.n_plus_1.single_feed_km2)} on one feed`]);
  if (w.homes != null) rows.push([ok(w.ok), "5 and 10 minute walk", `${w.homes_ok} of ${w.homes} home buildings`]);
  if (f.in_berths) rows.push([ok(f.in_berths.ok && f.too_high.ok), "Berths and ceiling clear", f.in_berths.ok && f.too_high.ok ? "clear" : "conflicts"]);
  return `<h3>Systems audit</h3><div class="small muted">Made ${esc(info.made || "")}${info.stale ? ' · <span class="sev-warning">out of date</span>' : ""} · ${fileLink(info.audit, "full audit")} · tick layers with the <b>Systems</b> button on the map</div>
    <div class="kv sys-kv">${rows.map(r => `<div>${r[0]} ${esc(r[1])}</div><div>${r[2]}</div>`).join("")}</div>`;
}
window.sysTools = sysTools; window.sysDraw = sysDraw; window.sysPanel = sysPanel; window.sysToggle = sysToggle;
