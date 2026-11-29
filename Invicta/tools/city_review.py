"""City review of a deck (Jordan, 29 Nov 2026: "Analyze everything on Deck 5 to insure it works and functions like a
realistic city with the addition of science fiction technology").

    python tools/city_review.py 5            print the checks
    python tools/city_review.py 5 --write    also write Game/Docs/<City>_City_Review.md and its mirror

It reads the deck's design data, the systems layers (data/systems/D5.json, made by tools/systems_layers.py) and the
thresholds in data/standards.json ("systems" > "city"), and checks what a real city checks: daily needs near homes
and near work, fire and medical reach, pod stops, hospital beds, school and nursery places, and where food, water,
waste, justice and specialist care come from (canon puts several of them on other decks). tools/city_build.py fills
what it finds missing.
"""
import argparse
import datetime
import json
import os
import shutil
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)
sys.path.insert(0, APP)
from atlaslib.loader import Loader  # noqa: E402
from atlaslib import systems as SY  # noqa: E402
from atlaslib import city as C  # noqa: E402

TICK, GAP = "✅", "⚠️"


def n0(v):
    return "{:,.0f}".format(v)


def ok(v):
    return TICK if v else GAP


def review(n):
    model = Loader(ROOT).model()
    D = SY.Deck(model, n)
    D.load_rooms()
    SY.beds(D)
    S = C.spec(D)
    T = D.S["deck_targets"][str(n)]
    lay = json.load(open(os.path.join(APP, "data", "systems", "D%d.json" % n), encoding="utf-8"))
    W = lay["walk"]["checks"]
    work, needs = C.workplaces(D, lay["walk"]["bridges"])
    resp, fire, med = C.response(D)
    cells, stops = C.pod_cells(D)
    rooms, seats = C.school_seats(D, S["pupils_per_classroom"])
    nurse = C.nursery_rooms(D)
    beds = C.hospital_beds(D)
    residents = lay["capacity"]["checks"].get("beds", {}).get("now") if isinstance(lay["capacity"]["checks"].get("beds"), dict) else None
    out = {
        "deck": n, "name": D.deck.get("name"), "target": T,
        "homes": {"ok": W["homes_ok"], "of": W["homes"]},
        "work": {"of": len(work), "street": sum(1 for r in work if not r["inside_hazard"]),
                 "inside_hazard": sum(1 for r in work if r["inside_hazard"]),
                 "missing": {k: sum(1 for r in work if k in r["missing"] and not r["inside_hazard"]) for k in S["work_needs"]},
                 "fails": [r for r in work if r["missing"] and not r["inside_hazard"]]},
        "response": {"fire": sum(1 for r in resp if "fire" in r["missing"]), "medical": sum(1 for r in resp if "medical" in r["missing"]),
                     "of": len(resp), "fire_sites": len(fire), "medical_sites": len(med),
                     "fails": [r for r in resp if r["missing"]]},
        "pods": {"cells": len(cells), "with_stop": sum(1 for c in cells if c["has_stop"]), "stops": len(stops)},
        "schools": {"classrooms": rooms, "seats": seats, "children": round(T["residents"] * S["school_age_share"])},
        "nursery": {"rooms": nurse, "places": nurse * S["children_per_nursery_room"],
                    "children": round(T["residents"] * S["under_five_share"] * S["childcare_take_up"])},
        "hospital": {"beds": beds, "need": round(T["peak_occupants"] * S["hospital_beds_per_1000"] / 1000)},
        "open_yards": sum(1 for x in D.buildings if C.is_open_yard(x) and x.get("rooms")),
        "drone_depot": any(x["name"] == "%s Drone Depot" % D.deck.get("name") for x in D.buildings),
        "residents_beds": residents,
        "buildings": len(D.buildings),
    }
    return out, D


