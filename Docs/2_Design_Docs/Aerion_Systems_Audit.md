# Deck 5 Aerion: systems audit

Made by `Invicta/tools/systems_layers.py` on 2026-11-30 from the deck's design data and the thresholds in `Invicta/data/standards.json` (`systems`). The four layers are in `Invicta/data/systems/D5.json` and show on the map with the **Systems** button. Everything the layers place (substation reach, bridges) is **canon** (Jordan, 29 Nov 2026: "Make everything canon on deck 6 and deck 5"). Hull, deck outline, districts and the Spine Atrium are untouched.

**Target (Jordan, 28 Nov 2026):** 180,000 residents plus about 25,000 daily transients, 205,000 at peak. Sheet S5 lists a design population of 200,000; both stay on record.

## Summary

| Check | Target | Now | |
|---|---|---|---|
| Beds for residents | 180,000 | 291,372 | ✅ |
| Home floor area | 67,812,640 sq ft (6,300,000 m²) (35 m² each) | 182,479,056 sq ft (16,952,858 m²) (58.2 m² each) | ✅ |
| Arrivals floor area | 3,229,173 sq ft (300,000 m²) to 4,036,467 sq ft (375,000 m²) | 74,290,189 sq ft (6,901,784 m²) | ✅ |
| Arrivals cleared per hour | 2,500 to 3,200 | 287,520 (4,792 booths and lanes) | ✅ |
| Buildings with a height | all | 0 missing (11 roads stay at deck level) | ✅ |
| Nothing in a berth or within 197 ft (60 m) of the ceiling | none | 0 in berths, 0 too high | ✅ |
| Every part of the floor inside a sealable zone | all | 62 zones, nothing outside | ✅ |
| Substation within 0.62 mi (1 km) of every spot | all | 2.5 acres (10,000 m²) outside reach | ✅ |
| A second substation within 1.24 mi (2 km) (N+1) | all | nothing on one feed | ✅ |
| Service shaft (water, waste risers) in every precinct | all | 0 missing | ✅ |
| Street mains clear of berths and launch aprons | all | all clear | ✅ |
| Homes with every need in a 5 and 10 minute walk | all | 99 of 99 buildings (291,372 of 291,372 residents) | ✅ |

## 1. Capacity

Beds are counted room by room from the plans with the occupancy rules in `standards.json` (`capacity.occupancy`): 1.5 people in a one-bedroom flat, 2.5 in two bedrooms, 3.5 in three, 4 to 5 in a house; a bunk room holds the bunks its description names, otherwise one per 91 sq ft (8.5 m²). Rooms repeated on several floors are counted on every floor. Hotel and hostel rooms are visitor beds. Bunks in fire stations, police posts, clinics, offices, hangars and plants are on-duty beds for crews on shift, not homes (4,236 of them).

- Residents' beds: **291,372** of 180,000.
- Visitor beds (hotels, hostels, crew cabins): 37,358.
- Home floor area: 182,479,056 sq ft (16,952,858 m²), 58.2 m² (626 sq ft) per resident against 35 m² (377 sq ft).
- Arrivals: 38,683,107 sq ft (3,593,778 m²) of processing halls plus 35,607,083 sq ft (3,308,006 m²) of visitor rooms. Health screening and border control have room for about 4,792 booths, desks and lanes (one per 323 sq ft, 30 m², of screening and passport floor); at one person a minute each that is about 287,520 an hour, far over the 3,200 needed, so arrivals are not the limit.

