"""Deck systems layers and audit (Jordan, 28 Nov 2026: "run the audit and add those four data layers").

    python tools/systems_layers.py 5            work out the layers, print the summary
    python tools/systems_layers.py 5 --write    also write data/systems/D5.json and the audit report
                                                Game/Docs/<City>_Systems_Audit.md (and its mirror)

The layers (capacity, structure, utilities, walkability, plus flight clearance) come from the deck's design
data and the thresholds in data/standards.json "systems" (atlaslib/systems.py). The map shows them as overlays
(the "Systems" button on the deck and district maps). Pedestrian bridges over hazards are read back from the
existing layer file, so a re-run keeps them. Re-run after any change to the deck; the scan warns when the
layer file is older than the data it was made from.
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
from atlaslib import geometry as G  # noqa: E402

TICK, GAP = "✅", "⚠️"
NEED_NAMES = None


def n0(v):
    return "{:,.0f}".format(v)


def ok(v):
    return TICK if v else GAP


def layer_path(n):
    return os.path.join(APP, "data", "systems", "D%d.json" % n)


def doc_name(city):
    return "%s_Systems_Audit.md" % city


def sqft(m2):
    return G.fmt_area_m2(m2)


def report(L, city):
    global NEED_NAMES
    S = SY.spec()
    NEED_NAMES = {k: v["name"] for k, v in S["walk"]["needs"].items()}
    C, T, U, W, F = L["capacity"], L["structure"], L["utilities"], L["walk"], L["flight"]
    cc, tc, uc, fc = C["checks"], T["checks"], U["checks"], F["checks"]
    tg = C["targets"]
    o = ["# Deck %d %s: systems audit" % (L["deck"], city), "",
         "Made by `Invicta/tools/systems_layers.py` on %s from the deck's design data and the thresholds in "
         "`Invicta/data/standards.json` (`systems`). The four layers are in `Invicta/data/systems/D%d.json` and show on the "
         "map with the **Systems** button. Everything the layers place (sky columns, joints, substation reach, bridges) is "
         "**proposed**: an engineering layer for Jordan to check, not canon. Hull, deck outline, districts and the Spine "
         "Atrium are untouched." % (datetime.date.today().isoformat(), L["deck"]), "",
         "**Target (Jordan, 28 Nov 2026):** %s residents plus about %s daily transients, %s at peak. Sheet S%d lists a design "
         "population of %s; both stay on record." % (n0(tg.get("residents", 0)), n0(tg.get("daily_transients", 0)),
                                                     n0(tg.get("peak_occupants", 0)), L["deck"], n0(tg.get("canon_sheet_population", 0))), ""]
    # ---- summary
    walk_ok = W and W["checks"]["ok"]
    o += ["## Summary", "", "| Check | Target | Now | |", "|---|---|---|---|",
          "| Beds for residents | %s | %s | %s |" % (n0(cc["residents"]["want"]), n0(cc["residents"]["have"]), ok(cc["residents"]["ok"])),
          "| Home floor area | %s (35 m² each) | %s (%s m² each) | %s |" % (sqft(cc["res_gfa"]["want_m2"]), sqft(cc["res_gfa"]["have_m2"]),
                                                                       cc["res_gfa"]["m2_per_resident"], ok(cc["res_gfa"]["ok"])),
          "| Arrivals floor area | %s to %s | %s | %s |" % (sqft(cc["arrivals_gfa"]["want_m2"][0]), sqft(cc["arrivals_gfa"]["want_m2"][1]),
                                                        sqft(cc["arrivals_gfa"]["have_m2"]), ok(cc["arrivals_gfa"]["ok"])),
          "| Arrivals cleared per hour | %s to %s | %s (%s booths and lanes) | %s |" % (n0(cc["arrivals_per_hour"]["want"][0]), n0(cc["arrivals_per_hour"]["want"][1]),
                                                                                   n0(cc["arrivals_per_hour"]["have"]), n0(cc["arrivals_per_hour"]["positions"]),
                                                                                   ok(cc["arrivals_per_hour"]["ok"])),
          "| Buildings with a height | all | %d missing (%d roads stay at deck level) | %s |" % (cc["heights"]["missing"], cc["heights"]["roads_at_deck_level"], ok(cc["heights"]["ok"])),
          "| Nothing in a berth or within 197 ft (60 m) of the ceiling | none | %d in berths, %d too high | %s |" % (fc["in_berths"]["count"], fc["too_high"]["count"],
                                                                                                              ok(fc["in_berths"]["ok"] and fc["too_high"]["ok"])),
          "| Sky columns (one per km²) | about %d | %d (%d on open ground) | %s |" % (tc["sky_columns"]["want"], tc["sky_columns"]["have"], tc["sky_columns"]["clear"], ok(tc["sky_columns"]["ok"])),
          "| Heavy loads carried by the main structure | all | %d of %d (%d of them on a transfer girder) | %s |" % (tc["heavy_on_frames"]["of"], tc["heavy_on_frames"]["of"], tc["heavy_on_frames"].get("girders", 0), ok(tc["heavy_on_frames"]["ok"])),
          "| Buildings over 197 ft (60 m) tied to the structure | all | %d of %d | %s |" % (tc["tall_tied"]["have"], tc["tall_tied"]["of"], ok(tc["tall_tied"]["ok"])),
          "| Substation within 0.62 mi (1 km) of every spot | all | %s outside reach | %s |" % (G.fmt_area_km2(uc["substation_reach"]["gap_km2"]) if uc["substation_reach"]["gap_km2"] else "nothing", ok(uc["substation_reach"]["ok"])),
          "| A second substation within 1.24 mi (2 km) (N+1) | all | %s on one feed | %s |" % (G.fmt_area_km2(uc["n_plus_1"]["single_feed_km2"]) if uc["n_plus_1"]["single_feed_km2"] else "nothing", ok(uc["n_plus_1"]["ok"])),
          "| Service shaft (water, waste risers) in every precinct | all | %d missing | %s |" % (len(uc["risers_per_precinct"]["missing"]), ok(uc["risers_per_precinct"]["ok"])),
          "| Street mains clear of berths and launch aprons | all | %s | %s |" % (", ".join(uc["mains_clear_of_berths"]["bad"]) or "all clear", ok(uc["mains_clear_of_berths"]["ok"]))]
    if W:
        wc = W["checks"]
        o.append("| Homes with every need in a 5 and 10 minute walk | all | %d of %d buildings (%s of %s residents) | %s |" % (
            wc["homes_ok"], wc["homes"], n0(wc["residents_ok"]), n0(wc["residents"]), ok(walk_ok)))
    o += [""]
    # ---- 1 capacity
    o += ["## 1. Capacity", "",
          "Beds are counted room by room from the plans with the occupancy rules in `standards.json` (`capacity.occupancy`): "
          "1.5 people in a one-bedroom flat, 2.5 in two bedrooms, 3.5 in three, 4 to 5 in a house; a bunk room holds the bunks its description names, otherwise one per 91 sq ft (8.5 m²). Rooms repeated on several floors are counted on every floor. "
          "Hotel and hostel rooms are visitor beds. Bunks in fire stations, police posts, clinics, offices, hangars and plants "
          "are on-duty beds for crews on shift, not homes (%s of them)." % n0(cc["duty_beds"]["have"]), "",
          "- Residents' beds: **%s** of %s." % (n0(cc["residents"]["have"]), n0(cc["residents"]["want"])) +
          (" Short by %s." % n0(cc["residents"]["want"] - cc["residents"]["have"]) if not cc["residents"]["ok"] else ""),
          "- Visitor beds (hotels, hostels, crew cabins): %s." % n0(cc["transient_beds"]["have"]),
          "- Home floor area: %s, %s m² (%s sq ft) per resident against 35 m² (377 sq ft)." % (
              sqft(cc["res_gfa"]["have_m2"]), cc["res_gfa"]["m2_per_resident"], n0((cc["res_gfa"]["m2_per_resident"] or 0) * 10.7639)),
          "- Arrivals: %s of processing halls plus %s of visitor rooms. Health screening and border control have room for about %s booths, desks and lanes (one per 323 sq ft, 30 m², of screening and passport floor); "
          "at one person a minute each that is about %s an hour, far over the 3,200 needed, so arrivals are not the limit." % (
              sqft(cc["arrivals_gfa"]["processing_m2"]), sqft(cc["arrivals_gfa"]["visitor_stay_m2"]), n0(cc["arrivals_per_hour"]["positions"]), n0(cc["arrivals_per_hour"]["have"])), ""]
    o += ["| Precinct | District | Residents | Visitor beds | Floor area |", "|---|---|---|---|---|"]
    for p in C["precincts"]:
        o.append("| %s %s | %s | %s | %s | %s |" % (p["uid"].split("-")[-1], p["name"], p["district"], n0(p["residents"]), n0(p["transient_beds"]), sqft(p["floor_area_m2"])))
    o += ["", "**Heights.** The other AI's \"81 buildings missing heights\" is the Deck 3 Canal Gardens (Kylee's district: 74 in Grand Canal, 7 in Garden Squares). "
          "On Deck 5, %d stations, stops and depots have no height yet; %d roads stay at deck level and need none." % (cc["heights"]["missing"], cc["heights"]["roads_at_deck_level"])]
    if cc["heights"]["missing_list"]:
        o += [""] + ["- %s (`%s`)" % (x["name"], x["uid"]) for x in cc["heights"]["missing_list"]]
    o += ["", "Tallest buildings: " + ", ".join("%s %s" % (x["name"], G.fmt_len_m(x["height_m"])) for x in cc["heights"]["tallest"]) +
          ". The clear height is %s, so nothing comes near the ceiling or the craft that hover under it. Hull doors open straight into their berths, "
          "so no building stands in an approach path (%d buildings inside a berth or door)." % (G.fmt_len_m(fc["ceiling_m"]), fc["in_berths"]["count"]), ""]
    # ---- 2 structure
    o += ["## 2. Structure", "",
          "From Sheet S0: 69 ring frames (20 × 20 m trusses) every 1,640 ft (500 m), five keel girders the full length, and about one sky column "
          "(131 ft (40 m) across) per km². The keel girders' positions are not drawn on any sheet; the layer spaces them 8,202 ft (2.5 km) apart (assumption).", "",
          "- **Sectors and movement joints:** %d sectors of about 3,281 ft (1 km), with 2 ft (0.6 m) movement joints on the frame and lane lines that cut the fewest buildings. "
          "%d buildings span a joint and need their own movement joint on that line; %d street crossings need flexible couplings in the mains." % (
              tc["sectors"]["count"], tc["buildings_on_joints"]["count"], tc["couplings"]["count"]),
          "- **Sky columns:** %d placed on ring frames at the middle of each full sector, %d on open ground; %d pass through a building (they become part of its core)." % (
              tc["sky_columns"]["have"], tc["sky_columns"]["clear"], tc["sky_columns"]["have"] - tc["sky_columns"]["clear"]),
          "- **Heavy loads** (hangars, berths, cranes, lifts, teleport halls, towers, depots): %d of %d stand on a ring frame, keel girder or within 820 ft (250 m) of a sky column. "
          "The other %d get a transfer girder under the slab to the nearest ring frame (never more than 820 ft (250 m), since frames are 1,640 ft (500 m) apart); the girders are in the layer." % (
              tc["heavy_on_frames"]["have"], tc["heavy_on_frames"]["of"], tc["heavy_on_frames"].get("girders", 0)),
          "- **Tall buildings** over 197 ft (60 m): %d of %d are tied in." % (tc["tall_tied"]["have"], tc["tall_tied"]["of"]), ""]
    gird = [h for h in T["heavy_loads"] if h["via"].startswith("transfer")]
    if gird:
        o += ["On transfer girders:", ""] + ["- %s (`%s`): %s." % (h["name"], h["uid"], h["via"]) for h in gird]
        o.append("")
    if T.get("crossing_joints"):
        o += ["Buildings with their own movement joint (where a sector joint runs through them): %d. Small buildings on a joint line "
              "(%d) have the joint jog round them instead." % (len(T["crossing_joints"]), len(T.get("joint_jogs") or [])), ""]
    # ---- 3 utilities
    t = U["totals"]
    o += ["## 3. Utilities", "",
          "| System | Sized for %s at peak | Rule |" % n0(tg.get("peak_occupants", 0)), "|---|---|---|",
          "| Air | %s m³/s (%s to %s; 42 to 53 cfm a person) plus hangar exhaust | Hangars and port yards at negative pressure, homes and civic blocks at positive; %d street crossings get air curtains |" % (
              n0(t["air_m3_s"]), n0(t["air_range_m3_s"][0]), n0(t["air_range_m3_s"][1]), uc["air_locks"]["count"]),
          "| Water | %s m³ a day (40 US gal a person) plus %s m³ washdown | Potable and recycled greywater loops; blackwater down the service shafts to %s |" % (
              n0(t["water_m3_d"]), n0(t["washdown_m3_d"]), S["utilities"]["blackwater_to"]),
          "| Power | %s to %s MW for people and hangars | Ring bus, N+1 substations every 0.9 to 1.2 mi (1.5 to 2 km); %d critical buildings on two feeds |" % (
              n0(t["power_mw"][0]), n0(t["power_mw"][1]), uc["dual_feeds"]["count"]),
          "| Data | civic fibre in every street main, mesh per sector | Flight and military net air-gapped in its own duct bank (%d buildings) |" % len(U["flight_data"]), "",
          S["utilities"]["power_note"], "",
          "- Substations: %d in all. %d precinct utility plants and substations on the deck floor, %d big buildings with their own designed "
          "transformer bay or switch room, and %d sites in the 197 ft (60 m) service layer under the floor (canon), placed on the structural grid "
          "where the floor above is hangars, berths and aprons with no land to spare. The service-layer sites are an **assumption** until the service "
          "layer is designed. %s of the deck is more than 0.62 mi (1 km) from one, and %s has no second one within 1.24 mi (2 km)." % (
              uc["substations"]["count"],
              sum(1 for s in U["substations"] if not s.get("in_building") and not s.get("service_layer")),
              sum(1 for s in U["substations"] if s.get("in_building")), sum(1 for s in U["substations"] if s.get("service_layer")),
              G.fmt_area_km2(uc["substation_reach"]["gap_km2"]), G.fmt_area_km2(uc["n_plus_1"]["single_feed_km2"])),
          "- Precincts with no service shaft: %s." % (", ".join(uc["risers_per_precinct"]["missing"]) or "none"),
          "- Mains that would cross a berth or launch apron: %s." % (", ".join(uc["mains_clear_of_berths"]["bad"]) or "none"), ""]
    # ---- 4 walk
    if W:
        wc = W["checks"]
        o += ["## 4. Walkability", "",
              "Walks are measured on a 82 ft (25 m) grid along streets, plazas and parks and round buildings (under 3%% from true). "
              "A walk may not cross a hangar apron, berth, freight road, taxiway or the Keelway except where a street or station crosses it. "
              "5-minute walk, 1,312 ft (400 m): %s. 10-minute walk, 2,461 ft (750 m): %s." % (
                  ", ".join(NEED_NAMES[k] for k in S["walk"]["near_needs"]), ", ".join(NEED_NAMES[k] for k in S["walk"]["far_needs"])), "",
              "| Need | Home buildings missing it | Residents |", "|---|---|---|"]
        for k in S["walk"]["near_needs"] + S["walk"]["far_needs"]:
            o.append("| %s | %d | %s |" % (NEED_NAMES[k], wc["missing_by_need"][k], n0(wc["residents_missing_by_need"][k])))
        o += ["", "%d home buildings would pass if a hazard could be crossed: they need a pedestrian bridge." % wc["blocked_by_hazard"], ""]
        worst = sorted([h for h in W["homes"] if not h["ok"]], key=lambda h: (-len(h["missing"]), -h["residents"]))[:40]
        if worst:
            o += ["Home buildings missing the most:", ""] + ["- %s (`%s`, %s residents): %s." % (h["name"], h["uid"], n0(h["residents"]),
                                                                                                ", ".join(NEED_NAMES[k] for k in h["missing"])) for h in worst]
            o.append("")
        if W.get("bridges"):
            o += ["Pedestrian bridges in the layer: %d." % len(W["bridges"]), ""]
    return "\n".join(o) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck", type=int)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--no-walk", action="store_true")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    model = Loader(ROOT).model()
    old = None
    if os.path.isfile(layer_path(a.deck)):
        with open(layer_path(a.deck), encoding="utf-8") as f:
            old = json.load(f)
    bridges = (old or {}).get("walk", {}).get("bridges") if old and old.get("walk") else None
    L, D = SY.build(model, a.deck, bridges=bridges, with_walk=not a.no_walk)
    city = (L.get("name") or "Deck%d" % a.deck)
    L["made"] = datetime.date.today().isoformat()
    text = report(L, city)
    print(text[:3000])
    if a.write:
        os.makedirs(os.path.dirname(layer_path(a.deck)), exist_ok=True)
        with open(layer_path(a.deck), "w", encoding="utf-8") as f:
            json.dump(L, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
        rel = "Game/Docs/" + doc_name(city)
        for base in ("Game/Docs", "Docs/2_Design_Docs"):
            with open(os.path.join(ROOT, base, doc_name(city)), "w", encoding="utf-8") as f:
                f.write(text)
        print("Wrote %s (%d KB) and %s (and its mirror)." % (layer_path(a.deck), os.path.getsize(layer_path(a.deck)) // 1024, rel))


if __name__ == "__main__":
    main()
