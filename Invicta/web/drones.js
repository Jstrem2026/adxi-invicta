// The drone fleet (Jordan, 29 Nov 2026): data/drones.json, worked out by atlaslib/drones.py into D.model.drones.
// Types, classes and stations are canon; the type split, counts, sizes and Deck 5 bases were approved by Jordan on 29 Nov 2026.
// Uses app.js helpers (esc, badge, dims, fileSrc, fileLink, IX, D); app.js routes #/drones and #/drones/<type> here.
const nC = v => Number(v || 0).toLocaleString("en-US");
const DECK_ORDER = [1, 2, 3, 4, 5, 6, 7, 8];
function droneData() { return (D && D.model && D.model.drones) || null; }

function dronesPage() {
  const dr = droneData();
  if (!dr || !dr.types) return `<div class="note">The drone fleet file did not load. See the Issues tab.</div>`;
  const total = dr.types.reduce((s, t) => s + t.complement, 0);
  const classes = dr.classes.map(c => `<div class="dr-class"><b>${esc(c.name)}</b><span>${nC(c.complement)}</span><small>${esc(c.job)}</small></div>`).join("");
  const head = DECK_ORDER.map(n => `<th class="num"><a href="#/deck/${n}">D${n}</a></th>`).join("");
  const rows = dr.types.map(t => `<tr><td><a href="#/drones/${t.key}">${esc(t.name)}</a></td><td class="muted">${esc(t.class_name)}</td>${DECK_ORDER.map(n => `<td class="num">${t.by_deck[n] ? nC(t.by_deck[n]) : ""}</td>`).join("")}<td class="num"><b>${nC(t.complement)}</b></td></tr>`).join("");
  const foot = `<tr><td><b>All drones</b></td><td></td>${DECK_ORDER.map(n => `<td class="num"><b>${nC(dr.per_deck[n])}</b></td>`).join("")}<td class="num"><b>${nC(total)}</b></td></tr>`;
  const cards = dr.types.map(t => `<a class="dr-card" href="#/drones/${t.key}"><img src="${fileSrc(t.thumb)}" alt="${esc(t.name)} drone" loading="lazy" width="400" height="500">
    <b>${esc(t.name)}</b><span>${esc(t.class_name)} · ${t.by_deck["5"] ? nC(t.by_deck["5"]) + " on Deck 5" : "Deck " + t.decks.join(", ")}</span></a>`).join("");
  return `<div class="help drones"><h1>Drones</h1>
    <p>The Invicta carries <b>${nC(total)} drones</b> in five classes (errata D4). They are the visible life of the ship: they clean, build, haul, farm, repair and guard, and each one is programmed for its one job. Tap a drone to see its job, size and where it is based.</p>
    <p class="small">${badge("canon")} the 16 types, their jobs, classes, main cities and which decks they serve (Design Bible and deck sheets). ${badge(dr.counts_status || "assumption")} the split of each class between its types, the counts per deck, the sizes and the Deck 5 home bases${dr.approved ? ` (${esc(dr.approved)})` : ": they make the fleet countable and are for Jordan to confirm"}.</p>
    <div class="dr-classes">${classes}</div>
    <div class="dr-grid">${cards}</div>
    <h2>How many on each deck</h2>
    <p class="small muted">${esc(dr.split_rule)} Deck 5 is counted at its peak of ${nC(dr.design_population["5"])} people (180,000 residents and about 25,000 daily arrivals).</p>
    <div class="tw"><table class="dr-table"><tr><th>Type</th><th>Class</th>${head}<th class="num">Ship</th></tr>${rows}${foot}</table></div>
    <h2>Who commands them</h2><p>${esc(dr.command)}</p>
    <p class="small muted">Pictures: the 16 reference images from the Design Bible and Blueprints, full size from Jordan (29 Nov 2026). Data: ${fileLink(dr.file, "drones.json")}.</p></div>`;
}

