# ADXI: Invicta (app) — working rules for Claude

This app reads the Luxuria Invicta design files and shows them as a drill-down map
(ship > deck city > district > precinct > block > building), a progress page and an
issue scan. It is game data only. The EX101 (the website ship) is a different ship and
does not belong here. Never touch C:\Studio\ArcaneDrift\Website.

## Where the truth lives

| What | Where | Who edits |
|---|---|---|
| Canon ship, decks, districts | `Docs/1_Canon_Source/Invicta/` | Read-only. Never edit. Changes go through `Game/Docs/02_Canon_Errata.md`. |
| Game numbers | `Game/Tools/InvictaGraybox/invicta_geometry.py` | Only when Jordan asks. |
| Design write-ups | `Game/Docs/*.md` (mirrored to `Docs/2_Design_Docs/`) | Yes, during design sessions. |
| Precinct, block and building data | `Invicta/data/decks/D<n>/<district>.json` | Yes, during design sessions. |
| Scanner rules and known issues | `Invicta/data/rules.json` | Yes. |

The app reads all of these every time it loads or rescans. There is no database
to keep in sync and no build step.

## Every design session

1. Run `python atlas.py --scan` first, so you know the starting issues.
2. When Jordan designs or changes a precinct, building or street, change both in the same session:
   - the data file `data/decks/D<n>/<district-slug>.json`, and
   - the design doc in `Game/Docs/` (for example `Port_of_Arrivals_Precincts.md`).
   The scanner compares them and flags any row that differs.
3. Copy every changed file in `Game/Docs/` to the same path in `Docs/2_Design_Docs/`.
   The scanner flags mirrors that differ.
4. Add new Invicta facts to `Game/Docs/Invicta_Ship_Reference.md` (and its mirror).
5. Run `python atlas.py --scan` again. Fix new errors and warnings before finishing.
   If an issue is real but accepted for now, add it to `acknowledged` in `data/rules.json`
   with a reason and date. Do not delete issues by weakening checks.
6. Tell Jordan what changed and what the scan says.

## Rules

- Never invent anything that has not been designed. Leave it out; the app shows it as
  "not designed yet". "We will address it slowly."
- Mark each building `status`: `canon` (Jordan approved), `proposed` (drafted, not approved)
  or `assumption` (filled in to make something work; must be confirmed).
- Plans are true top views: bow right, port up. Canon sheet plans are drawn mirrored.
- Ship frame: `x` km from the prow tip (0 to 34), `y` km across the beam, port negative.
  Frames F0 to F68 are 500 m apart. Lanes A to Y are 500 m bands, M on the centreline, A at port.
- Give measurements in US units first with metric alongside, for example
  `2,953 × 2,034 ft (900 × 620 m)`. Data files store metric (`_m`, `_km`, `_km2`).
- Blocks (Jordan, 26 Nov 2026): a block is a city block, the land between streets. The app
  cuts each precinct along its streets, then on 500 m frame or lane grid lines where a block
  is longer than 1 km, but never through a building: every building sits wholly inside one
  block (the scan reports an error otherwise). Block ids name the frame and lane of the
  bow-port corner (`D5-F43-F`, with a letter added when two share a corner); each block also
  gets a plain name (Block 1, Block 2 ...). When placing buildings, keep them clear of streets.
- Building shapes (Jordan, 27 Nov 2026): buildings follow their blocks, with curved edges along the
  atrium, the plaza rim and the hull, and courtyards, L and U shapes where they fit. Store the shape in
  `outline_km` / `holes_km` and keep `rect_km` as the overall box (see `data/README.md`).
- Map colours (Jordan, 27 Nov 2026): every building has a `category` (roads and transit dark grey, the
  Keelway light blue, police blue, fire red, medical white with a red edge, homes tan, shops orange,
  offices and government purple, industry, hangars and docks steel grey, utilities yellow, parks green,
  schools teal). Set it on every new building; `atlaslib/categories.py` holds the legend.
- Building purposes (Jordan, 27 Nov 2026): every building has a `purpose`, a short plain paragraph on what it is
  for, who uses it and what happens there, written for that building. Give every new building one, then run
  `python tools/purposes.py` so the design doc's "What each building is for" list matches.
