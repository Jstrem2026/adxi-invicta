"""Room programs for the buildings the Deck 5 systems build adds (28 Nov 2026), shared by every district.

Jordan, 28 Nov 2026: "build everything on deck 5" to meet the systems audit (tools/systems_layers.py):
neighbourhood hubs so every home has its daily needs in a 5 and 10 minute walk, district substations
so every spot has a substation within 0.62 mi (1 km) and a second within 1.24 mi (2 km), service shafts
where a precinct had none, and heights and rooms for the stations, stops and depots that had none.
Each district's PROGRAMS list ends with SYSTEMS_PROGRAMS, so its own programs win.
"""
from .common import (R, F, WC, WC_STAFF, CLEAN, COMMS, PLANT, KITCHENETTE, FIRST_AID, LOCKERS, BREAK, STORE,
                     service_shaft, LIGHT_COURT)


def _covered(name, about, fixtures=()):
    return (name, 1, about, [], list(fixtures), {"covered": True})


# ------------------------------------------------------------------ neighbourhood hub

NEIGHBOURHOOD_HUB = {
    "mode": "ring",
    "floors": [("Ground floor", 5.0, 1), ("Upper floor", 4.2, 1)],
    "wing": 22,
    "court": {"name": "Hub courtyard", "outdoor": True,
              "about": "A small planted courtyard with café tables, where neighbours sit and children play."},
    "hall_max_m2": 2500,
    "rooms": [
        [R("Grocer and food hall", 420, "The neighbourhood's grocer and a food hall with hot counters, so fresh food is a short walk from every home."),
         R("Café", 140, "A café and meeting place for the neighbourhood, open from early till late."),
         R("Pharmacy and first aid", 90, "A pharmacist hands out medicines and gives first aid; a defibrillator by the door."),
         R("Police post", 80, "A small police post with a front desk, where two officers are on duty round the clock."),
         R("Fire post appliance bay", 160, "A fire post with one fast rescue appliance and its crew, for fires and rescues in the neighbourhood."),
         R("Fire post crew room", 50, "The fire post crew rest and eat here between calls."),
         R("Community and civic desk", 80, "A city desk where residents register, report problems, book rooms and get help from the city."),
         R("Parcel lockers", 30, "Lockers where residents collect parcels day or night."),
         R("Pod stop", 120, "A covered pod stop at the hub's kerb, with seats and arrival boards, linking the neighbourhood to the Keelway and the rest of the deck."),
         WC, CLEAN, F("Shop unit", 60, "A small shop: bakery, hairdresser, repairs or flowers.")],
        [R("Family clinic", 260, "A doctors' and nurses' clinic for the neighbourhood: check-ups, vaccinations and minor treatment."),
         R("Clinic waiting room", 60, "Where patients wait to be seen."),
         R("Community hall", 200, "A hall residents book for meetings, classes, parties and the orientation talks for new arrivals."),
         R("Meeting room", 30, "A small room for meetings and tutoring.", 2),
         R("Hub manager's office", 20, "The hub manager runs the building and the community bookings."),
         WC, PLANT, F("Community room", 40, "A room residents can book: clubs, classes and children's groups.")],
    ],
    "structure": "Concrete frame on a 26 ft (8 m) grid, with a ground-floor appliance bay door to the street.",
    "look": ["A warm two-storey hub in tan stone and glass, its café spilling into a planted courtyard, with a blue police lamp and a red fire bay door at one corner.",
             "A low local centre with a long glazed shopfront, a timber canopy over the café terrace and the city's crest above the civic desk.",
             "A friendly corner building in pale brick with green awnings, a red fire post door and a lit pharmacy cross."],
    "entrances": "Shop and café doors on the street; the clinic and hall from the courtyard; the fire post's bay door straight onto the street.",
    "capacity": "About {people} people at once; serves every home within a 5-minute walk.",
    "services": "Kitchen extraction for the food hall, cold stores, medical gases for the clinic, fire post alerting, data.",
    "m2_per_person": 8,
}