| Precinct | District | Residents | Visitor beds | Floor area |
|---|---|---|---|---|
| P1 Governor's Quarter | Atrium Plaza | 0 | 0 | 6,297,222 sq ft (585,031 m²) |
| P2 Station Quarter | Atrium Plaza | 0 | 0 | 4,634,811 sq ft (430,588 m²) |
| P3 Guild Quarter | Atrium Plaza | 0 | 1,408 | 8,798,625 sq ft (817,419 m²) |
| P4 Rim Gardens | Atrium Plaza | 0 | 0 | 2,571,983 sq ft (238,945 m²) |
| P1 Cruiser Gates | Cruiser Docks | 0 | 0 | 6,349,179 sq ft (589,858 m²) |
| P2 Fleet Stores | Cruiser Docks | 0 | 0 | 31,639,021 sq ft (2,939,361 m²) |
| P3 Cruiser Repair Yards | Cruiser Docks | 0 | 0 | 50,176,208 sq ft (4,661,522 m²) |
| P4 Dock Freight | Cruiser Docks | 0 | 0 | 65,574,231 sq ft (6,092,045 m²) |
| P5 Fleet Quarter | Cruiser Docks | 23,700 | 8 | 46,737,160 sq ft (4,342,024 m²) |
| P6 Dockside | Cruiser Docks | 1,847 | 7,736 | 14,941,525 sq ft (1,388,113 m²) |
| P1 Port Approach | Flight Control | 0 | 0 | 6,033,936 sq ft (560,571 m²) |
| P2 Briefing Halls | Flight Control | 0 | 156 | 38,623,873 sq ft (3,588,275 m²) |
| P3 Beacon | Flight Control | 0 | 0 | 7,341,687 sq ft (682,065 m²) |
| P4 Dispatch | Flight Control | 0 | 0 | 26,952,920 sq ft (2,504,008 m²) |
| P5 Starboard Approach | Flight Control | 0 | 0 | 9,441,403 sq ft (877,135 m²) |
| P1 Flight School | Pilots' Quarter | 98,039 | 0 | 91,305,683 sq ft (8,482,575 m²) |
| P2 Simulator Halls | Pilots' Quarter | 0 | 0 | 64,748,413 sq ft (6,015,324 m²) |
| P3 Pilots' Commons | Pilots' Quarter | 21,091 | 6,648 | 54,757,824 sq ft (5,087,168 m²) |
| P4 Port Homes | Pilots' Quarter | 62,606 | 0 | 62,800,317 sq ft (5,834,340 m²) |
| P5 Quarter Station | Pilots' Quarter | 0 | 1,916 | 5,694,292 sq ft (529,017 m²) |
| P6 Starboard Homes | Pilots' Quarter | 57,843 | 0 | 61,840,962 sq ft (5,745,213 m²) |
| P2 Arrivals | Port of Arrivals | 160 | 756 | 19,280,920 sq ft (1,791,256 m²) |
| P5 Terminals | Port of Arrivals | 0 | 0 | 60,419,232 sq ft (5,613,130 m²) |
| P6 Concourse | Port of Arrivals | 0 | 18,581 | 52,425,489 sq ft (4,870,487 m²) |
| P7 Station | Port of Arrivals | 0 | 0 | 68,810,336 sq ft (6,392,689 m²) |
| P1 Bow Docks | Port of Arrivals | 0 | 149 | 26,244,719 sq ft (2,438,214 m²) |
| P3 Stern Docks | Port of Arrivals | 0 | 0 | 51,669,292 sq ft (4,800,234 m²) |
| P4 Freight | Port of Arrivals | 0 | 0 | 141,867,864 sq ft (13,179,955 m²) |
| P8 Shuttle Yards | Port of Arrivals | 0 | 0 | 74,883,356 sq ft (6,956,891 m²) |
| P1 Keelway Gate | Strike Hangars | 3,534 | 0 | 11,245,758 sq ft (1,044,765 m²) |
| P2 Ordnance Yards | Strike Hangars | 11,004 | 0 | 210,460,091 sq ft (19,552,381 m²) |
| P3 Port Launch Wing | Strike Hangars | 0 | 0 | 5,144,482 sq ft (477,938 m²) |
| P4 Starboard Launch Wing | Strike Hangars | 0 | 0 | 5,548,107 sq ft (515,436 m²) |
| P5 Port Rack Halls | Strike Hangars | 0 | 0 | 124,144,277 sq ft (11,533,380 m²) |
| P6 Starboard Rack Halls | Strike Hangars | 0 | 0 | 114,622,360 sq ft (10,648,765 m²) |
| P7 Port Repair Yards | Strike Hangars | 0 | 0 | 38,757,830 sq ft (3,600,720 m²) |
| P8 Wing Command | Strike Hangars | 11,548 | 0 | 95,230,980 sq ft (8,847,247 m²) |
| P9 Starboard Repair Yards | Strike Hangars | 0 | 0 | 40,694,731 sq ft (3,780,664 m²) |

**Heights.** The other AI's "81 buildings missing heights" is the Deck 3 Canal Gardens (Kylee's district: 74 in Grand Canal, 7 in Garden Squares). On Deck 5, 0 stations, stops and depots have no height yet; 11 roads stay at deck level and need none.

Tallest buildings: Grand Port Hotel 263 ft (80 m), The Beacon 262 ft (80 m), Rack Hall 1 212 ft (64 m), Rack Hall 2 212 ft (64 m), Rack Hall 3 212 ft (64 m). The clear height is 1,969 ft (600 m), so nothing comes near the ceiling or the craft that hover under it. Hull doors open straight into their berths, so no building stands in an approach path (0 buildings inside a berth or door).

## 2. Structure

The Invicta is built of void ore, which needs no support beams (Jordan, 29 Nov 2026, errata C12): no keel girders, sky columns, movement joints or load checks. The ring frames every 1,640 ft (500 m) stay only as the walls between the sealable zones, so a fire, a breach or bad air can be shut into one zone.

- **Sealable zones:** 62, one between each pair of ring frames the deck floor reaches. Sheet S5 counts 66 (F1 to F67); the deck was cut back to the concept hull (errata C10), so the zones at the tip of the bow fall outside it.

## 3. Utilities

| System | Sized for 205,000 at peak | Rule |
|---|---|---|
| Air | 4,612 m³/s (4,100 to 5,125; 42 to 53 cfm a person) plus hangar exhaust | Hangars and port yards at negative pressure, homes and civic blocks at positive; 69 street crossings get air curtains |
| Water | 30,750 m³ a day (40 US gal a person) plus 15,000 m³ washdown | Potable and recycled greywater loops; blackwater down the service shafts to Deck 6 Machina Waterworks and Deck 8 treatment, down the service shafts |
| Power | 450 to 600 MW for people and hangars | Ring bus, N+1 substations every 0.9 to 1.2 mi (1.5 to 2 km); 122 critical buildings on two feeds |
| Data | civic fibre in every street main, mesh per sector | Flight and military net air-gapped in its own duct bank (169 buildings) |

Jordan's spec sizes distribution for people and hangars at 450-600 MW. Canon Sheet S5 puts the whole deck's peacetime draw at 22.64 GW (gravity plates 6.26 GW, sky ceilings 5.30 GW, hangar operations 7.00 GW, homes and services 1.98 GW). The canon figures stand; the spec is the floor for the district substations.

- Substations: 223 in all. 33 precinct utility plants and substations on the deck floor, 6 big buildings with their own designed transformer bay or switch room, and 184 sites in the 197 ft (60 m) service layer under the floor (canon), placed on the structural grid where the floor above is hangars, berths and aprons with no land to spare. The service-layer sites are an **assumption** until the service layer is designed. 2.5 acres (10,000 m²) of the deck is more than 0.62 mi (1 km) from one, and 0.0 acres (0 m²) has no second one within 1.24 mi (2 km).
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