- Map reading (Jordan, 27 Nov 2026): building names sit inside their own shape (shortened to the code, or left off,
  when they can't be read); the clickable next-level areas get an outline, with a red ring on hover; the colour
  legend is a "Legend" button beside "Codes", with a tick box per colour.
- Rooms (Jordan, 27 Nov 2026): every room and zone in a building's plan has `about`, one plain sentence on what it does.
  Deck 5 buildings are designed with `tools/design_rooms.py` from hand-written programs in `tools/room_programs/`
  (change the program, then `bash tools/design_district.sh D5/<district> --redo`); the district's `<District>_Rooms.md`
  doc lists every building, floor and room. Each building has a concept render from its 3D plan (`concept_render`).
- Room checks (Jordan, 27 Nov 2026: "Yes, use Shapely"): the scan checks every room plan in `data/models`
  with exact geometry (`atlaslib/rooms.py`): overlaps, shapes that cross themselves, rooms outside the
  building or in its courtyard, rooms under 5 ft (1.5 m) wide, floors with no stairs or lift, floors that
  don't stack. Plan step 4 (27 Nov 2026) reworked both room designers to make clean plans (exact wall bands that
  follow curves and courtyards, then `atlaslib/plan_repair.py`), so a new or changed plan must not add any. The
  old plans are kept in git history and in the project files (`step4-backup/room-plans-before-step4-2026-11-27.zip`). Install Shapely once:
  `python -m pip install -r requirements.txt`. Tests: `python -m unittest discover -s tests -t .`
- Walls, doors, windows and stairs (Jordan, 27 Nov 2026, plan step 3): never write them into a plan file. They are
  worked out from the rooms by `atlaslib/fabric.py` and added when a plan is shown or exported (model@2, see
  `data/README.md`). To change them for one building, draw the door in the plan (it wins), or change a room; to
  change them everywhere, change the rules in `fabric.py` (Jordan approves). The scan lists spaces with no way in
  and stairs too big for their core.
- Standards (Jordan, 28 Nov 2026): door, window, wall and stair sizes come from `data/standards.json` (US building
  standards: doors 3 ft x 6 ft 8 in, entrances 6 x 8 ft, stairs 7 in rise and 11 in tread). Change sizes there. Its
  street and block sections are not applied yet; no deck layout changes from them without Jordan's OK.
- No stairs between decks (Jordan, 28 Nov 2026, canon): decks are joined only by fast elevators and teleport pads, in
  the Spine Atrium at the centre of every deck. Stairs are only inside buildings. One exception (Jordan, 28 Nov 2026): cargo-only teleport
  pads (no people) from the Port of Arrivals' Cargo Teleport Hall on Deck 5 straight to Deck 8. Second exception (Jordan, 28 Nov 2026): the
  Port of Arrivals' Deck Teleport Hall (P7-06, was the Deck-Transfer Lifts), teleport pads for people to every other deck. Both are errata D13. Two more (Jordan, 29 Nov 2026, errata D14): the Cruiser Docks' Freight Teleport Hall to Ferrum (P2-05, large cargo-only pads
  to Deck 8) and the Pilots' Quarter's Quarter Deck Teleport Hall (P5-03, pads for people to every other deck).
- 3D look (Jordan, 28 Nov 2026): how the 3D view is drawn (textures, light, shadows, haze, glow) lives in `web/look3d.js`, with a
  "Look" picker: Realistic (laptops), Balanced (phones and tablets start here), Simple (the old flat look). Textures are drawn in
  code, so no image files or licences. It never changes shapes or Walk mode; finishes still come only from the "look" text.
  Trim (baseboards, recessed ceiling lights, steel stair-tread plates, a framed glass lift enclosure) is drawn there too, as
  decoration only: it is not design data and Walk mode never bumps into it.
