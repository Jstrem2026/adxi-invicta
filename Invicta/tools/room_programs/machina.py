"""Room programs for every Deck 6 (Machina) district, written 29 Nov 2026. See tools/design_rooms.py.

Jordan, 29 Nov 2026: "Lets build deck 6", built the way Deck 5 was. Machina is the engineering city: power, water,
air, gravity and the Drift Engine (canon Sheet S6). It has no sky ceiling: its 1,247 ft (380 m) of height is lit by
white work light, with steam and blue reactor glow (bible look: steel grey and electric blue). Canon (Jordan, 29 Nov 2026). Reactor,
core and drive heights are assumptions until Jordan sets them. Each district module imports PROGRAMS from here.
"""
import copy

from .common import (R, F, WC, WC_STAFF, CLEAN, COMMS, PLANT, STORE, KITCHENETTE, FIRST_AID, RECEPTION, LOCKERS, BREAK,
                     SECURITY, MAIL, utility_plant, service_shaft, fire_station, clinic, canteen, garden, shed, offices, LIGHT_COURT)
from .systems import SYSTEMS_PROGRAMS, NEIGHBOURHOOD_HUB, STATION, COVERED_WALK, DRONE_DEPOT, NEIGHBOURHOOD_SCHOOL
from .pilots_quarter import (HOSPITAL, ring, apartments, houses, school, SECONDARY, QUARTER_LIBRARY, POLICE, CHILDCARE, COMMONS_MARKET,
                             SPORTS_FIELD)

WORK_LIGHT = "under the deck's white work lights (Machina has no sky ceiling)"


def yard(zones, look, floors_text, capacity, extra=4.0, **kw):
    p = {"mode": "yard", "floors": [("Ground", 4.0, 1)], "height_extra": extra, "zones": zones,
         "edge": ("Safety line", "A painted safety line and barrier round the working area."),
         "floors_text": floors_text, "structure": "Reinforced deck surface with tie-downs and power points.",
         "look": look, "entrances": "Service roads on every side.", "capacity": capacity,
         "services": "Floodlights, power points, drainage.", "m2_per_person": 3000}
    p.update(kw)
    return p


def park(kind, focus, style=0):
    g = garden(kind, focus, style=style)
    g["look"] = "A %s of lawns, shrubs and trees %s, with grow-lamps over the beds and lamp posts along the paths." % (kind, WORK_LIGHT)
    g["services"] = "Irrigation, grow-lamps over the planting, path lighting, drinking fountains, waste bins."
    return g


SUPPORT = [LOCKERS, WC_STAFF, BREAK]


def plant(hall, about, bay, bay_about, bay_w, h, rooms, upper, look, people=250, **kw):
    """A plant or works hall: one big hall in bays, a support wing (control, workshop, lockers), a gallery floor."""
    p = shed(hall, about, bay, bay_about, bay_w, list(rooms) + SUPPORT + [F("Spares store", 80, "Spare parts for this hall's machines.")],
             list(upper) + [KITCHENETTE, F("Engineers' office", 40, "Engineers who look after this hall's plant.")], look, h=h,
             structure=kw.pop("structure", "Steel portal-frame hall on a heavy slab, with an overhead crane on rails the length of the hall."),
             entrances=kw.pop("entrances", "Big roller doors for plant and drone carriers at each end; a crew door by the control room."),
             capacity=kw.pop("capacity", "About {people} crew on a shift."),
             services=kw.pop("services", "Heavy power, process water, compressed air, overhead crane, gas and leak detection."),
             m2_per_person=people, **kw)
    return p


CONTROL = lambda what, look: offices(
    [R("Control room", 260, "A wall of screens showing %s; operators run it round the clock in three shifts." % what),
     R("Shift supervisor's office", 30, "The shift supervisor who signs off every change to %s." % what),
     R("Alarm and incident room", 60, "Where an incident team gathers when an alarm goes off."), RECEPTION, WC, FIRST_AID,
     F("Engineers' office", 30, "Engineers who plan work on %s." % what)],
    [R("Records room", 60, "Logs and drawings for %s." % what), R("Training room", 80, "Operators practise on a copy of the control desks."),
     KITCHENETTE, WC_STAFF, F("Office", 30, "Offices for planners and engineers.")], look, floors=(1, 2),
    services="Two separate power feeds, battery backup, data links to every plant on the deck, filtered air.")

# ------------------------------------------------------------------ shared kinds

CREW_FLATS = apartments("crews and their families", look=[
    "A plain block of flats in grey panels with lit balconies, a short walk from the plant halls.",
    "Flats in steel-grey and white with a blue light strip along each balcony.",
    "A long block of crew flats over a lit arcade, the pipes of the nearest plant running past at roof level."], floors=(2, 3))
GALLERY_FLATS = apartments("families along the pipe gallery", extra0=[R("Pipe gallery walkway", 200,
    "A covered walkway along the front of the flats where the water, air and power lines run overhead (canon: housing among the pipe galleries).")],
    look=["Flats built along a covered pipe gallery, the lagged pipes running overhead and blue lamps lighting the walkway below.",
          "A terrace of flats under a steel pipe bridge, with planters along the gallery and warm lit windows."], floors=(2, 3))
APARTMENT_BLOCK = apartments("engineers' families", look=["A block of flats in tan and grey with balconies round a courtyard garden.",
                                                         "A tall block of family flats with teal balconies and a lit lobby."], floors=(2, 4))
STATION_TOWERS = apartments("tower residents", look=["Slim apartment towers by the station with lit balconies."], floors=(8, 10))
TERRACE_ROW = houses("Row house", 1, ["A row of two-storey houses with small front yards under the work lights.",
                                      "Row houses in tan and steel with blue door lamps."], "Back yards")
GARDEN_COURT = houses("Garden court home", (1, 2), ["Homes round a shared garden court lit by grow-lamps.",
                                                    "Low homes with balconies over a planted court."])
