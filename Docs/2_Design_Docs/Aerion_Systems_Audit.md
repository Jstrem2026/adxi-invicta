# Deck 5 Aerion: systems audit

Made by `Invicta/tools/systems_layers.py` on 2026-11-28 from the deck's design data and the thresholds in `Invicta/data/standards.json` (`systems`). The four layers are in `Invicta/data/systems/D5.json` and show on the map with the **Systems** button. Everything the layers place (sky columns, joints, substation reach, bridges) is **proposed**: an engineering layer for Jordan to check, not canon. Hull, deck outline, districts and the Spine Atrium are untouched.

**Target (Jordan, 28 Nov 2026):** 180,000 residents plus about 25,000 daily transients, 205,000 at peak. Sheet S5 lists a design population of 200,000; both stay on record.

## Summary

| Check | Target | Now | |
|---|---|---|---|
| Beds for residents | 180,000 | 292,446 | ✅ |
| Home floor area | 67,812,640 sq ft (6,300,000 m²) (35 m² each) | 183,442,039 sq ft (17,042,322 m²) (58.3 m² each) | ✅ |
| Arrivals floor area | 3,229,173 sq ft (300,000 m²) to 4,036,467 sq ft (375,000 m²) | 74,290,189 sq ft (6,901,784 m²) | ✅ |
| Arrivals cleared per hour | 2,500 to 3,200 | 287,520 (4,792 booths and lanes) | ✅ |
| Buildings with a height | all | 0 missing (11 roads stay at deck level) | ✅ |
| Nothing in a berth or within 197 ft (60 m) of the ceiling | none | 0 in berths, 0 too high | ✅ |
| Sky columns (one per km²) | about 300 | 295 (259 on open ground) | ✅ |
| Heavy loads carried by the main structure | all | 353 of 353 (55 of them on a transfer girder) | ✅ |
| Buildings over 197 ft (60 m) tied to the structure | all | 26 of 26 | ✅ |
| Substation within 0.62 mi (1 km) of every spot | all | 2.5 acres (10,000 m²) outside reach | ✅ |
| A second substation within 1.24 mi (2 km) (N+1) | all | nothing on one feed | ✅ |
| Service shaft (water, waste risers) in every precinct | all | 0 missing | ✅ |
| Street mains clear of berths and launch aprons | all | all clear | ✅ |
| Homes with every need in a 5 and 10 minute walk | all | 18 of 97 buildings (26,359 of 292,446 residents) | ⚠️ |

## 1. Capacity

Beds are counted room by room from the plans with the occupancy rules in `standards.json` (`capacity.occupancy`): 1.5 people in a one-bedroom flat, 2.5 in two bedrooms, 3.5 in three, 4 to 5 in a house; a bunk room holds the bunks its description names, otherwise one per 91 sq ft (8.5 m²). Rooms repeated on several floors are counted on every floor. Hotel and hostel rooms are visitor beds. Bunks in fire stations, police posts, clinics, offices, hangars and plants are on-duty beds for crews on shift, not homes (4,116 of them).

- Residents' beds: **292,446** of 180,000.
- Visitor beds (hotels, hostels, crew cabins): 37,358.
- Home floor area: 183,442,039 sq ft (17,042,322 m²), 58.3 m² (628 sq ft) per resident against 35 m² (377 sq ft).
- Arrivals: 38,683,107 sq ft (3,593,778 m²) of processing halls plus 35,607,083 sq ft (3,308,006 m²) of visitor rooms. Health screening and border control have room for about 4,792 booths, desks and lanes (one per 323 sq ft, 30 m², of screening and passport floor); at one person a minute each that is about 287,520 an hour, far over the 3,200 needed, so arrivals are not the limit.