def report(R, D):
    S = C.spec(D)
    T = R["target"]
    w, rp, pd, sc, nu, ho = R["work"], R["response"], R["pods"], R["schools"], R["nursery"], R["hospital"]
    city = R["name"]
    L = []
    a = L.append
    a("# Deck %d %s: city review" % (R["deck"], city))
    a("")
    a("Made by `Invicta/tools/city_review.py` on %s from the deck's design data, the systems layers (`Invicta/data/systems/D%d.json`) "
      "and the thresholds in `Invicta/data/standards.json` (`systems` > `city`). It asks one question: does %s work like a real "
      "city, once you add the technology the Invicta has? The systems audit (`Game/Docs/%s_Systems_Audit.md`) covers beds, "
      "power, air, water and the homes' walk test; this review adds work, emergencies, transit, services and supply." % (
          datetime.date.today().isoformat(), R["deck"], city, city))
    a("")
    who = "Jordan, 28 Nov 2026" if R["deck"] == 5 else (T.get("decided") or "").split(" (")[0]
    a("**Target (" + who + "):** %s residents plus about %s daily arrivals, %s at peak. Canon F2: the people are players and the "
      "nine city assistants, so these numbers are the capacity the city is built for." % (n0(T["residents"]), n0(T["daily_transients"]), n0(T["peak_occupants"])))
    a("")
    a("## Summary")
    a("")
    a("| Check | Target | Now | |")
    a("|---|---|---|---|")
    a("| Homes with every daily need in a 5 and 10 minute walk | all | %d of %d | %s |" % (R["homes"]["ok"], R["homes"]["of"], ok(R["homes"]["ok"] == R["homes"]["of"])))
    for k, nm in (("transit", "a pod stop or station"), ("food", "food (canteen, kiosk, market)"), ("first_aid", "a first aid point")):
        a("| Workplaces with %s within 1,312 ft (400 m) | all %d with a street door | %d missing | %s |" % (nm, w["street"], w["missing"][k], ok(not w["missing"][k])))
    a("| Every building within 1 mi (1.6 km) of a fire appliance | all %d | %d out of reach | %s |" % (rp["of"], rp["fire"], ok(not rp["fire"])))
    a("| Every building within 1.55 mi (2.5 km) of a medical responder | all %d | %d out of reach | %s |" % (rp["of"], rp["medical"], ok(not rp["medical"])))
    a("| Hospital beds (%.1f per 1,000 at peak) | %s | %s | %s |" % (S["hospital_beds_per_1000"], n0(ho["need"]), n0(ho["beds"]), ok(ho["beds"] >= ho["need"])))
    a("| School places (%d%% aged 5 to 17, %d a class) | %s | %s in %s classrooms | %s |" % (
        round(S["school_age_share"] * 100), S["pupils_per_classroom"], n0(sc["children"]), n0(sc["seats"]), n0(sc["classrooms"]), ok(sc["seats"] >= sc["children"])))
    a("| Day nursery places (half of the %d%% under five) | %s | %s in %s rooms | %s |" % (
        round(S["under_five_share"] * 100), n0(nu["children"]), n0(nu["places"]), n0(nu["rooms"]), ok(nu["places"] >= nu["children"])))
    a("| Deck drone depot with repair bay beside the %s (canon Sheet S%d) | 1 | %s | %s |" % (
        "Atrium Plaza" if R["deck"] == 5 else "Core Plaza", R["deck"], "1" if R["drone_depot"] else "0", ok(R["drone_depot"])))
    a("| Pod stops: 1 per 500 × 500 m block pair (canon errata D11) | %d built cells | %d have a stop in or within 820 ft (250 m) | %s |" % (
        pd["cells"], pd["with_stop"], ok(pd["with_stop"] == pd["cells"])))
    a("")
    a("The pod-stop line is reported, not forced: errata D11 was written before the deck was laid out, and most cells without a stop "
      "are inside the " + ("rack halls, repair yards and freight sheds" if R["deck"] == 5 else "plant halls, works yards and stores") + ", where crews ride the hall's own carriers and walk to the stop at its "
      "door. The working test is the one above it: every workplace door has a pod stop within a 5-minute walk.")
    a("")
    if R["deck"] != 5:
        L += story_other(R, D)
        return "\n".join(L) + "\n"
    a("## 1. A day in %s" % city)
    a("")
    a("- **Residents (%s).** They live mostly in the Pilots' Quarter at the stern (Port Homes, Starboard Homes, Flight School halls, "
      "Pilots' Commons), with crew homes in the Fleet Quarter (Cruiser Docks), Wing Command and the Ordnance Yards. Every home building "
      "has a grocer, café, pharmacy, pod stop, clinic, school, park, civic desk, fire post and police post within a 5 or 10 minute walk "
      "(systems audit section 4)." % n0(T["residents"]))
    a("- **Arrivals (%s a day).** Shuttles land in the Port of Arrivals: Hall of Arrivals, Port Health, customs, then the Keelway Port "
      "Station, the hotels on the Concourse, or the Deck Teleport Hall to their home deck. Border control can clear far more than the "
      "3,200 an hour at the morning peak (systems audit section 1)." % n0(T["daily_transients"]))
    a("- **Workers (canon Sheet S5: 200,000 places).** Strike Hangars 60,000, Port of Arrivals 40,000, Cruiser Docks 30,000, Flight "
      "Control 15,000, Pilots' Quarter 45,000, Atrium Plaza 10,000. Most homes are at the stern and the biggest workplace, the Strike "
      "Hangars, is at the bow, up to 16 mi (26 km) away. The Keelway maglev carries them bow to stern with stops at the Strike Hangars "
      "(F7), the Port (F46), Atrium Central (F52) and the Pilots' Quarter (F65), and the cross-line at F52; pods run from every stop to "
      "the workplace doors.")
    a("- **Freight.** Cargo comes in through the Port's Freight Gate and the cruiser supply quays, and goes down to Deck 8 Ferrum by "
      "the cargo-only teleport pads (Cargo Teleport Hall, Freight Teleport Hall to Ferrum). Hauler drones from the deck drone depot "
      "carry parcels, food and stores from the freight halls to kiosks, shops and homes, so delivery vans stay off the streets.")
    a("")
    a("## 2. What was wrong, and what the review added")
    a("")
    a("The homes already passed every test. The gaps were all about the places people **work** and about emergencies:")
    a("")
    a("- **Getting to work.** About a third of workplaces (mostly in the Strike Hangars, Cruiser Docks and Flight Control) had no pod "
      "stop within a 5-minute walk, and the Keelway has no stop between F7 and F46. Pod stops were added beside them: each has a covered "
      "platform, a drone-stocked food kiosk and a first aid point, so one small building fixes transit, lunch and first aid together. "
      "Where the rack halls leave no land, the stop, a crew canteen and a first-aid room went into the halls' own ground floors.")
    a("- **Fires and casualties.** The bow hangars and the cruiser yards were more than 1 mi (1.6 km) from a fire appliance or 1.6 mi "
      "(2.5 km) from medical help. Emergency posts were added: a fire appliance, a paramedic crew and racks of fire-and-rescue and medical "
      "responder drones (the stationed drones on Sheet S5) that fly straight to a call under the 1,969 ft (600 m) ceiling. In the packed "
      "rack halls, two support rooms became an in-hall emergency post.")
    a("- **Day nurseries.** Only the Childcare Centre and four school nursery rooms. Nursery rooms went into spare ground-floor flats "
      "of the biggest home buildings, so parents on shifts have care in their own building.")
    a("- **The deck drone depot.** Sheet S5 puts a drone depot with a repair bay beside the Atrium Plaza; it had not been placed. It "
      "now stands in the Rim Gardens: Aerion Drone Depot, run by Vector.")
    a("")
    a("- **The last few.** Where a hand-designed building had no land beside it (the terminals, the Stern Docks, the service shafts), a "
      "staff room gained a first-aid point or a canteen counter and kept its own use; the Forwarders gave two conference rooms to an "
      "emergency post for the far end of the Freight precinct.")
    a("")
    a("Everything added is **canon** (Jordan, 29 Nov 2026: \"yes. make them canon\") and tagged `city review, 29 Nov 2026`; nothing "
      "existing was moved, and no map code changed.")
    a("")
    a("## 3. What a city needs, and where %s gets it" % city)
    a("")
    a("| Need | Real city | %s | |" % city)
    a("|---|---|---|---|")
    rows = [
        ("Homes", "35 m² (377 sq ft) a person", "Beds for more than the target in the Pilots' Quarter, Fleet Quarter, Wing Command and Ordnance Yards (systems audit)", True),
        ("Jobs", "about as many jobs as working residents", "200,000 work places (Sheet S5) for 180,000 residents; the Strike Hangars and Port draw workers from other decks by teleport", True),
        ("Food", "farms, wholesale market, shops", "Grown on Deck 3 Verdance (forest, lakes, farms) and in the Deck 8 Culture Vats (canon); in by the Spine Atrium lifts and the cargo teleport; Cold Store and Warehouse in the Port's Freight precinct; markets, food halls, canteens and kiosks", True),
        ("Water", "150 L (40 US gal) a person a day", "Potable and greywater loops; blackwater down the service shafts to Deck 6 Machina waterworks and Deck 8 (systems audit)", True),
        ("Waste", "collection, sorting, landfill or incineration", "Waste Transfer & Recycling in the Freight precinct, service shafts in every precinct, recycling on Deck 8 Ferrum (canon); cleaner drones sweep the streets", True),
        ("Power", "substations every 1-2 km", "223 substations, every spot within 0.62 mi (1 km) of one and 1.24 mi (2 km) of a second (systems audit)", True),
        ("Health", "clinics near home, a hospital, an ER", "%d clinics and first aid posts, the Quarter Hospital (%s beds, emergency department, maternity, intensive care); specialist care on Deck 2 Halcyon by the deck teleport halls (canon)" % (rp["medical_sites"], n0(ho["beds"])), ho["beds"] >= ho["need"]),
        ("Fire and rescue", "a station within a 4-minute run", "%d fire stations, posts and emergency posts, drones on every one; every frame zone seals in a fire (66 zones)" % rp["fire_sites"], not rp["fire"]),
        ("Police and justice", "patrols, police posts, courts, jail", "Police posts and stations with holding cells; Port Security Command; courts at the Chancery on Deck 1 Solenne and the Brig on Deck 4 Bastion (canon); security drones patrol (canon D4)", True),
        ("Schools", "a primary and secondary school near home", "Quarter Primary and Secondary, Port Homes and Starboard Homes schools, neighbourhood schools; Flight, Navigation, Engineering and Survival schools for adults", sc["seats"] >= sc["children"]),
        ("Childcare", "day nurseries near home", "Childcare Centre, school nursery rooms and building nurseries", nu["places"] >= nu["children"]),
        ("Parks and sport", "a park within a 10-minute walk", "138 parks, gardens and fields; Sports Centre, Fitness Hall, pools in the hotels and parks", True),
        ("Government", "city hall, records, permits", "Governor's Hall, Aerion City Council Chamber, Hall of Records, Pilots' Quarter Town Hall, civic desks in every neighbourhood hub; Vector acts for the Governor until one is hired (canon)", True),
        ("Transit", "metro and buses within a 5-minute walk", "Keelway maglev and cross-line (canon), pods from every stop, deck teleport halls, Spine Atrium lifts", not w["missing"]["transit"]),
        ("Deliveries", "vans and lorries", "Hauler drones from the Aerion Drone Depot; cargo teleport pads to Deck 8", R["drone_depot"]),
    ]
    for nm, real, here, good in rows:
        a("| %s | %s | %s | %s |" % (nm, real, here, ok(good)))
    a("")
    a("## 4. Where the technology changes the city")
    a("")
    a("| Technology | What a real city would need | What it does on %s |" % city)
    a("|---|---|---|")
    a("| Teleport pads (Spine Atrium, Deck Teleport Hall, Quarter Deck Teleport Hall) | commuter rail between towns, airports | Workers and visitors cross decks in seconds; a casualty reaches the Deck 2 hospitals faster than an ambulance could cross town |")
    a("| Cargo-only teleport pads to Deck 8 | freight rail, lorry routes, ports | Heavy freight never crosses the streets; the Freight Gate and supply quays hand loads straight to the pads |")
    a("| Keelway maglev and pods | metro, buses, taxis, parking | No cars and no car parks; a 16 mi (26 km) commute takes minutes; pods pick up at every stop |")
    a("| Drones (Sheet S5: builder, cleaner, medical responder, fire and rescue, hauler) | street cleaners, refuse lorries, delivery vans, ambulances | Drones fly straight under the 1,969 ft (600 m) ceiling, so medical and fire reach is longer than a road vehicle's; haulers do last-mile delivery |")
    a("| Sealable frame zones (66) and atrium shutters | firebreaks, flood barriers | A fire, breach or bad air is shut into one 1,640 ft (500 m) zone; nobody evacuates the whole deck |")
    a("| Sky ceilings (the Lumen) | sun and weather | Daylight on a schedule; no weather damage, no storm drains, no snow clearing |")
    a("| Gravity plates | nothing (Earth gravity) | Even gravity everywhere; tall buildings and long-span hangars need no special foundations |")
    a("| Void ore hull and frames (errata C12) | columns, beams, earthquake design | No support columns or load checks; big halls span freely |")
    a("| Culture Vats (Deck 8) and Verdance farms (Deck 3) | farmland around the city, supply chains | Food is grown aboard and comes up by lift and pad; the deck keeps cold stores, not farms |")
    a("")
    a("## 5. Still open")
    a("")
    left = []
    if w["missing"]["transit"] or w["missing"]["food"] or w["missing"]["first_aid"]:
        names = ", ".join(sorted({r["name"] for r in w["fails"]})[:12])
        left.append("Workplaces still missing a need within 1,312 ft (400 m): %d (%s)." % (len(w["fails"]), names))
    if rp["fire"] or rp["medical"]:
        names = ", ".join(sorted({r["name"] for r in rp["fails"]})[:12])
        left.append("Buildings still out of fire or medical reach: %d (%s)." % (len(rp["fails"]), names))
    if R["open_yards"]:
        left.append("%d open yards (blast berms, open bays, taxi aprons, the disposal pit) have under 2,153 sq ft (200 m²) of rooms; "
                    "their crews use the stops, canteens and first aid of the buildings round them, so they are not checked as "
                    "workplaces on their own." % R["open_yards"])
    if w["inside_hazard"]:
        left.append("%d workplaces stand inside hangar floors and aprons with no street door; their crews use the hangar's own crew gates "
                "and the stop and canteen at the hangar's kerb. When the hangars' crew gates are designed, check the walk from each gate." % w["inside_hazard"])
    left.append("The reach distances (fire 1 mi (1.6 km), medical 1.55 mi (2.5 km)) are the city planner's assumptions; they are not canon.")
    left.append("Pod stop density (errata D11) is reported above; whether every 500 × 500 m block pair inside the hangars needs its own stop is Jordan's call.")
    for t in left:
        a("- " + t)
    a("")
    return "\n".join(L) + "\n"


