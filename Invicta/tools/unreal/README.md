# Export to Unreal (InvictaWalk)

`export_unreal.mjs` turns a district of the Invicta data into files the Unreal project
`C:\Studio\ArcaneDrift\Game\InvictaWalk` imports: one `.glb` per building and a `placements.json`.

The geometry is made by the site's own 3D view (`web/view3d.js`, Simple look), so Unreal shows exactly
what the site shows: every level, room, wall with its doorways, window, stair and lift. Each `.glb` is in
metres, origin at the lot's bow-port corner on the deck floor, +X bow, +Z starboard, +Y up (true, not
mirrored). `placements.json` gives each building's Unreal location in cm (origin the ship centre, +X bow,
+Y starboard, +Z up, as in `Game/Tools/InvictaGraybox/invicta_geometry.py`).

```
cd Invicta/tools/unreal && npm install        # once: the headless-browser driver (uses your installed Chrome)
cd ../..
node tools/unreal/export_unreal.mjs D5/port-of-arrivals --out C:/Studio/ArcaneDrift/Game/InvictaWalk/Import/D5/port-of-arrivals
```

Options: `--only P2-01,P2-02` (some buildings), `--furniture` (furnished rooms, heavy),
`--url http://127.0.0.1:8765/` (read a local `python atlas.py` instead of https://invicta.arcanedrift.net).

The Unreal side (import, placement check, look, deck shell) lives in `Game/Tools/InvictaWalk/`.