| Precinct | District | Residents | Visitor beds | Floor area |
|---|---|---|---|---|
| P1 Governor's Quarter | Atrium Plaza | 0 | 0 | 6,281,872 sq ft (583,605 m²) |
| P2 Station Quarter | Atrium Plaza | 0 | 0 | 4,484,331 sq ft (416,608 m²) |
| P3 Guild Quarter | Atrium Plaza | 0 | 1,408 | 8,749,542 sq ft (812,859 m²) |
| P4 Rim Gardens | Atrium Plaza | 0 | 0 | 2,215,966 sq ft (205,870 m²) |
| P1 Cruiser Gates | Cruiser Docks | 0 | 0 | 6,290,440 sq ft (584,401 m²) |
| P2 Fleet Stores | Cruiser Docks | 0 | 0 | 31,575,826 sq ft (2,933,490 m²) |
| P3 Cruiser Repair Yards | Cruiser Docks | 0 | 0 | 50,121,915 sq ft (4,656,478 m²) |
| P4 Dock Freight | Cruiser Docks | 0 | 0 | 65,486,204 sq ft (6,083,867 m²) |
| P5 Fleet Quarter | Cruiser Docks | 23,700 | 8 | 46,726,117 sq ft (4,340,998 m²) |
| P6 Dockside | Cruiser Docks | 1,482 | 7,736 | 13,871,786 sq ft (1,288,731 m²) |
| P1 Port Approach | Flight Control | 0 | 0 | 6,033,936 sq ft (560,571 m²) |
| P2 Briefing Halls | Flight Control | 0 | 156 | 38,623,873 sq ft (3,588,275 m²) |
| P3 Beacon | Flight Control | 0 | 0 | 7,332,172 sq ft (681,181 m²) |
| P4 Dispatch | Flight Control | 0 | 0 | 26,952,920 sq ft (2,504,008 m²) |
| P5 Starboard Approach | Flight Control | 0 | 0 | 9,441,403 sq ft (877,135 m²) |
| P1 Flight School | Pilots' Quarter | 98,068 | 0 | 91,305,683 sq ft (8,482,575 m²) |
| P2 Simulator Halls | Pilots' Quarter | 0 | 0 | 64,748,413 sq ft (6,015,324 m²) |
| P3 Pilots' Commons | Pilots' Quarter | 21,091 | 6,648 | 54,757,824 sq ft (5,087,168 m²) |
| P4 Port Homes | Pilots' Quarter | 63,364 | 0 | 62,797,217 sq ft (5,834,052 m²) |
| P5 Quarter Station | Pilots' Quarter | 0 | 1,916 | 5,646,102 sq ft (524,540 m²) |
| P6 Starboard Homes | Pilots' Quarter | 58,495 | 0 | 61,837,862 sq ft (5,744,925 m²) |
| P2 Arrivals | Port of Arrivals | 160 | 756 | 19,277,239 sq ft (1,790,914 m²) |
| P5 Terminals | Port of Arrivals | 0 | 0 | 60,329,677 sq ft (5,604,810 m²) |
| P6 Concourse | Port of Arrivals | 0 | 18,581 | 52,425,489 sq ft (4,870,487 m²) |
| P7 Station | Port of Arrivals | 0 | 0 | 68,770,004 sq ft (6,388,942 m²) |
| P1 Bow Docks | Port of Arrivals | 0 | 149 | 26,227,077 sq ft (2,436,575 m²) |
| P3 Stern Docks | Port of Arrivals | 0 | 0 | 51,665,611 sq ft (4,799,892 m²) |
| P4 Freight | Port of Arrivals | 0 | 0 | 141,811,278 sq ft (13,174,698 m²) |
| P8 Shuttle Yards | Port of Arrivals | 0 | 0 | 74,788,849 sq ft (6,948,111 m²) |
| P1 Keelway Gate | Strike Hangars | 3,534 | 0 | 11,191,281 sq ft (1,039,704 m²) |
| P2 Ordnance Yards | Strike Hangars | 11,004 | 0 | 209,284,866 sq ft (19,443,199 m²) |
| P3 Port Launch Wing | Strike Hangars | 0 | 0 | 4,985,456 sq ft (463,164 m²) |
| P4 Starboard Launch Wing | Strike Hangars | 0 | 0 | 5,381,719 sq ft (499,978 m²) |
| P5 Port Rack Halls | Strike Hangars | 0 | 0 | 124,131,081 sq ft (11,532,154 m²) |
| P6 Starboard Rack Halls | Strike Hangars | 0 | 0 | 114,577,582 sq ft (10,644,605 m²) |
| P7 Port Repair Yards | Strike Hangars | 0 | 0 | 37,555,361 sq ft (3,489,007 m²) |
| P8 Wing Command | Strike Hangars | 11,548 | 0 | 95,216,255 sq ft (8,845,879 m²) |
| P9 Starboard Repair Yards | Strike Hangars | 0 | 0 | 39,491,089 sq ft (3,668,842 m²) |