LODGE = apartments("shift crews", extra0=[R("Night canteen", 120, "A canteen open through the night for crews coming off shift.")],
                   look=["A crew lodge in steel grey with a lit canteen on the ground floor."], floors=(2, 3))
# ------------------------------------------------------------------ homes sized to the canon capacity
# Jordan, 29 Nov 2026: "check documentation for max capacity". The Design Bible gives Machina room for 160,000 people at full
# capacity (Sheet S6 design population; bible district table: Engineers' Quarter 60,000, Systems Yards 20,000, Waterworks
# 20,000, Air Plant 15,000, Grid Control 15,000, Reactor Halls 15,000, Drift Root 5,000, Core Plaza 10,000). The first room
# plans gave beds for 315,963, so homes in the over-full districts get bigger flats and fewer floors. Core Plaza has no homes
# (its people live next door in the Engineers' Quarter) and the Air Plant keeps its flats, so the Quarter carries the balance.
# district: (flat and home size multiplier, flat floors above the ground floor or None to keep the program's own)
HOME_SIZE = {"Engineers' Quarter": (1.72, (1, 2)), "Reactor Halls": (2.3, 1), "Drift Root": (2.6, 1), "Systems Yards": (1.25, None)}


def sized_home(base, keep_floors=False):
    """A home program sized for the building's district (see HOME_SIZE)."""
    def make(name, district=None):
        m, fl = HOME_SIZE.get(district, (1.0, None))
        if m == 1.0 and fl is None:
            return base
        p = copy.deepcopy(base)
        p["rooms"] = [[(r[0], round(r[1] * m), r[2]) + tuple(r[3:]) if r[0].startswith("*") else r for r in lv] for lv in p["rooms"]]
        if fl is not None and not keep_floors and len(p["floors"]) > 1:
            f = list(p["floors"][1]); f[2] = fl; p["floors"] = [p["floors"][0], tuple(f)] + list(p["floors"][2:])
        p["m2_per_person"] = round(p.get("m2_per_person", 35) * m)
        return p
    make.by_district = True
    return make


POCKET_PARK = park("small park", [("Playground", 1, "Swings, a slide and a climbing frame.")], style=2)
BIG_PARK = park("the Quarter's main park", [("Lake", 2, "A lake fed from the Waterworks, with a path round it."),
                                           ("Playground", 1, "A big adventure playground."),
                                           ("Sports lawn", 1, "Open lawn for games.")])
GARDEN = park("formal garden", [("Formal beds", 2, "Clipped hedges and flower beds.")])
RIM_GARDEN = park("rim garden", [("Overlook terrace", 1, "A terrace looking into the Spine Atrium.")])

# Corner Shops are neighbourhood hubs (29 Nov 2026, Deck 6 systems audit): the daily needs every home must have in a 5 and
# 10 minute walk (grocer, café, first aid, pod stop, police and fire posts, civic desk, family clinic). No flats above.
CORNER_SHOPS = copy.deepcopy(NEIGHBOURHOOD_HUB)
CORNER_SHOPS["look"] = ["A two-storey corner hub in grey and orange under a lit canopy, with a blue police lamp and a red fire bay door.",
                        "Corner shops in steel and glass with a café terrace under the work lights and a lit pharmacy cross."]
SHOPS = CORNER_SHOPS
MACHINA_HOSPITAL = copy.deepcopy(HOSPITAL)
MACHINA_HOSPITAL["floors"] = [("Ground floor", 5.5, 1), ("Clinical floor", 4.5, 1), ("Ward floor", 4.0, 1)]   # sized to the deck, not to Aerion
MACHINA_HOSPITAL["look"] = ["Machina's hospital: a white building with a red-edged roof, a lit emergency entrance and a sealed decontamination bay."]
MACHINA_HOSPITAL["rooms"][0].insert(1, R("Burns, radiation and decontamination unit", 400,
    "Treats burns, radiation and chemical injuries from the plants and reactors; casualties are washed down in sealed bays before treatment."))
MARKET = copy.deepcopy(COMMONS_MARKET)
MARKET["look"] = ["A big covered market hall with a steel roof and stalls lit by hanging work lamps."]

def _fire(prec, special, engines, style):
    return fire_station(prec, special, engines, style)


def _clinic(prec, special, size="small", style=0):
    return clinic(prec, special, size, style)


POLICE_POST = ring([("Ground floor", 4.5, 1), ("Upper floor", 4.0, 1)],
                   [[R("Front desk", 60, "Residents and workers report crimes and get help here."), R("Interview room", 15, "Interviews.", 2),
                     R("Holding cell", 10, "A short-stay cell until a prisoner is moved to the Brig on Deck 4 (canon).", 2), LOCKERS, WC,
                     F("Patrol office", 30, "Officers on patrol write their reports.")],
                    [R("Post commander's office", 25, "The commander."), KITCHENETTE, WC_STAFF, F("Office", 25, "Officers.")]],
                   ["A small post in dark blue panels with a lit blue lamp over the door."], capacity="About {people} officers.", m2_per_person=25)

TRAINING = lambda what, look: ring(
    [("Workshop floor", 6.0, 1), ("Classroom floor", 4.2, (1, 2))],
    [[R("Practice rig hall", 400, "Full-size practice rigs of %s, where trainees learn on real valves, switches and panels." % what),
      R("Simulator room", 120, "Control-desk simulators where trainees handle faults and alarms safely."), LOCKERS, WC, FIRST_AID,
      F("Workshop", 80, "Benches where trainees learn to strip and rebuild parts.")],
     [R("Exam room", 80, "Written and practical certification exams."), R("Staff room", 60, "Instructors."), WC,
      F("Classroom", 60, "Lessons for 24 trainees.")]],
    look, capacity="About {people} trainees and instructors.", m2_per_person=15)

OFFICES = offices([RECEPTION, WC, R("Meeting room", 40, "Bookable meeting room.", 2),
                   F("Open-plan office", 200, "Engineers, planners and draughtsmen who design changes to the plants and keep their records.")],
                  [KITCHENETTE, WC_STAFF, COMMS, F("Open-plan office", 200, "Engineers and planners.")],
                  ["A plain office block in steel grey with a band of windows on each floor.",
                   "An office block with a glazed stair tower and the Machina gear crest over the door."])