# ------------------------------------------------------------------ crew towers (homes for the population target)

_FLATS = [F("|Two-bedroom flat|Three-bedroom flat|One-bedroom flat", 75, "A flat with a living room, kitchen, bedrooms and bathroom, for a crew family, a couple or one person."),
          F("Studio flat", 40, "A studio flat for a single crew member on a long posting.")]
CREW_TOWERS = {
    "mode": "ring",
    "floors": [("Ground floor", 5.0, 1), ("Flat floor", 3.2, (24, 32))],
    "wing": 22,
    "court": {"name": "Lobby garden", "outdoor": True, "about": "A planted garden at the foot of the tower, open to the sky panels."},
    "hall_max_m2": 1500,
    "rooms": [[R("Entrance lobby", 200, "Post boxes, a concierge desk and the lift lobby; residents badge in here."),
               R("Residents' gym", 160, "A gym for residents coming off long shifts."),
               R("Laundry", 60, "Washers and dryers for residents."),
               R("Bike and pram store", 80, "Bikes and prams."), R("Bin store", 40, "Rubbish and recycling."),
               R("Children's playroom", 80, "A playroom for residents' children on rainy-day shifts.")] + _FLATS,
              [CLEAN] + _FLATS],
    "structure": "Concrete core-and-frame tower tied into the nearest sky column at every tenth floor, on a 26 ft (8 m) grid.",
    "look": ["A tall slim tower in tan panels and glass with deep balconies and a lit crown, its lobby garden at its foot.",
             "A high-rise of white fins and bronze glass, with sky gardens every ten floors.",
             "A stepped residential tower with planted terraces and the precinct's colours on its balcony edges."],
    "entrances": "Lobby entrance from the street; service and bins door at the back.",
    "capacity": "About {people} residents.",
    "services": "High-speed lifts, heating, cooling, water boosters every ten floors, data on every floor.",
    "m2_per_person": 35,
}

# ------------------------------------------------------------------ neighbourhood school

NEIGHBOURHOOD_SCHOOL = {
    "mode": "ring",
    "floors": [("Ground floor", 4.5, 1), ("Upper floor", 4.0, 1)],
    "wing": 22,
    "halls": [{"name": "School hall", "about": "The school hall for assemblies, sport, lunch and shows."}],
    "court": {"name": "Playground", "outdoor": True, "about": "A safe playground with a climbing frame, a garden and shade trees."},
    "hall_max_m2": 900,
    "rooms": [
        [R("Entrance and office", 100, "Parents and visitors are met here; the school runs from this office."),
         R("Kitchen", 100, "Cooks school lunches."), R("Nurse's room", 25, "First aid and medicines for pupils."), WC,
         R("Nursery room", 90, "Play-based learning for the youngest children."),
         F("Classroom", 65, "A classroom for 28 children aged 5 to 11."), F("Small group room", 25, "Teaching small groups.")],
        [R("Staff room", 80, "Teachers' lounge and workroom."), R("Library", 120, "Books, reading corners and computers."), WC,
         F("Classroom", 65, "A classroom for 28 children aged 11 to 16."), F("Specialist room", 80, "A room for art, music, science or computing.")],
    ],
    "structure": "Concrete frame on a 26 ft (8 m) grid with wide, well-lit classrooms.",
    "look": ["A low teal-trimmed school with big windows round a sunny playground.",
             "A two-storey school in pale brick with a planted roof and a colourful entrance canopy."],
    "entrances": "Pupils' gate from the street into the playground; visitors' door by the office.",
    "capacity": "About {people} pupils and staff.",
    "services": "Kitchen, heating, cooling and data on every floor.",
    "m2_per_person": 10,
}

# ------------------------------------------------------------------ district substation