**Heights.** The other AI's "81 buildings missing heights" is the Deck 3 Canal Gardens (Kylee's district: 74 in Grand Canal, 7 in Garden Squares). On Deck 5, 0 stations, stops and depots have no height yet; 11 roads stay at deck level and need none.

Tallest buildings: Grand Port Hotel 263 ft (80 m), The Beacon 262 ft (80 m), Rack Hall 1 212 ft (64 m), Rack Hall 2 212 ft (64 m), Rack Hall 3 212 ft (64 m). The clear height is 1,969 ft (600 m), so nothing comes near the ceiling or the craft that hover under it. Hull doors open straight into their berths, so no building stands in an approach path (0 buildings inside a berth or door).

## 2. Structure

From Sheet S0: 69 ring frames (20 × 20 m trusses) every 1,640 ft (500 m), five keel girders the full length, and about one sky column (131 ft (40 m) across) per km². The keel girders' positions are not drawn on any sheet; the layer spaces them 8,202 ft (2.5 km) apart (assumption).

- **Sectors and movement joints:** 345 sectors of about 3,281 ft (1 km), with 2 ft (0.6 m) movement joints on the frame and lane lines that cut the fewest buildings. 301 buildings span a joint and need their own movement joint on that line; 468 street crossings need flexible couplings in the mains.
- **Sky columns:** 295 placed on ring frames at the middle of each full sector, 259 on open ground; 36 pass through a building (they become part of its core).
- **Heavy loads** (hangars, berths, cranes, lifts, teleport halls, towers, depots): 298 of 353 stand on a ring frame, keel girder or within 820 ft (250 m) of a sky column. The other 55 get a transfer girder under the slab to the nearest ring frame (never more than 820 ft (250 m), since frames are 1,640 ft (500 m) apart); the girders are in the layer.
- **Tall buildings** over 197 ft (60 m): 26 of 26 are tied in.

On transfer girders:

