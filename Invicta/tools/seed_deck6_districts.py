"""Lay out the precinct plans of every Deck 6 (Machina) district (proposed, 29 Nov 2026).

    python tools/seed_deck6_districts.py      writes data/decks/D6/<district>.json and Game/Docs/<District>_Precincts.md
                                              (plus the Docs/2_Design_Docs mirror) for the eight Deck 6 districts

Jordan, 29 Nov 2026: "Lets build deck 6", the way Deck 5 was built. This uses the same layout engine as
tools/seed_deck5_districts.py (precincts on frame and lane lines inside the locked canon district outlines,
named streets, buildings placed 30 m clear of every street, then shaped to follow their blocks), run on the
Deck 6 Rev C outline. Every building gets its own name, map colour and purpose.

Canon kept (Sheet S6 and the design bible): the eight districts and their outlines (locked), the Keelway stops
Systems Yards (F16, errata C10), Waterworks (F46), Atrium Central (F52) and Reactor Halls (F65); the cross-line
stops North Lock, Atrium Central and South Lock (F52); the Governor's Hall, engineers' guild and Spine Bus control
in the Core Plaza; the drone depot with repair bay beside the plaza; the Hex (six-sided control hall at the centre
of the Reactor Halls where all six fusion cores can be seen at once); the Void Reactor, the Fusion Reactor's six
cores and the Dark Matter Drive; the base of the Drift Engine; the Aegis Lattice generators; housing among the
pipe galleries. Everything else is proposed. Re-running rewrites the eight files and keeps hand-written purposes.
"""
import json
import math
import os
import re
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)
sys.path.insert(0, APP)
sys.path.insert(0, os.path.join(APP, "tools"))
from atlaslib import geometry as G  # noqa: E402
from atlaslib.loader import Loader, make_blocks  # noqa: E402
from atlaslib.categories import categorize  # noqa: E402
from atlaslib import purposes as PU  # noqa: E402
import seed_deck5_districts as S  # noqa: E402  (layout engine; its Deck 5 specs are not used here)

TODAY = "2026-11-29"
DECK = 6


def _deck6():
    m = Loader(ROOT).model()
    d = next(x for x in m["decks"] if x["n"] == DECK)
    return d


D6 = _deck6()
S.OUTLINE = [tuple(p) for p in D6["outline_net"]]
S.dist_approved = lambda P: False


def _app_blocks(shape, bx, items, excl, streets):
    blds = []
    for it in items:
        if it.get("bays"):
            xs = [q[0] for q in it["bays"]] + [q[1] for q in it["bays"]]
            ys = [q[2] for q in it["bays"]] + [q[3] for q in it["bays"]]
            blds.append({"id": it.get("name"), "name": it["name"], "kind": it.get("kind", "building"), "bays_km": it["bays"],
                         "rect_km": [min(xs), max(xs), min(ys), max(ys)]})
        elif it.get("rect"):
            blds.append({"id": it.get("name"), "name": it["name"], "kind": it.get("kind", "building"), "rect_km": it["rect"]})
    blocks = make_blocks(DECK, shape, bx, blds, excl, streets)
    for blk in blocks:
        for b in blds:
            for s in (b.get("bays_km") or [b["rect_km"]]):
                if G.rect_overlap(s, blk["cell_km"]) > 1e-7:
                    blk["contents"].append(b["name"])
                    break
    return blocks


S.app_blocks = _app_blocks
PLAZA = S.PLAZA      # (26.0, 0.0, 1.7853): the Core Plaza circle, canon Sheet S6 (same place as Deck 5's)
SHAFT = S.SHAFT      # Spine Atrium shaft, 1.6 km across


def B(name, L, W, purpose, notes="", kind="building", **kw):
    d = {"name": name, "L": L, "W": W, "notes": notes, "kind": kind, "purpose": purpose}
    d.update(kw)
    return d


J = ("Jordan, 29 Nov 2026 (canon, errata D15): the Reactor Halls hold everything that allows time travel, inter-dimensional "
     "travel, teleporting and planet terraforming. ")


def U(prec, L=170, W=120):
    return [B("%s Utility Plant" % prec, L, W,
              "The %s's local utility plant: a zone substation stepping the 100 kV ring main down to 10 kV with 24 hours of "
              "batteries (canon), plus the air handlers and water pumps for the buildings around it." % prec,
              "substation · air · water", "utility"),
            B("%s Service Shaft" % prec, 100, 90,
              "The way down to the 60 m service layer under the %s: lifts and stairs for crews and drones who work on the "
              "gravity plates, pipes and cables below the deck floor." % prec, "access to the 60 m service layer", "utility")]


def STATION(name, rect, note, purpose):
    return B(name, 0, 0, purpose, note, "transport", status="canon", rect=rect)


def DISC(cx, cy, r, n=40):
    return [[round(cx + r * math.cos(2 * math.pi * k / n), 4), round(cy + r * math.sin(2 * math.pi * k / n), 4)] for k in range(n)]


def HEX(cx, cy, r):
    return [[round(cx + r * math.cos(math.pi / 3 * k), 4), round(cy + r * math.sin(math.pi / 3 * k), 4)] for k in range(6)]


YARD, PARK, BLD, UTIL = "yard", "park", "building", "utility"
HOMES = [("Gallery Flats", "flats built along a covered pipe gallery, the pipes running overhead", BLD,
          "Flats for engineers and their families in the {p}, built along a covered pipe gallery so the water, air and power "
          "lines run overhead in a walkway between the homes, as the canon sheet describes."),
         ("Apartment Block", "apartment flats for engineers' families", BLD,
          "An apartment block in the {p} with one- to three-bedroom flats for engineers, plant operators and their families."),
         ("Garden Court", "homes round a shared garden", BLD,
          "Family homes round a shared inner garden in the {p}, quieter homes away from the plant halls."),
         ("Pocket Park", "playground and lawn", PARK,
          "A small park in the {p}: a playground, lawn and benches under the work lights, a few minutes' walk from every home."),
         ("Terrace Row", "row houses", BLD,
          "A row of narrow row houses in the {p} for families who want their own front door.")]


def yard_fill(word, what, kind=YARD):
    return (word, what, kind, "%s in the {p}: %s." % ("An " + word.lower() if word[0] in "AEIOU" else "A " + word.lower(), what))


# ================================================================================== DISTRICTS
# Sizes are length (bow to stern) × width (across the beam) in metres. The placer may turn a building 90°.