WORKS_SHED = shed("Workshop hall", "A covered workshop for smaller jobs that don't need a full plant hall.", "Work bay",
                  "A bay with benches, a vice and a small crane.", 20,
                  [R("Tool crib", 60, "Tools signed out to fitters."), LOCKERS, WC_STAFF, F("Bench room", 50, "Benches.")],
                  [F("Mezzanine store", 60, "Light parts.")], ["A plain steel shed with roller doors.", "A grey works shed with a yellow dock edge."], h=10.0)
PARTS_STORE = shed("Store hall", "Racks of parts and tools in daily use, picked by drones.", "Rack bay", "A bay of racks to the roof.", 24,
                   [R("Issue counter", 60, "Parts are signed out."), WC_STAFF, F("Small parts cage", 50, "Small parts.")],
                   [F("Mezzanine store", 60, "Light parts.")], ["A plain grey store with roller doors.", "A store shed with lit bay numbers."], h=12.0)
STORES_HALL = shed("Racked store", "Racks to the roof of spare systems, picked by drones on rails.", "Rack aisle", "One aisle of high racks.", 30,
                   [R("Goods-in dock", 300, "Deliveries are checked and logged."), R("Despatch dock", 300, "Orders leave for the depots and other decks."),
                    R("Stock office", 60, "Stock controllers."), LOCKERS, WC_STAFF, F("Packing room", 80, "Orders are packed.")],
                   [R("Drone charging gallery", 200, "Picker drones charge here."), F("Mezzanine store", 80, "Light spares.")],
                   ["A huge windowless store with numbered doors and drones moving along its roof rails."], h=30.0)
TRAIN_ANNEX = TRAINING("the plant around it", ["A low training block with practice rigs visible through big windows."])

YARD = lambda what, hut="Yard office": yard(
    [("Stacking area", 4, "Open ground where %s are stacked in marked rows." % what,
      [{"size": (12, 8), "rooms": [(hut, 1, "The yard foreman's hut.")]}]),
     ("Crane lane", 1, "A lane for mobile cranes and heavy-lift drones."), ("Access lane", 1, "The lane in from the street.")],
    ["An open yard of %s under floodlights." % what], "Open yard; a hut", "Open storage for %s." % what)
BERM = yard([("Armoured berm", 4, "An armoured berm that keeps a failure in one hall from reaching the next."),
             ("Patrol path", 1, "A path along the top for inspections.")],
            ["A long armoured berm with a lit path along its top."], "Armoured berm", "Blast protection.", extra=14.0)
SMALL_UTIL = lambda what, about: shed(what, about, "Plant bay", "A bay of pumps, valves or fans.", 14,
                                      [R("Control panel room", 30, "Local controls and alarms."), WC_STAFF, F("Spares store", 30, "Spares.")],
                                      [F("Gallery", 40, "Walkway over the plant.")],
                                      ["A small plant house in grey with yellow doors.", "A louvred plant house with pipe bridges."], h=10.0)

# ------------------------------------------------------------------ Systems Yards

