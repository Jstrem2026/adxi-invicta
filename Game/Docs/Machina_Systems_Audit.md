# Deck 6 Machina: systems audit

Made by `Invicta/tools/systems_layers.py` on 2026-11-29 from the deck's design data and the thresholds in `Invicta/data/standards.json` (`systems`). The four layers are in `Invicta/data/systems/D6.json` and show on the map with the **Systems** button. Everything the layers place (substation reach, bridges) is **canon** (Jordan, 29 Nov 2026: "Make everything canon on deck 6 and deck 5"). Hull, deck outline, districts and the Spine Atrium are untouched.

**Target (Jordan, 29 Nov 2026 (canon with the Deck 6 plans)):** 160,000 residents plus about 10,000 daily transients, 170,000 at peak. Sheet S6 lists a design population of 160,000; both stay on record.

## Summary

| Check | Target | Now | |
|---|---|---|---|
| Beds for residents | 155,200 to 160,000 (canon full capacity) | 157,017 | ✅ |
| Home floor area | 60,277,902 sq ft (5,600,000 m²) (35 m² each) | 201,676,148 sq ft (18,736,326 m²) (119.3 m² each) | ✅ |
| Arrivals | none on this deck | no arrivals hall (checks do not apply) | ✅ |
| Buildings with a height | all | 0 missing (0 roads stay at deck level) | ✅ |
| Nothing in a berth or within 197 ft (60 m) of the ceiling | none | 0 in berths, 0 too high | ✅ |
| Every part of the floor inside a sealable zone | all | 53 zones, nothing outside | ✅ |
| Substation within 0.62 mi (1 km) of every spot | all | nothing outside reach | ✅ |
| A second substation within 1.24 mi (2 km) (N+1) | all | nothing on one feed | ✅ |
| Service shaft (water, waste risers) in every precinct | all | 0 missing | ✅ |
| Street mains clear of berths and launch aprons | all | all clear | ✅ |
| Homes with every need in a 5 and 10 minute walk | all | 100 of 100 buildings (157,017 of 157,017 residents) | ✅ |

## 1. Capacity

Beds are counted room by room from the plans with the occupancy rules in `standards.json` (`capacity.occupancy`): 1.5 people in a one-bedroom flat, 2.5 in two bedrooms, 3.5 in three, 4 to 5 in a house; a bunk room holds the bunks its description names, otherwise one per 91 sq ft (8.5 m²). Rooms repeated on several floors are counted on every floor. Hotel and hostel rooms are visitor beds. Bunks in fire stations, police posts, clinics, offices, hangars and plants are on-duty beds for crews on shift, not homes (440 of them).

- Residents' beds: **157,017** of 160,000.
- Visitor beds (hotels, hostels, crew cabins): 0.
- Home floor area: 201,676,148 sq ft (18,736,326 m²), 119.3 m² (1,284 sq ft) per resident against 35 m² (377 sq ft).
- Arrivals: 0 sq ft (0.0 m²) of processing halls plus 0 sq ft (0.0 m²) of visitor rooms. Health screening and border control have room for about 0 booths, desks and lanes (one per 323 sq ft, 30 m², of screening and passport floor); at one person a minute each that is about 0 an hour, far over the 3,200 needed, so arrivals are not the limit.

