"""Room programs for the Port of Arrivals lots that had no plan yet (written 27 Nov 2026). See tools/design_rooms.py.

The rest of the Port of Arrivals was planned earlier with tools/build_designs.py; its "What it does" sentences are
in port_of_arrivals_about.py. This file covers the Hall of Arrivals and arrival hangar (canon sizes and heights kept),
the shuttle gates, the P8 hangar rows and depot, the open berths and marina, and the parks and squares.
"""
from .common import (R, F, WC, WC_STAFF, CLEAN, COMMS, PLANT, KITCHENETTE, PRAYER, FIRST_AID, LOCKERS, BREAK,
                     SECURITY, garden)

PORT_STYLE = "Port of Arrivals style: graphite and gunmetal metal cladding, white exterior light lines."
SHED_LOOK = "Gunmetal sheds with full-width bay doors and a light strip over each door. " + PORT_STYLE

# ------------------------------------------------------------------ P2 Hall of Arrivals (canon 600 x 200 x 30 m)

HALL_OF_ARRIVALS = {
    "mode": "hall",
    "floors": [("Arrivals floor", 6.0, 1), ("Gallery floor", 6.0, 4)],   # 30 m (canon); amber lines every 6 m storey
    "support": 40,
    "support_edge": "far_y",   # the great hall keeps the Skyglass wall on the hull side; offices on the entrance side
    "room_depth": 11.0,
    "halls": [{"name": "Great Hall", "span": "all",
               "about": "The great hall itself, 98 ft (30 m) high and open to the roof, lit through the Skyglass wall that "
                        "looks out on Haven's Reach. Every arriving passenger walks through it.",
               "inside": [
                   {"name": "Skyglass wall", "at": (0.0, 0.0, 1.0, 0.03),
                    "about": "The 1,969 ft (600 m) glass wall onto space, 98 ft (30 m) tall, with mullions every 39 ft (12 m) (canon look)."},
                   {"name": "In-processing circle", "at": (0.42, 0.35, 0.16, 0.3),
                    "about": "The welcome point at the heart of the hall where new arrivals are in-processed and meet Avalon, Sentinel and Vector (canon)."},
                   {"name": "Seating island (bow)", "at": (0.12, 0.4, 0.14, 0.22),
                    "about": "Benches and planters where travellers sit, get their bearings and wait for friends."},
                   {"name": "Seating island (stern)", "at": (0.74, 0.4, 0.14, 0.22),
                    "about": "Benches and planters where travellers sit, get their bearings and wait for friends."},
                   {"name": "Arrivals boards", "at": (0.05, 0.86, 0.9, 0.04),
                    "about": "Screens listing every arriving shuttle, its gate and where its passengers go next."},
                   {"name": "Door to the arrival hangar", "at": (0.0, 0.08, 0.015, 0.13),
                    "about": "The 66 × 33 ft (20 × 10 m) door through to the arrival hangar (placeholder size, TUNE)."},
                   {"name": "Gate Concourse entry", "at": (0.985, 0.08, 0.015, 0.13),
                    "about": "Where passengers walk in from the Gate Concourse and the sixteen shuttle gates."},
               ]}],
    "rooms": [
        [R("Main entrance hall", 900, "Inside the 98 ft (30 m) wide main entrance (placeholder size), where people leave for the Arrivals Forecourt."),
         R("Information desk", 120, "Staff answer questions and hand out ship maps in every language."),
         R("Greeters' office", 150, "Base for the greeters who welcome each shuttle load of new arrivals."),
         R("Guides' room", 120, "Guides wait here to walk newcomers to customs, the terminals or the Keelway."),
         R("Porters' station", 200, "Porters and their luggage trolleys, ready to carry bags for arrivals."),
         R("Arrivals clerks' office", 200, "Clerks log every arrival and issue first passes and papers."),
         R("Customs officers' post", 180, "Customs officers watch the hall and send travellers on to customs and health screening."),
         R("Assisted travel desk", 80, "Help for travellers who need a wheelchair, a guide or extra time."),
         R("Lost and found", 80, "Things left in the hall are handed in and claimed here."),
         R("Family room", 100, "A quiet room with changing tables and play space for families after a long flight."),
         SECURITY, FIRST_AID, WC, WC, LOCKERS, CLEAN,
         F("Waiting lounge", 200, "Seats along the hall for people waiting for a connection or a friend."),
         F("Kiosk", 40, "Coffee, water and snacks for new arrivals.")],
        [R("Gallery café", 400, "A café on the gallery with views down into the great hall and out through the Skyglass wall."),
         R("Viewing gallery", 600, "An open gallery where visitors watch the hall and the shuttles outside."),
         R("Hall control room", 150, "Staff run the hall's lights, screens, doors and crowd flow."),
         R("Arrivals management office", 200, "The managers who run the Hall of Arrivals day to day."),
         R("Customs supervisors' office", 120, "Senior customs officers who oversee the hall's posts."),
         R("Translation service", 80, "Interpreters who help arrivals who don't speak the ship's languages."),
         KITCHENETTE, WC_STAFF, PLANT, COMMS, PRAYER,
         F("Staff office", 40, "Desks for the hall's greeters, guides and clerks."),
         F("Meeting room", 40, "A room for staff meetings and private talks with travellers.")],
    ],
    "structure": "Long-span roof trusses every 26 ft (8 m) over the great hall; concrete gallery floors in the office wing.",
    "look": "A vast hall of polished dark stone with amber light lines every 20 ft (6 m) storey and bronze trim, its whole hull "
            "side a 1,969 ft (600 m) Skyglass wall onto space (canon look).",
    "entrances": "Main entrance 98 ft (30 m) wide onto the Arrivals Forecourt (placeholder size); door to the arrival hangar; "
                 "Gate Concourse entry at the stern end.",
    "capacity": "About {people} people at a time at its busiest.",
    "services": "Arrivals boards, public address, Skyglass shutters, crowd sensors.",
    "m2_per_person": 6,
}

ARRIVAL_HANGAR = {
    "mode": "hall",
    "floors": [("Hangar floor", 5.0, 1), ("Upper floor", 5.0, 2)],   # 15 m (canon)
    "support": 16,
    "support_edge": "far_y",
    "halls": [{"name": "Arrival hangar bay", "span": "all",
               "about": "One covered bay where an arriving shuttle comes in through the hull dock door, lands on the pad and is unloaded under cover.",
               "inside": [
                   {"name": "Shuttle pad", "at": (0.25, 0.07, 0.5, 0.9),
                    "about": "The 131 ft (40 m) square landing pad (TUNE) with its touchdown lights."},
                   {"name": "Dock door", "at": (0.25, 0.0, 0.5, 0.05),
                    "about": "The 131 × 33 ft (40 × 10 m) door in the hull that the shuttle flies in through (canon)."},
                   {"name": "Door to the Hall", "at": (0.97, 0.1, 0.03, 0.45),
                    "about": "The 66 ft (20 m) wide door into the Hall of Arrivals (placeholder size, TUNE)."},
               ]}],
    "rooms": [
        [R("Unloading office", 40, "The crew chief plans each unload and signs for the cargo."),
         R("Baggage transfer room", 80, "Bags come off the shuttle and are loaded onto carts for the Hall."),
         R("Ground crew room", 60, "The hangar's ground crew wait here between arrivals."),
         R("Tool room", 40, "Tools and spares for turning the shuttle round."), WC_STAFF],
        [R("Hangar control room", 50, "Opens and closes the dock door and guides the shuttle onto the pad."),
         R("Crew rest room", 50, "Shuttle crews rest here while their craft is turned round."), PLANT, KITCHENETTE],
    ],
    "structure": "Steel portal frame with a 131 ft (40 m) dock door set in the hull wall.",
    "look": "A gunmetal hangar against the hull beside the Hall, with an orange-lit dock door and a marked pad inside. " + PORT_STYLE,
    "entrances": "Dock door in the hull for the shuttle; door into the Hall of Arrivals.",
    "capacity": "One shuttle at a time.",
    "services": "Ground power, fuel point, baggage carts.",
    "m2_per_person": 150,
}

