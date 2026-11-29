# Deck 5 Aerion: city review

Made by `Invicta/tools/city_review.py` on 2026-11-29 from the deck's design data, the systems layers (`Invicta/data/systems/D5.json`) and the thresholds in `Invicta/data/standards.json` (`systems` > `city`). It asks one question: does Aerion work like a real city, once you add the technology the Invicta has? The systems audit (`Game/Docs/Aerion_Systems_Audit.md`) covers beds, power, air, water and the homes' walk test; this review adds work, emergencies, transit, services and supply.

**Target (Jordan, 28 Nov 2026):** 180,000 residents plus about 25,000 daily arrivals, 205,000 at peak. Canon F2: the people are players and the nine city assistants, so these numbers are the capacity the city is built for.

## Summary

| Check | Target | Now | |
|---|---|---|---|
| Homes with every daily need in a 5 and 10 minute walk | all | 99 of 99 | ✅ |
| Workplaces with a pod stop or station within 1,312 ft (400 m) | all 711 with a street door | 0 missing | ✅ |
| Workplaces with food (canteen, kiosk, market) within 1,312 ft (400 m) | all 711 with a street door | 0 missing | ✅ |
| Workplaces with a first aid point within 1,312 ft (400 m) | all 711 with a street door | 0 missing | ✅ |
| Every building within 1 mi (1.6 km) of a fire appliance | all 1150 | 0 out of reach | ✅ |
| Every building within 1.55 mi (2.5 km) of a medical responder | all 1150 | 0 out of reach | ✅ |
| Hospital beds (2.4 per 1,000 at peak) | 492 | 8,724 | ✅ |
| School places (16% aged 5 to 17, 28 a class) | 28,800 | 45,920 in 1,640 classrooms | ✅ |
| Day nursery places (half of the 6% under five) | 5,400 | 5,400 in 450 rooms | ✅ |
| Deck drone depot with repair bay beside the Atrium Plaza (canon Sheet S5) | 1 | 1 | ✅ |
| Pod stops: 1 per 500 × 500 m block pair (canon errata D11) | 593 built cells | 499 have a stop in or within 820 ft (250 m) | ⚠️ |

The pod-stop line is reported, not forced: errata D11 was written before the deck was laid out, and most cells without a stop are inside the rack halls, repair yards and freight sheds, where crews ride the hall's own carriers and walk to the stop at its door. The working test is the one above it: every workplace door has a pod stop within a 5-minute walk.

## 1. A day in Aerion

- **Residents (180,000).** They live mostly in the Pilots' Quarter at the stern (Port Homes, Starboard Homes, Flight School halls, Pilots' Commons), with crew homes in the Fleet Quarter (Cruiser Docks), Wing Command and the Ordnance Yards. Every home building has a grocer, café, pharmacy, pod stop, clinic, school, park, civic desk, fire post and police post within a 5 or 10 minute walk (systems audit section 4).
- **Arrivals (25,000 a day).** Shuttles land in the Port of Arrivals: Hall of Arrivals, Port Health, customs, then the Keelway Port Station, the hotels on the Concourse, or the Deck Teleport Hall to their home deck. Border control can clear far more than the 3,200 an hour at the morning peak (systems audit section 1).
- **Workers (canon Sheet S5: 200,000 places).** Strike Hangars 60,000, Port of Arrivals 40,000, Cruiser Docks 30,000, Flight Control 15,000, Pilots' Quarter 45,000, Atrium Plaza 10,000. Most homes are at the stern and the biggest workplace, the Strike Hangars, is at the bow, up to 16 mi (26 km) away. The Keelway maglev carries them bow to stern with stops at the Strike Hangars (F7), the Port (F46), Atrium Central (F52) and the Pilots' Quarter (F65), and the cross-line at F52; pods run from every stop to the workplace doors.
- **Freight.** Cargo comes in through the Port's Freight Gate and the cruiser supply quays, and goes down to Deck 8 Ferrum by the cargo-only teleport pads (Cargo Teleport Hall, Freight Teleport Hall to Ferrum). Hauler drones from the deck drone depot carry parcels, food and stores from the freight halls to kiosks, shops and homes, so delivery vans stay off the streets.

## 2. What was wrong, and what the review added

The homes already passed every test. The gaps were all about the places people **work** and about emergencies:

- **Getting to work.** About a third of workplaces (mostly in the Strike Hangars, Cruiser Docks and Flight Control) had no pod stop within a 5-minute walk, and the Keelway has no stop between F7 and F46. Pod stops were added beside them: each has a covered platform, a drone-stocked food kiosk and a first aid point, so one small building fixes transit, lunch and first aid together. Where the rack halls leave no land, the stop, a crew canteen and a first-aid room went into the halls' own ground floors.
- **Fires and casualties.** The bow hangars and the cruiser yards were more than 1 mi (1.6 km) from a fire appliance or 1.6 mi (2.5 km) from medical help. Emergency posts were added: a fire appliance, a paramedic crew and racks of fire-and-rescue and medical responder drones (the stationed drones on Sheet S5) that fly straight to a call under the 1,969 ft (600 m) ceiling. In the packed rack halls, two support rooms became an in-hall emergency post.
- **Day nurseries.** Only the Childcare Centre and four school nursery rooms. Nursery rooms went into spare ground-floor flats of the biggest home buildings, so parents on shifts have care in their own building.
- **The deck drone depot.** Sheet S5 puts a drone depot with a repair bay beside the Atrium Plaza; it had not been placed. It now stands in the Rim Gardens: Aerion Drone Depot, run by Vector.