GRAVITY = "Steel hall on a deep isolated slab, so a plate under test cannot shake the deck; overhead cranes of 200 tons."
PROGRAMS_SY = [
    (r"^Yards Crew Hall$", ring([("Concourse floor", 7.0, 1), ("Upper floor", 4.2, 2)],
        [[R("Check-in barriers", 300, "Every yard worker badges in and out here."), R("Work order boards", 150, "Boards show where each crew is posted."),
          R("Kit issue counters", 200, "Crews collect overalls, helmets and tools."), WC, FIRST_AID, F("Crew muster point", 100, "A crew gathers before heading out.")],
         [R("Shift managers' room", 80, "Managers watch arrivals and call in reserves."), KITCHENETTE, WC, F("Briefing room", 60, "Shift briefings.")]],
        ["A wide steel-and-glass concourse with glowing work boards above rows of turnstiles."])),
    (r"^Yards Shift Lodge$", sized_home(LODGE)),
    (r"^Yards Clinic$", _clinic("the Systems Yards", [R("Crush injury room", 40, "Treats injuries from heavy plates and machinery.")])),
    (r"^Yards Fire Station$", _fire("the Systems Yards", [R("Heavy rescue store", 80, "Lifting bags and cutters for people trapped under plates.")], ["Pump 1", "Pump 2", "Heavy Rescue"], 0)),
    (r"^Yards Police Post$", POLICE_POST),
    (r"^(Yards|Plate Works|Purification|Grid|Reactor) Canteen$", canteen("plant crews", [R("Night counter", 40, "Hot food through the night shift.")], style=1)),
    (r"^Gate Garden$", GARDEN),
    (r"^Gate Yard", YARD("crew pods and drone carriers", "Yard marshal's hut")),
    (r"^Plate Assembly Hall$", plant("Plate assembly hall", "Gravity plates are built here layer by layer on long assembly lines, for decks that need new or spare plates.",
        "Assembly line", "One assembly line with a plate on its jig and robots laying the field layers.", 60, 40.0,
        [R("Line control room", 120, "Runs the assembly lines."), R("Quality lab", 150, "Checks every layer of every plate.")],
        [R("Viewing gallery", 120, "Visitors and trainees watch the lines.")],
        ["A vast steel hall with plates moving slowly along lit assembly lines.", "A long hall in grey cladding with a blue field-glow from the test jigs."],
        structure=GRAVITY, people=200)),
    (r"^Plate Test Hall$", plant("Test hall", "Each new or rebuilt plate is run at full field here before it is sent below a deck; inspectors sign off every one.",
        "Test bed", "A shielded bed where one plate runs at full field.", 60, 30.0,
        [R("Test control room", 150, "Runs the tests from behind shielding."), R("Inspectors' room", 60, "Inspectors sign off each plate.")],
        [R("Data room", 80, "Test results for every plate ever made.")], ["A shielded hall with heavy doors and a blue glow from the test beds."],
        structure=GRAVITY, people=300)),
    (r"^Coil Works$", plant("Coil winding hall", "Makes the field coils inside every gravity plate.", "Winding line", "One coil winding machine.", 30, 18.0,
        [R("Wire store", 150, "Drums of superconducting wire.")], [], ["A long hall of humming winding machines."])),
    (r"^Plate Rebuild Shop$", plant("Rebuild hall", "Worn plates lifted out of the service layer are stripped and rebuilt here.", "Strip bay",
        "A bay where one worn plate is taken apart.", 50, 30.0, [R("Salvage room", 120, "Good parts are cleaned and kept.")], [],
        ["A grimy steel hall with plates on stands and sparks from the cutters."], structure=GRAVITY)),
    (r"^Inertial Damper Works$", plant("Damper hall", "Builds and repairs the inertial dampers that cancel the ship's acceleration (canon).",
        "Damper bay", "A bay with one damper on its test stand.", 30, 20.0, [R("Calibration room", 100, "Dampers are tuned.")], [],
        ["A clean grey hall with dampers on test stands."])),
    (r"^Plate Stores$", STORES_HALL),
    (r"^Gravity Safety Office$", CONTROL("gravity across every deck", ["A steel-grey office with a live gravity map in its lobby window."])),
    (r"^Plate Yard", YARD("gravity plates waiting for transport")),
    (r"^Works Shed", WORKS_SHED), (r"^Parts Store", PARTS_STORE), (r"^Engineers' Offices 3$", dict(OFFICES, wing=24, room_depth=14.0, corridor=2.4)), (r"^Engineers' Offices", OFFICES),
    (r"^Crew Flats", sized_home(CREW_FLATS)), (r"^Corner Shops", CORNER_SHOPS), (r"^Pocket Park", POCKET_PARK),
    (r"^Ship Maintenance Depot$", plant("Depot hall", "The main depot that plans and sends maintenance crews and their vehicles to every deck.",
        "Crew bay", "A bay for one crew's vehicle and kit.", 20, 12.0,
        [R("Job board room", 200, "Boards showing every open maintenance job on the ship."), R("Dispatch desk", 80, "Sends crews out.")], [],
        ["A long depot with numbered crew bays and a giant lit job board in its lobby."], people=60)),
    (r"^(Systems Technician Drone|Hull Crawler) Depot$", lambda name: _drone_depot(name)),
    (r"^Pipe and Cable Depot$", STORES_HALL), (r"^Lift and Door Depot$", WORKS_SHED), (r"^Depot Workshops$", WORKS_SHED),
    (r"^Inspectors' Office$", OFFICES), (r"^Depot Yard", YARD("crew vehicles and drone carriers")),
    (r"^Strategic Stores Hall", STORES_HALL), (r"^Heavy Spares Hall$", STORES_HALL), (r"^Components Store$", PARTS_STORE),
    (r"^Emergency Supplies Store$", STORES_HALL), (r"^Stores Control$", CONTROL("the stock in every store", ["A small office block beside the stores."])),
    (r"^Ferrum Supply Office$", OFFICES), (r"^Stores Yard", YARD("crated spares")), (r"^Depot Shed", PARTS_STORE), (r"^Stores Shed", PARTS_STORE),
]


def _drone_depot(name):
    p = copy.deepcopy(DRONE_DEPOT)
    kind = "systems technician" if "Technician" in name else "hull crawler"
    p["halls"][0]["about"] = "Home base for Machina's %s drones (canon type): racks on chargers and the hatches they leave by." % kind
    p["rooms"][1][0] = R("Drone control room", 120, "Controllers and the city assistant Tessera send %s drones where they are needed." % kind)
    return p


MACHINA_DEPOT = copy.deepcopy(DRONE_DEPOT)
MACHINA_DEPOT["halls"][0]["about"] = ("Machina's drone depot (canon Sheet S6): builder, cleaner, medical responder, fire and rescue, systems "
                                      "technician and hull crawler drones are parked, charged and sent out from here to every district.")
MACHINA_DEPOT["rooms"][1][0] = R("Drone control room", 200, "Controllers and the city assistant Tessera watch every drone on Deck 6 and send them where they are needed.")

# ------------------------------------------------------------------ Waterworks and Air Plant (process halls)

def proc(hall, about, bay, bay_about, h=24.0, w=40, look=None, extra=(), people=400):
    return plant(hall, about, bay, bay_about, w, h, [R("Hall control room", 100, "Operators run this hall's process.")] + list(extra), [],
                 look or ["A long plant hall in steel grey with pipes running along its walls and a plume of steam at the roof vents."], people=people)