# ------------------------------------------------------------------ rows of bays (gates, hangars, berths)

def bay_row(label, bay, about, gap_name, gap_about, n=None, pitch=None, covered=True, fixtures=(), huts=(), first=1):
    """Zones for a row of equal bays along the lot. n: bays in the whole lot; or pitch: one bay every pitch metres
    (for a lot in several pieces). Numbers carry on from piece to piece."""
    def zones(ctx):
        L = ctx["ring_len"]
        if pitch:
            k = max(1, int((L + pitch - bay) // pitch))
            gap = pitch - bay
            end = (L - k * bay - (k - 1) * gap) / 2
        else:
            k = n
            gap = (L - k * bay) / (k - 1) if k > 1 else 0
            end = 0
        z = []
        if end > 1:
            z.append(("Row end", end, "Open ground at the end of the row, kept clear for walkways and fire access."))
        for i in range(k):
            no = ctx.get(label, first - 1) + 1
            ctx[label] = no
            z.append((label % no if "%" in label else "%s %d" % (label, no), bay, about, list(huts), list(fixtures),
                      {"covered": covered}))
            if i < k - 1 and gap > 1:
                z.append((gap_name, gap, gap_about))
        if end > 1:
            z.append(("Row end", end, "Open ground at the end of the row, kept clear for walkways and fire access."))
        return z
    return zones


def row_program(zones, h, look, structure, entrances, capacity, services, floors_text, m2pp=400):
    return {"mode": "yard", "floors": [("Bay floor", h, 1)], "height_extra": 0.0, "zones": zones,
            "floors_text": floors_text, "structure": structure, "look": look, "entrances": entrances,
            "capacity": capacity, "services": services, "m2_per_person": m2pp}


SHED_FIX = [("Craft door", "The full-width door the craft rolls in and out through.", (0.0, 0.94, 1.0, 0.06)),
            ("Tool room", "A small tool room at the back of the bay.", (0.0, 0.0, 0.2, 0.18)),
            ("Staff door", "The staff door at the back of the bay.", (0.45, 0.0, 0.1, 0.05))]

SHUTTLE_GATES = row_program(
    bay_row("Gate G%d", 80, "A covered gate where one passenger shuttle docks; its passengers step off and walk to the Hall of Arrivals.",
            "Gate gap", "A 66 ft (20 m) gap between two gate sheds, kept clear for walkways, fire access and service cables.",
            pitch=100, fixtures=SHED_FIX),
    15.0, SHED_LOOK,
    "Steel portal frame per bay, one full-width door to the apron (matches the canon Arrival hangar, 80 × 60 × 15 m).",
    "One full-width craft door per bay on the apron side; a staff door at the back.",
    "Sixteen shuttles at a time.", "Ground power, fuel and air at each gate.", "1 (single high bay each)", m2pp=600)

HANGAR_ROW = lambda row, n: row_program(
    bay_row("Bay %s%%d" % row, 40, "A public hangar bay for one small craft, rented by the day or the month.",
            "Bay wall", "The fire wall between two hangar bays.", n=n, fixtures=SHED_FIX),
    10.0, SHED_LOOK, "Steel portal frame per bay, one full-width door to the apron.",
    "One full-width craft door per bay on the apron side; a staff door at the back.",
    "%d small craft, one to a bay." % n, "Power and data in every bay.", "1 (single high bay each)")

SHUTTLE_DEPOT = row_program(
    bay_row("Depot bay %d", 80, "A covered bay where one of the port's own passenger shuttles is kept, cleaned and readied between flights.",
            "Bay wall", "The fire wall between two depot bays.", n=16, fixtures=SHED_FIX),
    15.0, SHED_LOOK, "Steel portal frame per bay, one full-width door to the apron (same size as the arrival gates).",
    "One full-width craft door per bay on the apron side; a staff door at the back.",
    "16 passenger shuttles.", "Ground power, fuel, water and cleaning points in every bay.", "1 (single high bay each)", m2pp=600)

BERTH_FIX = [("Mooring arms", "Arms that grip the ship's hull and hold it steady at the berth.", (0.02, 0.15, 0.06, 0.7)),
             ("Mooring arms (far side)", "Arms on the other side of the ship.", (0.92, 0.15, 0.06, 0.7)),
             ("Shore connection post", "Where shore power, water, air and data plug into the ship.", (0.4, 0.88, 0.2, 0.1))]


def berths(label, bay, n, what, h_extra=0.0):
    return {"mode": "yard", "floors": [("Berth floor", 4.0, 1)], "height_extra": h_extra,
            "zones": bay_row(label, bay, "An open berth for one %s, with mooring arms and shore connections." % what,
                             "Berth walkway", "A railed walkway between two berths, used by line handlers and inspectors.",
                             n=n, covered=False, fixtures=BERTH_FIX),
            "floors_text": "Open berths (no roof)", "structure": "Reinforced deck with mooring-arm foundations; fuel, power and water lines in trenches.",
            "look": "A row of open floodlit berths along the hull, striped at the edges, each with yellow mooring arms.",
            "entrances": "From space through the dock doors in the hull; service roads behind.",
            "capacity": "%d %ss." % (n, what), "services": "Shore power, water, air and data at every berth.", "m2_per_person": 4000}


def skiff_marina():
    """Moved inland 28 Nov 2026 (Jordan chose an inland basin behind a skiff lock): a 820 x 1,050 ft (250 x 320 m)
    basin of five rows of five slips, reached from the Skiff Lock's channel."""
    def row(first):
        return [("Slip %d" % (first + i), "A 131 ft (40 m) square slip for one skiff or private craft.",
                 ((5 + i * 50) / 250, 0.01, 40 / 250, 0.98)) for i in range(5)]
    office = [{"size": (30, 12), "rooms": [("Marina office", 2, "Books slips and welcomes visiting skiffs."),
                                           ("Skiff fuel point", 1, "Fuel for small craft.")]}]
    lane = "The lane skiffs taxi along between their slips and the Skiff Lock channel."
    return {"mode": "yard", "floors": [("Marina floor", 4.0, 1)], "height_extra": 0.0, "split": "across",
            "zones": [("Skiff slips", 40, "A row of five slips where skiffs and private craft tie up.", [], row(1)),
                      ("Taxi lane", 30, lane),
                      ("Skiff slips", 40, "A row of five slips where skiffs and private craft tie up.", [], row(6)),
                      ("Skiff slips", 40, "A row of five slips where skiffs and private craft tie up.", [], row(11)),
                      ("Taxi lane", 30, lane),
                      ("Skiff slips", 40, "A row of five slips where skiffs and private craft tie up.", [], row(16)),
                      ("Skiff slips", 40, "A row of five slips where skiffs and private craft tie up.", [], row(21)),
                      ("Taxi lane", 30, lane),
                      ("Marina walk", 30, "A walkway along the marina, with the marina office and fuel point.", office)],
            "floors_text": "Open marina; one small office", "structure": "Reinforced deck with tie-down points.",
            "look": "A floodlit basin of small craft in neat numbered slips, with a little lit office at the back.",
            "entrances": "From space through the Skiff Lock and its channel; walkway from the street.",
            "capacity": "25 skiffs.", "services": "Power and water at every slip; a fuel point.", "m2_per_person": 4000}

# ------------------------------------------------------------------ squares and parks

def plaza(focus, look, pav):
    return {"mode": "park", "floors": [("Ground", 4.0, 1)], "height_extra": 6.0, "shuffle_zones": True,
            "zones": [("Paved square", 3, "Open paving where people cross, meet and gather.", pav)] + list(focus) + [
                ("Tree-lined edge", 1, "A row of trees and benches along the edge of the square.")],
            "floors_text": "Open ground; one small kiosk", "edge": ("Kerb and bollards", "A low kerb and bollards that keep vehicles out of the square."),
            "structure": "Paving over the deck with drainage and power for lights and screens underneath.",
            "look": look, "entrances": "Open on every side.", "capacity": "Open to everyone; about {people} people at busy times.",
            "services": "Lighting, wayfinding screens, drinking fountains, waste bins.", "m2_per_person": 10}


KIOSK = [{"size": (20, 10), "rooms": [("Kiosk", 1, "Sells coffee, drinks and snacks."), ("Toilets", 1, "Public toilets.")]}]

ARRIVALS_FORECOURT = plaza(
    [("Meeting point", 1, "Where travellers coming out of the Hall's main doors meet friends and family.", [],
      [("Welcome map", "A big lit map of the ship for people just off their shuttle.", (0.3, 0.3, 0.4, 0.2))]),
     ("Pod waiting area", 1, "Benches and shelters beside the pickup lanes for people waiting for a pod or taxi.")],
    "A wide square of pale paving in front of the Hall's main doors, with a lit ship map and rows of young trees.", KIOSK)
TERMINAL_PLAZA = plaza(
    [("Wayfinding court", 1, "Signs and screens pointing to every terminal, the Keelway and the concourse."),
     ("Fountain court", 1, "A fountain with seating round it, a landmark meeting place between connections.")],
    "A busy square between the terminals, with a round fountain and tall lit signposts.", KIOSK)
KEELWAY_SQUARE = plaza(
    [("Station steps", 1, "Wide steps and ramps up to the Keelway Port Station entrance."),
     ("Event lawn", 1, "Grass for markets, music and gatherings in the square."),
     ("Bike and scooter racks", 1, "Racks and charging points for bikes and scooters.")],
    "A large square in front of the station, with broad steps, a lawn in the middle and lights strung between the trees.", KIOSK)

MARINA_PARK = garden("park beside the bow docks", [
    ("Dock view lawn", 2, "A lawn looking out over the bow docks and the ships coming in."),
    ("Outdoor gym", 1, "Exercise bars and machines for dock workers on their breaks.")])
DOCK_PARK = garden("park beside the stern docks", [
    ("Picnic lawn", 2, "Picnic tables on the grass for crews and dock workers."),
    ("Ball court", 1, "A hard court for football and basketball after shifts.")])
PROMENADE_PARK = garden("park through the concourse", [
    ("Promenade", 2, "A wide tree-lined walk through the park for travellers stretching their legs between flights."),
    ("Children's playground", 1, "Swings, slides and climbing frames for children waiting to travel."),
    ("Water garden", 1, "Shallow pools and fountains with stepping stones.")])
ATRIUM_EDGE_PARK = garden("long park at the edge of the Atrium Plaza", [
    ("Buffer woodland", 3, "Dense trees that screen the shuttle yards' noise and lights from the Atrium Plaza."),
    ("Yard workers' lawn", 1, "A lawn where shuttle yard crews take their breaks."),
    ("Plaza walk", 1, "A path linking the shuttle yards to the Atrium Plaza.")])
FORECOURT_GARDENS = garden("forecourt garden", [
    ("Welcome lawn", 2, "A lawn where travellers sit after their flight and wait for friends."),
    ("Flower borders", 1, "Long beds of flowers along the boulevard.")])

PROGRAMS = [
    (r"^Hall of Arrivals$", HALL_OF_ARRIVALS),
    (r"^Arrival hangar$", ARRIVAL_HANGAR),
    (r"^Shuttle gates", SHUTTLE_GATES),
    (r"^Hangar Row A$", HANGAR_ROW("A", 31)),
    (r"^Hangar Row B$", HANGAR_ROW("B", 62)),
    (r"^Shuttle Depot$", SHUTTLE_DEPOT),
    (r"^Medium Berths$", berths("Medium berth", 120, 15, "medium-sized civilian or private ship")),
    (r"^Corvette Berths$", berths("Corvette berth", 160, 8, "corvette")),
    (r"^Frigate Berths$", berths("Frigate berth", 400, 5, "frigate")),
    (r"^Skiff Marina$", skiff_marina()),
    (r"^Arrivals Forecourt$", ARRIVALS_FORECOURT),
    (r"^Terminal Plaza$", TERMINAL_PLAZA),
    (r"^Keelway Square$", KEELWAY_SQUARE),
    (r"^Marina Park$", MARINA_PARK),
    (r"^Dock Park$", DOCK_PARK),
    (r"^Promenade Park$", PROMENADE_PARK),
    (r"^Atrium Edge Park$", ATRIUM_EDGE_PARK),
    (r"^Bow Garden / Stern Garden$", FORECOURT_GARDENS),
]


# ================================================================== completing the port (Jordan, 28 Nov 2026)
# "I want you to complete every inch of Port of Arrivals." The city planner's buildings and the Freight Gate had
# footprints only; these programs give them their floors and rooms. No new buildings: each fills its own lot.

from .common import STORE, RECEPTION, LOCKERS as _LOCKERS  # noqa: E402

AIRLOCK_FIX = [
    {"name": "Outer door (hull)", "at": (0.3, 0.02, 0.4, 0.08),
     "about": "The airlock's outer door in the hull, 6 × 7 ft (1.83 × 2.13 m), the standard double door. It opens only when the chamber is empty of air."},
    {"name": "Inner door", "at": (0.3, 0.9, 0.4, 0.08),
     "about": "The inner door back into the ship, 6 × 7 ft (1.83 × 2.13 m). It stays locked while the outer door is open."},
    {"name": "Suit lockers and bench", "at": (0.04, 0.25, 0.14, 0.5),
     "about": "Lockers holding spare suits, helmets and tethers, and a bench where crews check each other's seals."},
    {"name": "Pressure control panel", "at": (0.82, 0.4, 0.14, 0.2),
     "about": "Pumps the air out and back in, shows the pressure on both sides and calls Port Security Command."},
]


def airlocks(where, n):
    return {
        "mode": "hall", "per_bay": True, "support": 12,
        "floors": [("Airlock floor", 4.0, 1)],
        "halls": [{"name": "{bay}", "span": "all",
                   "about": "A 33 × 26 ft (10 × 8 m) airlock chamber in the hull at %s, with a door at each end. Crews, "
                            "inspectors and suited workers step outside or come back in here without opening a ship-sized door." % where,
                   "inside": AIRLOCK_FIX}],
        "rooms": [[]],
        "floors_text": "1 (single chamber each)",
        "structure": "Void-ore pressure shell set into the hull, with two sealed doors and air pumps; each airlock sits in its own pressure zone.",
        "look": "A small gunmetal chamber in the hull wall with yellow-and-black striped door frames and a red and green light over each door. " + PORT_STYLE,
        "entrances": "Inner door from the dock walkway; outer door in the hull.",
        "capacity": "%d airlocks; up to 4 suited crew in each at a time." % n,
        "services": "Air pumps, pressure sensors, suit charging points and a direct line to Port Security Command.",
        "m2_per_person": 20,
    }


GUARD_HUT = [{"size": (14, 8), "rooms": [
    ("Berth guard booth", 2, "Guards check papers and passengers of every ship at the berth and call Port Security Command."),
    ("Search room", 1, "A private room where the guard searches people or bags taken off a ship.")]}]


def guard_berth(end):
    return {
        "mode": "yard", "per_bay": True, "floors": [("Berth floor", 4.0, 1)], "height_extra": 0.0,
        "zones": [("{bay}", 3, "A secure open berth at the %s end of the port for the port guard's patrol cutters, military "
                               "transports and official arrivals, with mooring arms and shore connections." % end, [],
                   BERTH_FIX),
                  ("Guard apron", 1, "A fenced apron behind the berth where arrivals are met by the guard and cleared on the spot.",
                   GUARD_HUT)],
        "floors_text": "Open berth (no roof); one guard booth",
        "structure": "Reinforced deck with mooring-arm foundations; shore lines in trenches; blast-rated guard booth.",
        "look": "An open floodlit berth along the hull, striped in police blue, with yellow mooring arms and a fenced apron "
                "with a small blue-lit guard booth.",
        "entrances": "From space through its own hull door; a guarded gate from the Dock Concourse.",
        "capacity": "One patrol cutter, military transport or official ship.",
        "services": "Shore power, water, air and data; cameras and door locks watched by Port Security Command.",
        "m2_per_person": 2000,
    }


CARGO_FIX = BERTH_FIX + [
    ("Cargo crane (bow)", "A gantry crane that lifts containers out of the freighter's holds onto the apron.", (0.12, 0.74, 0.2, 0.1)),
    ("Cargo crane (stern)", "A second gantry crane, so a freighter is worked from both ends at once.", (0.68, 0.74, 0.2, 0.1))]

FREIGHT_GATE = {
    "mode": "yard", "per_bay": True, "floors": [("Berth floor", 4.0, 1)], "height_extra": 0.0,
    "zones": [("{bay}", 1, "An open cargo berth, 1,312 × 492 ft (400 × 150 m), for one freighter, with its own 919 ft (280 m) "
                           "door in the hull, mooring arms, shore connections and two gantry cranes.", [], CARGO_FIX)],
    "floors_text": "Open berths (no roof)",
    "structure": "Reinforced deck with mooring-arm and crane foundations; fuel, power and water lines in trenches.",
    "look": "Three open floodlit berths stepping along the tapering hull, striped at the edges, with yellow mooring arms and tall "
            "gantry cranes over each.",
    "entrances": "From space through each berth's own hull door; the Freight Apron behind.",
    "capacity": "Three freighters.",
    "services": "Shore power, water, air and data at every berth; gantry cranes.",
    "m2_per_person": 4000,
}

APRON_HUT = [{"size": (16, 10), "rooms": [
    ("Apron control booth", 2, "The apron foreman plans which truck takes which load and keeps the cranes and tugs moving."),
    ("Drivers' shelter", 1, "Truck and tug drivers wait here, out of the way, while they are loaded.")]}]

FREIGHT_APRON = {
    "mode": "yard", "per_bay": True, "split": "y", "floors": [("Apron", 4.0, 1)], "height_extra": 0.0,
    "zones": [("Unloading strip", 2, "Where the gantry cranes set loads down from the freighter at {bay}."),
              ("Container stacks", 3, "Containers and crates stacked in numbered rows, waiting to be checked and moved on.", [],
               [("Container rows", "Numbered rows of containers stacked up to three high.", (0.08, 0.15, 0.84, 0.7))]),
              ("Truck lanes", 2, "Lanes where trucks and tugs pick up loads and drive off to the Freight Road.", APRON_HUT)],
    "floors_text": "Open apron (no roof); one control booth",
    "structure": "Heavy-duty deck paving rated for loaded container trucks; drainage and power for lights underneath.",
    "look": "Wide floodlit aprons of grey paving with yellow lane lines, rows of stacked containers and a small lit booth.",
    "entrances": "From the cargo berths on the hull side; the Freight Road at the back.",
    "capacity": "About 600 containers waiting at once across the three aprons.",
    "services": "Floodlights, power points for refrigerated containers, weighbridges.",
    "m2_per_person": 3000,
}

SKIFF_LOCK = {
    "mode": "yard", "split": "y", "floors": [("Lock floor", 10.0, 1)], "height_extra": 0.0,
    "zones": [("Outer lock gate", 6, "The lock's outer gate: the 131 ft (40 m) hull door skiffs fly in and out through.", [], [],
               {"covered": True}),
              ("Lock chamber", 60, "A sealed chamber, 131 × 197 ft (40 × 60 m), that holds two skiffs while the air is pumped "
                                   "out or back in.", [], [], {"covered": True}),
              ("Inner lock gate", 6, "The inner gate between the lock chamber and the channel to the marina.", [], [],
               {"covered": True}),
              ("Skiff channel", 179, "The channel skiffs taxi along from the lock to the Skiff Marina basin.", [],
               [("Lock control booth", "Lock keepers open and close the gates and pump the chamber from here.", (0.05, 0.4, 0.3, 0.06))])],
    "floors_text": "1 (lock chamber, 33 ft (10 m) clear) and an open channel",
    "structure": "Void-ore lock chamber set into the hull with two pressure gates; reinforced deck channel behind.",
    "look": "A gunmetal lock box in the hull with yellow-and-black striped gates and red and green lights, and a floodlit channel "
            "with blue edge lights up to the marina. " + PORT_STYLE,
    "entrances": "Outer gate from space; inner gate to the channel; crew door to the lock control booth.",
    "capacity": "Two skiffs at a time in the lock.",
    "services": "Air pumps, pressure sensors and gate controls watched by Port Security Command.",
    "m2_per_person": 2000,
}

PORT_SECURITY_COMMAND = {
    "mode": "ring",
    "floors": [("Ground floor", 5.0, 1), ("Command floor", 6.0, 1), ("Office floor", 4.2, 1), ("Secure basement", 4.5, 1, "below")],
    "wing": 24, "hall_max_m2": 2600,
    "halls": [{"name": "Port command room", "span": 2,
               "about": "The one room that watches every hull door of the port: every gate, berth, lock and airlock. From here the "
                        "duty commander can lock them all down at once.",
               "inside": [{"name": "Hull door wall", "at": (0.05, 0.05, 0.9, 0.08),
                           "about": "A wall of screens showing every hull door of the port, its camera and whether it is open, closed or locked."},
                          {"name": "Commander's platform", "at": (0.4, 0.72, 0.2, 0.14),
                           "about": "The duty commander's raised desk, with the port-wide lockdown switch."},
                          {"name": "Watch desks", "at": (0.12, 0.35, 0.76, 0.22),
                           "about": "Rows of desks where watch officers each mind one stretch of the hull front."}]}],
    "court": {"name": "Secure courtyard", "outdoor": True, "about": "A walled courtyard inside the building, with no way in from the street."},
    "rooms": [
        [R("Entrance and screening", 120, "Everyone passes a guard desk and a scanner before going any further."),
         R("Guard room", 80, "The guards who protect the building itself."),
         R("Armoury", 60, "Locked store for the port guard's weapons and armour."),
         R("Duty officer's office", 30, "The duty officer runs the shift and answers to the commander."),
         R("Briefing room", 90, "Each watch is briefed here before it takes over the command room."),
         R("Lockdown drill room", 120, "A copy of the command desks where watch officers practise lockdowns and breaches."),
         _LOCKERS, WC_STAFF, F("Guard offices", 30, "Offices for the port guard's officers and planners.")],
        [R("Liaison room", 80, "Officers from Customs & Border Hq, the harbourmasters and Gate Operations sit here beside the guard."),
         R("Crisis room", 70, "A closed room where the commander and the liaisons decide what to do in a serious incident."),
         R("Communications room", 60, "Radio, phone and data links to every guard post, berth, harbourmaster and the ship's command."),
         R("Quiet room", 25, "A dark room where a watch officer can step away for a few minutes.", 2),
         KITCHENETTE, WC_STAFF, F("Watch offices", 30, "Offices for watch officers writing up their logs.")],
        [R("Commander's office", 60, "The office of the Port Security commander."),
         R("Intelligence room", 90, "Analysts study ship lists, warnings and patterns to spot trouble before it arrives."),
         R("Records room", 60, "Logs of every door opening, lockdown and incident, kept for inquiries."),
         R("Training room", 90, "Classes for new watch officers and the port guard."),
         R("Mess", 120, "Meals for the staff of every watch."),
         WC_STAFF, F("Offices", 30, "Offices for the port security staff.")],
        [R("Backup command room", 300, "A second command room below deck that takes over if the main one is lost."),
         R("Server room", 200, "The computers and recorders behind every camera, lock and screen in the port."),
         R("Battery room", 160, "Batteries that keep the command room and every door lock working if the power fails."),
         F("Secure store", 120, "Locked stores for spares, radios and emergency kit.")],
    ],
    "structure": "Hardened reinforced concrete frame with blast-resistant glazing; raised floors for cables; duplicate power and data feeds.",
    "look": "A low, solid command block in charcoal panels with a blue light band and narrow tinted windows, with radio masts on "
            "its roof and a walled courtyard. " + PORT_STYLE,
    "entrances": "One guarded entrance with screening from the street; a vehicle gate to the secure courtyard.",
    "capacity": "About {people} staff over three watches; the command room seats about 40 watch officers.",
    "services": "Sees and can lock every hull door of the port; duplicate power, data and radio links; battery back-up.",
    "m2_per_person": 25,
}

PORT_GUARD_STATION = {
    "mode": "ring",
    "floors": [("Ground floor", 5.0, 1), ("Upper floor", 4.2, 2)],
    "wing": 24, "hall_max_m2": 3000,
    "halls": [{"name": "Patrol vehicle garage", "span": 1,
               "about": "Garage for the port guard's patrol cars and vans, each parked facing the doors, ready to go.",
               "bays": {"name": "Patrol bay", "width": 8, "max": 24,
                        "about": "One parking bay for a patrol car or van, with a charger and kit locker."}}],
    "court": {"name": "Drill yard", "outdoor": True, "about": "An open yard for parade, drills and vehicle checks."},
    "rooms": [
        [R("Front desk", 80, "Where the public and ship crews report trouble and ask for the guard."),
         R("Guard room", 120, "Guards on duty wait here for calls from Port Security Command."),
         R("Cutter crews' ready room", 120, "The crews of the patrol cutters at the Bow Guard Berth wait here in their kit."),
         R("Armoury", 80, "Locked store for the guard's weapons, armour and ammunition."),
         R("Holding cells", 120, "Short-stay cells for people held by the guard until police or customs take over."),
         R("Interview rooms", 30, "Rooms where the guard talks to people it has stopped.", 2),
         _LOCKERS, WC_STAFF, F("Guard offices", 30, "Offices for sergeants and the station's staff.")],
        [R("Bunk rooms", 30, "Rooms with bunks where guards on long shifts sleep between calls.", (8, 12)),
         R("Mess", 150, "Hot meals at any hour for guards and cutter crews."),
         R("Kitchen", 80, "Cooks for the mess."),
         R("Gym", 150, "Weights and machines to keep the guard fit."),
         R("Briefing room", 90, "Each shift is briefed here on ships arriving and any warnings."),
         R("Shower room", 30, "Showers and changing space.", 2),
         WC_STAFF, F("Offices", 30, "Offices for the guard's officers, training and planning.")],
    ],
    "structure": "Reinforced concrete frame with a hardened ground floor and a steel-roofed garage.",
    "look": "A three-storey guard station in charcoal panels with a blue light band, a row of garage doors onto the street and a "
            "walled drill yard behind. " + PORT_STYLE,
    "entrances": "Public front desk door; garage doors for the patrol vehicles; a gate to the Bow Guard Berth.",
    "capacity": "About {people} guards and cutter crew over three shifts.",
    "services": "Radio links to Port Security Command and the Bow Guard Berth, vehicle chargers, holding cells.",
    "m2_per_person": 40,
}

BORDER_POST = {
    "mode": "ring",
    "floors": [("Clearance floor", 5.0, 1), ("Office floor", 4.2, 1)],
    "wing": 24, "hall_max_m2": 3500,
    "halls": [{"name": "Passport control hall", "span": 1,
               "about": "Crews and passengers from the bow berths queue here to show their papers and be cleared into the ship.",
               "inside": [{"name": "Passport desks", "at": (0.1, 0.4, 0.8, 0.12),
                           "about": "A row of booths where border officers check papers and faces."},
                          {"name": "Queue lanes", "at": (0.1, 0.1, 0.8, 0.25),
                           "about": "Railed lanes that keep the queue in order."},
                          {"name": "Scan gates", "at": (0.1, 0.62, 0.8, 0.1),
                           "about": "Walk-through scanners everyone passes after the desks."}]}],
    "court": {"name": "Light court", "outdoor": True,
              "about": "An open court in the middle of the building that brings light and air to the inner rooms."},
    "rooms": [
        [R("Customs counters", 200, "Crews and travellers declare goods and pay any duty."),
         R("Baggage search room", 150, "Customs officers open and search bags picked out by the scanners."),
         R("Health check room", 80, "Port Health staff check anyone who looks unwell and send them on to Port Health if needed."),
         R("Interview rooms", 30, "Private rooms where officers question travellers.", 3),
         R("Holding room", 60, "A secure room where people refused entry wait for the guard or a ship back."),
         R("Red and green channels", 200, "The way out: green with nothing to declare, red to see a customs officer."),
         SECURITY, WC, WC_STAFF, F("Officers' room", 40, "Desks and lockers for the border and customs officers on duty.")],
        [R("Chief officer's office", 40, "The officer in charge of the post."),
         R("Records room", 60, "Papers and logs of everyone cleared here."),
         R("Training room", 80, "Classes for border and customs officers."),
         R("Mess", 100, "Meals and a rest area for the officers."),
         KITCHENETTE, WC_STAFF, F("Offices", 30, "Offices for the border and customs staff.")],
    ],
    "structure": "Reinforced concrete frame on a 9 m grid; a column-free clearance hall under a steel roof.",
    "look": "A long two-storey clearance building in graphite panels with a lit glass front onto the dock road and a slim blue light "
            "band. " + PORT_STYLE,
    "entrances": "Arrivals door from the bow berths; exit door to the street after the channels; staff door at the back.",
    "capacity": "About 800 crew and travellers an hour; {people} staff.",
    "services": "Passport desks and scanners linked to Customs & Border Hq; baggage scanners; holding room.",
    "m2_per_person": 30,
}


def first_aid_post(where):
    return {
        "mode": "ring",
        "floors": [("Ground floor", 4.5, 1), ("Upper floor", 4.0, 1)],
        "wing": 20, "hall_max_m2": 1500,
        "halls": [{"name": "Ambulance bay", "span": 1,
                   "about": "A covered bay where ambulances wait, ready to go to any berth or airlock at %s." % where,
                   "bays": {"name": "Ambulance stall", "width": 6, "max": 6,
                            "about": "One parking stall for an ambulance or rescue cart, with a charger and kit locker."}}],
        "court": {"name": "Garden court", "outdoor": True, "about": "A small garden where staff and patients get some air."},
        "rooms": [
            [R("Triage desk and waiting", 120, "Patients are checked here and seen in order of need."),
             R("Treatment bays", 30, "Curtained bays with a trolley, oxygen and monitors.", 6),
             R("Resuscitation room", 60, "For the most serious cases: a ventilator, defibrillator and full emergency kit."),
             R("Decontamination room", 50, "Showers and kit to clean off fuel, chemicals or vacuum frost before treatment."),
             R("Pharmacy store", 30, "Locked store of medicines and dressings."),
             R("Nurses' station", 30, "Nurses watch every bay from here."),
             WC, CLEAN, F("Treatment room", 25, "A private room with a couch and equipment for stitching, burns and minor injuries.")],
            [R("Crew rest room", 60, "Paramedics and nurses rest here between calls."),
             R("Bunk rooms", 20, "Rooms with bunks for crews on night shifts.", 4),
             R("Training room", 60, "Classes in first aid, rescue and suited-casualty care."),
             R("Manager's office", 25, "The post's manager plans rotas and supplies."),
             KITCHENETTE, WC_STAFF, F("Medical store", 30, "Spare stretchers, oxygen, dressings and suits.")],
        ],
        "structure": "Concrete frame on an 8 m grid; covered ambulance bay under a steel canopy.",
        "look": "A small two-storey post in white panels with a red edge band and a red-lit ambulance bay door. " + PORT_STYLE,
        "entrances": "Patient entrance at the front; ambulance doors on the street; staff door at the back.",
        "capacity": "6 treatment bays and a resuscitation room; {people} staff over three shifts.",
        "services": "Oxygen, emergency power, decontamination showers, a direct line to Port Health and the Medical Centre.",
        "m2_per_person": 40,
    }


CARGO_TELEPORT_HALL = {
    "mode": "hall",
    "floors": [("Pad floor", 12.0, 1), ("Control gallery", 5.0, 1)],
    "support": 30,
    "halls": [{"name": "Teleport pad hall", "span": "all",
               "about": "The hall of cargo teleport pads. Loads are set on a pad and sent straight down to Deck 8; ore, parts and "
                        "stores come back up the same way. Cargo only: no person ever stands on a pad when it is live.",
               "bays": {"name": "Cargo teleport pad", "count": 6,
                        "about": "One cargo teleport pad, ringed by a safety rail, sized for a full container. Sends cargo to Deck 8 and "
                                 "receives cargo from it."}}],
    "rooms": [
        [R("Load reception dock", 600, "Trucks and tugs from the Freight Gate, the bonded warehouses and Cargo Customs drop their loads here."),
         R("Customs seal check", 200, "Customs officers check the seal and papers of every load before it may be sent."),
         R("Load scanners", 200, "Scanners look inside every load, so nothing living and nothing forbidden goes on a pad."),
         R("Load staging", 800, "Loads wait in numbered lanes for their turn on a pad."),
         R("Received cargo hall", 600, "Cargo arriving from Deck 8 is checked and handed to trucks here."),
         _LOCKERS, WC_STAFF, F("Store", 60, "Spare straps, pallets and pad parts.")],
        [R("Teleport control room", 250, "Operators line up each send and receive with Deck 8 and stop a pad if anything is wrong."),
         R("Pad power room", 300, "The converters that feed each pad its burst of power."),
         R("Customs liaison office", 60, "The customs officer who signs off every load sent."),
         R("Engineers' workshop", 150, "Engineers test and repair the pads and their power."),
         KITCHENETTE, WC_STAFF, F("Offices", 30, "Offices for the hall's planners and managers.")],
    ],
    "structure": "Steel portal hall with a long-span roof over the pads; heavy reinforced pad bases; concrete control wing.",
    "look": "A tall windowless hall in gunmetal panels with a band of pale blue light round its top, six round pads glowing faintly "
            "inside, and a glazed control gallery overlooking them. " + PORT_STYLE,
    "entrances": "Wide truck doors to the load reception dock and the received cargo hall; a staff door to the control wing. No "
                 "public entrance.",
    "capacity": "Six cargo teleport pads; {people} staff over three shifts.",
    "services": "Cargo-only teleport pads to Deck 8; load scanners and seals checked by customs before every send; pad power converters.",
    "m2_per_person": 120,
}

PROGRAMS += [
    (r"^Arrivals Crew Airlocks$", airlocks("the Arrivals hull front", 5)),
    (r"^Bow Docks Crew Airlocks$", airlocks("the Bow Docks hull front", 5)),
    (r"^Stern Docks Crew Airlocks$", airlocks("the Stern Docks hull front", 10)),
    (r"^Bow Guard Berth$", guard_berth("bow")),
    (r"^Stern Guard Berth$", guard_berth("stern")),
    (r"^Freight Gate$", FREIGHT_GATE),
    (r"^Freight Apron$", FREIGHT_APRON),
    (r"^Skiff Lock$", SKIFF_LOCK),
    (r"^Port Security Command$", PORT_SECURITY_COMMAND),
    (r"^Port Guard Station$", PORT_GUARD_STATION),
    (r"^Bow Docks Border Post$", BORDER_POST),
    (r"^Bow Docks First Aid Post$", first_aid_post("the Bow Docks")),
    (r"^Stern Docks First Aid Post$", first_aid_post("the Stern Docks")),
    (r"^Cargo Teleport Hall$", CARGO_TELEPORT_HALL),
]


# ================================================================== the port's transit structures (Jordan, 28 Nov 2026)
# Jordan, walking the Arrivals precinct: "what is this thing I'm walking through?" The covered walkways, stops, ranks,
# locks and yards were still flat footprints. Each gets its floor and zones here, from its own purpose; no new
# buildings. Roads and streets stay paving (drawn as streets in 3D, not as buildings).

def _covered(name, about, fixtures=()):
    return (name, 1, about, [], list(fixtures), {"covered": True})


GATE_CONCOURSE = {
    "mode": "yard", "floors": [("Concourse", 6.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Gate Concourse walkway",
                       "The covered walkway behind all sixteen gates: passengers walk from their shuttle to the Hall of "
                       "Arrivals, and staff move between gates without crossing the aprons.",
                       [("Moving walkway (to the Hall)", "A moving walkway carrying arriving passengers toward the Hall of Arrivals.", (0.02, 0.2, 0.96, 0.15)),
                        ("Moving walkway (to the gates)", "A moving walkway carrying staff and departing passengers back along the gates.", (0.02, 0.65, 0.96, 0.15))])],
    "floors_text": "1 (covered walkway, 20 ft (6 m) clear)",
    "structure": "Steel portal frames on the deck with a glazed roof; open to each gate along its hull side.",
    "look": "A long, light covered walkway with a glazed roof on slim steel frames, two moving walkways down its length and "
            "white light lines along the edges. " + PORT_STYLE,
    "entrances": "From every shuttle gate along one side; into the Hall of Arrivals at its end; staff doors to the apron yards.",
    "capacity": "About {people} people walking at once.",
    "services": "Moving walkways, gate information boards, lighting and air.",
    "m2_per_person": 5,
}

APRON_YARDS = {
    "mode": "yard", "split": "y", "floors": [("Apron", 4.0, 1)], "height_extra": 0.0,
    "zones": [("Gate service stands", 3, "The stands behind each gate where ground crews meet a docked shuttle: baggage off "
                                         "and on, fuel, water, power and cleaning.", [],
               [("Ground power and water points", "Power, water and air hook-ups for the shuttles at each gate.", (0.02, 0.1, 0.96, 0.08))]),
              ("Baggage cart lanes", 2, "Lanes where baggage tugs pull carts between the gates and the Baggage Hall.",
               [{"size": (14, 8), "rooms": [("Ground crew shelter", 2, "Ground crews wait here between shuttles, out of the way."),
                                            ("Apron supervisor's booth", 1, "The apron supervisor sends crews and tugs to each gate.")]}]),
              ("Fuel and service truck lanes", 2, "Lanes for fuel trucks, catering vans and cleaning carts, kept apart from baggage.")],
    "floors_text": "Open apron (no roof); one crew shelter",
    "structure": "Heavy-duty deck paving with fuel, power and water lines in covered trenches.",
    "look": "Grey working aprons with yellow lane lines and stand markings, floodlit, with a small lit crew shelter.",
    "entrances": "From Gate Road; staff doors to the Gate Concourse; no public way in.",
    "capacity": "Ground crews for all sixteen gates at once.",
    "services": "Ground power, water, air and fuel at every stand; floodlights.",
    "m2_per_person": 2000,
}

POD_STOP = {
    "mode": "yard", "split": "across", "floors": [("Stop", 5.0, 1)], "height_extra": 0.0,
    "zones": [("Pod lane", 2, "The lane where pods pull in, stop at the platform and pull away."),
              _covered("Pod platform", "A covered platform with seats and arrival boards, where people from the hotels and "
                                       "shops wait for and board pods.",
                       [("Arrival boards", "Boards showing the next pods and where each one goes.", (0.05, 0.45, 0.9, 0.08))]),
              ("Pod lane", 2, "The lane where pods pull in, stop at the platform and pull away.")],
    "floors_text": "1 (covered platform) and open pod lanes",
    "structure": "Steel canopy on slim columns over the platform; pod lanes in the deck.",
    "look": "A long glass-roofed platform between two pod lanes, with blue edge lights and arrival boards. " + PORT_STYLE,
    "entrances": "From the street on both long sides; the platform is open along its length.",
    "capacity": "About {people} people waiting at once.",
    "services": "Pod charging points, arrival boards, lighting.",
    "m2_per_person": 5,
}

POD_TAXI_RANK = {
    "mode": "yard", "split": "across", "floors": [("Rank", 5.0, 1)], "height_extra": 0.0,
    "zones": [("Pod queue lanes", 3, "Lanes where empty pods queue in line, moving up as each one fills."),
              _covered("Pickup island", "A covered island where travellers leaving the station line up and get into the "
                                        "next pod or taxi.",
                       [("Queue rails", "Rails that keep the line of travellers in order.", (0.05, 0.3, 0.9, 0.1))]),
              ("Taxi queue lanes", 3, "Lanes where taxis queue in line for the pickup island.",
               [{"size": (12, 8), "rooms": [("Rank dispatcher's booth", 2, "The dispatcher keeps the lines moving and helps travellers with bags."),
                                            ("Drivers' rest room", 1, "Taxi drivers rest here between fares.")]}]),
              ("Exit lanes", 2, "Lanes that carry full pods and taxis out of the rank to the street.")],
    "floors_text": "1 (covered pickup island) and open queue lanes",
    "structure": "Steel canopy over the pickup island; queue lanes in the deck with charging points.",
    "look": "Wide rows of queue lanes with lane lights leading to a long glass-roofed pickup island. " + PORT_STYLE,
    "entrances": "From the Keelway Port Station; pods and taxis in and out from the street.",
    "capacity": "About {people} travellers waiting at once.",
    "services": "Pod and taxi charging, dispatch screens, lighting.",
    "m2_per_person": 40,
}

STATION_WALK = {
    "mode": "yard", "floors": [("Walk", 6.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Station Walk walkway", "The covered walkway between the Keelway Port Station and the port's terminals "
                                               "and concourse.",
                       [("Moving walkway (to the station)", "A moving walkway toward the Keelway Port Station.", (0.02, 0.2, 0.96, 0.18)),
                        ("Moving walkway (to the terminals)", "A moving walkway toward the terminals and concourse.", (0.02, 0.62, 0.96, 0.18))])],
    "floors_text": "1 (covered walkway, 20 ft (6 m) clear)",
    "structure": "Steel portal frames with a glazed roof.",
    "look": "A glazed covered walkway with two moving walkways and white light lines. " + PORT_STYLE,
    "entrances": "From the Keelway Port Station at one end; the terminals and concourse at the other.",
    "capacity": "About {people} people walking at once.",
    "services": "Moving walkways, lighting and air.",
    "m2_per_person": 5,
}

CROSS_LINE_STOP = {
    "mode": "yard", "split": "y", "floors": [("Station", 10.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Cross-line platforms", "The covered platforms where the cross-line to Flight Control stops to pick up "
                                               "and drop off passengers.",
                       [("Cross-line tracks", "The tracks of the line across the deck to Flight Control.", (0.02, 0.4, 0.96, 0.2))]),
              _covered("Station hall", "The station's hall: tickets, departure boards and seats while people wait for the next train.",
                       [("Departure boards", "Boards showing the next trains to Flight Control and back.", (0.1, 0.1, 0.8, 0.06))]),
              ("Station forecourt", 1, "Open ground in front of the station where people walk in from the stern docks.",
               [{"size": (20, 10), "rooms": [("Ticket and information office", 2, "Staff sell tickets and help passengers find their way."),
                                             ("Station staff room", 1, "The station's staff take their breaks here.")]}])],
    "floors_text": "1 (station hall and platforms, 33 ft (10 m) clear) and an open forecourt",
    "structure": "Steel-framed station shed over the platforms and hall.",
    "look": "A gunmetal station shed with a long glazed roof over the platforms and a lit name band over the forecourt. " + PORT_STYLE,
    "entrances": "From the forecourt on the stern docks side; trains along the platforms.",
    "capacity": "About {people} passengers at once.",
    "services": "Departure boards, ticket machines, lighting and air.",
    "m2_per_person": 15,
}

YARD_LOCKS = {
    "mode": "yard", "split": "across", "floors": [("Lock floor", 40.0, 1)], "height_extra": 0.0,
    "zones": [_covered("Yard lock 1", "A sealed lock where a ship waits while the air is matched before it moves between the "
                                      "berths and the repair yards."),
              ("Lock control strip", 1, "A strip between the two locks, with the lock control room.",
               [{"size": (20, 10), "rooms": [("Lock control room", 2, "Lock keepers open and close the gates and pump the locks from here."),
                                             ("Lock keepers' rest room", 1, "Lock keepers rest here between ships.")]}]),
              _covered("Yard lock 2", "A second lock, so one ship can go in while another comes out.")],
    "floors_text": "1 (two lock chambers, 131 ft (40 m) clear)",
    "structure": "Void-ore lock chambers with pressure gates at each end.",
    "look": "Two gunmetal lock boxes with yellow-and-black striped gates and red and green lights. " + PORT_STYLE,
    "entrances": "Ship gates at each end of each lock; crew door to the lock control room.",
    "capacity": "Two ships at a time.",
    "services": "Air pumps, pressure sensors and gate controls watched by Port Security Command.",
    "m2_per_person": 4000,
}
YARD_LOCKS["zones"][0] = YARD_LOCKS["zones"][0][:1] + (9,) + YARD_LOCKS["zones"][0][2:]
YARD_LOCKS["zones"][2] = YARD_LOCKS["zones"][2][:1] + (9,) + YARD_LOCKS["zones"][2][2:]

YARD_TAXIWAY = {
    "mode": "yard", "split": "across", "floors": [("Taxiway", 4.0, 1)], "height_extra": 0.0,
    "zones": [("Taxi lane (to the yards)", 9, "The lane ships taxi along from the berths to the repair yards."),
              ("Centre strip", 2, "A marked strip between the two lanes, with lights and marshal posts.", [],
               [("Taxiway lights and marshal posts", "Guide lights and posts where marshals wave ships along.", (0.2, 0.02, 0.6, 0.96))]),
              ("Taxi lane (to the berths)", 9, "The lane ships taxi along from the repair yards back to the berths.")],
    "floors_text": "Open taxiway (no roof)",
    "structure": "Reinforced deck rated for ships under tow.",
    "look": "A wide floodlit taxiway with yellow centre lines and blue edge lights.",
    "entrances": "From the berths at one end; the repair yards at the other; through the Yard Locks.",
    "capacity": "Two ships moving at once, one each way.",
    "services": "Guide lights, marshal posts, tow points.",
    "m2_per_person": 4000,
}

PROGRAMS += [
    (r"^Gate Concourse$", GATE_CONCOURSE),
    (r"^Apron yards$", APRON_YARDS),
    (r"^Pod Stop$", POD_STOP),
    (r"^Pod & Taxi Rank$", POD_TAXI_RANK),
    (r"^Station Walk$", STATION_WALK),
    (r"^Cross-Line Stop$", CROSS_LINE_STOP),
    (r"^Yard Locks$", YARD_LOCKS),
    (r"^Yard Taxiway$", YARD_TAXIWAY),
]


# ================================================================== P7-06 Deck Teleport Hall (Jordan, 28 Nov 2026)
# Jordan, on the Deck-Transfer Lifts: "Make them into Teleportation pads to other decks". A canon exception to
# deck-to-deck travel only in the Spine Atrium, like the cargo pads to Deck 8 (errata D13). Footprint and map code kept.
# People only; one pad room for each other deck. Pad count per room is a placeholder (TUNE).

_DECKS = [(1, "Solenne"), (2, "Halcyon"), (3, "Meridian"), (4, "Bastion"), (6, "Machina"), (7, "Claustra"), (8, "Ferrum")]

DECK_TELEPORT_HALL = {
    "mode": "hall",
    "floors": [("Pad floor", 12.0, 1), ("Gallery floor", 6.0, 1)],
    "support": 40,
    "halls": [{"name": "Teleport pad rooms", "span": "all",
               "about": "The pad rooms, one for each other deck of the ship.",
               "bays": {"name": "Teleport pads", "count": len(_DECKS),
                        "names": ["Teleport pads to Deck %d (%s)" % d for d in _DECKS],
                        "about": "Teleport pads for people going to and coming from one other deck. Travellers step onto a "
                                 "pad when it is clear and are sent straight to that deck's arrival pads; arrivals step off "
                                 "and walk out to the departures concourse. Number of pads per room is a placeholder (TUNE)."}}],
    "rooms": [
        [R("Departures concourse", 2400, "Travellers from the Keelway Port Station and the Interchange Hall walk in, check the boards and go to the pad room for their deck."),
         R("Arrivals concourse", 1600, "People arriving from the other decks walk out from the pad rooms to the station, pods and taxis."),
         R("Departure boards hall", 600, "Boards showing every pad room, the deck it goes to, and when its pads are next clear."),
         R("Travel desk", 200, "Staff help travellers find the right pad room and book help for anyone who needs it."),
         R("Pad safety check", 400, "Walk-through scanners and staff make sure nothing dangerous goes onto a pad."),
         R("Assisted travel room", 150, "Help for travellers with a wheelchair, a guide or small children before they use a pad."),
         R("Waiting lounge", 800, "Seats for people waiting for a friend arriving from another deck."),
         SECURITY, FIRST_AID, WC, WC, LOCKERS, CLEAN,
         R("Kiosk", 40, "Coffee, water and snacks for travellers.", 4),
         F("Concourse seating", 300, "Seats along the concourse where travellers wait for their pad room to be called.")],
        [R("Teleport control room", 400, "Operators line up each send and receive with the other decks and stop a pad if anything is wrong."),
         R("Pad power room", 600, "The converters that feed each pad its burst of power."),
         R("Engineers' workshop", 250, "Engineers test and repair the pads and their power."),
         R("Hall management office", 200, "The managers who run the Deck Teleport Hall day to day."),
         R("Viewing gallery", 400, "A gallery where visitors watch the pad rooms below."),
         KITCHENETTE, WC_STAFF, PLANT, COMMS,
         R("Staff office", 40, "Desks for the hall's operators, guides and engineers.", 4),
         F("Pad operators' office", 300, "Open offices for the operators and planners who run each pad room's sends and arrivals.")],
    ],
    "structure": "Steel portal hall with a long-span roof over the pad rooms; reinforced pad bases; concrete concourse and gallery wing.",
    "look": "A long, tall hall in gunmetal panels with a band of pale blue light round its top, glowing round pads in each pad "
            "room, and a glazed gallery over the concourse. " + PORT_STYLE,
    "entrances": "Main entrance from the station side onto the departures concourse; exit from the arrivals concourse; staff door "
                 "to the gallery wing.",
    "capacity": "Seven pad rooms, one for each other deck; about {people} travellers at a time at its busiest.",
    "services": "Teleport pads for people to every other deck; safety scanners before the pads; pad power converters; departure boards.",
    "m2_per_person": 20,
}

PROGRAMS += [
    (r"^Deck Teleport Hall$", DECK_TELEPORT_HALL),
]

# Shared programs for what the Deck 5 systems build adds (28 Nov 2026); this district's own programs win.
from .systems import SYSTEMS_PROGRAMS  # noqa: E402
PROGRAMS = list(PROGRAMS) + SYSTEMS_PROGRAMS