SUBSTATION = {
    "mode": "hall",
    "floors": [("Switch floor", 8.0, 1), ("Cable basement", 4.5, 1, "below")],
    "support": 12,
    "halls": [{"name": "Transformer hall", "span": 1,
               "about": "Two transformers in fire-walled bays (one spare, so the neighbourhood keeps its power if one fails) step the ring bus down for the streets around.",
               "bays": {"name": "Transformer bay", "width": 14, "max": 3,
                        "about": "One transformer in a fire-walled bay with its oil catch pit and cooling fans."}}],
    "rooms": [
        [R("Switch room", 120, "Switchgear joins the substation to the deck's ring bus on two sides and feeds every street around it."),
         R("Control and relay room", 40, "Protection relays trip a faulty cable in a split second; the ship's grid control watches from here."),
         R("Battery room", 40, "Batteries keep the switchgear and the emergency busbar working through a power cut."),
         F("Spares store", 30, "Spare fuses, breakers and cable joints.")],
        [R("Cable vault", 200, "Where the ring bus cables and the street feeders come up from the service layer."),
         F("Cable gallery", 60, "Racks of cables leaving for the streets.")],
    ],
    "structure": "Reinforced concrete box with fire walls between the transformer bays; blast-relief roof panels.",
    "look": ["A neat graphite box with yellow louvred doors, a lit substation number and a mesh-screened transformer yard.",
             "A small windowless block in ribbed grey metal with yellow-striped doors and a planted roof."],
    "entrances": "Double doors for lifting out a transformer; a crew door with card access.",
    "capacity": "Power for the streets within 0.62 mi (1 km), with a spare transformer (N+1); unmanned, visited by crews.",
    "services": "Transformers, switchgear, protection relays, standby batteries, fire suppression.",
    "m2_per_person": 400,
}

# ------------------------------------------------------------------ transport buildings that had no plan

POD_STOP = {
    "mode": "yard", "split": "across", "floors": [("Stop", 5.0, 1)], "height_extra": 0.0,
    "zones": [("Pod lane", 2, "The lane where pods pull in, stop at the platform and pull away."),
              _covered("Pod platform", "A covered platform with seats and arrival boards, where people wait for and board pods.",
                       [("Arrival boards", "Boards showing the next pods and where each one goes.", (0.05, 0.45, 0.9, 0.08))]),
              ("Pod lane", 2, "The lane where pods pull in, stop at the platform and pull away.")],
    "floors_text": "1 (covered platform) and open pod lanes",
    "structure": "Steel canopy on slim columns over the platform; pod lanes in the deck.",
    "look": ["A long glass-roofed platform between two pod lanes, with blue edge lights and arrival boards.",
             "A slim steel canopy over a platform of pale paving, lit from below, with a lit stop name at each end."],
    "entrances": "From the street on both long sides; the platform is open along its length.",
    "capacity": "About {people} people waiting at once.",
    "services": "Pod charging points, arrival boards, lighting.",
    "m2_per_person": 5,
}

STATION = {
    "mode": "yard", "split": "y", "floors": [("Station", 12.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Platforms", "The covered platforms where trains stop to pick up and drop off passengers.",
                       [("Tracks", "The tracks through the station.", (0.02, 0.4, 0.96, 0.2))]),
              _covered("Station hall", "The station's hall: ticket gates, departure boards and seats while people wait for the next train.",
                       [("Departure boards", "Boards showing the next trains.", (0.1, 0.1, 0.8, 0.06)),
                        ("Ticket gates", "Gates where passengers tap in and out.", (0.1, 0.8, 0.8, 0.06))]),
              ("Station forecourt", 1, "Open ground in front of the station where people walk in from the streets.",
               [{"size": (24, 12), "rooms": [("Ticket and information office", 2, "Staff sell tickets and help passengers find their way."),
                                             ("Station staff room", 1, "The station's staff take their breaks here."),
                                             ("Toilets", 1, "Public toilets.")]}])],
    "floors_text": "1 (station hall and platforms, 39 ft (12 m) clear) and an open forecourt",
    "structure": "Steel-framed station shed over the platforms and hall.",
    "look": ["A gunmetal station shed with a long glazed roof over the platforms and a lit name band over the forecourt.",
             "A tall station hall of white steel arches and glass, with the line colours running along its eaves."],
    "entrances": "From the forecourt; trains along the platforms.",
    "capacity": "About {people} passengers at once.",
    "services": "Departure boards, ticket gates, lighting and air.",
    "m2_per_person": 15,
}