- Berths Fire Station (`D5-cruiser-docks-P1-13`): transfer girder to F44 (796 ft (242 m)).
- Berth Utility Plant (`D5-cruiser-docks-P1-15`): transfer girder to F46 (804 ft (245 m)).
- Quay Yard 5 (`D5-cruiser-docks-P1-21`): transfer girder to F44 (352 ft (107 m)).
- Dock Freight Office (`D5-cruiser-docks-P4-07`): transfer girder to F36 (386 ft (118 m)).
- Dock Freight Utility Plant (`D5-cruiser-docks-P4-12`): transfer girder to F40 (545 ft (166 m)).
- Dock Freight Service Shaft (`D5-cruiser-docks-P4-13`): transfer girder to F40 (566 ft (172 m)).
- Container Stacks 3 (`D5-cruiser-docks-P4-18`): transfer girder to F36 (386 ft (118 m)).
- Dockside Offices (`D5-cruiser-docks-P6-03`): transfer girder to F48 (530 ft (162 m)).
- Dockside Hostel (`D5-cruiser-docks-P6-05`): transfer girder to F50 (479 ft (146 m)).
- Dockside Pod Stop (`D5-cruiser-docks-P6-08`): transfer girder to F53 (804 ft (245 m)).
- Dockside Shops 2 (`D5-cruiser-docks-P6-13`): transfer girder to F50 (479 ft (146 m)).
- Dockside Shops 8 (`D5-cruiser-docks-P6-25`): transfer girder to F53 (779 ft (238 m)).
- Dockside Shops 9 (`D5-cruiser-docks-P6-27`): transfer girder to F54 (820 ft (250 m)).
- Dockside Neighbourhood Hub 2 (`D5-cruiser-docks-P6-30`): transfer girder to F54 (85 ft (26 m)).
- Antenna Field 3 (`D5-flight-control-P1-11`): transfer girder to F56 (766 ft (234 m)).
- Beacon Utility Plant (`D5-flight-control-P3-07`): transfer girder to F58 (491 ft (150 m)).
- Antenna Field 11 (`D5-flight-control-P5-19`): transfer girder to F58 (650 ft (198 m)).
- Pilots' Towers 2 (`D5-pilots-quarter-P4-02`): transfer girder to F64 (405 ft (123 m)).
- Starboard Towers 1 (`D5-pilots-quarter-P6-01`): transfer girder to F63 (257 ft (78 m)).
- Arrival hangar (`D5-port-of-arrivals-P2-02`): transfer girder to F42 (525 ft (160 m)).
- Arrivals Crew Airlocks (`D5-port-of-arrivals-P2-24`): transfer girder to F43 (768 ft (234 m)).
- Station Pod Depot (`D5-port-of-arrivals-P7-07`): transfer girder to F48 (787 ft (240 m)).
- Bow Docks Fire Station (`D5-port-of-arrivals-P1-02`): transfer girder to F39 (802 ft (244 m)).
- Bow Docks Chandlery (`D5-port-of-arrivals-P1-03`): transfer girder to F39 (787 ft (240 m)).
- Bow Docks Police Post (`D5-port-of-arrivals-P1-04`): transfer girder to F40 (820 ft (250 m)).
- Bow Docks Utility Plant (`D5-port-of-arrivals-P1-08`): transfer girder to F38 (738 ft (225 m)).
- Bow Docks Service Shaft (`D5-port-of-arrivals-P1-09`): transfer girder to F39 (361 ft (110 m)).
- Bow Guard Berth (`D5-port-of-arrivals-P1-13`): transfer girder to F41 (246 ft (75 m)).
- Bow Docks Crew Airlocks (`D5-port-of-arrivals-P1-15`): transfer girder to F39 (736 ft (224 m)).
- Stern Docks Private Flights Lounge (`D5-port-of-arrivals-P3-02`): transfer girder to F47 (820 ft (250 m)).
- Stern Docks Police Post (`D5-port-of-arrivals-P3-04`): transfer girder to F48 (554 ft (169 m)).
- Stern Docks Utility Plant (`D5-port-of-arrivals-P3-12`): transfer girder to F54 (574 ft (175 m)).
- Stern Guard Berth (`D5-port-of-arrivals-P3-19`): transfer girder to F55 (230 ft (70 m)).
- Stern Docks Crew Airlocks (`D5-port-of-arrivals-P3-20`): transfer girder to F51 (45 ft (14 m)).
- Engine Test Hall (`D5-port-of-arrivals-P8-19`): transfer girder to F48 (509 ft (155 m)).
- Strike Hangars Clinic (`D5-strike-hangars-P1-07`): transfer girder to F5 (806 ft (246 m)).
- Gate Yard 6 (`D5-strike-hangars-P1-24`): transfer girder to F7 (796 ft (242 m)).
- Fuel Control Room (`D5-strike-hangars-P2-15`): transfer girder to F14 (669 ft (204 m)).
- Blast Berm 7 (`D5-strike-hangars-P2-36`): transfer girder to F14 (384 ft (117 m)).
- Blast Berm 10 (`D5-strike-hangars-P2-42`): transfer girder to F10 (347 ft (106 m)).
- Port Launch Service Shaft (`D5-strike-hangars-P3-12`): transfer girder to F26 (647 ft (197 m)).
- Starboard Launch Ready Rooms (`D5-strike-hangars-P4-10`): transfer girder to F22 (772 ft (235 m)).
- Launch Apron 7 (`D5-strike-hangars-P4-20`): transfer girder to F24 (224 ft (68 m)).
- Port Rack Lift Control (`D5-strike-hangars-P5-08`): transfer girder to F20 (372 ft (113 m)).
- Port Racks Service Shaft (`D5-strike-hangars-P5-23`): transfer girder to F26 (361 ft (110 m)).
- Taxi Apron 5 (`D5-strike-hangars-P5-33`): transfer girder to F26 (361 ft (110 m)).
- Open Bay 9 (`D5-strike-hangars-P5-40`): transfer girder to F20 (259 ft (79 m)).
- Open Bay 12 (`D5-strike-hangars-P5-46`): transfer girder to F25 (796 ft (242 m)).
- Taxi Apron 13 (`D5-strike-hangars-P5-49`): transfer girder to F26 (820 ft (250 m)).
- Starboard Hangar Canteen (`D5-strike-hangars-P6-18`): transfer girder to F24 (544 ft (166 m)).
- Starboard Racks Service Shaft (`D5-strike-hangars-P6-24`): transfer girder to F26 (443 ft (135 m)).
- Taxi Apron 6 (`D5-strike-hangars-P6-36`): transfer girder to F26 (443 ft (135 m)).
- Taxi Apron 9 (`D5-strike-hangars-P6-42`): transfer girder to F20 (259 ft (79 m)).
- Open Bay 12 (`D5-strike-hangars-P6-47`): transfer girder to F21 (820 ft (250 m)).
- Hangar Commissary (`D5-strike-hangars-P8-15`): transfer girder to F32 (796 ft (243 m)).