function droneView(key) {
  const dr = droneData();
  const t = dr && dr.types.find(x => x.key === key);
  if (!t) return `<div class="note">Unknown drone type ${esc(key)}. <a href="#/drones">All drones</a></div>`;
  const decks = t.decks.map(n => `<a href="#/deck/${n}">Deck ${n} ${esc((IX.decks[n] || {}).name || "")}</a>: ${nC(t.by_deck[n])}`).join("<br>");
  const s = t.size_m;
  let bases = "";
  for (const n of Object.keys(dr.bases || {})) {
    const B = (dr.bases[n] || {})[key];
    if (!B) continue;
    const gs = B.groups.map(g => {
      const list = g.buildings.map(b => `<li><a href="#/building/${b.uid}">${esc(b.name)}</a> <b>${nC(b.count)}</b></li>`).join("");
      const many = g.buildings.length > 6;
      return `<div class="dr-group"><div>${badge(g.status)} <b>${esc(g.label)}</b>: ${nC(g.count)} drones in ${g.buildings.length} building${g.buildings.length === 1 ? "" : "s"}</div>
        ${many ? `<details><summary class="small">Show the ${g.buildings.length} buildings</summary><ul>${list}</ul></details>` : `<ul>${list}</ul>`}</div>`;
    }).join("");
    const miss = (dr.missing_bases || []).filter(m => String(m.deck) === n && m.type === key)
      .map(m => `<div class="dr-group muted small">Not built yet: ${esc(m.label)}. Its share is held by the bases above until it is.</div>`).join("");
    bases += `<h2>Home bases on Deck ${n} (${nC(B.count)})</h2>${gs}${miss}`;
  }
  const rep = (t.decks.includes(5) && (dr.repair || {})["5"]) ? dr.repair["5"].map(r => `<li>${esc(r.label)}${r.buildings.length ? ": " + r.buildings.map(b => `<a href="#/building/${b.uid}">${esc(b.name)}</a>`).join(", ") : ` <span class="muted">(not built yet)</span>`}</li>`).join("") : "";
  const others = t.decks.filter(n => !(dr.bases || {})[n]);
  return `<div class="help drones"><div class="small"><a href="#/drones">← All drones</a></div>
    <h1>${esc(t.name)} drone</h1>
    <div class="dr-detail"><figure class="concept"><a href="${fileSrc(t.image)}" target="_blank" rel="noopener"><img src="${fileSrc(t.image)}" alt="${esc(t.name)} drone" width="1122" height="1402"></a>
      <figcaption>Reference image (canon, Design Bible and Blueprints) · <a href="${fileSrc(t.image)}" target="_blank" rel="noopener">full size</a></figcaption></figure>
    <div><div class="kv">
      <div>Class</div><div>${esc(t.class_name)} ${badge("canon")}</div>
      <div>Job</div><div>${esc(t.job)}</div>
      <div>Main city</div><div>${esc(t.main_city)}</div>
      <div>Stationed on</div><div>${decks}</div>
      <div>Ship total</div><div>${nC(t.complement)} ${badge(dr.counts_status || "assumption")}</div>
      <div>Size</div><div>${dims(s[0], s[1], s[2])} <span class="small muted">long × wide × tall</span> ${badge(t.size_status)}</div>
      <div>Moves on</div><div>${esc(t.moves)}</div>
      <div>The image shows</div><div>${esc(t.image_shows)}</div></div>
    <p class="small muted">${esc(dr.size_rule)}</p></div></div>
    ${bases}
    ${rep ? `<h2>Repairs</h2><ul>${rep}</ul>` : ""}
    ${others.length ? `<p class="small muted">Home bases on Deck ${others.join(", ")}: not designed yet (those decks have no buildings yet). Each city keeps its drones in a Drone Depot beside its Atrium Plaza and in charging alcoves in every district (Design Bible).</p>` : ""}</div>`;
}

// "Drones based here" on a building page.
function dronesHere(uid) {
  const dr = droneData();
  const list = dr && (dr.by_building || {})[uid];
  if (!list || !list.length) return "";
  return `<h3>Drones based here</h3><div class="kv">${list.map(x => `<div><a href="#/drones/${x.type}">${esc(x.name)}</a></div><div>${nC(x.count)} <span class="small muted">${esc(x.group)}</span></div>`).join("")}</div>
    <div class="small muted">See <a href="#/drones">Drones</a> for how the counts are worked out.</div>`;
}