PROGRAMS_WA = [
    (r"^Intake Hall$", proc("Intake hall", "Used water from all eight decks arrives here and is screened for solids.", "Screen channel", "One screen channel with a raking screen.")),
    (r"^Settling Halls$", proc("Settling hall", "Long tanks where solids sink out of the water.", "Settling tank", "One long settling tank with a scraper.", h=16.0, w=50)),
    (r"^Sludge Works$", proc("Sludge hall", "Sludge is pressed and dried into solids for reuse.", "Press bay", "One filter press.")),
    (r"^Grease and Oil Separator$", proc("Separator hall", "Grease and oil are skimmed off the water.", "Separator tank", "One separator tank.", h=14.0)),
    (r"^Bioreactor Hall", proc("Bioreactor hall", "Tanks where living cultures eat what is left in the water.", "Bioreactor tank", "One bioreactor tank with its air diffusers.", h=20.0, w=50)),
    (r"^Membrane Hall$", proc("Membrane hall", "Fine membranes filter the water down to the size of viruses.", "Membrane rack", "One rack of membrane modules.")),
    (r"^Reverse Osmosis Hall$", proc("Reverse osmosis hall", "High-pressure membranes take out salts.", "Pressure train", "One high-pressure membrane train.")),
    (r"^Brine Works$", proc("Brine hall", "Concentrates leftover salts for Ferrum and the Verdance farms.", "Evaporator", "One brine evaporator.")),
    (r"^Distillation Hall$", proc("Distillation hall", "Vapour distillation for the cleanest water.", "Still", "One vapour-compression still.", h=30.0)),
    (r"^UV and Ozone Hall$", proc("UV and ozone hall", "Ultraviolet light and ozone kill anything still alive.", "UV reactor", "One bank of UV lamps.")),
    (r"^Water Quality Lab$|^Water Chemistry Labs$|^Atmosphere Labs$|^Reactor Physics Lab$", ring(
        [("Lab floor", 4.8, 1), ("Lab floor", 4.2, (1, 2))],
        [[R("Sample reception", 60, "Samples arrive from every plant and deck."), R("Chemistry lab", 150, "Analysers test samples round the clock.", 2),
          R("Instrument room", 80, "Mass spectrometers and analysers."), WC, FIRST_AID, F("Lab bench room", 60, "Lab benches.")],
         [R("Senior scientists' office", 30, "Senior scientists."), KITCHENETTE, WC_STAFF, F("Lab", 60, "Labs for research.")]],
        ["A clean white lab block with fume stacks on the roof."], capacity="About {people} scientists.", m2_per_person=20)),
    (r"^Clean Water Reservoir|^Fire Water Reservoir$", proc("Covered reservoir", "A covered tank of clean water.", "Reservoir cell",
        "One cell of the reservoir, so it can be drained for inspection.", h=20.0, w=60, look=["A low covered tank with inspection hatches along its roof."], people=2000)),
    (r"^Main Pump Station$", proc("Pump hall", "Big pumps send clean water to every deck up the risers in the Spine Atrium.", "Pump set", "One pump set.", h=20.0)),
    (r"^Mineral Balancing Plant$|^Plant Annex", proc("Process hall", "Extra process tanks.", "Tank bay", "One process tank.", h=16.0)),
    (r"^(Intake|Reclamation|Purification|Distribution|Scrubber|Oxygen|Climate|Lattice|Void Reactor|Drive|Drift) Control Room$",
     lambda name: CONTROL(name.replace(" Control Room", "").lower() + " plant", ["A steel-grey control block with a band of lit screens behind its glass."])),
    (r"^(Waterworks|Air Plant|Grid) Control Centre$", lambda name: CONTROL("the whole %s" % name.replace(" Control Centre", ""),
        ["A tall control block with a glass control floor looking over the plant, lit electric blue at night."])),
    (r"^(Waterworks|Air Plant|Grid|Shield Technicians'|Drift) (Training )?School$", lambda name: TRAINING("the plant", ["A training block with practice rigs behind big windows."])),
    (r"^(Waterworks|Air Plant|Grid|Gallery|Operators' Row|North Lock|South Lock|Plaza) Clinic$", lambda name: _clinic(name.replace(" Clinic", ""), [])),
    (r"^(Waterworks|Air Plant|Grid|North Lock|South Lock) Fire Station$", lambda name: _fire(name.replace(" Fire Station", ""),
        [R("Hazardous materials store", 60, "Kit for chemical, gas and electrical incidents.")], ["Pump 1", "Pump 2", "Hazmat"], len(name) % 4)),
    (r"Police Post$", POLICE_POST),
    (r"^(Operators'|Climate Crews'|Grid Crews'|Reactor Crews'|Drift Crews') Lodge$", sized_home(LODGE)),
    (r"(Waterworks|Air Plant|Grid|Lock|Gallery|Hullside|Operators' Row) Shops$", SHOPS),
    (r"^Tank Yard", YARD("spare tanks and pipe stock")), (r"^Membrane Yard", YARD("membrane racks being cleaned")),
    (r"^Pump House", SMALL_UTIL("Pump hall", "Pumps that lift water between the treatment stages.")),
    (r"^Valve House", SMALL_UTIL("Valve hall", "Main valves where the water mains can be shut off zone by zone.")),
    (r"^Training Annex", TRAIN_ANNEX),
    # Air Plant
    (r"^Scrubber Hall", proc("Scrubber hall", "Regenerating beds take carbon dioxide out of the returned air.", "Scrubber bed", "One pair of scrubber beds.", h=30.0)),
    (r"^Particle Filter Hall$", proc("Filter hall", "Banks of filters take dust, smoke and spores out of the air.", "Filter bank", "One bank of filters.")),
    (r"^Trace Gas Hall$", proc("Trace gas hall", "Catalytic beds burn off trace gases.", "Catalyst bed", "One catalyst bed.")),
    (r"^Carbon Recovery Works$", proc("Recovery hall", "Captured carbon dioxide is split into carbon and oxygen.", "Reactor bay", "One recovery reactor.")),
    (r"^Electrolysis Hall", proc("Electrolysis hall", "Water is split into oxygen and hydrogen.", "Electrolyser", "One electrolyser stack.", h=20.0)),
    (r"^Oxygen Stores$", proc("Gas store", "Pressurised oxygen kept as a reserve for the ship.", "Tank bay", "One bay of oxygen tanks inside blast walls.", h=20.0, people=2000)),
    (r"^Nitrogen Balance Plant$|^Hydrogen Recovery Plant$", proc("Gas plant hall", "Keeps the ship's gas mix right and stores the reserve.", "Gas train", "One gas processing train.")),
    (r"^Return Air Hall$|^Return Fan Hall$|^Supply Fan Hall$", proc("Fan hall", "Giant fans move air between the Air Plant and every deck.", "Fan", "One giant fan in its housing.", h=36.0, w=50)),
    (r"^Smoke Purge Plant$", proc("Purge hall", "Clears smoke out of a deck's air after a fire.", "Purge fan", "One purge fan and its filters.")),
    (r"^Chiller Hall$", proc("Chiller hall", "Chillers cool the air and send the heat to the Twin Vent Pods (canon).", "Chiller", "One chiller set.")),
    (r"^Humidity Hall$", proc("Humidity hall", "Takes water out of the air or adds it.", "Humidity unit", "One humidity unit.")),
    (r"^Filter Yard", YARD("spent filter banks")), (r"^Gas Yard", YARD("spare gas tanks")),
    (r"^Gas Store", SMALL_UTIL("Gas store", "Bottled gases inside blast walls.")),
    (r"^Duct House", SMALL_UTIL("Duct junction hall", "Where the big air ducts meet and can be closed off.")),
    (r"^Fan House", SMALL_UTIL("Fan hall", "Booster fans for the big ducts.")),
]

