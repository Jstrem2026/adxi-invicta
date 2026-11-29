# Arcane Drift — Canon Errata (Revision B)

**Version:** 0.2 · 20 Nov 2026 · Layers on top of the reference folder (`C:\Studio\AI Projects\ArcaneDrift\Invicta`), which stays untouched. Accepted rows override every older source. The game build reads only Revision B values.

Legend: ✅ decided by Jordan · ⏳ proposed, awaiting answer

## 0. Decision log

| Date | ID | Jordan's decision |
|---|---|---|
| 20 Nov 2026 | A1 | **Max is the Captain of the Invicta. He is Jordan's character.** The "Supreme Commander" title and every reference to it are removed. |
| 20 Nov 2026 | A2 | **The Captain's Chair is at the centre of the main bridge**, looking out over the other officers and the window into space. |
| 20 Nov 2026 | B1 | Everyday Lance shot = **340 kilotons**. |
| 20 Nov 2026 | C1 | **Reshape** the prow and stern so every deck fits. |
| 20 Nov 2026 | D5 | Currency = **Mark**. |
| 20 Nov 2026 | F1 | Max is **Jordan's character** (played by Jordan). |
| 20 Nov 2026 | F2 | **No simulated characters.** The 260,000 drones handle upkeep. Only the nine NPCs (for now). |
| 20 Nov 2026 | G1 | **Players elect City Councils (5 per city) and an Assembly (24 delegates, 3 per city) each season.** They set taxes and laws within the Charter and have **no power over Max's command**. |
| 20 Nov 2026 | C2 | Aerion's extra **0.9 km² is taken from the Strike Hangars** (110 → 109.1 km²). |
| 27 Nov 2026 | C8 | **The Keelway stop frames are right.** Where a sheet's "from deck bow" distance differs, the frame wins. |
| 27 Nov 2026 | A1, A3, A4, A6, B2–B5, B7–B9, C3–C7, D1–D4, D6–D8, D11, E1–E3, F3–F8 | **All remaining proposed errata approved as written.** |
| 28 Nov 2026 | D12 | **No stairs between decks.** People, vehicles and ships move deck to deck only through the Spine Atrium at the centre of every deck, by teleporter or fast elevator. |
| 28 Nov 2026 | D13 | **Two exceptions to D12.** Cargo-only teleport pads (no people) go from the Port of Arrivals' Cargo Teleport Hall on Deck 5 straight to Deck 8. The Port of Arrivals' Deck-Transfer Lifts become the **Deck Teleport Hall**: teleport pads for people from Deck 5 to every other deck ("Make them into Teleportation pads to other decks"). |
| 29 Nov 2026 | D14 | **Two more exceptions to D12 on Deck 5.** The Cruiser Docks' Freight Lift to Ferrum becomes the **Freight Teleport Hall to Ferrum**: large cargo teleport pads straight to Deck 8 ("Use large teleportation pads to get to deck 8"). The Pilots' Quarter's Quarter Deck Lifts become the **Quarter Deck Teleport Hall**: teleport pads for people to every other deck. |
| 29 Nov 2026 | D15 | **Machina is the engineering heart of the ship.** Deck 6 runs power, water, air, the reactors and the grid for the entire ship ("It's the heart of the ship for all things engineering"). Its **Reactor Halls** hold everything that allows **time travel, inter-dimensional travel, teleporting and planet terraforming** ("and more"). |
| D16 | Ring main is a cable bundle | Jordan, 29 Nov 2026 ("yes"). Sheet 6 gives "one ring main per city" at 100 kV. At that voltage Deck 6's 9.07 GW draw is about 55,142 A, far too much for one cable, so each city's ring main is a **bundle of at least 28 parallel 100 kV circuits** run together round the city (`Invicta/tools/machina_math.py`, part A2). Voltage and the one-ring-per-city layout are unchanged. | ✅ |
| 28 Nov 2026 | C10 | **Cut the decks back** to fit the concept hull (Jordan's six-view sheet); change nothing else. Add a **Bridge Level** (like Deck 1 but smaller) on top of Deck 1 for the bridge, where the front windows are. |
| 28 Nov 2026 | C9 | **The concept hull, deck outlines and districts are canon.** |
| 28 Nov 2026 | C11 | **The Bridge cannot separate.** It is part of the ship. |
| 29 Nov 2026 | C12 | **No support beams.** The ship is built of indestructible void ore, so Sheet S0's five keel girders and the sky columns are not part of the ship ("Support beams are not necessary"). The ring frames stay only as the walls between the 66 sealable zones. |
| 28 Nov 2026 | A8 | **The NPCs are not Governors.** They are digital assistants that manage their cities until real people move into the career positions they are hired to do. |
| 28 Nov 2026 | A9 | **Governor is a real-person job.** "Governor's Hall" and the "Grand Council" keep their names. Until a deck's Governor is hired, its assistant acts for the Governor and never holds the title. |

## 1. Command and government

| ID | Item | Revision B value | State |
|---|---|---|---|
| A1 | Captain | **Max**, played by Jordan. Highest authority aboard. Holds: command of the ship, declaration of war, sole Invicta Lance authorisation, Charter ratification, appointment of XO, officers, Deck Chiefs (with XO), Fleet Admiral. Not elected; never a player-held rank. | ✅ |
| A1 | Supreme Commander | **Removed.** Every canon line that used it now reads "Captain". Canon Q54–Q58, Q196, Q202 and Q222 (elected commander, "vote Max out") are **retired**. | ✅ |
| A1 | Top player office | **Executive Officer (XO)**, appointed by Max. Below: Chief Operations Officer and the other command officers (appointed). | ✅ |
| A1 | Player elections | **City Councils** (5 per city) and the **Assembly** (24 delegates) are elected each season. They set taxes, local budgets and laws within the Charter. Neither can override the Captain's command, war powers, the Lance, appointments or Charter ratification. No election for Captain. | ✅ G1 |
| A2 | Main bridge (Throne Deck) | One **Captain's Chair** on a raised dais at the centre. Officer stations in three stepped rings in front of and around it. A great **forward window** looks out into space over the prow. The holographic tactical sphere floats above the dais. The chair wakes for the Talisman bearer (Max) in the opening. | ✅ |
| A3 | Succession | Max › XO › Avalon › Sentinel (in declared war: Max › XO › Sentinel › Avalon). Q46 retired. | ✅ |
| A4 | Ranks | 22 player positions (all 23 minus Captain). Grades E1–E9, O1 Ensign … O6 Fleet Admiral. Squadron Leader (≥O2), Cruiser Captain (≥O4). | ✅ |
| A6 | Council rooms | Hall of Keys (Deck 1) = Grand Council ceremonial seat. Council Chamber (Bridge L7) = secure room. Assembly meets in the Chancery. | ✅ |
| A7 | Bodies | Captain (Max) commands · Grand Council (the 8 deck Governors, real people; each deck's assistant acts in the seat until its Governor is hired, A9) administers · Assembly (elected players) legislates within the Charter; City Councils run city budgets. | ✅ (G1) |
| A8 | The deck NPCs | **Not Governors.** Aurelia (D1), Lyra (D2), Mira (D3), Sentinel (D4), Vector (D5), Tessera (D6), Vesper (D7) and Orin (D8) are **digital assistants**, not Governors. They can manage and run systems on their own, without human interaction, and they manage their cities until real people move into the career positions they are hired to do (such as the player Deck Chief beside each one). Avalon is the lead digital assistant and runs the whole ship. They never hold the title "Governor" (see A9): on Sheets S1 to S8 the "Governor: <name>" line reads **City assistant: <name>, acting for the Governor until one is hired**. Decided by Jordan, 28 Nov 2026: "They are digital assistants that manage their cities until REAL people move into career positions they are hired to do." and "They can manage and run systems without human interaction." | ✅ |
| A9 | Governor, Governor's Hall, Grand Council | **Governor is a real-person job**, one per deck, that a player is hired into. **Governor's Hall** (each deck's plaza) stays the Governor's office, its staff stay "Governor's staff", and the eight Governors meet as the **Grand Council** in the Hall of Keys (A6, A7, Sheet S1). Until a real person is hired, the deck's assistant acts in the seat ("Aurelia, acting for the Governor of Solenne") but never holds the title. When a real Governor joins, the assistant steps back to running the city's systems. Decided by Jordan, 28 Nov 2026. | ✅ |

## 2. Physics and figures

| ID | Item | Old | Revision B | State |
|---|---|---|---|---|
| B1 | Lance everyday shot | 1.4×10¹⁸ J "340 Mt" | **1.44×10¹⁵ J ≈ 340 kt** (6 TW × 240 s); surge vaults hold one shot | ✅ |
| B2 | Lance full release | "breaks worlds", 1 month | Void-conduit discharge; mechanism a labelled mystery; Captain-only; 30-day respool | ✅ |
| B3 | Mass | 143 Gt | **530 Gt**; 557 kg/m³ interior average | ✅ |
| B4 | Void Ore energy | "spoonful powers a deck a year" | Unchanged; flagged **Void Anomaly #1** (≈500× beyond mass-energy) | ✅ |
| B5 | Fusion role | "main" and "backup" | Void Reactor = everyday 150 GW; Fusion = battle + hot standby | ✅ |
| B7 | Bridge escape | 3,000 / 90 d | 3,500 / 90 d or 12,000 / 10 d. **No longer applies (C11, 28 Nov 2026): the Bridge cannot separate.** | ✅ |
| B8 | Battle heat | — | Lance draw leaves as the beam; Aegis load re-radiated; ≤1 TW to keel tanks | ✅ |
| B9 | Height overall | 4.6 km | 5.5 km with Crown and fins | ✅ |

## 3. Geometry

| ID | Item | Revision B | State |
|---|---|---|---|
| C1 | Hull side profile | New file `geometry_revB/hull_side_profile_km_revB.csv`. Terraced prow: dorsal line 2.05 km at the tip → 2.80 at x 0.4 → 3.25 at x 1.4 → 3.70 at x 3.4 → 4.10 at x 7.4. Ventral line 1.30 at x 0.4 → 0.86 at x 1.4 → 0.42 at x 3.4 → 0 at x 6.4. Full height to x 33.55, then a 450 m-radius stern. **Verified:** all 8 decks with 180 m dorsal/ventral and 120 m flank armor fit at every 10 m station. Top view unchanged. | ✅ |
| C1 | Deck outlines | `geometry_revB/deckN_*_revB.csv`, clipped to hull minus flank armor. Only Aerion changes (net 305.0 → 304.1 km²). Total 1,949.1 km². | ✅ |
| C2 | Aerion's 0.9 km² | Taken from the Strike Hangars (110 → 109.1 km²) | ✅ |
| C3 | Width convention | Table "W" = net width at the widest frame; add gross column | ✅ |
| C4 | Launch shafts | 32 shafts, 60 × 40 m, F16–F28, lanes D–F and T–V; "launch towers" in Decks 1–4 | ✅ |
| C5 | Cruisers | 2,000 × 420 × 300 m; 3 Aerion Cruiser Gates (starboard, F38–F48); Drydock Prime port door 2.2 km × 340 m | ✅ |
| C6 | Bridge interior | Superseded by A2: the main bridge is forward-facing with a window; the overhead-dome conflict goes away. The Throne Deck becomes 30 m tall (Level 12 grows 20 → 30 m, bridge height 150 → 160 m) to fit the tactical sphere. | ✅ |
| C7 | Plan labels on Sheets S1, S4, S7 | The plans print **The Chancery** (S1), **Command Block** (S4) and **Inner Ward** (S7) inside a neighbouring district's shape. The district areas show which shape is which (15, 35 and 20 km² / 5.8, 13.5 and 7.7 sq mi). Revision B uses the shape whose area matches. Only the labels move; no areas or boundaries change. Found by the Invicta Atlas scan, 26 Nov 2026. | ✅ |
| C8 | Keelway stop distances on the deck sheets | **The frames are right.** Each stop sits at its frame (x = frame × 0.5 km). The sheets' "from deck bow" figures are off by 0.2 km and are replaced by the frame distance: Deck 1 Embassy Gate F17 0.62 mi (1.0 km, sheet 1.2); Deck 2 Observatory F9 0.62 mi (1.0 km, sheet 1.2); Deck 3 Verdance F5 0.62 mi (1.0 km, sheet 1.2); Deck 4 Proving Grounds F3 0.62 mi (1.0 km, sheet 1.2); Deck 4 Armory F25 7.46 mi (12.0 km, sheet 11.8); Deck 6 Systems Yards F5 0.62 mi (1.0 km, sheet 1.2); Deck 7 Outer Ward F9 0.62 mi (1.0 km, sheet 1.2); Deck 8 Deep Holds F15 0.62 mi (1.0 km, sheet 1.2). Sheet S5's Strike Hangars stop (F3) follows the same rule. Decided by Jordan, 27 Nov 2026. | ✅ |
| C9 | Concept hull (Rev C) | New files `geometry_revC/hull_plan_km_revC.csv` and `geometry_revC/hull_side_profile_km_revC.csv`, traced from Jordan's six-view concept sheet (`art/concept/invicta-concept-six-views.png`, 28 Nov 2026): pointed bow, wider forward flanks, armoured side pods, blunt stern with four engine nozzles, and the art's long thin nose and narrower stern in the side view. Same 21.13 × 7.71 × 2.55 mi (34.0 × 12.4 × 4.1 km) as canon. The top view is joined with the canon one so the decks keep their full width. **The Crown** (Jordan: the raised part on top is the bridge, where the front windows are) sits over the windowed module of the concept's top view, 6.65 to 11.62 mi (10.7 to 18.7 km) from the prow, 4.97 × 3.23 mi (8 × 5.2 km), and holds the **Bridge Level** (Jordan: "another level, like deck 1 but smaller, on top of deck 1"): 1,247 ft (380 m) clear, floor 13,058 ft (3,980 m), 14.3 sq mi (37.1 km²), with the Crown Bridge at its front behind the windows, which step down in three terraces (the steps are an assumption). Crown roof 2.82 mi (4.54 km) above the keel. Shown on the ship page as "Concept". Approved as canon by Jordan, 28 Nov 2026 ("the Hull, deck outlines, and the districts are all completed. Those can be canon."); the window terraces stay an assumption. | ✅ |
| C10 | Decks cut back to the concept hull | Decided by Jordan, 28 Nov 2026 ("you can cut back the decks"; "do not change anything else except what is necessary to fit the decks inside the ship's silhouette"). New files `geometry_revC/deckN_*_revC.csv`: each Rev B deck is cut square across where the concept side view can no longer hold it with its 590 ft (180 m) armour. Net floor: Deck 1 147.0, Deck 2 219.3, Deck 3 266.0, Deck 4 284.5, Deck 5 301.9, Deck 6 258.8, Deck 7 210.8, Deck 8 136.2 km²; total 704.4 sq mi (1,824.4 km², was 1,949.1). Districts that reach past a deck end shrink by what was cut. Keelway stops left outside move to the first frame 0.62 mi (1.0 km) inside the new deck end (the C8 rule): Embassy Gate F24, Observatory F17, Verdance F10, Proving Grounds F6, Strike Hangars F7, Systems Yards F16, Outer Ward F22, Deep Holds F29, Worker Quarters F59. Deck 5 Strike Hangars: 41.2 sq mi (106.8 km²); P1 Keelway Gate is now F5 to F8, its seven buildings in the cut moved back unchanged, and 13 filler yards and gardens came out. The game file `invicta_geometry.py` now says Strike Hangars F7 too (Jordan, 28 Nov 2026). | ✅ |
| C11 | The Bridge cannot separate | Decided by Jordan, 28 Nov 2026: "On the Invicta, the Bridge can't separate. It's part of the ship." The Crown Bridge is built into the ship and is never a detachable command ship or escape vessel. This overrides every canon line that says otherwise: Sheet S0 ("Detachable command ship"), Sheet S9 ("The detachable command ship"; Name "Crown Bridge, detachable command ship"; "Separation time 40 seconds"; Level 1 "Separation Collar"), the deck sheets' "Deck core ... runs the city if the Bridge separates" (the deck cores stay; only that reason no longer applies), the blueprint set ("Crown Bridge (detachable)", "can detach as an escape vessel", "Separation time", Drift jump step "the Bridge may separate if ordered") and errata B7. Not decided yet: whether the Bridge keeps its own fusion torches and Drift Engine (Sheet S9 Level 1); left as they are until Jordan says. | ✅ |
| C12 | No support beams | Decided by Jordan, 29 Nov 2026: "The ship is made of indestructible void ore. Support beams are not necessary." Sheet S0 lists five keel girders (34 km × 300 × 100 m) and about 1,950 sky columns (40 m across); neither is built. The 69 ring frames stay only as the walls between the sealable zones (66 per deck, F1 to F67). The structure layer shows the frames and zones and no longer checks loads. | ✅ |

## 4. Cities, systems, naming

| ID | Item | Revision B | State |
|---|---|---|---|
| D1 | Height limit | 300 m; landmarks ≤ 360 m, one per city | ✅ |
| D2 | Build state | Shell, streets, transit and landmarks built; district interiors sealed until opened | ✅ |
| D3 | Verdance weather | "Low weather" (mist, rain, wind); Mother Tree pruned at 300 m | ✅ |
| D4 | Drone classes | Worker 120k · Maintenance 60k · Emergency 20k · Defensive 40k · Offensive 20k | ✅ |
| D5 | Currency | **Mark (₥)** | ✅ |
| D6 | Claustra landmark | The Sealed Vault | ✅ |
| D7 | Directions | Bow Lock / Stern Lock; Starboard Gate | ✅ |
| D8 | Renames | Lyceum; Cybernetics Works; Works Quay; Lumen Dome | ✅ |
| D11 | Pod stops | One per 500 × 500 m block pair | ✅ |
| D12 | Moving between decks | **No stairs between decks** (at 1,444 ft (440 m) or more per deck they would be far too big). Every deck has its Atrium Plaza with the Spine Atrium at its centre; the Spine Atrium is where people, vehicles and ships move deck to deck, by **teleporter** or **fast elevator** (the 24 Lift Rings and larger lifts). Stairs exist only inside buildings, within one deck. Sizes and number of the teleporters and ship and vehicle lifts are not designed yet. Adds teleporters to the Bible's Spine Atrium section. | ✅ |
| D13 | Exceptions to D12 | Jordan, 28 Nov 2026. (1) **Cargo Teleport Hall** (Deck 5, Port of Arrivals P4-17): cargo-only teleport pads straight to Deck 8, never people. (2) **Deck Teleport Hall** (Deck 5, Port of Arrivals P7-06, was the Deck-Transfer Lifts): teleport pads for people to every other deck, one pad room per deck. Everything else between decks still goes through the Spine Atrium. | ✅ |
| D14 | More exceptions to D12 | Jordan, 29 Nov 2026. (1) **Freight Teleport Hall to Ferrum** (Deck 5, Cruiser Docks P2-05, was the Freight Lift to Ferrum): large cargo-only teleport pads straight to Deck 8, never people. (2) **Quarter Deck Teleport Hall** (Deck 5, Pilots' Quarter P5-03, was the Quarter Deck Lifts): teleport pads for people to every other deck, one pad room per deck, like the Deck Teleport Hall. Footprints and map codes kept. | ✅ |
| D15 | Machina's role and the Reactor Halls | Jordan, 29 Nov 2026. Deck 6 Machina is the engineering heart of the whole ship: all power, water, air, reactors and the ship-wide grid are run from it. The Reactor Halls hold everything that allows time travel, inter-dimensional travel, teleporting and planet terraforming, "and more" (the rest not named yet). How each system works is not designed. The Deck 6 plan gives each a hall (Temporal Engine Hall and Dimensional Gate Hall beside the Void Reactor; Teleport Core Hall and Terraforming Engine Hall in the Drive Halls); names, sizes and places are canon (Jordan, 29 Nov 2026: "Make everything canon on deck 6 and deck 5"). | ✅ |

## 5. Lore

| ID | Item | Revision B | State |
|---|---|---|---|
| E1 | Age of the Talisman | Power primordial; Eliam bound for centuries | ✅ |
| E2 | Natalia ↔ Black Veil | History is the Mia tragedy; no romantic/familial/rival bond | ✅ |
| E3 | Immortality | Consciousness immortal; bodies replaced | ✅ |

## 6. Game-design rulings

| ID | Ruling | State |
|---|---|---|
| F1 | **Max is Jordan's character.** Jordan plays Max live (Captain's authority in-game). Max also appears in authored cinematics, performed by an actor/mocap when Jordan isn't the one on stage. | ✅ |
| F2 | **No simulated people.** Population = players + the nine NPCs. The 260,000 drones are the visible "life" of the ship (cleaning, building, hauling, farming, security). The canon population figures (1.82 M) are *capacity*, filled only by players. | ✅ |
| F3 | Jettison = ejection off-ship + loss of citizenship/rank/housing + timed ban; no permadeath unless opt-in | ✅ |
| F4 | Invicta hub + Drift Network (1 home + 4 frontier systems) | ✅ |
| F5 | Aboard: consensual PvP only; frontier High / Low / Void | ✅ |
| F6 | 1 ship day = 3 real hours; season = 4 real months | ✅ |
| F7 | Game is source of truth for ranks; Discord mirrored by bot | ✅ |
| F8 | PC first; M / PEGI 18; soft-currency casino | ✅ |

## 7. New questions raised by the decisions

| ID | Question | Recommendation |
|---|---|---|
| **G1** ✅ | With Max as permanent Captain, should players still elect anything? | **Decided 20 Nov: yes.** Recommended was: City Councils + Assembly (civil laws, taxes within the Charter). It keeps the "player-run" pillar without touching Max's command. |
| **G2** | When Jordan is offline, who acts for the Captain? | The XO (a player Max appoints) handles routine orders; Lance and war stay Max-only. Avalon runs the ship (canon). |
| **G3** | Who opens empty districts and fills empty shops without Settlers? | Players and drones. Districts open only as fast as players move in; drone crews keep sealed districts maintained and lit. Shops are player-run or NPC/drone-run kiosks (vending, automated stores). |
| **G4** | Does "Only the NPCs for now" leave room for simulated people later? | Keep the technology option open (no design depends on it). Revisit after Early Access. |
| **G5** ✅ | With the NPCs as city assistants (A8), what are "Governor's Hall", "Governor's staff" and the "Grand Council" called? | **Decided 28 Nov: the names stay.** Governor is a real-person job; the assistant acts for it until one is hired (A9). |