COVERED_WALK = {
    "mode": "yard", "floors": [("Walk", 6.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Covered walkway", "A covered walkway so travellers change lines without going outside.",
                       [("Moving walkway", "A moving walkway for people with bags.", (0.02, 0.35, 0.96, 0.25))])],
    "floors_text": "1 (covered walkway, 20 ft (6 m) clear)",
    "structure": "Steel portal frames with a glazed roof.",
    "look": "A glazed covered walkway with a moving walkway and white light lines.",
    "entrances": "Open at both ends.",
    "capacity": "About {people} people walking at once.",
    "services": "Moving walkway, lighting and air.",
    "m2_per_person": 5,
}


def depot(what, bay, bay_about, h=14.0):
    return {
        "mode": "hall",
        "floors": [("Depot floor", h, 1), ("Gallery floor", 4.5, 1)],
        "support": 18,
        "halls": [{"name": "%s shed" % what, "span": 2, "about": "The covered shed where the %s are parked, checked and serviced." % what.lower(),
                   "bays": {"name": bay, "width": 20, "max": 12, "about": bay_about}}],
        "rooms": [[R("Depot control room", 60, "Controllers plan which vehicle goes out next and track each one."),
                   R("Workshop", 200, "Fitters repair motors, brakes and doors."), LOCKERS, WC_STAFF,
                   F("Parts store", 60, "Spare parts on racks.")],
                  [R("Crew room", 80, "Drivers and fitters rest between shifts."), KITCHENETTE, F("Offices", 30, "Depot offices.")]],
        "structure": "Steel portal-frame shed on a heavy-duty slab with inspection pits.",
        "look": ["A long steel shed with roller doors along one side and the depot's number in big yellow figures.",
                 "A grey ribbed depot hall with clerestory windows and floodlit aprons."],
        "entrances": "Vehicle doors at each end; crew door by the control room.",
        "capacity": "About {people} crew on a shift.",
        "services": "Charging or power rails, washing plant, inspection pits, overhead crane.",
        "m2_per_person": 300,
    }


KEELWAY_DEPOT = depot("Keelway trains", "Train road", "One stabling road for a Keelway train, with a pit underneath and a walkway alongside.", 12.0)
RAIL_DEPOT = depot("Munitions trains", "Train road", "One road for a munitions train, inside blast walls.", 12.0)
TRANSPORTER_DEPOT = depot("Heavy transporters", "Transporter bay", "One bay for a heavy carrier that moves modules to and from the berths.", 18.0)

LIFT_HALL = {
    "mode": "hall",
    "floors": [("Lift hall", 12.0, 1), ("Machine floor", 6.0, 1)],
    "support": 16,
    "halls": [{"name": "Lift hall", "span": 1, "about": "The hall where the lifts arrive: wide doors, queuing lanes and a dispatcher's view of every car.",
               "bays": {"name": "Lift car bay", "width": 24, "max": 8, "about": "The doors of one lift car and its loading space."}}],
    "rooms": [[R("Lift control room", 60, "Operators send the lifts and watch every car on screens."), LOCKERS, WC_STAFF,
               F("Holding area", 80, "Space for loads or passengers waiting for the next car.")],
              [R("Lift machinery", 200, "The motors, brakes and controls that drive the lifts."), F("Machine gallery", 60, "Walkways around the machinery.")]],
    "structure": "Reinforced concrete lift hall over the shafts, with a steel machine floor above.",
    "look": "A tall concrete hall with a row of big lift doors, each with a lit car number above it.",
    "entrances": "Wide doors on the street side; crew door by the control room.",
    "capacity": "About {people} people or loads at once.",
    "services": "Lift drives, standby power, ventilation, lighting.",
    "m2_per_person": 50,
}