- **The last few.** Where a hand-designed building had no land beside it (the terminals, the Stern Docks, the service shafts), a staff room gained a first-aid point or a canteen counter and kept its own use; the Forwarders gave two conference rooms to an emergency post for the far end of the Freight precinct.

Everything added is **canon** (Jordan, 29 Nov 2026: "yes. make them canon") and tagged `city review, 29 Nov 2026`; nothing existing was moved, and no map code changed.

## 3. What a city needs, and where Aerion gets it

| Need | Real city | Aerion | |
|---|---|---|---|
| Homes | 35 m² (377 sq ft) a person | Beds for more than the target in the Pilots' Quarter, Fleet Quarter, Wing Command and Ordnance Yards (systems audit) | ✅ |
| Jobs | about as many jobs as working residents | 200,000 work places (Sheet S5) for 180,000 residents; the Strike Hangars and Port draw workers from other decks by teleport | ✅ |
| Food | farms, wholesale market, shops | Grown on Deck 3 Verdance (forest, lakes, farms) and in the Deck 8 Culture Vats (canon); in by the Spine Atrium lifts and the cargo teleport; Cold Store and Warehouse in the Port's Freight precinct; markets, food halls, canteens and kiosks | ✅ |
| Water | 150 L (40 US gal) a person a day | Potable and greywater loops; blackwater down the service shafts to Deck 6 Machina waterworks and Deck 8 (systems audit) | ✅ |
| Waste | collection, sorting, landfill or incineration | Waste Transfer & Recycling in the Freight precinct, service shafts in every precinct, recycling on Deck 8 Ferrum (canon); cleaner drones sweep the streets | ✅ |
| Power | substations every 1-2 km | 223 substations, every spot within 0.62 mi (1 km) of one and 1.24 mi (2 km) of a second (systems audit) | ✅ |
| Health | clinics near home, a hospital, an ER | 64 clinics and first aid posts, the Quarter Hospital (8,724 beds, emergency department, maternity, intensive care); specialist care on Deck 2 Halcyon by the deck teleport halls (canon) | ✅ |
| Fire and rescue | a station within a 4-minute run | 73 fire stations, posts and emergency posts, drones on every one; every frame zone seals in a fire (66 zones) | ✅ |
| Police and justice | patrols, police posts, courts, jail | Police posts and stations with holding cells; Port Security Command; courts at the Chancery on Deck 1 Solenne and the Brig on Deck 4 Bastion (canon); security drones patrol (canon D4) | ✅ |
| Schools | a primary and secondary school near home | Quarter Primary and Secondary, Port Homes and Starboard Homes schools, neighbourhood schools; Flight, Navigation, Engineering and Survival schools for adults | ✅ |
| Childcare | day nurseries near home | Childcare Centre, school nursery rooms and building nurseries | ✅ |
| Parks and sport | a park within a 10-minute walk | 138 parks, gardens and fields; Sports Centre, Fitness Hall, pools in the hotels and parks | ✅ |
| Government | city hall, records, permits | Governor's Hall, Aerion City Council Chamber, Hall of Records, Pilots' Quarter Town Hall, civic desks in every neighbourhood hub; Vector acts for the Governor until one is hired (canon) | ✅ |
| Transit | metro and buses within a 5-minute walk | Keelway maglev and cross-line (canon), pods from every stop, deck teleport halls, Spine Atrium lifts | ✅ |
| Deliveries | vans and lorries | Hauler drones from the Aerion Drone Depot; cargo teleport pads to Deck 8 | ✅ |

## 4. Where the technology changes the city

| Technology | What a real city would need | What it does on Aerion |
|---|---|---|
| Teleport pads (Spine Atrium, Deck Teleport Hall, Quarter Deck Teleport Hall) | commuter rail between towns, airports | Workers and visitors cross decks in seconds; a casualty reaches the Deck 2 hospitals faster than an ambulance could cross town |
| Cargo-only teleport pads to Deck 8 | freight rail, lorry routes, ports | Heavy freight never crosses the streets; the Freight Gate and supply quays hand loads straight to the pads |
| Keelway maglev and pods | metro, buses, taxis, parking | No cars and no car parks; a 16 mi (26 km) commute takes minutes; pods pick up at every stop |
| Drones (Sheet S5: builder, cleaner, medical responder, fire and rescue, hauler) | street cleaners, refuse lorries, delivery vans, ambulances | Drones fly straight under the 1,969 ft (600 m) ceiling, so medical and fire reach is longer than a road vehicle's; haulers do last-mile delivery |
| Sealable frame zones (66) and atrium shutters | firebreaks, flood barriers | A fire, breach or bad air is shut into one 1,640 ft (500 m) zone; nobody evacuates the whole deck |
| Sky ceilings (the Lumen) | sun and weather | Daylight on a schedule; no weather damage, no storm drains, no snow clearing |
| Gravity plates | nothing (Earth gravity) | Even gravity everywhere; tall buildings and long-span hangars need no special foundations |
| Void ore hull and frames (errata C12) | columns, beams, earthquake design | No support columns or load checks; big halls span freely |
| Culture Vats (Deck 8) and Verdance farms (Deck 3) | farmland around the city, supply chains | Food is grown aboard and comes up by lift and pad; the deck keeps cold stores, not farms |

## 5. Still open

- 195 open yards (blast berms, open bays, taxi aprons, the disposal pit) have under 2,153 sq ft (200 m²) of rooms; their crews use the stops, canteens and first aid of the buildings round them, so they are not checked as workplaces on their own.
- The reach distances (fire 1 mi (1.6 km), medical 1.55 mi (2.5 km)) are the city planner's assumptions; they are not canon.
- Pod stop density (errata D11) is reported above; whether every 500 × 500 m block pair inside the hangars needs its own stop is Jordan's call.