- Fast mode (Jordan, 28 Nov 2026: "I want everything FAST. I dont care about textures and things that bog it down. You can do 3D
  concept art for reference. Disable the walk-through."): the 3D view is a light reference model, Orbit only. Walk, the Realistic
  and Balanced looks (textures, shadows, glow, trim) and drawn furniture are switched off by `FAST_DEFAULT` in `web/view3d.js`.
  Nothing was deleted and the data (rooms, furniture) is unchanged. To bring it back: set `FAST_DEFAULT = false`, or in one
  browser run `localStorage.setItem("adxi.fast", "off")`. Door fixtures (an airlock's inner door, a craft door) are not drawn
  as separate frames; the green door the fabric cuts in the wall is the door.
- City planner (Jordan, 28 Nov 2026: every deck is a working city built around its purpose): a district's program is in
  `data/city_programs.json`; `python tools/city_planner.py <deck-district> --apply` checks it and adds what is missing as
  `proposed` (additive only, backups in `backups/`). Then run `tools/purposes.py`, `tools/doc_codes.py` and the scan.
  The Port of Arrivals program: hull doors for military, commercial and community traffic, crew airlocks per pressure zone,
  fire, police, medical and border clearance within reach of every hull door, one command room for every hull door.
- Furniture (Jordan, 28 Nov 2026: "Furnish the rooms with any three.js abilities"): never write furniture into a plan file. It is
  worked out from the rooms by `atlaslib/furnish.py` from the rules in `data/furniture.json` (pieces, groups, and which rooms get
  what) and drawn by `web/furnish3d.js` with instancing; solid in Walk mode. To add a district, add it to `districts` there;
  to change what a room gets, change the rules.
- Stairs, lifts and roads in 3D (Jordan, 28 Nov 2026): stairs are drawn as real concrete stairs (sloping slabs, landings on
  columns where they stand free, handrails and 42 in guards with 4 in balusters); lifts are real elevators (shaft, sliding
  doors, call button, a cab that rides; `web/walk.js` runs them); roads, streets and lanes with no plan are paving, not
  blocks. Guard lines and lift doors are worked out in `atlaslib/fabric.py`; sizes and lift speed in `data/standards.json`.
- Furniture and doors (Jordan, 28 Nov 2026): nothing stands in a door's 5 ft (1.52 m) clear space, and every door of a
  room is reachable from the others round the furniture; the scan checks both.
- City systems (Jordan, 28 Nov 2026): each deck's population target and the systems thresholds are in `data/standards.json`
  (`systems`). `python tools/systems_layers.py 5 --write` builds the capacity, structure, utilities and walk layers into
  `data/systems/D5.json` and the audit `Game/Docs/Aerion_Systems_Audit.md`; the map's Systems button draws them. Re-run it after
  any Deck 5 change (the scan warns when the layers are stale). `tools/systems_build.py` fills gaps as `proposed` (backups in `backups/`).
  Where no land is free, `systems_build.py 5 groundfloor` puts missing daily needs (grocer, café, pharmacy, pod stop, clinic, civic
  desk, fire and police posts, classrooms) into spare ground-floor rooms (Jordan, 29 Nov 2026), tagged `planner` in the plan. A
  `design_rooms.py --redo` of those buildings wipes them: run the groundfloor step again afterwards.
- City review (Jordan, 29 Nov 2026: "Analyze everything on Deck 5 to insure it works and functions like a realistic city with the
  addition of science fiction technology"): `python tools/city_review.py 5 --write` checks what the systems audit does not
  (workplaces with a pod stop, food and first aid within 400 m; every building within 1.6 km of fire and 2.5 km of medical response;
  hospital beds, school and nursery places; canon D11 pod stops; the canon drone depot) and writes `Game/Docs/Aerion_City_Review.md`.
  Thresholds in `data/standards.json` (`systems` > `city`), checks in `atlaslib/city.py`. `tools/city_build.py 5 stops|emergency|drones|nurseries`
  fills gaps (tag `city review, 29 Nov 2026`; packed rack halls get rooms converted in their ground floors instead). Re-run the review
  after systems_layers.
- Drones (Jordan, 29 Nov 2026): the fleet is in `data/drones.json` (16 canon types, errata D4 class totals, deck stations from the
  sheets; type split, per-deck counts, sizes and base choices approved by Jordan, 29 Nov 2026). `atlaslib/drones.py` works out counts and Deck 5 home
  bases on every load by matching building names and categories, so new depots, posts and stations get drones automatically. The site's
  Drones tab and building pages show them. After changing drones.json or Deck 5 buildings, run `python tools/drones_doc.py`.
- No support beams (Jordan, 29 Nov 2026, errata C12): void ore is indestructible, so there are no keel girders, sky columns or
  load checks; ring frames are only the walls between the sealable zones.
- Shared designs (Jordan, 29 Nov 2026: "More buildings should share the same design"): `data/shared_designs.json` groups buildings
  into standard designs (fire station, works shed, garden, apartment block ...); landmarks stay one-off. `python tools/shared_designs.py 5 --write`
  tags each building with `shared_design` and writes `Game/Docs/Aerion_Shared_Designs.md`. Buildings keep their own footprint, storeys and
  rooms; the site shows the shared design and reuses one concept image for every building with it. Re-run it after adding Deck 5 buildings.
- Blueprints (Jordan, 30 Nov 2026: "complete deck 5 with full documentation, blueprints, blueprint images"): `python tools/blueprints.py 5 --write`
  draws one true-scale blueprint per precinct and one overview per district (SVG + PNG in `Game/Docs/art/blueprints/<district>/`) from the
  data: frames, lanes, streets, blocks, every building outline with its code, a building schedule (storeys, height) and a title block. It links
  them from the precinct data (`blueprint`, `blueprint_svg`, `overview_blueprint`) and the design docs; the site shows them on precinct and
  district pages. Hand-made blueprints (Port of Arrivals) are left alone. Re-run it after any layout change.
- Label everything. Anything without its own name gets a generic one: Street A, Warehouse 3,
  Berth 2. Real names always win.
- Keep game data separate from website data.
- Deck 6 engineering math (Jordan, 29 Nov 2026: "I want to apply all realistic and theoretical mathematic approaches to deck 6"):
  `python tools/machina_math.py --write` works out power, grid, heat, water, air and fuel for the whole ship from the canon sheets, plus
  reference physics for the Reactor Halls' systems (errata D15), into `data/systems/D6_math.json` and `Game/Docs/Machina_Engineering_Math.md`.
  Every input names its source (canon sheet, errata, standards.json, physics reference, or assumption); `tests/test_machina_math.py` checks
  the canon sheets agree. Change an input there, never a result.

See `data/README.md` for the data file format.