SYSTEMS = {
    "district": "Systems Yards", "file": "systems-yards", "doc": "Systems_Yards_Precincts.md", "title": "Systems Yards", "scale": 1.3,
    "lead": ("Systems Yards is the bow district of Deck 6 (Machina), from the cut-back bow end (F14.5, errata C10) to F25, the full "
             "width of the deck. Canon (Sheet S6): gravity plate works, maintenance depots and spare systems, 20,000 people "
             "(technicians, fitters, depot workers, inspectors), centre address D6-F17-M, Keelway stop Systems Yards at F16 "
             "(moved from F5 when the deck was cut back, errata C10). Its outline is the locked canon district outline (Rev C)."),
    "rule": ("Layout rule: crews arrive at the Yards Gate by the Keelway at the bow end; the gravity plate works (the heaviest work, "
             "making and testing the plates that sit in the 60 m service layer under every deck) are on the port side, the spare "
             "systems stores on the starboard side, and the maintenance depots that send crews ship-wide line the Keelway between them. "
             "Q128 (canon): Machina keeps strategic inventories of essential components."),
}
SYSTEMS["precincts"] = [
    {"id": "P1", "name": "Yards Gate", "bounds": [7.225, 9.0, -4.0, 4.0], "lanes": "G–S",
     "role": "Systems Yards Keelway station (F16, canon), crew check-in, clinic, fire and police posts",
     "intro": "Where the yards' 20,000 workers arrive for their shifts, at the Systems Yards Keelway stop (canon, F16).",
     "streets": [("Keelway", "y", 0.0, 60), ("Gate Road", "y", -1.2, 30), ("Depot Road", "y", 1.2, 30)],
     "items": [
         STATION("Systems Yards Station", [7.75, 8.25, 0.05, 0.18], "Keelway stop Systems Yards, F16 (canon, errata C10) · two platforms",
                 "The Keelway stop for the Systems Yards (canon, moved to F16 when the deck was cut back). Two platforms and crew "
                 "turnstiles where every shift arrives and leaves."),
         B("Yards Crew Hall", 260, 180, "The yards' check-in hall: crews badge in, collect the day's work orders and kit, and see "
           "which depot, works or store they are posted to.", "shift check-in · work orders · kit issue"),
         B("Yards Shift Lodge", 240, 160, "Rest rooms and bunks for crews on long shifts and for fitters sent from other decks "
           "for a few days.", "bunks for crews on long shifts and visiting fitters, rooms for trainee fitters"),
         B("Yards Clinic", 140, 100, "A small clinic for the yards: first aid, injuries at work, and health checks for crews "
           "who handle heavy plates and machinery."),
         B("Yards Fire Station", 160, 110, "Fire and rescue for the Systems Yards, with crews and fire and rescue drones "
           "trained for fires in plant halls and in the service layer below."),
         B("Yards Police Post", 120, 90, "The yards' police post: site security, stores theft and safety patrols."),
         B("Yards Canteen", 180, 120, "A big canteen open round the clock for the yards' three shifts."),
         B("Gate Garden", 200, 140, "A garden by the station where crews wait for trains and take their breaks.", kind="park"),
     ] + U("Yards Gate")},
    {"id": "P2", "name": "Gravity Plate Works", "bounds": [9.0, 12.5853, -4.5, -1.0], "lanes": "D–K",
     "role": "Gravity plate factory halls, test beds, coil works",
     "intro": "Where the gravity plates that hold every deck at 1 g (canon, in the 60 m service layer) are made, tested and rebuilt.",
     "streets": [("Plate Road", "y", -2.5, 40), ("F21 Street", "x", 10.5, 30)],
     "items": [
         B("Plate Assembly Hall", 500, 260, "The main gravity plate factory: plates are built here, layer by layer, for decks "
           "that need new or spare plates."),
         B("Plate Test Hall", 360, 220, "Each new or rebuilt plate is run here at full field before it is sent below a deck; "
           "inspectors sign off every one."),
         B("Coil Works", 320, 200, "Makes the field coils inside every gravity plate."),
         B("Plate Rebuild Shop", 300, 200, "Worn plates lifted out of the service layer are stripped and rebuilt here."),
         B("Inertial Damper Works", 280, 180, "Builds and repairs the inertial dampers that cancel the ship's acceleration "
           "(the plates' second job, canon)."),
         B("Plate Stores", 300, 180, "Finished plates waiting to be fitted, stacked by deck and frame."),
         B("Gravity Safety Office", 140, 100, "Runs the canon safe-mode procedures for local gravity failures (Q151) and trains "
           "the crews who carry them out."),
         B("Plate Works Canteen", 140, 100, "Canteen for the plate works' shifts."),
     ] + U("Gravity Plate Works"),
     "fill": [yard_fill("Plate Yard", "open yard where plates are moved by heavy-lift drones between the halls"),
              ("Works Shed", "covered workshop", BLD, "A covered workshop in the {p} for smaller plate and coil jobs.")]},
    {"id": "P3", "name": "Maintenance Depots", "bounds": [9.0, 12.5853, -1.0, 1.0], "lanes": "L–N",
     "role": "Depots that send maintenance crews and drones ship-wide, along the Keelway",
     "intro": "The ship's maintenance depots, either side of the Keelway, so crews and drones can reach every deck by the Spine Atrium.",
     "streets": [("Keelway", "y", 0.0, 60), ("F21 Street", "x", 10.5, 30)],
     "items": [
         B("Ship Maintenance Depot", 360, 200, "The main depot that plans and sends maintenance crews to every deck, with the "
           "job boards for the whole ship."),
         B("Systems Technician Drone Depot", 260, 160, "Home base for Machina's systems technician drones (canon type): charging "
           "racks, repair benches and the dispatch desk that sends them out."),
         B("Hull Crawler Depot", 240, 160, "Base for the hull crawler drones (canon type) that inspect the Void Ore hull "
           "(Q153), with their charging bays and inspection data room."),
         B("Pipe and Cable Depot", 260, 160, "Pipe, valve and cable stock and the crews who replace them in the service layer."),
         B("Lift and Door Depot", 220, 140, "Crews who keep the deck's lifts, pressure doors and atrium shutters working."),
         B("Depot Workshops", 260, 160, "Benches and machine tools for repairs that are easier to bring back than to do on site."),
         B("Inspectors' Office", 160, 110, "Ship inspectors who certify repairs, plates and lifts before they go back into service."),
     ],
     "fill": [yard_fill("Depot Yard", "open yard for crew vehicles and drone carriers"),
              ("Depot Shed", "covered store", BLD, "A covered depot shed in the {p} for tools and parts in daily use.")]},
    {"id": "P4", "name": "Spare Systems Stores", "bounds": [9.0, 12.5853, 1.0, 4.5], "lanes": "N–V",
     "role": "Strategic stores of spare systems and components (canon Q128)",
     "intro": "The ship's strategic stores (canon Q128): spare pumps, fans, transformers, gravity plates, controls and raw stock.",
     "streets": [("Stores Road", "y", 2.5, 40), ("F21 Street", "x", 10.5, 30)],
     "items": [
         B("Strategic Stores Hall 1", 460, 240, "Spare systems kept for the whole ship (canon Q128): pumps, fans, valves and "
           "transformers on racks to the roof, picked by drones."),
         B("Strategic Stores Hall 2", 460, 240, "Spare control units, sensors and cable drums, kept dry and logged by serial number."),
         B("Heavy Spares Hall", 400, 260, "The biggest spares: reactor pumps, coolant heat exchangers and spare gravity plates."),
         B("Components Store", 280, 180, "Small components sorted into bins and drawers for the depots and workshops."),
         B("Emergency Supplies Store", 260, 160, "Emergency supplies for the ship (canon Q128): shelter kits, air candles, "
           "water purifiers and repair kits."),
         B("Stores Control", 160, 100, "Keeps the stock list for every store and decides what to reorder from Ferrum."),
         B("Ferrum Supply Office", 140, 100, "Orders parts made in Ferrum (canon Q161: Ferrum makes, Machina installs and certifies)."),
     ] + U("Spare Systems Stores"),
     "fill": [yard_fill("Stores Yard", "open stacking yard for crated spares"),
              ("Stores Shed", "covered store", BLD, "A covered store in the {p} for spares that come and go every day.")]},
]