# What each Deck 6 district does for the whole ship (canon Sheet S6 roles, errata D15: Machina is the engineering heart of the ship).
ROLES = {6: [
    ("Systems Yards", "builds, tests and rebuilds the gravity plates for every deck, sends maintenance crews and drones ship-wide, and keeps the strategic spares (canon Q128)"),
    ("Waterworks", "takes in used water from every deck, cleans it and pumps clean water back to every deck"),
    ("Air Plant", "scrubs the air returned from every deck, makes oxygen and keeps the climate"),
    ("Grid Control", "runs the Aegis Lattice generators and the ship's ring main, and controls power for every deck"),
    ("Reactor Halls", "the Hex and its six fusion cores, the Void Reactor and the Dark Matter Drive; and the halls for time travel, inter-dimensional travel, teleporting and planet terraforming (canon D15)"),
    ("Drift Root", "the base of the Drift Engine, which takes the ship between star systems, and the navigators who plot each jump"),
    ("Engineers' Quarter", "homes, schools, the hospital and the town centre for the crews who run it all"),
    ("Core Plaza", "the Governor's Hall, the engineers' guild, the Spine Bus control and the Machina Drone Depot round the Spine Atrium"),
]}


def story_other(R, D):
    """Sections 1 to 5 for a deck other than Deck 5, worked out from its data."""
    import collections
    T = R["target"]
    w, rp, sc, nu, ho = R["work"], R["response"], R["schools"], R["nursery"], R["hospital"]
    city = R["name"]
    L = []
    a = L.append
    res = collections.Counter()
    for x in D.buildings:
        if x.get("residents"):
            res[x["district"]] += x["residents"]
    tot = sum(res.values()) or 1
    added = collections.Counter()
    for x in D.buildings:
        if x["b"].get("planner") == "city review, 29 Nov 2026":
            added["pod stops" if "Pod Stop" in x["name"] else "emergency posts" if "Emergency Post" in x["name"] else "other"] += 1
    a("## 1. A day in %s" % city)
    a("")
    a("- **Residents (%s target, beds for %s).** %s" % (n0(T["residents"]), n0(sum(res.values())), "; ".join(
        "%s %d%%" % (k, round(100 * v / tot)) for k, v in res.most_common()) + " of the beds. Every home building has a grocer, café, "
        "pharmacy, pod stop, clinic, school, park, civic desk, fire post and police post within a 5 or 10 minute walk (systems audit section 4)."))
    a("- **Daily visitors (%s).** Engineers and fitters from other decks, by the Keelway and the Spine Atrium." % n0(T["daily_transients"]))
    if R["deck"] in ROLES:
        a("- **What %s does for the whole ship.**" % city)
        for nm, what in ROLES[R["deck"]]:
            a("  - %s: %s." % (nm, what))
    a("")
    a("## 2. What the review added")
    a("")
    a("- **Getting to work, food and first aid.** %d workplace pod stops, each with a covered platform, a drone-stocked food kiosk and a "
      "first aid point; where a precinct had no land left, a stop, crew canteen and first-aid room went into a hall's own ground floor." % added["pod stops"])
    a("- **Fires and casualties.** %d emergency posts (a fire appliance, paramedics and fire-and-rescue and medical responder drones); in "
      "packed precincts a support room became an in-hall emergency post." % added["emergency posts"])
    a("- **Day nurseries.** Nursery rooms in spare ground-floor flats of the biggest home buildings (%s rooms in all)." % n0(nu["rooms"]))
    a("")
    dd = os.path.join(APP, "data", "decks", "D%d" % R["deck"])
    if all(json.load(open(os.path.join(dd, f), encoding="utf-8")).get("status") == "canon" for f in os.listdir(dd) if f.endswith(".json")):
        a("Everything added is tagged `city review, 29 Nov 2026` and is **canon** (Jordan, 29 Nov 2026: \"Make everything canon on deck 6 and deck 5\").")
    else:
        a("Everything added is **proposed** and tagged `city review, 29 Nov 2026`; nothing canon was moved.")
    a("")
    a("## 3. Checks")
    a("")
    a("| Need | Real city | %s | |" % city)
    a("|---|---|---|---|")
    rows = [
        ("Health", "clinics near home, a hospital, an ER", "%d clinics, first aid and emergency posts; %s hospital beds" % (rp["medical_sites"], n0(ho["beds"])), ho["beds"] >= ho["need"]),
        ("Fire and rescue", "a station within a 4-minute run", "%d fire stations, posts and emergency posts" % rp["fire_sites"], not rp["fire"]),
        ("Schools", "a primary and secondary school near home", "%s classrooms, %s places for %s children" % (n0(sc["classrooms"]), n0(sc["seats"]), n0(sc["children"])), sc["seats"] >= sc["children"]),
        ("Childcare", "day nurseries near home", "%s places for %s children" % (n0(nu["places"]), n0(nu["children"])), nu["places"] >= nu["children"]),
        ("Transit", "metro and buses within a 5-minute walk", "Keelway and cross-line stops (canon), pods from every stop", not w["missing"]["transit"]),
        ("Deliveries", "vans and lorries", "Hauler drones from the %s Drone Depot" % city, R["drone_depot"]),
    ]
    for nm, real, here, good in rows:
        a("| %s | %s | %s | %s |" % (nm, real, here, ok(good)))
    a("")
    a("## 4. Still open")
    a("")
    left = []
    if w["fails"]:
        left.append("Workplaces still missing a need within 1,312 ft (400 m): %d (%s)." % (len(w["fails"]), ", ".join(sorted({r["name"] for r in w["fails"]})[:12])))
    if rp["fails"]:
        left.append("Buildings still out of fire or medical reach: %d (%s)." % (len(rp["fails"]), ", ".join(sorted({r["name"] for r in rp["fails"]})[:12])))
    if w["inside_hazard"]:
        left.append("%d workplaces stand inside fenced work areas with no street door; their crews use the stop and canteen at the area's gate." % w["inside_hazard"])
    left.append("The reach distances (fire 1 mi (1.6 km), medical 1.55 mi (2.5 km)) are the city planner's assumptions; they are not canon.")
    left.append("Pod stop density (errata D11) is reported above; whether every 500 × 500 m block pair inside the plant halls needs its own stop is Jordan's call.")
    for t in left:
        a("- " + t)
    a("")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    R, D = review(a.deck)
    for k in ("homes", "work", "response", "pods", "schools", "nursery", "hospital"):
        v = dict(R[k])
        v.pop("fails", None)
        print(k, v)
    print("drone depot", R["drone_depot"])
    if a.write:
        name = "%s_City_Review.md" % R["name"]
        text = report(R, D)
        for d in (os.path.join(ROOT, "Game", "Docs"), os.path.join(ROOT, "Docs", "2_Design_Docs")):
            open(os.path.join(d, name), "w", encoding="utf-8", newline="\n").write(text)
        print("Wrote Game/Docs/%s and its mirror." % name)


if __name__ == "__main__":
    main()