| Precinct | District | Residents | Visitor beds | Floor area |
|---|---|---|---|---|
| P1 Scrubber Halls | Air Plant | 0 | 0 | 51,907,196 sq ft (4,822,336 m²) |
| P2 Oxygen Works | Air Plant | 0 | 0 | 68,624,110 sq ft (6,375,388 m²) |
| P3 Air Intake Halls | Air Plant | 0 | 0 | 51,456,812 sq ft (4,780,494 m²) |
| P4 Climate Control | Air Plant | 0 | 0 | 45,230,902 sq ft (4,202,088 m²) |
| P5 Air Plant Centre | Air Plant | 9,603 | 0 | 19,740,206 sq ft (1,833,925 m²) |
| P1 Governor's Quarter | Core Plaza | 0 | 0 | 6,056,681 sq ft (562,684 m²) |
| P2 Station Quarter | Core Plaza | 0 | 0 | 1,625,684 sq ft (151,031 m²) |
| P3 Guild Quarter | Core Plaza | 0 | 0 | 5,242,294 sq ft (487,025 m²) |
| P4 Spine Bus Quarter | Core Plaza | 0 | 0 | 3,613,574 sq ft (335,712 m²) |
| P1 South Lock | Drift Root | 4,672 | 0 | 50,469,374 sq ft (4,688,758 m²) |
| P2 Drift Navigation | Drift Root | 0 | 0 | 42,198,439 sq ft (3,920,363 m²) |
| P3 Drift Engine Root | Drift Root | 0 | 0 | 64,511,661 sq ft (5,993,329 m²) |
| P1 Quarter Commons | Engineers' Quarter | 10,162 | 0 | 38,840,604 sq ft (3,608,410 m²) |
| P2 Station Homes | Engineers' Quarter | 15,453 | 0 | 27,910,434 sq ft (2,592,964 m²) |
| P3 Gallery Homes | Engineers' Quarter | 24,426 | 0 | 43,592,957 sq ft (4,049,918 m²) |
| P4 Hullside Homes | Engineers' Quarter | 23,704 | 0 | 46,302,277 sq ft (4,301,622 m²) |
| P1 Aegis Generator Halls | Grid Control | 0 | 0 | 29,047,846 sq ft (2,698,633 m²) |
| P2 Lattice Works | Grid Control | 0 | 0 | 43,990,759 sq ft (4,086,875 m²) |
| P3 Ring Main Switchyards | Grid Control | 0 | 0 | 63,203,361 sq ft (5,871,784 m²) |
| P4 Grid Control Centre | Grid Control | 14,566 | 0 | 45,712,824 sq ft (4,246,860 m²) |
| P1 North Lock | Reactor Halls | 0 | 0 | 54,899,854 sq ft (5,100,363 m²) |
| P2 The Hex | Reactor Halls | 0 | 0 | 36,891,443 sq ft (3,427,327 m²) |
| P3 Void Reactor | Reactor Halls | 0 | 0 | 54,635,815 sq ft (5,075,833 m²) |
| P4 Drive Halls | Reactor Halls | 0 | 0 | 69,660,029 sq ft (6,471,628 m²) |
| P5 Reactor Station | Reactor Halls | 0 | 0 | 48,978,368 sq ft (4,550,239 m²) |
| P6 Reactor Services | Reactor Halls | 2,918 | 0 | 28,003,413 sq ft (2,601,602 m²) |
| P7 Operators' Row | Reactor Halls | 11,821 | 0 | 33,421,191 sq ft (3,104,930 m²) |
| P1 Yards Gate | Systems Yards | 19,974 | 0 | 47,816,684 sq ft (4,442,315 m²) |
| P2 Gravity Plate Works | Systems Yards | 0 | 0 | 68,644,001 sq ft (6,377,236 m²) |
| P3 Maintenance Depots | Systems Yards | 0 | 0 | 45,037,862 sq ft (4,184,154 m²) |
| P4 Spare Systems Stores | Systems Yards | 0 | 0 | 66,737,142 sq ft (6,200,083 m²) |
| P1 Intake Works | Waterworks | 0 | 0 | 53,987,505 sq ft (5,015,603 m²) |
| P2 Reclamation Halls | Waterworks | 0 | 0 | 71,626,154 sq ft (6,654,287 m²) |
| P3 Purification Halls | Waterworks | 0 | 0 | 73,968,596 sq ft (6,871,907 m²) |
| P4 Reservoir Halls | Waterworks | 0 | 0 | 60,026,102 sq ft (5,576,607 m²) |
| P5 Waterworks Centre | Waterworks | 19,718 | 0 | 37,986,876 sq ft (3,529,096 m²) |