# ------------------------------------------------------------------ Grid Control

PROGRAMS_GC = [
    (r"^Aegis Generator Hall", plant("Generator hall", "Aegis Lattice generators (canon) that power the hexagonal shield cells on this side of the ship.",
        "Generator", "One shield generator, glowing gold when the Lattice takes a hit.", 60, 60.0,
        [R("Generator control room", 150, "Shield technicians run the generators.")], [R("Viewing gallery", 100, "Looks down on the generators.")],
        ["A towering steel hall with gold-lit generators in a row and hexagon-patterned walls."], people=400)),
    (r"^Lattice Capacitor Hall$|^Battery Hall", proc("Capacitor hall", "Banks that store energy for the shield and the substations.", "Bank", "One bank of storage cells.")),
    (r"^Emitter Workshops$", WORKS_SHED), (r"^Lattice Test Hall$", proc("Test hall", "A shielded hall where emitters are run at full power.", "Test cell", "One shielded test cell.", h=24.0)),
    (r"^Lattice Stores$", STORES_HALL),
    (r"^Ring Main Switchyard", proc("Switch hall", "Switchgear for Deck 6's 100 kV ring main (canon).", "Switch bay", "One bay of switchgear.", h=18.0, people=600)),
    (r"^Transformer Hall$", proc("Transformer hall", "Spare transformers and the bays where they are tested and swapped.", "Transformer bay", "One transformer bay.", h=18.0)),
    (r"^Cable Works$", proc("Cable hall", "Big power cables are made up and repaired.", "Cable line", "One cable jointing line.", h=14.0)),
    (r"^Electricians' Depot$", WORKS_SHED), (r"^Power Planning Office$", OFFICES),
    (r"^Emitter Yard", YARD("spare shield emitters")), (r"^Switch Yard", YARD("spare switchgear and cable drums")),
]

# ------------------------------------------------------------------ Engineers' Quarter

PROGRAMS_EQ = [
    (r"^Quarter Market Hall$", MARKET),
    (r"^Quarter Clinic$", _clinic("the Engineers' Quarter", [R("Children's room", 40, "For sick children."), R("Dental surgery", 25, "Dentists.", 2)], "large", 1)),
    (r"^(Machina|Gallery|Hullside|Station) Primary School$", NEIGHBOURHOOD_SCHOOL),
    (r"^(Machina|Hullside|Gallery) Secondary School$", SECONDARY),
    (r"^Machina Hospital$", MACHINA_HOSPITAL),
    (r"^Quarter Civic Hall$", offices([R("Civic desk", 120, "Housing, permits and help for residents."), R("Public hall", 300, "A hall for meetings."), WC,
                                      F("Interview room", 15, "Private interviews.")], [KITCHENETTE, WC_STAFF, F("Office", 30, "City staff.")],
                                     ["A civic hall in pale stone with the Machina gear crest over the door."], floors=1)),
    (r"^Quarter Fire Station$", _fire("the Engineers' Quarter", [], ["Pump 1", "Pump 2", "Ladder"], 2)),
    (r"^Quarter Police Station$", POLICE),
    (r"^Quarter Sports Ground$", SPORTS_FIELD),
    (r"^Quarter Library$", QUARTER_LIBRARY),
    (r"^Commons Shops$", SHOPS),
    (r"^Quarter Nursery$", CHILDCARE),
    (r"^Station Towers$", sized_home(STATION_TOWERS, keep_floors=True)),
    (r"^Station Square$", park("station square", [("Café terrace", 1, "Café tables outside the station.")])),
    (r"^Quarter Park$", BIG_PARK),
    (r"^Apartment Block", sized_home(APARTMENT_BLOCK)), (r"^Gallery Flats", sized_home(GALLERY_FLATS)), (r"^Garden Court", sized_home(GARDEN_COURT)), (r"^Terrace Row", sized_home(TERRACE_ROW)),
]

# ------------------------------------------------------------------ Reactor Halls and Drift Root

GATE = lambda zone: ring(
    [("Lock floor", 7.0, 1), ("Upper floor", 4.2, 1)],
    [[R("Clearance barriers", 300, "Every worker's badge and clearance are checked before they enter the %s." % zone),
      R("Dosimeter issue", 80, "Each worker collects a dosimeter that records any radiation they meet."),
      R("Decontamination lock", 200, "On the way out, workers and tools are scanned and washed before they leave the zone."),
      R("Change rooms", 150, "Workers change into zone clothing."), SECURITY, WC, FIRST_AID,
      F("Waiting area", 60, "Visitors wait for their escort.")],
     [R("Gate control room", 80, "Guards and safety officers watch every lock door."), KITCHENETTE, WC_STAFF, F("Office", 25, "Gate officers.")]],
    ["A heavy grey lock building with yellow-and-black doors and a lit clearance board over the barriers."],
    capacity="About {people} workers through the lock each shift.", m2_per_person=20)