# ------------------------------------------------------------------ city review (29 Nov 2026)
# Jordan, 29 Nov 2026: "Analyze everything on Deck 5 to insure it works and functions like a realistic city with the
# addition of science fiction technology." tools/city_build.py adds these where atlaslib/city.py finds a gap.

WORK_POD_STOP = {
    "mode": "yard", "split": "across", "floors": [("Stop", 5.0, 1)], "height_extra": 0.0,
    "zones": [("Pod lane", 2, "The lane where pods pull in, stop at the platform and pull away."),
              _covered("Pod platform", "A covered platform with seats and arrival boards, where workers wait for and board pods to the Keelway and their homes.",
                       [("Arrival boards", "Boards showing the next pods and where each one goes.", (0.05, 0.45, 0.9, 0.08))]),
              ("Stop forecourt", 2, "Paved ground where workers walk in from the streets and building doors around.",
               [{"size": (14, 8), "rooms": [("Automated food kiosk", 2, "A drone-stocked kiosk selling hot meals, snacks and drinks round the clock, restocked from the deck's food stores (food is grown on Deck 3 Verdance and in the Deck 8 Culture Vats)."),
                                            ("First aid point", 1, "A first-aid cabinet, defibrillator and emergency call point; pressing it sends the nearest medical responder drone."),
                                            ("Parcel lockers", 1, "Lockers where workers collect parcels the hauler drones drop off.")]}])],
    "floors_text": "1 (covered platform and kiosk) and open pod lanes",
    "structure": "Steel canopy on slim columns over the platform; a small kiosk pavilion; pod lanes in the deck.",
    "look": ["A glass-roofed platform beside a pod lane, with blue edge lights, arrival boards and a lit orange kiosk at one end.",
             "A slim steel canopy over pale paving, lit from below, with a small kiosk pavilion and a green first-aid cross."],
    "entrances": "From the street and the forecourt on all sides; the platform is open along its length.",
    "capacity": "About {people} people waiting at once.",
    "services": "Pod charging points, arrival boards, kiosk cold store and drone hatch, defibrillator, emergency call point, lighting.",
    "m2_per_person": 5,
}

EMERGENCY_POST = {
    "mode": "hall",
    "floors": [("Appliance floor", 7.0, 1), ("Crew floor", 4.0, 1)],
    "support": 14,
    "halls": [{"name": "Appliance and drone hall", "span": 1,
               "about": "Fire appliances and racks of fire-and-rescue and medical responder drones stand ready here; the drones launch through roof hatches and fly straight under the deck ceiling to a call.",
               "bays": {"name": "Appliance bay", "width": 8, "max": 4,
                        "about": "One bay for a fire appliance or rescue carrier, with its charger, hose reels and kit."}}],
    "rooms": [
        [R("Drone launch bay", 120, "Racks of fire-and-rescue and medical responder drones on chargers, under roof hatches that open in two seconds."),
         R("Watch room", 30, "The duty officer takes calls from the deck's emergency centre and sends crews and drones."),
         R("Treatment room", 40, "Paramedics stabilise a casualty here before a teleport or carrier run to a hospital."),
         R("Decontamination room", 30, "Showers to clean fuel, coolant and chemicals off crews and casualties."),
         LOCKERS, WC_STAFF, F("Kit store", 30, "Breathing sets, foam, cutting gear, stretchers and spare drone batteries.")],
        [R("Crew room", 70, "The crew eat, rest and train here between calls."),
         R("Bunk rooms", 20, "Bunks for the crew on night shift.", 3), KITCHENETTE, R("Fitness room", 40, "Crews keep fit between calls."),
         F("Office", 20, "Rotas, reports and inspections.")],
    ],
    "structure": "Concrete frame with a clear-span appliance hall; drone hatches in the roof.",
    "look": ["A compact red-trimmed post with two big appliance doors, a row of roof drone hatches and a lit red and white emergency band.",
             "A low graphite post with red doors, a white-and-red medical stripe and drone hatches glowing along its roof."],
    "entrances": "Appliance doors straight onto the street; crew door at the side; drones through the roof.",
    "capacity": "One fire appliance crew, a paramedic crew and about 24 drones; {people} crew over three shifts.",
    "services": "Drone chargers, appliance chargers, breathing-air compressor, decontamination showers, a direct line to the Rescue Coordination Centre.",
    "m2_per_person": 40,
}