Buildings with their own movement joint (where a sector joint runs through them): 301. Small buildings on a joint line (12) have the joint jog round them instead.

## 3. Utilities

| System | Sized for 205,000 at peak | Rule |
|---|---|---|
| Air | 4,612 m³/s (4,100 to 5,125; 42 to 53 cfm a person) plus hangar exhaust | Hangars and port yards at negative pressure, homes and civic blocks at positive; 69 street crossings get air curtains |
| Water | 30,750 m³ a day (40 US gal a person) plus 15,000 m³ washdown | Potable and recycled greywater loops; blackwater down the service shafts to Deck 6 Machina Waterworks and Deck 8 treatment, down the service shafts |
| Power | 450 to 600 MW for people and hangars | Ring bus, N+1 substations every 0.9 to 1.2 mi (1.5 to 2 km); 113 critical buildings on two feeds |
| Data | civic fibre in every street main, mesh per sector | Flight and military net air-gapped in its own duct bank (117 buildings) |

Jordan's spec sizes distribution for people and hangars at 450-600 MW. Canon Sheet S5 puts the whole deck's peacetime draw at 22.64 GW (gravity plates 6.26 GW, sky ceilings 5.30 GW, hangar operations 7.00 GW, homes and services 1.98 GW). The canon figures stand; the spec is the floor for the district substations.

- Substations: 223 in all. 33 precinct utility plants and substations on the deck floor, 6 big buildings with their own designed transformer bay or switch room, and 184 sites in the 197 ft (60 m) service layer under the floor (canon), placed on the structural grid where the floor above is hangars, berths and aprons with no land to spare. The service-layer sites are an **assumption** until the service layer is designed. 2.5 acres (10,000 m²) of the deck is more than 0.62 mi (1 km) from one, and 0.0 acres (0 m²) has no second one within 1.24 mi (2 km).
- Precincts with no service shaft: none.
- Mains that would cross a berth or launch apron: none.

## 4. Walkability

Walks are measured on a 82 ft (25 m) grid along streets, plazas and parks and round buildings (under 3% from true). A walk may not cross a hangar apron, berth, freight road, taxiway or the Keelway except where a street or station crosses it. 5-minute walk, 1,312 ft (400 m): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift. 10-minute walk, 2,461 ft (750 m): medical clinic, school or training hall, park or greenway, civic or orientation office, fire station or post, police post.

| Need | Home buildings missing it | Residents |
|---|---|---|
| food hall or grocer | 36 | 74,650 |
| café or third place | 56 | 209,629 |
| first aid or pharmacy | 57 | 180,579 |
| transit stop or lift | 75 | 258,274 |
| medical clinic | 39 | 127,399 |
| school or training hall | 13 | 39,229 |
| park or greenway | 0 | 0 |
| civic or orientation office | 65 | 201,354 |
| fire station or post | 71 | 242,404 |
| police post | 71 | 258,375 |

1 home buildings would pass if a hazard could be crossed: they need a pedestrian bridge.

Home buildings missing the most:

- Armorers' Lodge (`D5-strike-hangars-P2-17`, 11,004 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, school or training hall, civic or orientation office, fire station or post, police post.
- Duty Crew Lodge 2 (`D5-strike-hangars-P8-10`, 6,304 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, school or training hall, civic or orientation office, fire station or post, police post.
- Duty Crew Lodge 1 (`D5-strike-hangars-P8-09`, 5,244 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, school or training hall, civic or orientation office, fire station or post, police post.
- Apartment Block 2 (`D5-pilots-quarter-P4-22`, 4,554 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Garden Court 4 (`D5-pilots-quarter-P6-31`, 3,848 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Apartment Block 6 (`D5-pilots-quarter-P4-38`, 3,510 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Garden Court 6 (`D5-pilots-quarter-P4-39`, 3,216 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Pilots' Towers 1 (`D5-pilots-quarter-P4-01`, 2,972 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Pilots' Towers 2 (`D5-pilots-quarter-P4-02`, 2,848 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Garden Court 2 (`D5-pilots-quarter-P4-23`, 2,628 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Trainee Flats (`D5-pilots-quarter-P6-09`, 1,668 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Terrace Row 5 (`D5-pilots-quarter-P6-37`, 1,368 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Apartment Block 3 (`D5-pilots-quarter-P4-26`, 1,305 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Garden Court 5 (`D5-pilots-quarter-P4-35`, 908 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Garden Apartments 3 (`D5-pilots-quarter-P6-08`, 860 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Crew Terraces 2 (`D5-pilots-quarter-P4-12`, 620 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Terrace Row 4 (`D5-pilots-quarter-P6-33`, 412 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Family Courts 1 (`D5-pilots-quarter-P6-10`, 305 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Terrace Row 2 (`D5-pilots-quarter-P4-25`, 256 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Courtyard Homes 2 (`D5-pilots-quarter-P4-09`, 230 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Crew Terraces 3 (`D5-pilots-quarter-P4-13`, 184 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Terrace Row 1 (`D5-pilots-quarter-P6-21`, 184 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Crew Terraces 1 (`D5-pilots-quarter-P4-11`, 148 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Row Houses 1 (`D5-pilots-quarter-P6-13`, 148 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Row Houses 2 (`D5-pilots-quarter-P6-14`, 148 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Apartment Block 4 (`D5-pilots-quarter-P6-30`, 10,938 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, civic or orientation office, fire station or post, police post.
- Apartment Block 5 (`D5-pilots-quarter-P6-34`, 9,642 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, civic or orientation office, fire station or post, police post.
- Cadet House 9 (`D5-pilots-quarter-P1-34`, 9,163 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Terrace Row 5 (`D5-pilots-quarter-P4-37`, 4,304 residents): food hall or grocer, café or third place, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Garden Court 5 (`D5-pilots-quarter-P6-35`, 4,264 residents): food hall or grocer, café or third place, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Apartment Block 5 (`D5-pilots-quarter-P4-34`, 4,080 residents): food hall or grocer, café or third place, first aid or pharmacy, medical clinic, civic or orientation office, fire station or post, police post.
- Cadet House 1 (`D5-pilots-quarter-P1-18`, 3,016 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Family Apartments 3 (`D5-pilots-quarter-P4-07`, 2,744 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Trainee Halls 2 (`D5-pilots-quarter-P1-09`, 2,565 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Trainee Halls 1 (`D5-pilots-quarter-P1-08`, 1,512 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Instructors' Apartments (`D5-pilots-quarter-P1-11`, 1,305 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Senior Pilots' Villas (`D5-pilots-quarter-P4-14`, 1,275 residents): food hall or grocer, café or third place, transit stop or lift, school or training hall, civic or orientation office, fire station or post, police post.
- Garden Court 4 (`D5-pilots-quarter-P4-31`, 292 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, civic or orientation office, fire station or post, police post.
- Courtyard Homes 1 (`D5-pilots-quarter-P4-08`, 275 residents): café or third place, first aid or pharmacy, transit stop or lift, medical clinic, civic or orientation office, fire station or post, police post.
- Garden Court 2 (`D5-pilots-quarter-P6-23`, 256 residents): food hall or grocer, café or third place, first aid or pharmacy, transit stop or lift, civic or orientation office, fire station or post, police post.

