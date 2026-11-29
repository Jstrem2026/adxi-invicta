# Invicta drone fleet

Game data: `Invicta/data/drones.json`, worked out by `Invicta/atlaslib/drones.py` and shown on the site's Drones tab. This doc is written by `Invicta/tools/drones_doc.py`; change the data, then run it again.

Status: the classes (the Design Bible's four kinds, with Emergency split out by errata D4), the 16 types with their jobs, main cities and pictures, the class totals (errata D4) and the drones stationed on each deck (deck sheets S1 to S8) are ✅ canon. The split of each class between its types, the counts per deck, the sizes and the Deck 5 home bases were approved by Jordan on 29 Nov 2026 (✅ canon).

## 1. Classes (canon, errata D4)

| Class | Job | Drones |
|---|---|---|
| Worker | Do the labour: building, hauling, farming, manufacturing. | 120,000 |
| Maintenance | Inspect, clean and repair the ship and its systems. | 60,000 |
| Emergency | Fires, rescues and first aid (the Design Bible counts these with Maintenance; errata D4 splits them out). | 20,000 |
| Defensive | Protect the ship, its cities and the people aboard. | 40,000 |
| Offensive | Attack threats to the ship. | 20,000 |
| **All** | | **260,000** |

## 2. The 16 types

Sizes are long × wide × tall, read off the reference images (approved by Jordan, 29 Nov 2026).

| Type | Class | Job | Main city | Moves on | Size | Ship total |
|---|---|---|---|---|---|---|
| Builder | Worker | Constructs and fits out districts as settlers arrive; builds each Drone Depot and charging alcove as part of the district it serves. | All cities | Six legs | 20 × 13 × 18 ft (6 × 4 × 5.5 m) | 20,000 |
| Hauler | Worker | Carries cargo and stores along the Keelway and between loading docks, warehouses and berths. | Aerion, Ferrum | Four track units | 46 × 15 × 16 ft (14 × 4.5 × 5 m) | 20,000 |
| Farmer | Worker | Tends the farms, hydroponics and biospheres. | Meridian | Four legs | 15 × 10 × 11 ft (4.5 × 3 × 3.5 m) | 20,000 |
| Fabricator | Worker | Runs manufacturing and the refining of void ore; builds replacement drones. | Ferrum | Four legs | 16 × 13 × 15 ft (5 × 4 × 4.5 m) | 20,000 |
| Lab assistant | Worker | Handles samples and equipment in labs. | Halcyon | Four wheels | 4 × 3 × 6 ft (1.2 × 1 × 1.8 m) | 20,000 |
| Residential and consumer | Worker | Home helpers, deliveries and cleaning in homes. One of the two kinds of drone residents may command. | Residential districts | Two tracks | 3 × 3 × 5 ft (1 × 0.8 × 1.5 m) | 20,000 |
| Hull crawler | Maintenance | Inspects and repairs the armour belt and the outside of the hull. Docks at hull airlocks in Machina. | Machina | Six magnetic legs | 16 × 11 × 7 ft (5 × 3.5 × 2 m) | 20,000 |
| Systems technician | Maintenance | Services power, air, water and gravity systems, including the service layer under the deck. | Machina | Four legs | 11 × 10 × 10 ft (3.5 × 3 × 3 m) | 20,000 |
| Cleaner | Maintenance | Keeps streets, atriums and ducts clean. | All cities | Four legs on brush pads | 11 × 10 × 9 ft (3.5 × 3 × 2.8 m) | 20,000 |
| Medical responder | Emergency | Carries medical supplies and gives first aid; brings patients in on its stretcher. | All cities | Four legs | 11 × 10 × 10 ft (3.5 × 3 × 3 m) | 10,000 |
| Fire and rescue | Emergency | Puts out fires and finds and carries out trapped people. | All cities | Four legs | 13 × 10 × 11 ft (4 × 3 × 3.5 m) | 10,000 |
| Sentry | Defensive | Patrols and guards key sites. | Bastion | Four legs | 15 × 11 × 11 ft (4.5 × 3.5 × 3.5 m) | 13,334 |
| Shield guardian | Defensive | Carries the hexagonal shield emitters that protect crowds and structures. | Bastion | Four legs | 15 × 16 × 13 ft (4.5 × 5 × 4 m) | 13,333 |
| Intercept | Defensive | Shoots down incoming missiles and fighters. | Hull and Aerion | Flies (engines) | 33 × 30 × 8 ft (10 × 9 × 2.5 m) | 13,333 |
| Strike | Offensive | Attacks enemy ships and fighters. | Aerion | Flies (engines) | 46 × 39 × 11 ft (14 × 12 × 3.5 m) | 10,000 |
| Boarding | Offensive | Clears hostile ships and boarding parties. | Bastion | Four track units | 36 × 20 × 18 ft (11 × 6 × 5.5 m) | 10,000 |

Pictures: `Invicta/data/concepts/drones/<type>.webp` (full size from Jordan, 29 Nov 2026) are the same 16 reference images as the canon Blueprints (`Docs/1_Canon_Source/Invicta/blueprints/drones/`).

## 3. Drones on each deck

Approved by Jordan (29 Nov 2026): each class's canon total is shared equally between its types; each type's total is shared between the decks it is stationed on by population. Intercept drones are all with Aerion's strike hangars until the hull batteries are designed.

| Type | Deck 1 | Deck 2 | Deck 3 | Deck 4 | Deck 5 | Deck 6 | Deck 7 | Deck 8 | Ship |
|---|---|---|---|---|---|---|---|---|---|
| Builder | 2,192 | 2,630 | 5,699 | 1,973 | 2,247 | 1,753 | 438 | 3,068 | 20,000 |
| Hauler |  |  |  |  | 8,454 |  |  | 11,546 | 20,000 |
| Farmer |  |  | 20,000 |  |  |  |  |  | 20,000 |
| Fabricator |  |  |  |  |  |  |  | 20,000 | 20,000 |
| Lab assistant |  | 20,000 |  |  |  |  |  |  | 20,000 |
| Residential and consumer | 4,167 | 5,000 | 10,833 |  |  |  |  |  | 20,000 |
| Hull crawler |  |  |  |  |  | 20,000 |  |  | 20,000 |
| Systems technician |  |  |  |  |  | 20,000 |  |  | 20,000 |
| Cleaner | 2,192 | 2,630 | 5,699 | 1,973 | 2,247 | 1,753 | 438 | 3,068 | 20,000 |
| Medical responder | 1,096 | 1,315 | 2,850 | 986 | 1,123 | 877 | 219 | 1,534 | 10,000 |
| Fire and rescue | 1,096 | 1,315 | 2,850 | 986 | 1,123 | 877 | 219 | 1,534 | 10,000 |
| Sentry |  |  |  | 13,334 |  |  |  |  | 13,334 |
| Shield guardian |  |  |  | 13,333 |  |  |  |  | 13,333 |
| Intercept |  |  |  |  | 13,333 |  |  |  | 13,333 |
| Strike |  |  |  |  | 10,000 |  |  |  | 10,000 |
| Boarding |  |  |  | 10,000 |  |  |  |  | 10,000 |
| **All** | **10,743** | **32,890** | **47,931** | **42,585** | **38,527** | **45,260** | **1,314** | **40,750** | **260,000** |

## 4. Deck 5 home bases

Counted at 205,000 people (Deck 5 peak: 180,000 residents and about 25,000 daily arrivals).

### Builder (2,247)

- ✅ Aerion Drone Depot (canon: beside the Atrium Plaza): 1,348 drones in 1 building: P4-11 Aerion Drone Depot (1,348).
- ✅ District charging alcoves (canon), kept at each utility plant until alcoves are designed: 899 drones in 33 buildings: P4-05 Atrium Plaza Utility Plant (28), P1-15 Berth Utility Plant (28), P2-09 Fleet Stores Utility Plant (28), P3-12 Repair Yards Utility Plant (28), P4-12 Dock Freight Utility Plant (28), P5-12 Fleet Quarter Utility Plant (28), P6-09 Dockside Utility Plant (28), P1-07 Port Approach Utility Plant (28), P2-09 Briefing Halls Utility Plant (27), P3-07 Beacon Utility Plant (27), P4-09 Dispatch Utility Plant (27), P5-07 Starboard Approach Utility Plant (27), P1-16 Flight School Utility Plant (27), P2-12 Simulator Halls Utility Plant (27), P3-19 Commons Utility Plant (27), P4-16 Port Homes Utility Plant (27), P5-08 Station Utility Plant (27), P6-16 Starboard Homes Utility Plant (27), P1-08 Bow Docks Utility Plant (27), P2-20 Arrivals Utility Plant (27), P3-12 Stern Docks Utility Plant (27), P4-10 Freight Utility Plant (27), P5-12 Terminals Utility Plant (27), P6-14 Concourse Utility Plant (27), P7-09 Station Utility Plant (27), P8-10 Shuttle Yards Utility Plant (27), P1-11 Gate Utility Plant (27), P2-22 Ordnance Utility Plant (27), P5-22 Port Racks Utility Plant (27), P6-23 Starboard Racks Utility Plant (27), P7-11 Port Yards Utility Plant (27), P8-20 Wing Command Utility Plant (27), P9-11 Starboard Yards Utility Plant (27).

### Hauler (8,454)

- ✅ Freight sheds, warehouses, cargo halls and depots: 6,341 drones in 37 buildings: P2-03 Fleet Stores Warehouse (172), P2-04 Repair Parts Depot (172), P2-05 Freight Teleport Hall to Ferrum (172), P2-11 Stores Shed 1 (172), P2-13 Stores Shed 2 (172), P2-15 Stores Shed 3 (172), P2-17 Stores Shed 4 (172), P2-19 Stores Shed 5 (172), P2-21 Stores Shed 6 (172), P2-23 Stores Shed 7 (172), P3-07 Heavy Transporter Depot (172), P4-02 Container Yard (172), P4-03 Bonded Warehouse (172), P4-04 Cold Store (172), P4-08 Hazardous Cargo Shed (171), P4-15 Freight Shed 1 (171), P4-17 Freight Shed 2 (171), P4-19 Freight Shed 3 (171), P4-21 Freight Shed 4 (171), P4-23 Freight Shed 5 (171), P4-25 Freight Shed 6 (171), P4-27 Freight Shed 7 (171), P4-29 Freight Shed 8 (171), P4-31 Freight Shed 9 (171), P4-33 Freight Shed 10 (171), P4-01 Bonded Warehouse A (171), P4-02 Bonded Warehouse B (171), P4-03 Cargo Sorting Hub (171), P4-04 Baggage Logistics (171), P4-07 Cold Store (171), P4-08 Warehouse C (171), P4-13 Ground Vehicle Depot (171), P4-16 Container Yard (171), P4-17 Cargo Teleport Hall (171), P8-20 Yard Stores (171), P7-07 Port Repair Parts Warehouse (171), P9-08 Starboard Repair Parts Warehouse (171).
- ✅ Aerion Drone Depot: last-mile deliveries and pod stop kiosk restocking: 1,268 drones in 1 building: P4-11 Aerion Drone Depot (1,268).
- ✅ Loader Drone Depot: rounds from the magazines to the racks (canon building): 845 drones in 1 building: P2-12 Loader Drone Depot (845).

### Cleaner (2,247)

- ✅ Aerion Drone Depot (canon: beside the Atrium Plaza): 449 drones in 1 building: P4-11 Aerion Drone Depot (449).
- ✅ District charging alcoves (canon), kept at each utility plant until alcoves are designed: 1,798 drones in 33 buildings: P4-05 Atrium Plaza Utility Plant (55), P1-15 Berth Utility Plant (55), P2-09 Fleet Stores Utility Plant (55), P3-12 Repair Yards Utility Plant (55), P4-12 Dock Freight Utility Plant (55), P5-12 Fleet Quarter Utility Plant (55), P6-09 Dockside Utility Plant (55), P1-07 Port Approach Utility Plant (55), P2-09 Briefing Halls Utility Plant (55), P3-07 Beacon Utility Plant (55), P4-09 Dispatch Utility Plant (55), P5-07 Starboard Approach Utility Plant (55), P1-16 Flight School Utility Plant (55), P2-12 Simulator Halls Utility Plant (55), P3-19 Commons Utility Plant (55), P4-16 Port Homes Utility Plant (55), P5-08 Station Utility Plant (54), P6-16 Starboard Homes Utility Plant (54), P1-08 Bow Docks Utility Plant (54), P2-20 Arrivals Utility Plant (54), P3-12 Stern Docks Utility Plant (54), P4-10 Freight Utility Plant (54), P5-12 Terminals Utility Plant (54), P6-14 Concourse Utility Plant (54), P7-09 Station Utility Plant (54), P8-10 Shuttle Yards Utility Plant (54), P1-11 Gate Utility Plant (54), P2-22 Ordnance Utility Plant (54), P5-22 Port Racks Utility Plant (54), P6-23 Starboard Racks Utility Plant (54), P7-11 Port Yards Utility Plant (54), P8-20 Wing Command Utility Plant (54), P9-11 Starboard Yards Utility Plant (54).

### Medical responder (1,123)

- ✅ Clinics, hospitals and first aid posts: 562 drones in 17 buildings: P4-04 Plaza Clinic (34), P5-10 Fleet Clinic (33), P6-07 Dockside Clinic (33), P1-15 Flight School Clinic (33), P3-08 Quarter Hospital (33), P3-09 Family Health Centre (33), P4-15 Port Homes Clinic (33), P6-15 Starboard Homes Clinic (33), P1-21 Bow Docks First Aid Post (33), P2-12 Port Health (33), P5-14 Medical Centre (33), P6-06 Travellers' Clinic (33), P7-04 Station Clinic (33), P8-21 Stern Docks First Aid Post (33), P1-07 Strike Hangars Clinic (33), P2-21 Ordnance Clinic (33), P8-12 Hangar Medical Centre (33).
- ✅ Emergency posts (fire and medical responder racks): 561 drones in 20 buildings: P3-10 Guild Quarter Emergency Post 1 (29), P1-32 Cruiser Gates Emergency Post 1 (28), P2-24 Fleet Stores Emergency Post 1 (28), P3-33 Cruiser Repair Yards Emergency Post 1 (28), P4-35 Dock Freight Emergency Post 1 (28), P4-42 Dock Freight Emergency Post 2 (28), P4-24 Freight Emergency Post 1 (28), P5-15 Terminals Emergency Post 1 (28), P5-16 Terminals Emergency Post 2 (28), P7-14 Station Emergency Post 1 (28), P8-22 Shuttle Yards Emergency Post 1 (28), P1-30 Keelway Gate Emergency Post 1 (28), P2-59 Ordnance Yards Emergency Post 1 (28), P3-25 Port Launch Wing Emergency Post 1 (28), P3-26 Port Launch Wing Emergency Post 2 (28), P3-27 Port Launch Wing Emergency Post 3 (28), P4-24 Starboard Launch Wing Emergency Post 1 (28), P4-25 Starboard Launch Wing Emergency Post 2 (28), P4-26 Starboard Launch Wing Emergency Post 3 (28), P6-56 Starboard Rack Halls Emergency Post 1 (28).

### Fire and rescue (1,123)

- ✅ Fire stations, rescue centre and emergency posts: 1,123 drones in 42 buildings: P3-10 Guild Quarter Emergency Post 1 (27), P1-13 Berths Fire Station (27), P1-32 Cruiser Gates Emergency Post 1 (27), P2-08 Stores Fire Station (27), P2-24 Fleet Stores Emergency Post 1 (27), P3-11 Repair Yards Fire Station (27), P3-33 Cruiser Repair Yards Emergency Post 1 (27), P4-11 Dock Freight Fire Station (27), P4-35 Dock Freight Emergency Post 1 (27), P4-42 Dock Freight Emergency Post 2 (27), P1-05 Port Approach Fire Station (27), P4-08 Dispatch Fire Station (27), P5-04 Rescue Coordination Centre (27), P3-17 Quarter Fire Station (27), P1-02 Bow Docks Fire Station (27), P2-13 Arrivals Fire Station (27), P3-03 Stern Docks Fire Station (27), P4-05 Freight Fire Station (27), P4-24 Freight Emergency Post 1 (27), P5-15 Terminals Emergency Post 1 (27), P5-16 Terminals Emergency Post 2 (27), P7-14 Station Emergency Post 1 (27), P8-05 Shuttle Yards Fire Station (27), P8-22 Shuttle Yards Emergency Post 1 (27), P1-08 Prow Fire Station (27), P1-30 Keelway Gate Emergency Post 1 (27), P2-20 Ordnance Fire Station (27), P2-59 Ordnance Yards Emergency Post 1 (27), P3-11 Port Wing Fire Station (27), P3-25 Port Launch Wing Emergency Post 1 (27), P3-26 Port Launch Wing Emergency Post 2 (27), P3-27 Port Launch Wing Emergency Post 3 (26), P4-12 Starboard Wing Fire Station (26), P4-24 Starboard Launch Wing Emergency Post 1 (26), P4-25 Starboard Launch Wing Emergency Post 2 (26), P4-26 Starboard Launch Wing Emergency Post 3 (26), P5-20 Port Racks Fire Station (26), P6-21 Starboard Racks Fire Station (26), P6-56 Starboard Rack Halls Emergency Post 1 (26), P7-10 Port Yards Fire Station (26), P8-18 Command Fire Station (26), P9-10 Starboard Yards Fire Station (26).

### Intercept (13,333)

- ✅ Intercept Drone Racks, Strike Hangars (canon: Aerion keeps Intercept drones with the strike hangars): 13,333 drones in 1 building: P2-18 Intercept Drone Racks (13,333).

### Strike (10,000)

- ✅ Strike Drone Racks, Strike Hangars (canon: Aerion keeps Strike drones with the strike hangars): 10,000 drones in 1 building: P2-19 Strike Drone Racks (10,000).

### Repairs

- Maintenance bay in the Aerion Drone Depot (canon: every Drone Depot has one): Aerion Drone Depot
- Drone Repair Bay, Strike Hangars: strike and intercept drones (canon building): Drone Repair Bay

## 5. Who commands them (canon)

A drone answers only to someone with access to it. Each deck assistant runs the worker and maintenance drones of its own city; crew and officers with clearance can override it. Defensive and offensive drones answer only to Sentinel and Avalon among the assistants. Max, as Captain, can command any drone. Residents have no access except residential drones and drones their career needs. No one can make a drone go against its programming. Broken drones go to the maintenance bay in each city's Drone Depot; Fabricator drones in Ferrum build replacements. (Design Bible, canon.)