CORE = lambda name: {
    "mode": "hall",
    "floors": [("Core hall", 220.0, 1), ("Control gallery", 6.0, 1)],
    "support": 30,
    "halls": [{"name": "Core containment hall", "span": 1,
               "about": "%s (canon): a Sovereign-class fusion core, a glowing blue sphere held in its field cradle, with its control window facing the Hex." % name}],
    "rooms": [[R("Core field room", 200, "The field generators that hold the core in place."), R("Coolant pump room", 300, "Pumps carrying the core's heat to the coolant plant."),
               R("Shutdown room", 80, "Emergency shutdown gear, tested every shift (canon Q149)."), LOCKERS, WC_STAFF,
               F("Instrument room", 60, "Sensors that watch the core.")],
              [R("Core watch room", 100, "Certified operators watch this core; it is also seen from the Hex."), KITCHENETTE,
               F("Gallery", 60, "Walkway round the top of the hall.")]],
    "structure": "Void Ore containment shell round a round hall; height 722 ft (220 m) is an assumption.",
    "look": "A round hall with a glowing blue sphere inside, seen through a tall window facing the Hex; steam vents at its crown.",
    "entrances": "One crew lock from the core ring road; a heavy-lift door for parts.",
    "capacity": "About {people} operators on a shift.",
    "services": "Field power, coolant loops to the Core Coolant Plant, radiation monitoring, emergency shutdown.",
    "m2_per_person": 1500,
}

HEX = {
    "mode": "ring",
    "floors": [("Control floor", 12.0, 1), ("Watch floor", 6.0, 2)],
    "wing": 30,
    "halls": [{"name": "Hex control floor", "span": 3,
               "about": "The six-sided control floor (canon landmark) where all six fusion cores can be seen at once through its six windows; reactor engineers run the whole Fusion Reactor from here and Tessera coordinates (canon Q148)."}],
    "rooms": [[R("Core desk", 60, "One desk for each core, facing its window.", 6), R("Reactor chief's office", 60, "The chief reactor engineer."),
               R("Incident room", 120, "Where the shutdown team gathers in an alarm."), SECURITY, WC_STAFF, FIRST_AID,
               F("Engineers' room", 40, "Reactor engineers.")],
              [R("Grid link room", 80, "Talks to Grid Control about how much power the cores send out."), KITCHENETTE, WC_STAFF,
               F("Office", 30, "Safety officers and planners.")]],
    "structure": "Six-sided hall with a Void Ore frame and six tall armoured windows; size an assumption.",
    "look": "A six-sided hall of dark steel and glass glowing electric blue from the six cores around it (bible look).",
    "entrances": "Crew locks on the stern and bow faces; a tunnel to each core.",
    "capacity": "About {people} engineers and operators on a shift.",
    "services": "Two separate power feeds, battery backup, filtered air, links to every core and to Grid Control.",
    "m2_per_person": 30,
}

BIG_HALL = lambda name, about, h, look: {
    "mode": "hall",
    "floors": [("Main hall", h, 1), ("Control gallery", 6.0, 1)],
    "support": 36,
    "halls": [{"name": name, "span": 1, "about": about}],
    "rooms": [[R("Local control room", 150, "Operators beside the machine."), R("Field and power room", 300, "Power and field gear."),
               R("Shutdown room", 80, "Emergency shutdown gear (canon Q149)."), LOCKERS, WC_STAFF, F("Instrument room", 60, "Sensors.")],
              [R("Watch gallery", 200, "A gallery looking down into the hall."), KITCHENETTE, F("Gallery", 60, "Walkways.")]],
    "structure": "Void Ore-lined hall; height %d ft (%d m) is an assumption." % (round(h * 3.28084), h),
    "look": look, "entrances": "A crew lock and a heavy-lift door.", "capacity": "About {people} operators on a shift.",
    "services": "Field power, coolant loops, radiation and field monitoring, emergency shutdown.", "m2_per_person": 1200,
}

PROGRAMS_RH = [
    # Jordan, 29 Nov 2026 (canon, errata D15): the Reactor Halls hold time travel, inter-dimensional travel, teleporting and
    # planet terraforming. How each works is not designed: the halls are shells with a control gallery, all sizes assumptions.
    (r"^Temporal Engine Hall$", BIG_HALL("Temporal engine hall", "The ship's time travel system (canon D15); how it works is not designed yet.",
        120.0, "A tall sealed hall, its machine hidden behind shielding walls; a faint shimmer at the watch gallery glass.")),
    (r"^Dimensional Gate Hall$", BIG_HALL("Dimensional gate hall", "The ship's inter-dimensional travel system (canon D15); how it works is not designed yet.",
        120.0, "A tall sealed hall with a dark ring-shaped machine at its centre under blue field light.")),
    (r"^Teleport Core Hall$", BIG_HALL("Teleport core hall", "The core that powers and keeps in step the teleport pads across the ship (canon D15); how it works is not designed yet.",
        80.0, "A high hall of pale blue light where field columns rise to the ceiling.")),
    (r"^Terraforming Engine Hall$", BIG_HALL("Terraforming engine hall", "The ship's planet terraforming system (canon D15); how it works is not designed yet.",
        120.0, "A huge hall with sealed tanks and field emitters, lit green and white.")),
    (r"^The Hex$", HEX),
    (r"^Fusion Core \d$", CORE),
    (r"^Void Reactor Hall$", BIG_HALL("Void Reactor hall", "The Void Reactor (canon): runs on refined Void Ore and carries everyday power for the whole ship, about 150 GW.",
        160.0, "A huge dark hall with a quiet violet-blue glow at its heart.")),
    (r"^Dark Matter Drive Hall$", BIG_HALL("Drive hall", "The Dark Matter Propulsion Drive (canon), which drives the five main engines and can feed the grid.",
        200.0, "A towering hall with a dark core ringed by blue field coils, its feed ducts leading aft.")),
    (r"^Drift Engine Root Hall$", BIG_HALL("Root hall", "The base of the Drift Engine (canon), the stern core rooted in Deck 6 that folds a channel ahead of the hull.",
        300.0, "A cathedral-high hall where the root of the Drift Engine rises into the dark, a slow blue-gold shimmer along it.")),
    (r"^Void Ore Fuel Vault$", ring([("Vault floor", 6.0, 1)], [[R("Fuel vault", 200, "The guarded vault for refined Void Ore fuel."), SECURITY, WC_STAFF,
        F("Handling room", 40, "Fuel is checked in and out.")]], ["A windowless armoured block with one heavy door."], m2_per_person=100)),
    (r"^Fuel Handling Hall$|^Engine Feed Hall$|^Field Coil Hall$|^Core Coolant Plant$", lambda name: proc(name.replace(" Plant", " hall").replace(" Hall", " hall"),
        {"Fuel Handling Hall": "Void Ore fuel is loaded into the reactor by remote handlers.",
         "Engine Feed Hall": "The drive's output is split to the five main engines (canon).",
         "Field Coil Hall": "The coils that shape the drift channel, with their spares.",
         "Core Coolant Plant": "Pumps and heat exchangers carry the cores' heat to the Twin Vent Pods (canon)."}[name], "Bay", "One bay of plant.", h=40.0)),
    (r"^(North Lock|South Lock|Stern Lock) Gate$", lambda name: GATE("Drift Root" if "South" in name else "reactor zone")),
    (r"^(Reactor|Drift) Safety Office$|^Channel Survey Office$|^Navigation Archive$", OFFICES),
    (r"^Operators' Certification Hall$|^Drift Training School$", TRAINING("reactor and drift control desks", ["A training block with full-size control desk simulators."])),
    (r"^Reactor Emergency Post$", _fire("the reactor zone", [R("Radiation kit store", 60, "Suits and meters for radiation incidents.")], ["Pump 1", "Rescue"], 3)),
    (r"^Reactor Workshops$|^Drive Workshops$|^Drift Engine Workshops$", WORKS_SHED), (r"^Reactor Stores$", STORES_HALL),
    (r"^Drift Plotting Hall$", CONTROL("each jump's drift channel", ["A dark plotting hall with a glowing star chart table at its centre."])),
    (r"^Blast Berm", BERM), (r"^Lock Yard", YARD("crew carts and drone carriers")),
]