WATER = {
    "district": "Waterworks", "file": "waterworks", "doc": "Waterworks_Precincts.md", "title": "Waterworks", "scale": 1.3,
    "lead": ("The Waterworks fill the port side of Deck 6 (Machina) forward, F25 to F40, from the hull to just starboard of the Keelway. "
             "Canon (Sheet S6): water reclamation for the whole ship, 15.4 sq mi (40.0 km²), 20,000 people (water engineers, chemists, "
             "plant operators), centre address D6-F33-G. The ship carries about 273,000 m³ of water outside the Glass Lakes (bible); "
             "the Waterworks clean and return it. The Keelway stop named Waterworks is at F46, beside Grid Control (canon)."),
    "rule": ("Layout rule: used water comes in at the bow end (Intake Works), is cleaned in the Reclamation Halls along the hull, "
             "purified and tested in the halls along the Keelway, stored in the Reservoir Halls, and sent out to every deck through the "
             "Spine Atrium. The Waterworks Centre at the stern end holds control, labs and homes for shift crews."),
}
WATER["precincts"] = [
    {"id": "P1", "name": "Intake Works", "bounds": [12.5853, 16.0, -5.6059, -2.5], "lanes": "A–G",
     "role": "Used water arrives from every deck; screening, settling and sludge handling",
     "intro": "Where the ship's used water arrives from every deck, is screened and settled.",
     "streets": [("Intake Road", "y", -4.0, 40), ("F29 Street", "x", 14.5, 30)],
     "items": [
         B("Intake Hall", 460, 260, "Used water from all eight decks arrives here through the risers in the Spine Atrium and is "
           "screened for solids before treatment."),
         B("Settling Halls", 500, 280, "Long settling tanks where solids sink out of the water before it goes on to the "
           "Reclamation Halls."),
         B("Sludge Works", 320, 200, "Turns the settled sludge into dry solids that go to Ferrum and Verdance for reuse."),
         B("Grease and Oil Separator", 260, 160, "Takes grease and oil out of the water from kitchens and workshops."),
         B("Intake Control Room", 160, 100, "Operators watch every incoming main and can divert flow if a deck sends something it shouldn't."),
     ] + U("Intake Works"),
     "fill": [yard_fill("Tank Yard", "open yard of spare settling tanks and pipe stock"),
              ("Pump House", "pump house", UTIL, "A pump house in the {p} that lifts water between the treatment stages.")]},
    {"id": "P2", "name": "Reclamation Halls", "bounds": [16.0, 19.8647, -5.6059, -2.5], "lanes": "A–G",
     "role": "Biological and membrane treatment halls along the hull",
     "intro": "The long treatment halls along the port hull, where the water is cleaned by bioreactors and membranes.",
     "streets": [("Reclamation Road", "y", -4.0, 40), ("F36 Street", "x", 18.0, 30)],
     "items": [
         B("Bioreactor Hall 1", 500, 260, "Tanks where living cultures eat what is left in the water after settling."),
         B("Bioreactor Hall 2", 500, 260, "The second bioreactor line, so one can be cleaned while the other runs (canon Q150: no single fault stops a system)."),
         B("Membrane Hall", 420, 240, "Fine membranes filter the treated water down to the size of viruses."),
         B("Reverse Osmosis Hall", 400, 240, "High-pressure membranes take out salts and anything still dissolved."),
         B("Brine Works", 260, 160, "Concentrates the leftover salts for Ferrum and the Verdance farms."),
         B("Reclamation Control Room", 160, 100, "Operators running the bioreactor and membrane lines."),
     ] + U("Reclamation Halls"),
     "fill": [("Pump House", "pump house", UTIL, "A pump house in the {p} that moves water between the halls."),
              yard_fill("Membrane Yard", "open yard where membrane racks are cleaned and swapped")]},
    {"id": "P3", "name": "Purification Halls", "bounds": [12.5853, 15.5, -2.5, 0.3441], "lanes": "H–M",
     "role": "Distillation, UV and final purification beside the Keelway",
     "intro": "The last stages: distillation, UV and mineral balancing, so the water leaving is fit to drink.",
     "streets": [("Keelway", "y", 0.0, 60), ("F29 Street", "x", 14.5, 30)],
     "items": [
         B("Distillation Hall", 420, 240, "Vapour distillation for the cleanest water: drinking water and the reactors' coolant make-up."),
         B("UV and Ozone Hall", 300, 180, "Ultraviolet light and ozone kill anything left alive before storage."),
         B("Mineral Balancing Plant", 240, 160, "Adds back the minerals that make water good to drink."),
         B("Purification Control Room", 160, 100, "Operators running the final stages."),
         B("Water Quality Lab", 220, 140, "Chemists test samples from every stage and every deck round the clock."),
         B("Purification Canteen", 140, 100, "Canteen for the purification shifts."),
     ],
     "fill": [("Pump House", "pump house", UTIL, "A pump house in the {p} that sends clean water on to the reservoirs."),
              ("Plant Annex", "more process tanks", BLD, "A smaller plant hall in the {p} with extra process tanks.")]},
    {"id": "P4", "name": "Reservoir Halls", "bounds": [15.5, 18.0, -2.5, 0.3441], "lanes": "H–M",
     "role": "Covered clean-water reservoirs and the main pump station to every deck",
     "intro": "Covered reservoirs of clean water, and the pump station that sends it to every deck through the Spine Atrium.",
     "streets": [("Keelway", "y", 0.0, 60), ("F34 Street", "x", 17.0, 30)],
     "items": [
         B("Clean Water Reservoir 1", 420, 300, "A covered tank of clean drinking water, kept as the ship's day-to-day store."),
         B("Clean Water Reservoir 2", 420, 300, "A second clean-water tank, so either can be emptied for inspection."),
         B("Fire Water Reservoir", 300, 200, "Water kept only for fire fighting on Deck 6 and the decks it supplies."),
         B("Main Pump Station", 320, 200, "The big pumps that send clean water to every deck up and down the risers in the Spine Atrium."),
         B("Distribution Control Room", 160, 100, "Operators balancing water supply across all eight decks."),
     ],
     "fill": [("Valve House", "valve house", UTIL, "A valve house in the {p} where the main pipes can be shut off zone by zone.")]},
    {"id": "P5", "name": "Waterworks Centre", "bounds": [18.0, 19.8647, -2.5, 0.3441], "lanes": "H–M",
     "role": "Waterworks control centre, labs, training, clinic and homes for shift crews",
     "intro": "The heart of the Waterworks: control centre, chemists' labs, the training school and homes for shift crews.",
     "streets": [("Keelway", "y", 0.0, 60), ("Centre Road", "y", -1.3, 30)],
     "items": [
         B("Waterworks Control Centre", 260, 180, "The control room for the whole Waterworks: every tank, pump and pipe on screen, "
           "and the desk that talks to each deck's water engineers."),
         B("Water Chemistry Labs", 240, 160, "Chemists who develop treatments and investigate anything unusual in the water."),
         B("Waterworks Training School", 220, 140, "Trains new plant operators and certifies water engineers."),
         B("Waterworks Clinic", 140, 100, "Clinic for the district's workers and their families."),
         B("Waterworks Fire Station", 160, 110, "Fire and rescue for the Waterworks, trained for chemical spills and flooded halls."),
         B("Waterworks Police Post", 120, 90, "Police post for the Waterworks."),
         B("Operators' Lodge", 260, 160, "Apartment flats for plant operators who work night shifts in the Waterworks.",
           "apartment flats for shift crews"),
         B("Waterworks Shops", 200, 120, "A grocer, café and everyday shops for the district."),
     ] + U("Waterworks Centre"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for workers on their breaks.")]},
]

AIR = {
    "district": "Air Plant", "file": "air-plant", "doc": "Air_Plant_Precincts.md", "title": "Air Plant", "scale": 1.3,
    "lead": ("The Air Plant fills the starboard side of Deck 6 (Machina) forward, F25 to F40, from just starboard of the Keelway to the "
             "hull. Canon (Sheet S6): air scrubbing, oxygen make-up and climate control, 13.5 sq mi (35.0 km²), 15,000 people (air "
             "engineers, climate technicians, plant operators), centre address D6-F33-T. The bible: Verdance's plants renew about 60% "
             "of the ship's oxygen; the Air Plant on Deck 6 makes the rest."),
    "rule": ("Layout rule: the mirror of the Waterworks. Stale air from every deck comes in at the bow end, is scrubbed in the halls "
             "along the hull, topped up with oxygen in the Oxygen Works, brought to the right temperature and humidity in Climate "
             "Control, and pushed back to the decks by the fan halls. Each deck has independent environmental zones (canon Q152)."),
}
AIR["precincts"] = [
    {"id": "P1", "name": "Scrubber Halls", "bounds": [12.5853, 16.0, 2.5, 5.6059], "lanes": "R–Y",
     "role": "CO₂ scrubbing and filtering of the ship's air",
     "intro": "The scrubber halls along the starboard hull, where carbon dioxide and dust are taken out of the ship's air.",
     "streets": [("Scrubber Road", "y", 4.0, 40), ("F29 Street", "x", 14.5, 30)],
     "items": [
         B("Scrubber Hall 1", 480, 260, "Carbon dioxide is taken out of the returned air by regenerating scrubber beds."),
         B("Scrubber Hall 2", 480, 260, "The second scrubber line, so one can be regenerated while the other runs."),
         B("Particle Filter Hall", 360, 220, "Banks of filters take dust, smoke and spores out of the air."),
         B("Trace Gas Hall", 280, 180, "Catalytic beds burn off trace gases that build up in a closed ship."),
         B("Carbon Recovery Works", 260, 160, "Turns the captured carbon dioxide into carbon and oxygen for reuse."),
         B("Scrubber Control Room", 160, 100, "Operators running the scrubber lines."),
     ] + U("Scrubber Halls"),
     "fill": [yard_fill("Filter Yard", "open yard where spent filter banks are stacked for cleaning"),
              ("Duct House", "duct junction", UTIL, "A duct junction house in the {p} where the big air ducts meet and can be closed off.")]},
    {"id": "P2", "name": "Oxygen Works", "bounds": [16.0, 19.8647, 2.5, 5.6059], "lanes": "R–Y",
     "role": "Oxygen make-up (bible: about 40% of the ship's oxygen), nitrogen balance, gas stores",
     "intro": "Makes the oxygen the Verdance farms don't (about 40%, bible), and keeps the nitrogen balance right.",
     "streets": [("Oxygen Road", "y", 4.0, 40), ("F36 Street", "x", 18.0, 30)],
     "items": [
         B("Electrolysis Hall 1", 460, 240, "Splits water into oxygen and hydrogen to top up the ship's oxygen."),
         B("Electrolysis Hall 2", 460, 240, "The second electrolysis line."),
         B("Oxygen Stores", 300, 200, "Pressurised oxygen kept as a reserve for the whole ship."),
         B("Nitrogen Balance Plant", 280, 180, "Keeps the right mix of nitrogen in the air and stores the reserve."),
         B("Hydrogen Recovery Plant", 240, 160, "Collects the hydrogen from electrolysis and sends it to the reactors and Ferrum."),
         B("Oxygen Control Room", 160, 100, "Operators running oxygen make-up for all eight decks."),
     ] + U("Oxygen Works"),
     "fill": [yard_fill("Gas Yard", "open yard of spare gas tanks inside blast walls")]},
    {"id": "P3", "name": "Air Intake Halls", "bounds": [12.5853, 15.5, 0.3441, 2.5], "lanes": "N–R",
     "role": "Return air arrives from every deck; fan and duct halls",
     "intro": "Stale air from every deck arrives up the Spine Atrium ducts and is pulled in by the return fans.",
     "streets": [("F29 Street", "x", 14.5, 30), ("Intake Lane", "y", 1.4, 30)],
     "items": [
         B("Return Air Hall", 420, 240, "The return ducts from all eight decks end here; giant fans pull the stale air in."),
         B("Return Fan Hall", 320, 200, "The return fans and their spares."),
         B("Smoke Purge Plant", 240, 160, "Clears smoke out of a deck's air after a fire and keeps it away from the other decks (canon Q152)."),
         B("Intake Control Room", 160, 100, "Operators watching air quality from every zone."),
     ],
     "fill": [("Duct House", "duct junction", UTIL, "A duct junction house in the {p} where the big air ducts meet and can be closed off.")]},
    {"id": "P4", "name": "Climate Control", "bounds": [15.5, 18.0, 0.3441, 2.5], "lanes": "N–R",
     "role": "Heating, cooling, humidity, and the supply fans to every deck",
     "intro": "Brings the cleaned air to the right warmth and humidity for each deck, then sends it back out.",
     "streets": [("F34 Street", "x", 17.0, 30), ("Climate Lane", "y", 1.4, 30)],
     "items": [
         B("Chiller Hall", 400, 240, "Chillers that cool the air, sending their heat to the radiators of the Twin Vent Pods (canon)."),
         B("Humidity Hall", 300, 200, "Takes water out of the air (back to the Waterworks) or adds it where a deck is too dry."),
         B("Supply Fan Hall", 360, 220, "The supply fans that push fresh air to every deck up the Spine Atrium."),
         B("Climate Control Room", 180, 120, "Climate technicians setting each deck's temperature and humidity (Verdance keeps its own weather)."),
     ],
     "fill": [("Duct House", "duct junction", UTIL, "A duct junction house in the {p} where the big air ducts meet and can be closed off.")]},
    {"id": "P5", "name": "Air Plant Centre", "bounds": [18.0, 19.8647, 0.3441, 2.5], "lanes": "N–R",
     "role": "Air Plant control centre, labs, training, clinic and homes for shift crews",
     "intro": "The Air Plant's control centre, labs and training school, with homes and shops for shift crews.",
     "streets": [("Centre Lane", "y", 1.4, 30)],
     "items": [
         B("Air Plant Control Centre", 240, 180, "The control room for the whole Air Plant, with each deck's environmental zones (canon Q152) on screen."),
         B("Atmosphere Labs", 220, 140, "Air engineers test samples from every zone and study leaks and contamination."),
         B("Air Plant Training School", 200, 140, "Trains new plant operators and certifies air engineers."),
         B("Air Plant Clinic", 140, 100, "Clinic for the district's workers, with a breathing lab for gas exposure."),
         B("Air Plant Fire Station", 160, 110, "Fire and rescue for the Air Plant, with breathing sets for every responder."),
         B("Air Plant Police Post", 120, 90, "Police post for the Air Plant."),
         B("Climate Crews' Lodge", 240, 160, "Apartment flats for climate technicians on night shifts.", "apartment flats for shift crews"),
         B("Air Plant Shops", 200, 120, "A grocer, café and everyday shops for the district."),
     ] + U("Air Plant Centre"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for workers on their breaks.")]},
]

GRID = {
    "district": "Grid Control", "file": "grid-control", "doc": "Grid_Control_Precincts.md", "title": "Grid Control", "scale": 1.2,
    "lead": ("Grid Control is the port half of Deck 6's middle, F40 to F51, from the hull to the Keelway. Canon (Sheet S6): power "
             "distribution and the Aegis Lattice generators, 11.6 sq mi (30.0 km²), 15,000 people (grid controllers, shield "
             "technicians, electricians), centre address D6-F45-G. Canon systems: the Spine Bus (three 1 MV DC lines), one 100 kV ring "
             "main per city, a 10 kV substation per zone with 24 hours of batteries, 400 V in the buildings. Deck 6 draws 9.07 GW."),
    "rule": ("Layout rule: the Aegis Lattice generators sit along the hull, where the shield cells are fed; the ring main switchyards "
             "are forward; the Grid Control Centre faces the Core Plaza, beside the Spine Bus control (canon, in the plaza)."),
}
GRID["precincts"] = [
    {"id": "P1", "name": "Aegis Generator Halls", "bounds": [19.8647, 22.75, -5.6059, -3.5], "lanes": "A–F",
     "role": "Aegis Lattice generators (canon) along the port hull",
     "intro": "The Aegis Lattice generators (canon), along the port hull, that feed the ship's hexagonal shield cells.",
     "streets": [("Lattice Road", "y", -4.5, 40)],
     "items": [
         B("Aegis Generator Hall 1", 500, 260, "Canon: one of the Aegis Lattice generator halls. It powers the hexagonal shield cells "
           "(up to 3 TW in battle, bible) on this side of the ship.", status="canon"),
         B("Aegis Generator Hall 2", 500, 260, "Canon: the second Aegis Lattice generator hall, so the shield holds if one hall is lost.", status="canon"),
         B("Lattice Capacitor Hall", 360, 220, "Banks that store energy for the shield, so it can take a hit before the generators catch up."),
         B("Lattice Control Room", 180, 120, "Shield technicians watch every cell of the Lattice; Bastion and the Bridge's Tactical "
           "level (Aegis Lattice control, canon) give the orders."),
     ] + U("Aegis Generator Halls"),
     "fill": [yard_fill("Emitter Yard", "open yard of spare shield emitters waiting to be fitted")]},
    {"id": "P2", "name": "Lattice Works", "bounds": [22.75, 25.5088, -5.6059, -3.5], "lanes": "A–F",
     "role": "Shield emitter workshops, test hall, shield technicians' school",
     "intro": "Workshops and the test hall for the shield emitters, and the school for shield technicians.",
     "streets": [("Lattice Road", "y", -4.5, 40)],
     "items": [
         B("Emitter Workshops", 360, 220, "Shield emitters from the hull are repaired and rebuilt here."),
         B("Lattice Test Hall", 320, 220, "A shielded hall where emitters are run at full power before they go back to the hull."),
         B("Shield Technicians' School", 220, 140, "Trains and certifies shield technicians."),
         B("Lattice Stores", 260, 160, "Spare emitters, capacitors and cable."),
     ],
     "fill": [("Works Shed", "covered workshop", BLD, "A covered workshop in the {p} for smaller emitter jobs.")]},
    {"id": "P3", "name": "Ring Main Switchyards", "bounds": [19.8647, 22.75, -3.5, 0.0], "lanes": "G–M",
     "role": "Deck 6's 100 kV ring main switchyards, transformer halls, cable works",
     "intro": "The switchyards of Deck 6's 100 kV ring main (canon) and the workshops that keep it running.",
     "streets": [("Keelway", "y", -0.025, 50), ("Switchyard Road", "y", -2.0, 40)],
     "items": [
         B("Ring Main Switchyard North", 400, 260, "Switchgear for the forward half of Deck 6's ring main (100 kV, canon)."),
         B("Ring Main Switchyard South", 400, 260, "Switchgear for the aft half of the ring main, so either half can feed the whole loop."),
         B("Transformer Hall", 360, 220, "Spare transformers and the bays where they are tested and swapped."),
         B("Cable Works", 300, 200, "Makes up and repairs the big power cables run through the service layer."),
         B("Electricians' Depot", 240, 160, "Base for the electricians who look after the 64 zone substations (canon) and the deck's wiring."),
         B("Grid Canteen", 140, 100, "Canteen for the switchyard shifts."),
     ] + U("Ring Main Switchyards"),
     "fill": [yard_fill("Switch Yard", "open yard of spare switchgear and cable drums")]},
    {"id": "P4", "name": "Grid Control Centre", "bounds": [22.75, 25.5088, -3.5, 0.0], "lanes": "G–M", "excl": [PLAZA],
     "role": "Grid Control Centre, power planning, grid training, clinic, fire and police, homes for shift crews",
     "intro": "The control centre for the ship's power, facing the Core Plaza, with services and homes for grid crews.",
     "streets": [("Keelway", "y", -0.025, 50), ("Control Road", "y", -2.0, 40)],
     "items": [
         B("Grid Control Centre", 300, 200, "The control room that balances power across all eight decks: the Spine Bus, every ring main "
           "and the backup cores (canon). Power is never cut to essential life support (canon Q129)."),
         B("Power Planning Office", 200, 140, "Plans each deck's power budget (150 GW in peacetime, bible) and battle loads."),
         B("Grid Training School", 220, 140, "Trains grid controllers and electricians."),
         B("Grid Clinic", 140, 100, "Clinic for the district's workers, with a burns room for electrical injuries."),
         B("Grid Fire Station", 160, 110, "Fire and rescue for Grid Control, trained for electrical fires."),
         B("Grid Police Post", 120, 90, "Police post for Grid Control."),
         B("Grid Crews' Lodge", 260, 160, "Apartment flats for grid controllers on shift work.", "apartment flats for shift crews"),
         B("Grid Shops", 200, 120, "A grocer, café and everyday shops for the district."),
     ] + U("Grid Control Centre"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for workers on their breaks.")]},
]

QUARTER = {
    "district": "Engineers' Quarter", "file": "engineers-quarter", "doc": "Engineers_Quarter_Precincts.md", "title": "Engineers' Quarter",
    "scale": 1.0,
    "lead": ("The Engineers' Quarter is the starboard half of Deck 6's middle, F40 to F51, from the Keelway to the hull. Canon (Sheet S6): "
             "housing built among the pipe galleries, 11.6 sq mi (30.0 km²), 60,000 people (engineers' families, shopkeepers, home "
             "helpers), centre address D6-F45-S. The Keelway stop Waterworks (canon, F46) is on the Quarter's Keelway edge."),
    "rule": ("Layout rule: Machina's main homes, schools and family services sit here, next to the plants their families work in. "
             "Quarter Commons is the town centre, beside Waterworks station; homes fill the rest, many built along covered pipe "
             "galleries (canon) with the pipes overhead. There is no sky ceiling on Deck 6 (canon); streets are lit by work light."),
}
QUARTER["precincts"] = [
    {"id": "P1", "name": "Quarter Commons", "bounds": [19.8647, 22.75, 0.0, 2.5], "lanes": "M–R",
     "role": "Town centre: market, schools, clinic, civic hall, sports",
     "intro": "The Quarter's town centre: market hall, schools, the Quarter clinic, the civic hall and the sports ground.",
     "streets": [("Keelway", "y", 0.025, 50), ("Commons Road", "y", 1.3, 40), ("F43 Street", "x", 21.5, 30)],
     "items": [
         B("Quarter Market Hall", 300, 180, "The covered market: grocers, butchers, bakers and food stalls for the Quarter's families."),
         B("Quarter Clinic", 220, 140, "The main clinic for Deck 6's families: family doctors, children's care, dentists; serious cases go "
           "to Halcyon's hospitals (canon)."),
         B("Machina Primary School", 240, 160, "A primary school for the Quarter's children (canon Q134: schooling for every child)."),
         B("Machina Secondary School", 280, 180, "A secondary school with workshops and labs, where many pupils start towards an engineering career."),
         B("Quarter Civic Hall", 200, 140, "A local office of the Governor's Hall: housing, permits and help desks, and a hall for meetings."),
         B("Quarter Fire Station", 160, 110, "Fire and rescue for the Engineers' Quarter."),
         B("Quarter Police Station", 160, 110, "Police station for the Engineers' Quarter."),
         B("Quarter Sports Ground", 300, 200, "Pitches, a track and a sports hall for the Quarter.", kind="park"),
         B("Quarter Library", 160, 110, "A public library with study rooms and a makers' workshop."),
         B("Machina Hospital", 300, 200, "The deck's hospital: emergency department, wards, intensive care, maternity, and a burns, "
           "radiation and trauma unit for injuries from the plants and reactors. Specialist care stays on Halcyon (canon). Proposed, "
           "so Machina meets the city review's 2.4 beds per 1,000 people.", cat="medical"),
         B("Commons Shops", 220, 120, "Shops and cafés along Commons Road, with flats above.", "shops with apartment flats above"),
     ] + U("Quarter Commons"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p}: playground, lawn and benches.")]},
    {"id": "P2", "name": "Station Homes", "bounds": [22.75, 25.5088, 0.0, 2.5], "lanes": "M–R", "excl": [PLAZA],
     "role": "Waterworks Keelway station (canon, F46), homes by the station, nursery",
     "intro": "Homes round the Waterworks Keelway stop (canon, F46), the stop for the Quarter and Grid Control.",
     "streets": [("Keelway", "y", 0.025, 50), ("Station Road", "y", 1.3, 40)],
     "items": [
         STATION("Waterworks Station", [22.8, 23.2, 0.06, 0.19], "Keelway stop Waterworks, F46 (canon) · two platforms",
                 "The Keelway stop named Waterworks (canon, F46). It sits on the edge between the Engineers' Quarter and Grid Control and "
                 "is the station for both."),
         B("Station Towers", 200, 160, "Apartment towers by the station for engineers who travel to the plants each day.",
           "apartment flats by the station"),
         B("Station Primary School", 220, 140, "A primary school for the homes round Waterworks station."),
         B("Quarter Nursery", 160, 110, "A day nursery for children under five, so parents on shift work have care close to home."),
         B("Station Square", 200, 140, "The square outside Waterworks station, with cafés and seats.", kind="plaza"),
     ],
     "fill": [HOMES[1], HOMES[3], HOMES[0]]},
    {"id": "P3", "name": "Gallery Homes", "bounds": [19.8647, 22.75, 2.5, 5.6059], "lanes": "R–Y",
     "role": "Homes along covered pipe galleries (canon), parks, school",
     "intro": "Homes built along covered pipe galleries (canon): rows of flats with the water, air and power lines running overhead.",
     "streets": [("Gallery Road", "y", 3.8, 40), ("F43 Street", "x", 21.5, 30)],
     "items": [
         B("Gallery Primary School", 220, 140, "A second primary school, for the homes near the hull."),
         B("Gallery Secondary School", 260, 160, "A third secondary school, for the homes along the pipe galleries, so every Quarter child has a place (city review)."),
         B("Gallery Clinic", 120, 90, "A neighbourhood clinic and pharmacy."),
         B("Gallery Shops", 180, 110, "Corner shops, a café and a laundrette."),
     ],
     "fill": HOMES},
    {"id": "P4", "name": "Hullside Homes", "bounds": [22.75, 25.5088, 2.5, 5.6059], "lanes": "R–Y", "excl": [PLAZA],
     "role": "Homes along the starboard hull, park, school",
     "intro": "Homes along the starboard hull and the Core Plaza rim, with the Quarter Park.",
     "streets": [("Gallery Road", "y", 3.8, 40)],
     "items": [
         B("Quarter Park", 360, 220, "The Quarter's biggest park, with a lake fed from the Waterworks, under bright work lights.", kind="park"),
         B("Hullside Primary School", 220, 140, "A primary school for the homes near the hull."),
         B("Hullside Secondary School", 260, 160, "A second secondary school, so every Quarter child has a place (city review)."),
         B("Hullside Shops", 180, 110, "Corner shops and a café."),
     ],
     "fill": HOMES},
]

REACTOR = {
    "district": "Reactor Halls", "file": "reactor-halls", "doc": "Reactor_Halls_Precincts.md", "title": "Reactor Halls", "scale": 1.0,
    "lead": ("The Reactor Halls are the stern of Deck 6 (Machina) on the port side, F51 to the stern wall, from the hull to 1.28 mi (2.06 km) "
             "starboard of the Keelway. Canon (Sheet S6 and the bible): the Void Reactor (everyday power, about 150 GW), the Fusion "
             "Reactor's six Sovereign-class cores (15 TW for battle and backup; any four can run the ship) and the Dark Matter Drive "
             "(feeds the five main engines; all three are interchangeable for power), 19.3 sq mi (50.0 km²), 15,000 people (reactor "
             "engineers, safety officers, certified operators), centre address D6-F63-D, Keelway stop Reactor Halls at F65, cross-line "
             "stop North Lock at F52. Landmark (canon): the Hex, a six-sided control hall at the centre of the Reactor Halls where all six "
             "cores can be seen at once. At the start of the story the reactors run at 1% (canon)."),
    "rule": ("Layout rule: the Hex sits at the centre of the district with the six fusion core halls round it in a ring, so each core "
             "faces the Hex. The Void Reactor is along the port hull, the Dark Matter Drive at the stern end next to the main engines. "
             "Everyone enters the reactor zone through one of the two locks: North Lock (cross-line, canon) and the Reactor Station "
             "(Keelway, canon). Core and hall sizes are assumptions until Jordan sets them."),
}
HX, HY = 29.5, -1.9            # the Hex: centre of the Reactor Halls (proposed)
CORE_R, CORE_RING = 0.21, 0.75  # core hall radius and ring radius (assumptions)


def _cores():
    out = []
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        cx, cy = HX + CORE_RING * math.cos(a), HY + CORE_RING * math.sin(a)
        r = [round(cx - CORE_R, 4), round(cx + CORE_R, 4), round(cy - CORE_R, 4), round(cy + CORE_R, 4)]
        out.append(B("Fusion Core %d" % (k + 1), 0, 0,
                     "Canon: one of the Fusion Reactor's six Sovereign-class cores (15 TW in all for battle and backup; any four can run the "
                     "whole ship). A round containment hall round a glowing blue core sphere, its control window facing the Hex. "
                     "Hall size an assumption.", "Canon core; round hall 1,378 ft (420 m) across (assumption)", status="canon", rect=r,
                     cat="utilities", outline_fixed=DISC(cx, cy, CORE_R - 0.002), shape_name="round"))
    return out


REACTOR["precincts"] = [
    {"id": "P1", "name": "North Lock", "bounds": [25.5088, 28.0, -5.6059, -2.5], "lanes": "A–H", "excl": [PLAZA],
     "role": "Cross-line stop North Lock (canon, F52), the reactor zone's port entrance: checks, decontamination, safety",
     "intro": "The reactor zone's port-side way in, at the cross-line stop North Lock (canon, F52).",
     "streets": [("Cross-line", "x", 26.0, 40), ("Lock Road", "y", -3.6, 40)],
     "items": [
         STATION("North Lock Station", [26.05, 26.45, -4.75, -4.45], "Cross-line stop North Lock, F52 (canon)",
                 "The cross-line stop North Lock (canon, F52), the port-side way into the reactor zone."),
         B("North Lock Gate", 260, 180, "Every worker entering the reactor zone passes here: badge and clearance checks, dosimeters "
           "issued, and the decontamination lock on the way out."),
         B("Reactor Safety Office", 200, 140, "Safety officers who run the layered monitoring, containment and shutdown procedures (canon Q149)."),
         B("Operators' Certification Hall", 260, 160, "Trains and certifies reactor operators; only certified operators work the cores (canon workers)."),
         B("North Lock Fire Station", 160, 110, "Fire and rescue for the reactor zone, trained for radiation and coolant emergencies."),
         B("North Lock Clinic", 140, 100, "Clinic with a radiation unit for the reactor zone."),
         B("Reactor Police Post", 120, 90, "Reactor security: guards the locks and the Void Ore stores."),
     ] + U("North Lock"),
     "fill": [yard_fill("Lock Yard", "open yard for crew carts and drone carriers waiting at the lock")]},
    {"id": "P2", "name": "The Hex", "bounds": [28.0, 31.0, -3.5, -0.3], "lanes": "F–M",
     "role": "The Hex (canon landmark) and the six fusion core halls round it (canon)",
     "intro": "The Hex (canon landmark), a six-sided control hall with the six fusion cores in a ring round it, all in sight at once.",
     "streets": [],
     "items": [
         B("The Hex", 0, 0, "Canon landmark: the six-sided control hall at the centre of the Reactor Halls where all six cores can be seen "
           "at once. Reactor engineers run the whole Fusion Reactor from here; Tessera coordinates (canon Q148).",
           "Canon landmark; six-sided hall 1,181 ft (360 m) across (size an assumption)", status="canon",
           rect=[round(HX - 0.18, 4), round(HX + 0.18, 4), round(HY - 0.156, 4), round(HY + 0.156, 4)], cat="utilities",
           outline_fixed=HEX(HX, HY, 0.178), shape_name="hexagon"),
     ] + _cores(),
     "fill": []},
    {"id": "P3", "name": "Void Reactor", "bounds": [28.0, 31.0, -5.6059, -3.5], "lanes": "A–E",
     "role": "The Void Reactor (canon), Void Ore fuel, time travel and inter-dimensional travel (canon D15)",
     "intro": "The Void Reactor (canon), which runs on refined Void Ore and carries the ship's everyday power.",
     "streets": [("Void Road", "y", -4.4, 40)],
     "items": [
         B("Void Reactor Hall", 700, 400, "Canon: the Void Reactor. It runs on refined Void Ore (a spoonful powers a deck for a year) "
           "and carries everyday life for the whole ship, about 150 GW. Hall size proposed.", status="canon", cat="utilities"),
         B("Void Ore Fuel Vault", 200, 140, "The guarded vault for the refined Void Ore that fuels the reactor, delivered from Ferrum.",
           cat="utilities"),
         B("Void Reactor Control Room", 180, 120, "Operators running the Void Reactor."),
         B("Fuel Handling Hall", 240, 160, "Where Void Ore fuel is loaded into the reactor by remote handlers.", cat="utilities"),
         B("Temporal Engine Hall", 400, 260, "The ship's time travel system. " + "%sIt sits beside the Void Reactor, which feeds it. How it "
           "works is not designed yet; hall name, size and place are proposed." % J, "time travel (canon, errata D15)", cat="utilities"),
         B("Dimensional Gate Hall", 400, 260, "The ship's inter-dimensional travel system, the way between dimensions. "
           "%sHow it works is not designed yet; hall name, size and place are proposed." % J, "inter-dimensional travel (canon, errata D15)",
           cat="utilities"),
     ] + U("Void Reactor"),
     "fill": [yard_fill("Blast Berm", "armoured berm between the reactor halls")]},
    {"id": "P4", "name": "Drive Halls", "bounds": [31.0, 33.1971, -5.6059, -1.0], "lanes": "A–K",
     "role": "The Dark Matter Drive (canon), engine feeds, teleporting and terraforming (canon D15)",
     "intro": "The Dark Matter Drive (canon) at the stern end, next to the five main engines it drives.",
     "streets": [("Drive Road", "y", -3.2, 40)],
     "items": [
         B("Dark Matter Drive Hall", 600, 400, "Canon: the Dark Matter Propulsion Drive. It drives the five main engines at the stern "
           "and can feed the ship's grid (canon: the three systems are interchangeable). Hall size proposed.", status="canon", cat="utilities"),
         B("Drive Control Room", 180, 120, "Engineers running the drive and talking to the Bridge's helm."),
         B("Engine Feed Hall", 300, 200, "Where the drive's output is split to the five main engines (3 large, 2 small, canon).", cat="utilities"),
         B("Drive Workshops", 260, 160, "Repairs for drive parts that can be brought out of the hall."),
         B("Teleport Core Hall", 360, 240, "The heart of the ship's teleporting: the core that powers and keeps in step the teleport pads "
           "across the ship. %sHow it works is not designed yet; hall name, size and place are proposed." % J,
           "teleporting (canon, errata D15)", cat="utilities"),
         B("Terraforming Engine Hall", 400, 260, "The ship's planet terraforming system, used to make a planet fit to live on. "
           "%sHow it works is not designed yet; hall name, size and place are proposed." % J, "planet terraforming (canon, errata D15)",
           cat="utilities"),
     ] + U("Drive Halls"),
     "fill": [yard_fill("Blast Berm", "armoured berm between the drive halls")]},
    {"id": "P5", "name": "Reactor Station", "bounds": [31.0, 33.1971, -1.0, 2.0618], "lanes": "L–Q",
     "role": "Keelway stop Reactor Halls (canon, F65), the stern lock, coolant plant",
     "intro": "The Keelway's end of the line, Reactor Halls (canon, F65), and the reactor zone's stern lock.",
     "streets": [("Keelway", "y", 0.0, 60)],
     "items": [
         STATION("Reactor Halls Station", [32.25, 32.75, 0.05, 0.18], "Keelway stop Reactor Halls, F65 (canon) · end of the line",
                 "The Keelway's last stop, Reactor Halls (canon, F65), the stern way into the reactor zone."),
         B("Stern Lock Gate", 240, 160, "The stern way into the reactor zone: badge and clearance checks, dosimeters, decontamination."),
         B("Core Coolant Plant", 360, 220, "Pumps and heat exchangers that carry the cores' heat to the Twin Vent Pods' radiators (canon) "
           "and, in battle, to the keel water tanks.", cat="utilities"),
         B("Reactor Emergency Post", 160, 110, "Fire and rescue post at the stern end of the reactor zone."),
     ] + U("Reactor Station")},
    {"id": "P6", "name": "Reactor Services", "bounds": [25.5088, 28.0, -2.5, 2.0618], "lanes": "H–Q", "excl": [PLAZA],
     "role": "Workshops, stores, labs and lodges for the reactor crews, beside the Core Plaza",
     "intro": "The reactor crews' workshops, stores and labs, between the Core Plaza and the Hex.",
     "streets": [("Keelway", "y", 0.0, 60), ("Cross-line", "x", 26.0, 40)],
     "items": [
         B("Reactor Workshops", 300, 200, "Machine shops for reactor parts that can be worked on outside the halls."),
         B("Reactor Stores", 260, 160, "Spare parts for the cores, the Void Reactor and the Drive."),
         B("Reactor Physics Lab", 220, 140, "Engineers who study the cores' behaviour; what Void Ore is remains unknown (canon Q154)."),
         B("Reactor Crews' Lodge", 260, 160, "Apartment flats for operators who work the long shifts.", "apartment flats for shift crews"),
         B("Reactor Canteen", 180, 120, "Canteen for the reactor crews."),
     ] + U("Reactor Services"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for crews on their breaks.")]},
    {"id": "P7", "name": "Operators' Row", "bounds": [28.0, 31.0, -0.3, 2.0618], "lanes": "M–Q",
     "role": "Homes, shops and a clinic for the reactor zone's operators",
     "intro": "A street of homes, shops and a clinic for the operators who work the cores, between the Hex and the Keelway.",
     "streets": [("Keelway", "y", 0.0, 60)],
     "items": [
         B("Operators' Row Shops", 200, 120, "A grocer, café and everyday shops."),
         B("Operators' Row Clinic", 120, 90, "A neighbourhood clinic and pharmacy."),
     ],
     "fill": [HOMES[1], HOMES[3], HOMES[2]]},
]

DRIFT = {
    "district": "Drift Root", "file": "drift-root", "doc": "Drift_Root_Precincts.md", "title": "Drift Root", "scale": 1.0,
    "lead": ("The Drift Root is the stern of Deck 6 (Machina) on the starboard side, F51 to the stern wall, from 1.28 mi (2.06 km) "
             "starboard of the Keelway to the hull. Canon (Sheet S6 and the bible): the base of the Drift Engine (stern core, rooted in "
             "Deck 6), 9.7 sq mi (25.0 km²), 5,000 people (drift engineers, navigators, safety officers), centre address D6-F63-V, "
             "cross-line stop South Lock at F52. The Drift Engine folds a channel ahead of the hull; a jump takes about 30 minutes to spool."),
    "rule": ("Layout rule: the Drift Engine's root hall sits at the stern end; the navigators' plotting rooms are midway; South Lock, the "
             "way in, is at the bow end on the cross-line. Sizes are assumptions until Jordan sets them."),
}
DRIFT["precincts"] = [
    {"id": "P1", "name": "South Lock", "bounds": [25.5088, 28.5, 2.0618, 5.6059], "lanes": "Q–Y", "excl": [PLAZA],
     "role": "Cross-line stop South Lock (canon, F52), entry checks, services and homes for drift crews",
     "intro": "The Drift Root's way in, at the cross-line stop South Lock (canon, F52).",
     "streets": [("Cross-line", "x", 26.0, 40), ("Lock Road", "y", 3.8, 40)],
     "items": [
         STATION("South Lock Station", [26.05, 26.45, 4.45, 4.75], "Cross-line stop South Lock, F52 (canon)",
                 "The cross-line stop South Lock (canon, F52), the way into the Drift Root."),
         B("South Lock Gate", 240, 160, "Badge and clearance checks for everyone entering the Drift Root (canon Q156: high-level authorisation)."),
         B("Drift Safety Office", 180, 120, "Safety officers who set the safety clearances for every jump (canon Q155)."),
         B("South Lock Fire Station", 160, 110, "Fire and rescue for the Drift Root."),
         B("South Lock Clinic", 140, 100, "Clinic for the drift crews."),
         B("Drift Crews' Lodge", 240, 160, "Apartment flats for drift engineers and navigators on watch.", "apartment flats for shift crews"),
         B("Lock Shops", 180, 110, "A grocer, café and everyday shops."),
     ] + U("South Lock"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for crews on their breaks.")]},
    {"id": "P2", "name": "Drift Navigation", "bounds": [28.5, 30.5, 2.0618, 5.6059], "lanes": "Q–Y",
     "role": "Drift plotting, channel survey, navigation archives",
     "intro": "Where drift navigators plot each jump with the Bridge's Navigation level (canon) and keep the new star charts.",
     "streets": [("Plotting Road", "y", 3.8, 40)],
     "items": [
         B("Drift Plotting Hall", 300, 200, "Navigators plot each jump's channel within charted constraints (canon Q155), with the Bridge's "
           "Navigation level (Drift Engine plotting, canon)."),
         B("Channel Survey Office", 200, 140, "Measures the channel ahead before and during a jump."),
         B("Navigation Archive", 180, 120, "Maps, logs and mission data made after the ship left the Void (canon Q157)."),
         B("Drift Training School", 200, 140, "Trains and certifies drift engineers and navigators."),
     ] + U("Drift Navigation"),
     "fill": [("Pocket Park", "small park", PARK, "A small park in the {p} for crews on their breaks.")]},
    {"id": "P3", "name": "Drift Engine Root", "bounds": [30.5, 33.1971, 2.0618, 5.6059], "lanes": "Q–Y",
     "role": "The base of the Drift Engine (canon), its field coils and control",
     "intro": "The base of the Drift Engine (canon), the stern core rooted in Deck 6.",
     "streets": [("Root Road", "y", 3.0, 40)],
     "items": [
         B("Drift Engine Root Hall", 700, 400, "Canon: the base of the Drift Engine, the stern core rooted in Deck 6 that folds a channel "
           "ahead of the hull. A jump takes about 30 minutes to spool. Hall size proposed.", status="canon", cat="utilities"),
         B("Drift Control Room", 200, 140, "Drift engineers spool and run each jump from here, on the Bridge's order."),
         B("Field Coil Hall", 300, 200, "The coils that shape the drift channel, with their spares.", cat="utilities"),
         B("Drift Engine Workshops", 240, 160, "Repairs for Drift Engine parts."),
     ] + U("Drift Engine Root"),
     "fill": [yard_fill("Blast Berm", "armoured berm round the root hall")]},
]


def _q(sx, sy):
    return S.quarter_disc(PLAZA[0], PLAZA[1], PLAZA[2] - 0.0003, sx, sy)


CORE = {
    "district": "Core Plaza", "file": "core-plaza", "doc": "Core_Plaza_Precincts.md", "title": "Core Plaza", "scale": 1.0,
    "lead": ("The Core Plaza is Deck 6's central plaza, a circle 2.22 mi (3.57 km) across centred on F52 on the centreline, around the "
             "Spine Atrium shaft. Canon (Sheet S6): 3.9 sq mi (10.0 km²), the Governor's Hall, the engineers' guild and Spine Bus control, "
             "10,000 people (engineers, grid controllers, clerks), centre address D6-F52-M; the deck core runs under Tessera's hall "
             "(canon), and the drone depot with its repair bay is beside the plaza (canon). The Keelway and the cross-line both stop at "
             "Atrium Central. The Spine Atrium itself is left alone (Jordan)."),
    "rule": ("Layout rule: the Keelway and the cross-line cut the plaza ring into four quarters, as on Deck 5. The shaft is an opening and "
             "is not part of any precinct, so the four precincts add up to 3.09 sq mi (8.0 km²)."),
}
CORE["precincts"] = [
    {"id": "P1", "name": "Governor's Quarter", "poly": _q(-1, -1), "lanes": "I–M", "excl": [SHAFT],
     "role": "Governor's Hall (canon), City Council, Deck Chief Engineer, records",
     "intro": "The seat of Machina's government: the Governor's Hall (canon), where Tessera acts for the Governor until one is hired.",
     "streets": [("Keelway", "y", -0.025, 50), ("Cross-line", "x", 25.9875, 25)],
     "items": [
         B("Governor's Hall", 300, 200, "Canon: the seat of Machina's government. Tessera, the city assistant, acts for the Governor until "
           "a real Governor is hired (errata A8, A9). The deck core that can run the city alone sits beneath it (canon). Footprint proposed.",
           status="canon"),
         B("Machina City Council Chamber", 200, 140, "Where Machina's five elected councillors (errata G1) meet in public to set the city's budget and laws."),
         B("Deck Chief Engineer's Office", 160, 120, "The office of the Deck Chief Engineer (canon post): the player Deck Chief who works beside Tessera."),
         B("Hall of Records", 180, 120, "Clerks: permits, citizenship and housing desks for Deck 6."),
         B("Governor's Guard Post", 140, 100, "The plaza guards."),
         B("Governor's Garden", 260, 180, "A formal garden on the plaza rim.", kind="park"),
     ]},
    {"id": "P2", "name": "Station Quarter", "poly": _q(-1, 1), "lanes": "M–Q", "excl": [SHAFT],
     "role": "Atrium Central station (canon), interchange, transit crews",
     "intro": "Atrium Central (canon), where the Keelway meets the cross-line.",
     "streets": [("Keelway", "y", 0.025, 50), ("Cross-line", "x", 25.9875, 25)],
     "items": [
         STATION("Atrium Central Station", [24.75, 25.15, 0.08, 0.24], "Canon stop for the Keelway and the cross-line",
                 "Atrium Central (canon), the stop where the Keelway meets the cross-line, beside the Spine Atrium."),
         B("Interchange Walk", 300, 100, "A covered walk between the Keelway and cross-line platforms.", kind="transport"),
         B("Station Plaza", 240, 180, "The square outside Atrium Central.", kind="plaza"),
         B("Transit Crews' Hall", 200, 120, "The base for Deck 6's transit crews."),
         B("Help Desk Pavilion", 120, 90, "Maps, lost property and help for visitors to Machina."),
     ]},
    {"id": "P3", "name": "Guild Quarter", "poly": _q(1, -1), "lanes": "I–M", "excl": [SHAFT],
     "role": "The engineers' guild (canon), Machina Drone Depot (canon), certification",
     "intro": "Home of the engineers' guild (canon), and the drone depot with its repair bay (canon) on the plaza rim.",
     "streets": [("Keelway", "y", -0.025, 50), ("Cross-line", "x", 26.0125, 25)],
     "items": [
         B("Engineers' Guild", 320, 200, "Canon: the guildhall of Machina's engineers, where engineers are admitted, graded and certified. "
           "Footprint proposed.", status="canon"),
         B("Machina Drone Depot", 300, 260, "Canon (Sheet S6): the drone depot beside the plaza with its repair bay. Home base for Deck 6's "
           "drones (builders, cleaners, medical responders, fire and rescue, systems technicians, hull crawlers).", status="canon"),
         B("Certification Hall", 200, 140, "Machina certifies the mechanical readiness of the ship's systems and weapons (canon Q109, Q161)."),
         B("Guild Archive", 180, 120, "Every engineer's record and every certificate the guild has issued."),
     ]},
    {"id": "P4", "name": "Spine Bus Quarter", "poly": _q(1, 1), "lanes": "M–Q", "excl": [SHAFT],
     "role": "Spine Bus control (canon), ring main feed, clinic, gardens",
     "intro": "Spine Bus control (canon): where Deck 6's ring main is fed from the Spine Bus at the Atrium.",
     "streets": [("Keelway", "y", 0.025, 50), ("Cross-line", "x", 26.0125, 25)],
     "items": [
         B("Spine Bus Control", 300, 200, "Canon: controls the Spine Bus, the three superconducting 1 MV DC lines (one in the keel, two in the "
           "Spine Atrium wall) that carry the ship's power; any one can carry the peacetime load. Footprint proposed.", status="canon"),
         B("Ring Main Feed Hall", 220, 140, "Where Deck 6's 100 kV ring main is fed from the Spine Bus at the Atrium (canon).", cat="utilities"),
         B("Plaza Clinic", 120, 90, "First aid and a walk-in clinic for the plaza."),
         B("Atrium Rim Gardens", 400, 200, "Gardens on the rim of the Spine Atrium.", kind="park"),
         B("Rim Cafés", 240, 100, "Cafés facing the gardens."),
     ] + U("Core Plaza")},
]

# ---------------------------------------------------------------------------------- block fillers
# Blocks left empty after the named buildings get fillers in this rotation (parks about one in six).
CREW = ("Crew Flats", "apartment flats for shift crews and their families", BLD,
        "Apartment flats in the {p} for plant crews and their families, so night-shift workers live a short walk from their work.")
CORNER = ("Corner Shops", "a grocer, café and everyday shops with flats above", BLD,
          "A row of everyday shops in the {p}, a grocer, café and pharmacy counter, with flats above.")
PARKF = ("Pocket Park", "small park", PARK, "A small park in the {p}: lawn, benches and a playground under the work lights.")
SHED = ("Works Shed", "covered workshop", BLD, "A covered workshop in the {p} for smaller jobs that don't need a full hall.")
STORE = ("Parts Store", "covered store", BLD, "A covered store in the {p} for parts and tools in daily use.")
OFFICE = ("Engineers' Offices", "offices for engineers and planners", BLD,
          "Offices in the {p} for the engineers and planners who design changes and keep the records for the plants around them.")
TRAIN = ("Training Annex", "classrooms and practice rigs", BLD,
         "Classrooms and practice rigs in the {p} where apprentices learn the plant around them.")
HOMEMIX = [HOMES[1], HOMES[0], HOMES[2], CORNER, HOMES[4], HOMES[3]]
RIM = [("Rim Garden", "garden on the plaza ring", PARK, "A garden on the Core Plaza ring in the {p}, with seats under the work lights."),
       ("Plaza Pavilion", "kiosks and seating", BLD, "A pavilion in the {p} with kiosks, a café counter and seating.")]
FILLS = {
    ("Core Plaza", "P1"): RIM, ("Core Plaza", "P2"): RIM, ("Core Plaza", "P3"): RIM, ("Core Plaza", "P4"): RIM,
    ("Systems Yards", "P1"): [yard_fill("Gate Yard", "parking for crew pods and drone carriers"), CORNER, OFFICE, PARKF, CREW],
    ("Reactor Halls", "P5"): [yard_fill("Blast Berm", "armoured berm between the stern lock and the plant"), STORE, SHED, OFFICE],
    ("Systems Yards", "P2"): [yard_fill("Plate Yard", "open yard where plates are moved by heavy-lift drones between the halls"), SHED, STORE, OFFICE],
    ("Systems Yards", "P3"): [yard_fill("Depot Yard", "open yard for crew vehicles and drone carriers"), SHED, OFFICE, STORE],
    ("Systems Yards", "P4"): [yard_fill("Stores Yard", "open stacking yard for crated spares"), STORE, SHED],
    ("Waterworks", "P1"): [yard_fill("Tank Yard", "open yard of spare settling tanks and pipe stock"),
                           ("Pump House", "pump house", UTIL, "A pump house in the {p} that lifts water between the treatment stages."), SHED, OFFICE],
    ("Waterworks", "P2"): [("Pump House", "pump house", UTIL, "A pump house in the {p} that moves water between the halls."),
                           yard_fill("Membrane Yard", "open yard where membrane racks are cleaned and swapped"), SHED, TRAIN],
    ("Waterworks", "P3"): [("Plant Annex", "more process tanks", BLD, "A smaller plant hall in the {p} with extra process tanks."),
                           ("Pump House", "pump house", UTIL, "A pump house in the {p} that sends clean water on to the reservoirs."), OFFICE, STORE],
    ("Waterworks", "P4"): [("Valve House", "valve house", UTIL, "A valve house in the {p} where the main pipes can be shut off zone by zone."), STORE, SHED],
    ("Waterworks", "P5"): [CREW, PARKF, CORNER, OFFICE],
    ("Air Plant", "P1"): [yard_fill("Filter Yard", "open yard where spent filter banks are stacked for cleaning"),
                          ("Duct House", "duct junction", UTIL, "A duct junction house in the {p} where the big air ducts meet and can be closed off."), SHED, OFFICE],
    ("Air Plant", "P2"): [yard_fill("Gas Yard", "open yard of spare gas tanks inside blast walls"),
                          ("Gas Store", "covered gas store", UTIL, "A covered store in the {p} for bottled gases, inside blast walls."), SHED, TRAIN],
    ("Air Plant", "P3"): [("Duct House", "duct junction", UTIL, "A duct junction house in the {p} where the big air ducts meet and can be closed off."),
                          ("Fan House", "spare fans", UTIL, "A fan house in the {p} with booster fans for the big ducts."), OFFICE, SHED],
    ("Air Plant", "P4"): [("Fan House", "spare fans", UTIL, "A fan house in the {p} with booster fans for the big ducts."), STORE, SHED],
    ("Air Plant", "P5"): [CREW, CORNER, OFFICE, PARKF],
    ("Grid Control", "P1"): [yard_fill("Emitter Yard", "open yard of spare shield emitters waiting to be fitted"),
                             ("Battery Hall", "battery banks", UTIL, "Battery banks in the {p} that keep the shield generators' controls alive if the ring main drops."), SHED],
    ("Grid Control", "P2"): [SHED, STORE, OFFICE],
    ("Grid Control", "P3"): [yard_fill("Switch Yard", "open yard of spare switchgear and cable drums"),
                             ("Battery Hall", "battery banks", UTIL, "Battery banks in the {p} that hold 24 hours of power for the zone substations (canon)."), SHED, OFFICE],
    ("Grid Control", "P4"): [CREW, PARKF, CORNER, OFFICE],
    ("Engineers' Quarter", "P1"): [CORNER, HOMES[1], HOMES[0], PARKF],
    ("Engineers' Quarter", "P2"): HOMEMIX,
    ("Engineers' Quarter", "P3"): HOMEMIX,
    ("Engineers' Quarter", "P4"): HOMEMIX,
    ("Reactor Halls", "P1"): [yard_fill("Lock Yard", "open yard for crew carts and drone carriers waiting at the lock"), TRAIN, OFFICE, STORE],
    ("Reactor Halls", "P3"): [yard_fill("Blast Berm", "armoured berm between the reactor halls"), STORE],
    ("Reactor Halls", "P4"): [yard_fill("Blast Berm", "armoured berm between the drive halls"), SHED, STORE],
    ("Reactor Halls", "P6"): [CREW, SHED, CORNER, OFFICE, PARKF, STORE],
    ("Reactor Halls", "P7"): [HOMES[1], OFFICE, HOMES[2], SHED, PARKF, CORNER],
    ("Drift Root", "P1"): [CREW, PARKF, CORNER, OFFICE, SHED],
    ("Drift Root", "P2"): [OFFICE, TRAIN, PARKF, STORE],
    ("Drift Root", "P3"): [yard_fill("Blast Berm", "armoured berm round the root hall"), SHED, STORE],
}

DISTRICTS = [CORE, SYSTEMS, WATER, AIR, GRID, QUARTER, REACTOR, DRIFT]
for _D in DISTRICTS:
    for _P in _D["precincts"]:
        if (_D["district"], _P["id"]) in FILLS:
            _P["fill"] = FILLS[(_D["district"], _P["id"])]
        _P.setdefault("fill", [])
        if _P.get("bounds"):
            dpoly = next(z["polygon_km"] for z in D6["districts"] if z["name"] == _D["district"])
            _P["poly"] = [tuple(p) for p in G.clip([tuple(p) for p in dpoly], G.rect_poly(_P["bounds"]))]


PLANT_CAT = {"Systems Yards": "industry", "Waterworks": "utilities", "Air Plant": "utilities", "Grid Control": "utilities",
             "Reactor Halls": "utilities", "Drift Root": "utilities"}


def build(D):
    pset = {"schema": "invicta-atlas/precincts@1", "deck": DECK, "district": D["district"], "status": "proposed", "version": "v1",
            "updated": TODAY, "doc": "Game/Docs/" + D["doc"],
            "note": "Laid out 29 Nov 2026 (Jordan: \"Lets build deck 6\") following the Deck 5 pattern. Proposed, awaiting Jordan.",
            "precincts": []}
    rows = []
    for P in D["precincts"]:
        fills = [f[:3] for f in P["fill"]]
        fill_purpose = {f[0]: f[3] for f in P["fill"] if len(f) > 3}
        Q = dict(P)
        Q["fill"] = fills
        Q["items"] = [dict(it) for it in P["items"]]
        if not any(it["name"].endswith("Service Shaft") for it in Q["items"]):
            Q["items"].append(U(P["name"])[1])   # every precinct gets a way down to the service layer (systems audit)
        spec = {it["name"]: it for it in Q["items"]}
        shape, area, streets, bld = S.lay_out(D, Q)
        for b in bld:
            it = spec.get(b["name"])
            if it:
                b["purpose"] = it["purpose"]
                if it.get("status"):
                    b["status"] = it["status"]
                if it.get("cat"):
                    b["category"] = it["cat"]
                if it.get("outline_fixed"):
                    b["outline_km"] = [it["outline_fixed"]]
                    b.pop("holes_km", None)
                    b["shape"] = it["shape_name"]
            if not (it or {}).get("cat") and b["category"] == "offices" and re.search(r"\bhalls?\b|plant\b|annex|switchyard|separator", b["name"], re.I) \
                    and not re.search(r"control|office|civic|guild|records|school|certif|council|governor|crew|lodge|market", b["name"], re.I):
                b["category"] = PLANT_CAT.get(D["district"], b["category"])   # a plant or works hall, not an office
            if not it:
                fam = PU.family(b["name"])
                b["purpose"] = fill_purpose.get(fam, "").format(p=P["name"]) or b.get("notes", "")
        bx = G.bbox(shape)
        f0, f1 = S.frames_for(bx[0], bx[1])
        L, W = bx[1] - bx[0], bx[3] - bx[2]
        p = {"id": P["id"], "name": P["name"], "frames": "%s–%s" % (f0, f1), "lanes": P["lanes"],
             "bounds_km": [round(v, 4) for v in (P.get("bounds") or bx)],
             "polygon_km": [[round(a, 4), round(b, 4)] for a, b in P["poly"]],
             "status": "proposed", "area_km2_stated": round(area, 2), "role": P["role"],
             "intro": "%s. %s" % (S.km_text(L, W), P["intro"]), "build_order": int(P["id"][1:])}
        if P.get("excl"):
            p["exclude_circles_km"] = [list(c) for c in P["excl"]]
            p["exclude_note"] = ("Spine Atrium shaft (canon) is an opening, not part of the precinct" if P["excl"][0] == SHAFT
                                 else "Core Plaza (canon) is not part of the precinct")
        p["buildings"] = bld
        p["streets"] = streets
        pset["precincts"].append(p)
        rows.append((P, p, L, W, area))
    return pset, rows


def doc_for(D, pset, rows):
    total = sum(r[4] for r in rows)
    out = ["# %s — Precinct Plans (⏳ proposed, 29 Nov 2026, awaiting Jordan)" % D["title"], ""]
    out.append("Laid out 29 Nov 2026 (Jordan: \"Lets build deck 6\") following the Deck 5 pattern. %s Everything here is a proposal "
               "unless marked canon. Plans are true top views: **bow right, port up**." % D["lead"])
    out.append("")
    out.append(D["rule"])
    out.append("")
    out.append("Common sizes (proposed, as on Deck 5): main roads 131 ft (40 m), streets 98 ft (30 m), the Keelway corridor 197 ft (60 m). "
               "Every building is kept 98 ft (30 m) clear of the streets, so no block edge ever cuts a building. Buildings follow their "
               "blocks and take a shape that suits their use. Deck 6 has no sky ceiling (canon): its 1,247 ft (380 m) of height is lit by "
               "work light. No stairs between decks (canon): deck-to-deck travel is by the Spine Atrium's lifts and pads.")
    out.append("")
    out.append("## Layout")
    out.append("")
    out.append("| # | Precinct | Frames | Lanes | Size | Area | What is there |")
    out.append("|---|---|---|---|---|---|---|")
    for P, p, L, W, a in rows:
        out.append("| %s | %s | %s | %s | %s | %s | %s |" % (p["id"], p["name"], p["frames"], p["lanes"], S.km_text(L, W), S.area_text(a), p["role"]))
    out.append("")
    out.append("Total %s." % S.area_text(total))
    out.append("")
    for P, p, L, W, a in rows:
        fa, fb = p["frames"].split("–")
        la, lb = p["lanes"].split("–")
        out.append("## %s · %s — %s to %s, lanes %s–%s" % (p["id"], p["name"], fa, fb, la, lb))
        out.append("")
        out.append("%s, %s. %s Status: proposed." % (S.km_text(L, W), S.area_text(a), P["intro"]))
        out.append("")
        names = []
        for s in p["streets"]:
            if s["name"] not in names:
                names.append(s["name"])
        if names:
            out.append("Streets: " + "; ".join("%s, %s ft (%d m)" % (n, S.ftn(next(s["width_m"] for s in p["streets"] if s["name"] == n)),
                                                                      next(s["width_m"] for s in p["streets"] if s["name"] == n)) for n in names) + ".")
            out.append("")
        out.append("| Item | Size | Notes |")
        out.append("|---|---|---|")
        for b in p["buildings"]:
            note = b["notes"]
            if b["status"] == "canon" and not note.lower().startswith("canon"):
                note = "**Canon** · " + note
            if b.get("shape") and b["shape"] != "follows its block":
                note += " · shape: %s" % b["shape"]
            out.append("| %s | %s | %s |" % (b["name"], b["size_text"], note))
        out.append("")
    return "\n".join(out)


def write_reference(results):
    L = ["", "## 9. Deck 6 Machina precincts (⏳ proposed, 29 Nov 2026, awaiting Jordan)", "",
         "Jordan asked (29 Nov 2026): \"Lets build deck 6\". Every Deck 6 district now has a precinct plan in the Deck 5 pattern, inside the "
         "locked canon district outlines (Rev C). All proposed. Canon kept: the Keelway stops Systems Yards (F16, errata C10), Waterworks "
         "(F46), Atrium Central (F52) and Reactor Halls (F65); the cross-line stops North Lock and South Lock (F52); the Governor's Hall, "
         "engineers' guild and Spine Bus control in the Core Plaza; the drone depot beside the plaza; the Hex at the centre of the Reactor "
         "Halls with the six fusion cores round it; the Void Reactor; the Dark Matter Drive; the base of the Drift Engine; the Aegis "
         "Lattice generators. Sizes of the Hex, the cores and the big halls are assumptions. Homes are mostly in the Engineers' Quarter "
         "(housing among the pipe galleries, canon), with lodges for shift crews in each district. Made by "
         "`Invicta/tools/seed_deck6_districts.py`.", ""]
    for D, pset in results:
        nb = sum(len(p["buildings"]) for p in pset["precincts"])
        tot = sum(p["area_km2_stated"] for p in pset["precincts"])
        L.append("**%s** (%d precincts, %d items, %s). Details: `%s`." % (D["district"], len(pset["precincts"]), nb, S.area_text(tot), D["doc"]))
        L += ["", "| # | Precinct | Frames | Lanes | Area | What is there |", "|---|---|---|---|---|---|"]
        for p in pset["precincts"]:
            L.append("| %s | %s | %s | %s | %s | %s |" % (p["id"], p["name"], p["frames"], p["lanes"], S.area_text(p["area_km2_stated"]), p["role"]))
        L.append("")
    txt = "\n".join(L) + "\n"
    head = "\n## 9. Deck 6 Machina precincts"
    for base in ("Game/Docs", "Docs/2_Design_Docs"):
        path = os.path.join(ROOT, *base.split("/"), "Invicta_Ship_Reference.md")
        s = open(path, encoding="utf-8").read()
        if head in s:
            a = s.index(head)
            nxt = s.find("\n## ", a + 5)
            rest = s[nxt:] if nxt >= 0 else ""
            s = s[:a].rstrip("\n") + "\n" + txt + rest
        else:
            s = s.rstrip("\n") + "\n" + txt
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)


def main():
    only = sys.argv[1:]
    results = []
    os.makedirs(os.path.join(APP, "data", "decks", "D6"), exist_ok=True)
    for D in DISTRICTS:
        if only and D["file"] not in only:
            continue
        pset, rows = build(D)
        path = os.path.join(APP, "data", "decks", "D6", D["file"] + ".json")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                PU.keep_purposes(json.load(f), pset)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(pset, f, ensure_ascii=False, separators=(", ", ": "))
            f.write("\n")
        doc = PU.put_section(doc_for(D, pset, rows), PU.doc_section(pset)).rstrip("\n")
        for base in ("Game/Docs", "Docs/2_Design_Docs"):
            with open(os.path.join(ROOT, *base.split("/"), D["doc"]), "w", encoding="utf-8", newline="\n") as f:
                f.write(doc + "\n")
        nb = sum(len(p["buildings"]) for p in pset["precincts"])
        print("%-20s %d precincts, %d buildings, %.2f km²" % (D["district"], len(rows), nb, sum(r[4] for r in rows)))
        results.append((D, pset))
    if not only:
        write_reference(results)


if __name__ == "__main__":
    main()