**Heights.** The other AI's "81 buildings missing heights" is the Deck 3 Canal Gardens (Kylee's district: 74 in Grand Canal, 7 in Garden Squares). On Deck 6, 0 stations, stops and depots have no height yet; 0 roads stay at deck level and need none.

Tallest buildings: Drift Engine Root Hall 1,004 ft (306 m), Fusion Core 1 741 ft (226 m), Fusion Core 2 741 ft (226 m), Fusion Core 3 741 ft (226 m), Fusion Core 4 741 ft (226 m). The clear height is 1,247 ft (380 m), so nothing comes near the ceiling or the craft that hover under it. Hull doors open straight into their berths, so no building stands in an approach path (0 buildings inside a berth or door).

## 2. Structure

The Invicta is built of void ore, which needs no support beams (Jordan, 29 Nov 2026, errata C12): no keel girders, sky columns, movement joints or load checks. The ring frames every 1,640 ft (500 m) stay only as the walls between the sealable zones, so a fire, a breach or bad air can be shut into one zone.

- **Sealable zones:** 53, one between each pair of ring frames the deck floor reaches. Sheet S5 counts 66 (F1 to F67); the deck was cut back to the concept hull (errata C10), so the zones at the tip of the bow fall outside it.

## 3. Utilities

| System | Sized for 170,000 at peak | Rule |
|---|---|---|
| Air | 3,825 m³/s (3,400 to 4,250; 42 to 53 cfm a person) plus hangar exhaust | Hangars and port yards at negative pressure, homes and civic blocks at positive; 45 street crossings get air curtains |
| Water | 25,500 m³ a day (40 US gal a person) plus 15,000 m³ washdown | Potable and recycled greywater loops; blackwater down the service shafts to Deck 6 Machina Waterworks and Deck 8 treatment, down the service shafts |
| Power | 450 to 600 MW for people and hangars | Ring bus, N+1 substations every 0.9 to 1.2 mi (1.5 to 2 km); 52 critical buildings on two feeds |
| Data | civic fibre in every street main, mesh per sector | Flight and military net air-gapped in its own duct bank (1 buildings) |

Jordan's spec sizes distribution for people and hangars at 450-600 MW. Canon Sheet S5 puts the whole deck's peacetime draw at 22.64 GW (gravity plates 6.26 GW, sky ceilings 5.30 GW, hangar operations 7.00 GW, homes and services 1.98 GW). The canon figures stand; the spec is the floor for the district substations.

- Substations: 201 in all. 23 precinct utility plants and substations on the deck floor, 1 big buildings with their own designed transformer bay or switch room, and 177 sites in the 197 ft (60 m) service layer under the floor (canon), placed on the structural grid where the floor above is hangars, berths and aprons with no land to spare. The service-layer sites are an **assumption** until the service layer is designed. 0.0 acres (0 m²) of the deck is more than 0.62 mi (1 km) from one, and 0.0 acres (0 m²) has no second one within 1.24 mi (2 km).
- Precincts with no service shaft: none.
- Mains that would cross a berth or launch apron: none.

## 4. Walkability

Walks are measured on a 82 ft (25 m) grid along streets, plazas and parks and round buildings (under 3% from true). A walk may not cross a hangar apron, berth, freight road, taxiway or the Keelway except where a street or station crosses it. 5-minute walk, 1,312 ft (400 m): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift. 10-minute walk, 2,461 ft (750 m): medical clinic, school or training hall, park or greenway, civic or orientation office, fire station or post, police post.

| Need | Home buildings missing it | Residents |
|---|---|---|
| food hall or grocer | 0 | 0 |
| café or third place | 0 | 0 |
| first aid or pharmacy | 0 | 0 |
| transit stop or lift | 0 | 0 |
| medical clinic | 0 | 0 |
| school or training hall | 0 | 0 |
| park or greenway | 0 | 0 |
| civic or orientation office | 0 | 0 |
| fire station or post | 0 | 0 |
| police post | 0 | 0 |

0 home buildings would pass if a hazard could be crossed: they need a pedestrian bridge.