# ------------------------------------------------------------------ Core Plaza

from .atrium_plaza import GOVERNORS_HALL as _GH, COUNCIL as _CO, DECK_CHIEF as _DC, HALL_OF_RECORDS as _HR  # noqa: E402


def _retext(p, pairs):
    s = repr(p)
    q = copy.deepcopy(p)

    def walk(x):
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, tuple):
            return tuple(walk(v) for v in x)
        if isinstance(x, str):
            for a, b in pairs:
                x = x.replace(a, b)
            return x
        return x
    return walk(q)


_D6 = [("Governor Vector's", "The Governor's (Tessera acts for the Governor until one is hired)"), ("Vector", "Tessera"), ("Aerion", "Machina"),
       ("Deck 5", "Deck 6"), ("Atrium Plaza", "Core Plaza"), ("Flight Control", "Grid Control")]
def _gh_d6():
    """Machina's Governor's Hall: Deck 5's program in Machina's words; its halls rise one floor, not two, so every
    wing of the Governor's floor keeps a stair (the Deck 6 lot is shaped differently)."""
    p = _retext(_GH, _D6)
    p["halls"] = [dict(h, span=1) if h.get("span") else h for h in p["halls"]]
    return p


PROGRAMS_CP = [
    (r"^Governor's Hall$", _gh_d6()),
    (r"^Machina City Council Chamber$", _retext(_CO, _D6)),
    (r"^Deck Chief Engineer's Office$", _retext(_DC, _D6)),
    (r"^Hall of Records$", _retext(_HR, _D6)),
    (r"^Governor's Guard Post$", POLICE_POST),
    (r"^Governor's Garden$", GARDEN), (r"^Rim Garden", RIM_GARDEN), (r"^Atrium Rim Gardens$", RIM_GARDEN),
    (r"^Plaza Pavilion", park("plaza garden", [("Kiosk lawn", 1, "Kiosks, a café counter and seating round a lawn.")], style=1)),
    (r"^Help Desk Pavilion$", ring([("Pavilion floor", 5.0, 1)], [[R("Kiosk counter", 40, "Drinks, snacks and help."), WC,
        F("Seating area", 60, "Seats and tables.")]], ["A light steel pavilion with a glass roof lit from inside."], m2_per_person=10)),
    (r"^Station Plaza$", park("station square", [("Café terrace", 1, "Café tables outside the station.")])),
    (r"^Transit Crews' Hall$", OFFICES),
    (r"^Engineers' Guild$", _retext(_GH, _D6 + [("Hall of Petitions", "Guild hall"), ("Governor's floor", "Guild council floor"),
                                               ("Governor's office", "Guildmaster's office"), ("Governor", "Guildmaster")])),
    (r"^Machina Drone Depot$", MACHINA_DEPOT),
    (r"^Certification Hall$", TRAINING("certification tests", ["A formal hall in grey stone with test rigs inside."])),
    (r"^Guild Archive$", _retext(_HR, _D6)),
    (r"^Spine Bus Control$", CONTROL("the Spine Bus and every deck's ring main feed", ["A dark control block on the Atrium rim, lit electric blue."])),
    (r"^Ring Main Feed Hall$", proc("Feed hall", "Deck 6's 100 kV ring main is fed from the Spine Bus here (canon).", "Feed bay", "One feed transformer bay.")),
    (r"^Rim Cafés$", SHOPS),
]

COMMON = [
    (r"^(.+) Utility Plant$", lambda name: utility_plant(name.replace(" Utility Plant", ""), style=len(name) % 4)),
    (r"^Interchange Walk$", COVERED_WALK),
]

from .systems import WORK_POD_STOP, EMERGENCY_POST   # noqa: E402
# city review additions first, so a district prefix ("Scrubber Halls ...") never catches them
_CITY = [(r" Pod Stop \d+$", WORK_POD_STOP), (r" Emergency Post( \d+)?$", EMERGENCY_POST)]
PROGRAMS = COMMON + _CITY + [(r"^(.+) Service Shaft$", lambda name: service_shaft(name.replace(" Service Shaft", ""), style=len(name) % 3))] + PROGRAMS_CP + PROGRAMS_SY + PROGRAMS_WA + PROGRAMS_GC + PROGRAMS_EQ + PROGRAMS_RH + list(SYSTEMS_PROGRAMS)