DRONE_DEPOT = {
    "mode": "hall",
    "floors": [("Drone hall", 14.0, 1), ("Control gallery", 5.0, 1)],
    "support": 24,
    "halls": [{"name": "Drone hall", "span": 1,
               "about": "The deck's main drone depot (canon Sheet S5): builder, cleaner, medical responder, fire and rescue, and hauler drones are parked, charged and sent out from here to every district.",
               "bays": {"name": "Drone bay", "width": 20, "max": 12,
                        "about": "One bay of drone racks on chargers, under a roof hatch the drones fly in and out of."}}],
    "rooms": [
        [R("Drone repair bay", 600, "The repair bay (canon): technicians and builder drones fix broken drones, swap motors and test them before they go back out."),
         R("Battery store", 200, "Spare drone batteries charging in fire-safe cabinets."),
         R("Parts store", 200, "Motors, rotors, arms and sensors for the repair bay."),
         R("Hauler loading dock", 300, "Where hauler drones pick up parcels and stores for shops, kiosks and homes across the deck."),
         LOCKERS, WC_STAFF, F("Workshop", 80, "Benches for drone repairs and tests.")],
        [R("Drone control room", 200, "Controllers and the city assistant Vector watch every drone on the deck and send them where they are needed."),
         R("Crew room", 80, "Technicians rest between shifts."), KITCHENETTE, WC_STAFF,
         F("Office", 25, "Depot offices.")],
    ],
    "structure": "Steel portal-frame hall on a heavy slab with roof hatches over every bay.",
    "look": ["A long yellow-trimmed hall with a roof of drone hatches that open in rows, and a glass control gallery along one side.",
             "A ribbed graphite drone hall with lit bay numbers and a constant traffic of drones lifting off its roof."],
    "entrances": "Vehicle doors at each end, a crew door by the control room, and drone hatches in the roof.",
    "capacity": "Racks for the deck's working drones; about {people} technicians and controllers on a shift.",
    "services": "Drone chargers, battery cooling, fire suppression, a data link to every drone.",
    "m2_per_person": 200,
}

SYSTEMS_PROGRAMS = [
    (r" Pod Stop \d+$", WORK_POD_STOP),
    (r"Emergency Post( \d+)?$", EMERGENCY_POST),
    (r"^Aerion Drone Depot$", DRONE_DEPOT),
    (r"Neighbourhood Hub( \d+)?$", NEIGHBOURHOOD_HUB),
    (r"Neighbourhood School( \d+)?$", NEIGHBOURHOOD_SCHOOL),
    (r"Crew Towers( \d+)?$", CREW_TOWERS),
    (r"Substation( \d+)?$", SUBSTATION),
    (r"Pod Stop( \d+)?$", POD_STOP),
    (r"Station$", STATION),
    (r"Station Entrance$", STATION),
    (r"^Interchange Walk$", COVERED_WALK),
    (r"^Keelway Depot$", KEELWAY_DEPOT),
    (r"^Ordnance Rail Depot$", RAIL_DEPOT),
    (r"^Heavy Transporter Depot$", TRANSPORTER_DEPOT),
    (r"Lifts?( to [A-Z][a-z]+)?$", LIFT_HALL),
    (r"Pod and Taxi Rank$", POD_STOP),
    # a program made for the building's own name (tools/design_rooms.py calls it with the name)
    (r"^(.+) Service Shaft$", lambda name: service_shaft(name.replace(" Service Shaft", ""), style=len(name) % 3)),
]
