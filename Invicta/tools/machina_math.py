"""Deck 6 Machina: the engineering math, worked out from canon numbers (Jordan, 29 Nov 2026: "I want to apply all realistic
and theoretical mathematic approaches to deck 6").

    python tools/machina_math.py           print the results
    python tools/machina_math.py --write   write data/systems/D6_math.json and Game/Docs/Machina_Engineering_Math.md (and its mirror)

Machina runs power, water, air, the reactors and the grid for the whole ship (errata D15), so every sum here is for the
whole ship unless it says Deck 6. Each input says where it comes from: a canon sheet (S0 general arrangement, S6 Machina,
blueprint Sheet 6 power grid), an errata row, a standard in data/standards.json, or a textbook value (marked "physics" or
"engineering reference"). Anything chosen to make a sum work is marked "assumption". Part A is real engineering; part B
is theoretical physics for the Reactor Halls' systems (time travel, inter-dimensional travel, teleporting, terraforming),
given as reference math only: how those systems work is not designed, and nothing here makes it canon.
"""
import argparse
import datetime
import json
import math
import os

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(APP)

# ------------------------------------------------------------------ physical constants (CODATA 2018)
C = 299_792_458.0          # speed of light, m/s
G = 6.674_30e-11           # gravitational constant, m3 kg-1 s-2
SIGMA = 5.670_374_419e-8   # Stefan-Boltzmann, W m-2 K-4
K_B = 1.380_649e-23        # Boltzmann, J/K
HBAR_C = 3.161_526_773e-26  # reduced Planck constant x c, J m
G0 = 9.806_65              # standard gravity, m/s2 (the plates hold 1 g, canon)
DAY = 86_400.0
YEAR = 365.25 * DAY

# ------------------------------------------------------------------ canon inputs
DECKS = [  # Sheet S0 section 3: name, net floor km2, floor elevation m above keel, design population
    (1, "Solenne", 160.0, 3540, 200_000), (2, "Halcyon", 230.0, 3100, 240_000), (3, "Meridian", 270.0, 2660, 520_000),
    (4, "Bastion", 285.0, 2220, 180_000), (5, "Aerion", 305.0, 1560, 200_000), (6, "Machina", 275.0, 1120, 160_000),
    (7, "Claustra", 235.0, 680, 40_000), (8, "Ferrum", 190.0, 240, 280_000)]
POWER = [  # blueprint Sheet 6, electrical power budget (GW), and how S6 shares each to a deck
    ("Sky ceilings and the Lumen", 25, "sky"), ("Verdance grow lights", 15, "deck3"), ("Hangar operations", 7, "deck5"),
    ("Gravity plates", 40, "area"), ("Homes, hotels and services", 18, "people"), ("Ferrum", 30, "deck8"),
    ("Air, water and cooling", 10, "area"), ("Computing and sensors", 5, "people")]
SRC_S0 = "canon Sheet S0 (general arrangement)"
SRC_S6 = "canon Sheet S6 (Deck 6 Machina)"
SRC_P6 = "canon blueprint Sheet 6 (power grid)"


def fmt(v, d=0):
    if v is None:
        return "-"
    if 1e6 <= abs(v) < 1e9:
        return "%.1f million" % (v / 1e6)
    if 1e9 <= abs(v) < 1e12:
        return "%.2f billion" % (v / 1e9)
    if abs(v) >= 1e12 or (abs(v) < 1e-3 and v != 0):
        m, e = ("%.*e" % (max(d, 2), v)).split("e")
        return "%s×10^%d" % (m, int(e))
    return "{:,.{d}f}".format(v, d=d)


def us(si, kind, d=0):
    """US units first, metric alongside."""
    conv = {"m": (3.28084, "ft", "m"), "m2": (10.7639, "sq ft", "m²"), "m3": (264.172, "US gal", "m³"),
            "m3s": (264.172 * 60, "US gal a minute", "m³/s"), "kg": (2.20462 / 2000, "US tons", "kg"),
            "t": (1.10231, "US tons", "t"), "km2": (0.386102, "sq mi", "km²"), "K": (1.8, "°F (difference)", "K"),
            "mm": (0.0393701, "in", "mm")}
    f, a, b = conv[kind]
    return "%s %s (%s %s)" % (fmt(si * f, d), a, fmt(si, d), b)


def calcs():
    pop = sum(p for *_, p in DECKS)
    area = sum(a for _, _, a, _, _ in DECKS)
    d6 = next(d for d in DECKS if d[0] == 6)
    out = []

    # A1 power budget and the Deck 6 draw (checks Sheet S6 section 6)
    budget = sum(g for _, g, _ in POWER)
    share = {"area": d6[2] / area, "people": d6[4] / pop, "sky": 0.0, "deck3": 0.0, "deck5": 0.0, "deck8": 0.0}
    rows = [(n, g, g * share[k]) for n, g, k in POWER]
    d6_gw = sum(r[2] for r in rows)
    out.append({"id": "A1", "part": "real", "title": "Power budget and Deck 6's share",
                "inputs": [("Ship peacetime budget, by load", "%d GW" % budget, SRC_P6), ("Net floor, all decks", "%s km²" % fmt(area, 1), SRC_S0),
                           ("People, all decks", "{:,}".format(pop), SRC_S0), ("Deck 6 floor and people", "275 km², 160,000", SRC_S6),
                           ("Rule", "area loads pro rata by floor area, people loads by population, single-deck loads in full", SRC_S6)],
                "steps": ["Deck 6 share of area = 275 / %s = %.4f" % (fmt(area, 1), share["area"]),
                          "Deck 6 share of people = 160,000 / %s = %.4f" % (fmt(pop), share["people"])] +
                         ["%s: %d GW × share = %.2f GW" % (n, g, v) for n, g, v in rows if v],
                "results": [("Ship peacetime total", "%d GW (canon: 150 GW)" % budget), ("Deck 6 draw", "%.2f GW (Sheet S6: 9.07 GW)" % d6_gw),
                            ("Homes and services per person", "%.1f kW (canon: about 10 kW)" % (18e9 / pop / 1e3)),
                            ("Gravity plates per square foot", "%.2f W/sq ft (%.1f W/m²)" % (40e9 / (area * 1e6) / 10.7639, 40e9 / (area * 1e6)))],
                "finding": "The canon sheets agree with each other: the eight loads add to 150 GW and Deck 6's share works out to Sheet S6's 9.07 GW.",
                "data": {"budget_gw": budget, "deck6_gw": round(d6_gw, 3), "rows": [[n, g, round(v, 3)] for n, g, v in rows]}})

    # A2 conductors: Spine Bus 1 MV DC on 3 lines, ring main 100 kV, zone substations 10 kV, buildings 400 V
    bus_v, lines = 1.0e6, 3
    peace, battle = 150e9, 9.7e12
    i_peace, i_battle = peace / bus_v / lines, battle / bus_v / lines
    length = 30_000.0      # assumption: longest Spine Bus run, stern reactors to the bow decks
    rho_cu = 1.68e-8       # copper at 20 °C, ohm m (engineering reference)
    loss = 0.01            # assumption: 1% loss allowed in the bus
    area_cu = lambda p, i: rho_cu * length / (loss * p / lines / i ** 2)
    ring_v, pf = 100e3, 0.95
    i_ring = d6_gw * 1e9 / (math.sqrt(3) * ring_v * pf)
    cable_a = 2_000.0      # engineering reference: a large 100 kV cable circuit carries about 2,000 A
    zones = 64             # Sheet S6: 64 sealable zones on Deck 6
    i_zone = d6_gw * 1e9 / zones / (math.sqrt(3) * 10e3 * pf)
    store_h = 24           # canon: zone substations hold 24 hours of batteries
    store_wh = d6_gw * 1e9 * store_h
    out.append({"id": "A2", "part": "real", "title": "Grid: Spine Bus, ring main and substations",
                "inputs": [("Spine Bus", "1 MV DC on 3 lines", SRC_P6), ("Ring main", "100 kV, one per city", SRC_P6),
                           ("Zone substations", "10 kV, one per frame zone; 24 hours of batteries", SRC_P6 + "; Deck 6 seed (canon)"),
                           ("Battle total", "about 9.7 TW", SRC_P6), ("Bus length", "about 18.6 mi (30 km)", "assumption"),
                           ("Copper resistivity", "1.68×10^-8 Ω·m", "engineering reference"), ("Loss allowed in the bus", "1%", "assumption"),
                           ("Power factor", "0.95", "assumption"), ("One 100 kV cable circuit", "about 2,000 A", "engineering reference")],
                "steps": ["Current per bus line, peacetime: I = P / (V × lines) = 150 GW / (1 MV × 3) = %s A" % fmt(i_peace),
                          "Current per bus line, battle: 9.7 TW / (1 MV × 3) = %s A" % fmt(i_battle),
                          "Copper for 1%% loss: A = ρ·L / R, with R = 0.01 × P_line / I²",
                          "Ring main, Deck 6: I = P / (√3 × V × pf) = %.2f GW / (√3 × 100 kV × 0.95) = %s A" % (d6_gw, fmt(i_ring)),
                          "Circuits needed = %s A / 2,000 A = %.1f" % (fmt(i_ring), i_ring / cable_a),
                          "Per zone substation: %.2f GW / %d zones = %.0f MW, at 10 kV = %s A" % (d6_gw, zones, d6_gw * 1e3 / zones, fmt(i_zone)),
                          "Battery energy, Deck 6 = %.2f GW × %d h = %.0f GWh" % (d6_gw, store_h, store_wh / 1e9)],
                "results": [("Spine Bus line, peacetime", "%s A, %.1f sq in (%.0f cm²) of copper for 1%% loss" % (fmt(i_peace), area_cu(peace, i_peace) * 1550, area_cu(peace, i_peace) * 1e4)),
                            ("Spine Bus line, battle", "%s A, %.0f sq in (%.2f m²) of copper for 1%% loss" % (fmt(i_battle), area_cu(battle, i_battle) * 1550, area_cu(battle, i_battle))),
                            ("Deck 6 ring main current", "%s A: at least %d parallel 100 kV circuits" % (fmt(i_ring), math.ceil(i_ring / cable_a))),
                            ("Zone substation", "%.0f MW, %s A at 10 kV" % (d6_gw * 1e3 / zones, fmt(i_zone))),
                            ("Deck 6 batteries for 24 hours", "%.0f GWh" % (store_wh / 1e9))],
                "finding": ("\"One ring main per city\" at 100 kV cannot be a single cable: Deck 6 alone needs about %s A, so the ring main is a "
                            "bundle of at least %d parallel circuits (canon: Jordan approved the bundle on 29 Nov 2026, errata D16). In battle the Spine Bus carries about %s A a line, "
                            "which copper can do at 1%% loss with %.0f sq in (%.2f m²) of conductor a line; it does not need superconductors."
                            % (fmt(i_ring), math.ceil(i_ring / cable_a), fmt(i_battle), area_cu(battle, i_battle) * 1550, area_cu(battle, i_battle))),
                "data": {"bus_a_peace": round(i_peace), "bus_a_battle": round(i_battle), "ring_a_d6": round(i_ring),
                         "ring_circuits_min": math.ceil(i_ring / cable_a), "zone_mw": round(d6_gw * 1e3 / zones, 1), "battery_gwh": round(store_wh / 1e9)}})

    # A3 heat rejection: every watt ends as heat and leaves by radiators (Twin Vent Pods, canon)
    eps = 0.9
    temps = [300, 500, 800, 1000]
    rad = [(t, peace / (eps * SIGMA * t ** 4) / 2) for t in temps]   # two-sided panels
    burst_j, d_t, cp_w = 1e12 * 240, 60.0, 4186.0
    tank_kg = burst_j / (cp_w * d_t)
    out.append({"id": "A3", "part": "real", "title": "Heat: radiators and the keel tanks",
                "inputs": [("Peacetime power, all of it ends as heat", "150 GW", SRC_P6), ("Radiators", "the Twin Vent Pods", "canon (Core Coolant Plant)"),
                           ("Battle heat to keel tanks", "at most 1 TW", "canon errata B8"), ("Lance shot", "240 s", "canon errata B1"),
                           ("Emissivity", "0.9", "engineering reference"), ("Water temperature rise in the tanks", "60 K (108 °F)", "assumption")],
                "steps": ["Stefan–Boltzmann: P = ε·σ·A·T⁴, two-sided panel, so A = P / (2·ε·σ·T⁴)"] +
                         ["At %d K: A = %s km²" % (t, fmt(a / 1e6, 2)) for t, a in rad] +
                         ["Battle heat for one shot: 1 TW × 240 s = %s J" % fmt(burst_j),
                          "Water to soak it: m = E / (c·ΔT) = %s J / (4,186 × 60) = %s kg" % (fmt(burst_j), fmt(tank_kg))],
                "results": [("Radiator panel area at %d K" % t, us(a / 1e6, "km2", 2)) for t, a in rad] +
                           [("Keel tank water for one battle shot", "%s (%s)" % (us(tank_kg / 1000, "m3"), "%.2f million tonnes" % (tank_kg / 1e9)))],
                "finding": ("Rejecting 150 GW is the biggest single engineering job on the ship. Cool radiators (300 K, 80 °F) would need about "
                            "%s of panel, a fifth of the hull's whole 356 sq mi (921 km²) of skin (canon S0); run hot (1,000 K, 1,340 °F) they need %s. So the "
                            "Twin Vent Pods must run their radiators hot, and the Core Coolant Plant has to pump the heat up to that temperature." % (us(rad[0][1] / 1e6, "km2"), us(rad[-1][1] / 1e6, "km2", 1))),
                "data": {"radiator_km2": {str(t): round(a / 1e6, 2) for t, a in rad}, "keel_tank_t": round(tank_kg / 1000)}})

    # A4 water for the whole ship
    lpd = 150.0                         # data/standards.json: 150 L (40 US gal) a person a day
    q_day = pop * lpd / 1000            # m3/day
    q_s = q_day / DAY
    recov = 0.98                        # engineering reference: ISS water recovery reaches about 98%
    v_pipe = 2.5                        # m/s design velocity, engineering reference
    d_pipe = math.sqrt(4 * q_s / (math.pi * v_pipe))
    eta = 0.80
    lift = [(n, name, ppl, el - d6[3]) for n, name, _, el, ppl in DECKS]
    p_lift = sum(1000 * G0 * (q_s * ppl / pop) * max(h, 0) / eta for _, _, ppl, h in lift)
    stock = 0.7e9 * 1000 / 1000         # canon S0 mass budget: water 0.7 billion tonnes, in m3
    out.append({"id": "A4", "part": "real", "title": "Water: one loop for 1.82 million people",
                "inputs": [("People", "{:,}".format(pop), SRC_S0), ("Water per person", "40 US gal (150 L) a day", "data/standards.json"),
                           ("Recovery", "98%", "engineering reference (ISS)"), ("Pipe velocity", "8.2 ft/s (2.5 m/s)", "engineering reference"),
                           ("Pump efficiency", "80%", "engineering reference"), ("Water aboard", "0.7 billion tonnes", SRC_S0 + " mass budget"),
                           ("Deck floor heights", "Sheet S0 section 7", SRC_S0)],
                "steps": ["Daily flow = %s × 150 L = %s m³ a day = %.2f m³/s" % (fmt(pop), fmt(q_day), q_s),
                          "Make-up at 98%% recovery = %s m³ a day" % fmt(q_day * (1 - recov)),
                          "Main riser diameter, one pipe: d = √(4Q / πv) = %.2f m" % d_pipe,
                          "Pumping up from Deck 6 (floor 1,120 m): P = ρ·g·Q·H / η, each deck's share of Q by its people"] +
                         ["Deck %d %s: lift %s m" % (n, nm, fmt(h)) for n, nm, _, h in lift if h > 0],
                "results": [("Clean water out of the Waterworks", "%s a day (%.2f m³/s)" % (us(q_day, "m3"), q_s)),
                            ("Make-up water a day", us(q_day * (1 - recov), "m3")),
                            ("One main riser", us(d_pipe, "m", 1) + " across"),
                            ("Pump power to lift water to the upper decks", "%.0f MW" % (p_lift / 1e6)),
                            ("Days of use in the water aboard", "%s" % fmt(stock / q_day))],
                "finding": ("Water is easy for the ship: a day's use is %.2f%% of the water aboard, and lifting it to Decks 1 to 5 takes about %.0f MW, "
                            "under 1%% of the 10 GW air, water and cooling budget. Water from Decks 7 and 8 comes up the other way, and used water "
                            "falling back to Deck 6 can drive turbines. Where the 2%% make-up comes from is not designed yet."
                            % (100 * q_day / stock, p_lift / 1e6)),
                "data": {"flow_m3_day": round(q_day), "flow_m3_s": round(q_s, 3), "makeup_m3_day": round(q_day * (1 - recov)),
                         "riser_m": round(d_pipe, 2), "lift_mw": round(p_lift / 1e6, 1)}})

    # A5 air: oxygen, carbon dioxide, the scrubbers and the ducts
    o2, co2 = 0.84, 1.04               # kg per person a day, NASA BVAD (engineering reference)
    o2_t, co2_t = pop * o2 / 1000, pop * co2 / 1000
    air_kg = 808.1e9 * 1.2             # Sheet S0: 808 km3 of city air at 1.2 kg/m3
    co2_limit_kg = (1000 - 420) * 1e-6 * air_kg * 44.0 / 28.97
    days_to_limit = co2_limit_kg / (co2_t * 1000)
    make_share = 0.40                  # bible: the Oxygen Works makes about 40% (Verdance the rest)
    e_o2 = 2 * 285.83e3 / 0.032        # J per kg O2 from splitting water (2 H2O per O2)
    p_o2 = pop * o2 * make_share * e_o2 / 0.70 / DAY
    p_scrub = co2_t * 3.5e9 / DAY      # amine regeneration about 3.5 GJ a tonne (engineering reference)
    dc = 200e-6 * 1.2 * 44.0 / 28.97   # 200 ppm between return and supply air, kg/m3
    q_air = co2_t * 1000 / DAY / dc
    duct_v, dp, fan_eta = 15.0, 2000.0, 0.70
    duct_a = q_air / duct_v
    p_fan = q_air * dp / fan_eta
    out.append({"id": "A5", "part": "real", "title": "Air: oxygen, carbon dioxide, scrubbers and ducts",
                "inputs": [("People", "{:,}".format(pop), SRC_S0), ("Oxygen used", "1.85 lb (0.84 kg) a person a day", "engineering reference (NASA BVAD)"),
                           ("Carbon dioxide made", "2.29 lb (1.04 kg) a person a day", "engineering reference (NASA BVAD)"),
                           ("City air", "808 km³ at 1.2 kg/m³", SRC_S0), ("CO₂ limit", "1,000 ppm (now 420)", "engineering reference (ASHRAE)"),
                           ("Oxygen Works share", "about 40% (Verdance makes the rest)", "bible (Deck 6 seed)"),
                           ("Electrolysis efficiency", "70%", "assumption"), ("Return to supply CO₂ difference", "200 ppm", "assumption"),
                           ("Duct air speed, fan pressure", "49 ft/s (15 m/s), 2 kPa, fans 70%", "engineering reference")],
                "steps": ["Oxygen a day = %s × 0.84 kg = %s t; CO₂ a day = %s t" % (fmt(pop), fmt(o2_t), fmt(co2_t)),
                          "CO₂ the city air can take before 1,000 ppm = 580 ppm × %s kg × 44/28.97 = %s t" % (fmt(air_kg), fmt(co2_limit_kg / 1000)),
                          "Days with every scrubber off = %s t / %s t a day = %.0f days" % (fmt(co2_limit_kg / 1000), fmt(co2_t), days_to_limit),
                          "Splitting water: 2 × 285.8 kJ per mol O₂ = %.1f MJ/kg; at 70%% the Oxygen Works' 40%% share needs %.0f MW" % (e_o2 / 1e6, p_o2 / 1e6),
                          "Scrubbers: %s t CO₂ a day × 3.5 GJ/t = %.0f MW" % (fmt(co2_t), p_scrub / 1e6),
                          "Return air to the Air Plant: Q = CO₂ / Δc = %s m³/s; duct area = Q / v = %s m²; fan power = Q·Δp / η = %.0f MW" % (fmt(q_air), fmt(duct_a), p_fan / 1e6)],
                "results": [("Oxygen used, ship", "%s a day" % us(o2_t, "t")), ("CO₂ to remove, ship", "%s a day" % us(co2_t, "t")),
                            ("Time before CO₂ reaches 1,000 ppm with scrubbers off", "%.0f days" % days_to_limit),
                            ("Oxygen Works power", "%.0f MW" % (p_o2 / 1e6)), ("Scrubber power", "%.0f MW" % (p_scrub / 1e6)),
                            ("Return air flow to the Air Plant", "%s cubic feet a minute (%s m³/s)" % (fmt(q_air * 35.3147 * 60), fmt(q_air))),
                            ("Total duct cross-section", us(duct_a, "m2")), ("Return fan power", "%.0f MW" % (p_fan / 1e6))],
                "finding": ("The city air is a huge buffer: with every scrubber off the CO₂ would take about %.0f days to reach 1,000 ppm, so an Air "
                            "Plant breakdown gives the crews months, not minutes, to fix it. Moving the air is the hard part: about %s of duct between the decks and "
                            "the Air Plant, and the Oxygen Works, scrubbers and fans together use about %.0f MW, about %.0f%% of the 10 GW air, "
                            "water and cooling budget." % (days_to_limit, us(duct_a, "m2"), (p_o2 + p_scrub + p_fan) / 1e6, (p_o2 + p_scrub + p_fan) / 1e8)),
                "data": {"o2_t_day": round(o2_t), "co2_t_day": round(co2_t), "co2_buffer_days": round(days_to_limit),
                         "o2_works_mw": round(p_o2 / 1e6), "scrub_mw": round(p_scrub / 1e6), "return_air_m3_s": round(q_air), "duct_m2": round(duct_a), "fan_mw": round(p_fan / 1e6)}})

    # A6 fuel: the fusion cores and the Void Reactor
    dt_j = 17.59e6 * 1.602_176_634e-19 / (5.0 * 1.660_539e-27)   # D-T fusion energy per kg of fuel
    fus_w, fus_eff = 15e12, 0.40
    burn = fus_w / fus_eff / dt_j
    deck_year = d6_gw * 1e9 * YEAR
    mass_eq = deck_year / C ** 2
    spoon = 5e-6 * 22_590      # a 5 mL spoon of the densest known metal (osmium, 22,590 kg/m3)
    out.append({"id": "A6", "part": "real", "title": "Fuel: the fusion cores and the Void Reactor",
                "inputs": [("Fusion Reactor", "6 cores, 15 TW (2.5 TW each), plus 2 backup cores of 0.5 TW", SRC_P6),
                           ("Void Reactor", "a spoonful of Void Ore powers a deck for a year; everyday 150 GW", "canon (blueprint, errata B5)"),
                           ("D-T fusion", "17.59 MeV per reaction", "physics"), ("Heat to electricity", "40%", "assumption")],
                "steps": ["D-T fuel energy = 17.59 MeV / 5 u = %s J/kg" % fmt(dt_j),
                          "Fuel at full fusion power = 15 TW / 0.40 / %s = %.0f kg/s" % (fmt(dt_j), burn),
                          "A deck-year of Deck 6 power = %.2f GW × 1 year = %s J" % (d6_gw, fmt(deck_year)),
                          "Mass that equals: m = E / c² = %.2f kg" % mass_eq,
                          "A spoonful even of osmium = 5 mL × 22,590 kg/m³ = %.0f g, whose whole mass-energy is %s J" % (spoon * 1000, fmt(spoon * C ** 2))],
                "results": [("Fusion fuel at full power (all six cores)", "%.2f lb (%.3f kg) a second, %.1f US tons (%.1f t) a day" % (burn * 2.20462, burn, burn * DAY / 907.185, burn * DAY / 1000)),
                            ("Fusion fuel in a 4-minute Lance shot", "%.0f lb (%.0f kg)" % (burn * 240 * 2.20462, burn * 240)),
                            ("Mass-energy of one Deck 6 year", "%.2f kg" % mass_eq),
                            ("Void Ore energy against its own mass", "at least %.0f times" % (mass_eq / spoon))],
                "finding": ("The fusion numbers are real physics: all six cores at 15 TW burn about %.2f lb (%.2f kg) of deuterium-tritium a second. The Void Reactor is "
                            "not: a spoonful of anything holds at most %s J even if all of its mass turned to energy, and a deck-year needs %.0f "
                            "times that. So Void Ore cannot be a fuel that burns its own mass; it must draw energy from somewhere outside normal "
                            "physics. That fits canon, which says what Void Ore is remains unknown (Q154)." % (burn * 2.20462, burn, fmt(spoon * C ** 2), mass_eq / spoon)),
                "data": {"fusion_kg_s": round(burn, 1), "deck_year_j": deck_year, "deck_year_kg": round(mass_eq, 3), "void_ratio_min": round(mass_eq / spoon)}})

    # B1 teleporting
    m_p = 80.0
    e_p = m_p * C ** 2
    bits = 1e32                       # order-of-magnitude estimates of the bits to describe a body run 10^28 to 10^32
    landauer = bits * K_B * 300 * math.log(2)
    out.append({"id": "B1", "part": "theory", "title": "Teleporting (Teleport Core Hall)",
                "inputs": [("A person", "176 lb (80 kg)", "assumption"), ("Bits to describe a body", "about 10^32 (estimates run 10^28 to 10^32)", "physics literature (order of magnitude)"),
                           ("Temperature", "300 K (80 °F)", "assumption")],
                "steps": ["If a pad turned a person into energy: E = m·c² = %s J, %.1f years of the ship's whole 150 GW" % (fmt(e_p), e_p / 150e9 / YEAR),
                          "Least energy to handle the data (Landauer): E = N·k·T·ln 2 = %s J, %.1f seconds of 150 GW" % (fmt(landauer), landauer / 150e9),
                          "Quantum teleportation sends a state with 2 classical bits per qubit and shared entanglement; the no-cloning theorem means the original state is destroyed as the copy is made"],
                "results": [("Energy if a person were turned into energy", fmt(e_p) + " J"), ("Least energy to process one person's data", fmt(landauer) + " J")],
                "finding": ("A pad cannot work by turning people into energy and back: one trip would take %.1f years of the ship's power. "
                            "Moving the pattern costs almost nothing by comparison (%.0f s of the ship's power). The Teleport Core Hall would "
                            "work on information, not mass, and physics says the person leaving is not copied: they are moved." % (e_p / 150e9 / YEAR, landauer / 150e9)),
                "data": {"mc2_j": e_p, "landauer_j": landauer}})

    # B2 time travel
    r_throat = 1.0
    m_neg = r_throat * C ** 2 / (2 * G)
    v = 0.99
    gamma = 1 / math.sqrt(1 - v ** 2)
    out.append({"id": "B2", "part": "theory", "title": "Time travel (Temporal Engine Hall)",
                "inputs": [("Model", "a traversable wormhole with one mouth moved at high speed (Morris, Thorne and Yurtsever, 1988)", "physics"),
                           ("Throat radius", "3.3 ft (1 m)", "assumption"), ("Speed of the moving mouth", "0.99 c", "assumption")],
                "steps": ["Negative (exotic) mass to hold a throat open is of order m ≈ r·c² / 2G = %s kg for a 1 m throat (Jupiter is 1.9×10^27 kg)" % fmt(m_neg),
                          "Time dilation: γ = 1 / √(1 − v²/c²) = %.2f" % gamma,
                          "A mouth carried at 0.99 c for 1 year of its own time comes back %.2f years behind the other mouth" % (gamma - 1)],
                "results": [("Exotic mass for a 1 m wormhole", "about %s kg, negative" % fmt(m_neg)), ("Time offset per year at 0.99 c", "%.2f years" % (gamma - 1))],
                "finding": ("General relativity allows time machines on paper, but they need negative energy, which no known matter has, in amounts "
                            "near a third of Jupiter's mass for every metre of throat; Hawking's chronology protection conjecture says nature may forbid "
                            "them. The Temporal Engine Hall sits beside the Void Reactor, whose energy already lies outside normal physics (A6)."),
                "data": {"neg_mass_kg_per_m": m_neg, "gamma_099": round(gamma, 3)}})

    # B3 inter-dimensional travel
    sizes = [1.616e-35, 1e-18, 5e-5]
    out.append({"id": "B3", "part": "theory", "title": "Inter-dimensional travel (Dimensional Gate Hall)",
                "inputs": [("Model", "extra dimensions (Kaluza–Klein, brane worlds); canon: the void lies between dimensions", "physics; canon story"),
                           ("Sizes tried", "Planck length 1.6×10^-35 m, 10^-18 m, 50 µm", "physics (50 µm is about the smallest tested by gravity experiments)")],
                "steps": ["Energy to reach a dimension of size L is about E = ħc / L"] +
                         ["L = %s m: E = %s J per particle" % (fmt(l), fmt(HBAR_C / l)) for l in sizes],
                "results": [("Planck-size dimension", "%s J per particle (the LHC reaches 2×10^-6 J)" % fmt(HBAR_C / sizes[0]))],
                "finding": ("If the other dimensions are tiny, reaching them takes about %s J for every single particle, far beyond any machine; if they "
                            "are large (brane worlds) the cost could be small but no one has found them. "
                            "Canon says the void lies between dimensions and that the Invicta later found a way out; how the Dimensional Gate Hall "
                            "works is not designed." % fmt(HBAR_C / sizes[0])),
                "data": {"planck_j": HBAR_C / sizes[0]}})

    # B4 terraforming
    r_mars, g_mars = 3.3895e6, 3.721
    a_mars = 4 * math.pi * r_mars ** 2
    m_atm = 101_325 * a_mars / g_mars
    e_warm = m_atm * 1005 * 60
    sun = 586.2 * math.pi * r_mars ** 2 * 0.75
    out.append({"id": "B4", "part": "theory", "title": "Planet terraforming (Terraforming Engine Hall)",
                "inputs": [("Example planet", "Mars: radius 2,106 mi (3,390 km), gravity 0.38 g", "physics"),
                           ("Goal", "one Earth atmosphere (101.3 kPa), warmed by 60 K (108 °F)", "assumption"),
                           ("Sunlight at Mars", "586 W/m², 25% reflected", "physics")],
                "steps": ["Air needed = p·A / g = 101,325 × %s / 3.721 = %s kg" % (fmt(a_mars), fmt(m_atm)),
                          "Heat to warm it 60 K = m·c·ΔT = %s J" % fmt(e_warm),
                          "With the ship's 150 GW: %s years; with the fusion cores' 15 TW: %s years" % (fmt(e_warm / 150e9 / YEAR), fmt(e_warm / 15e12 / YEAR)),
                          "Sunlight Mars absorbs = %s W, which delivers that heat in %.0f days" % (fmt(sun), e_warm / sun / DAY)],
                "results": [("Atmosphere to make", "%s kg" % fmt(m_atm)), ("Heat to warm it", "%s J" % fmt(e_warm)),
                            ("Time on the ship's own power", "%s years" % fmt(e_warm / 150e9 / YEAR)), ("Time on sunlight", "%.0f days" % (e_warm / sun / DAY))],
                "finding": ("The ship can never heat a planet with its own power (%s years at 150 GW), but the planet's sun delivers the same heat in "
                            "about %.0f days. So a terraforming engine works by steering what a planet already has: trapping sunlight, moving "
                            "gas and water, seeding life. The math points the design that way; how the Terraforming Engine Hall works is not designed."
                            % (fmt(e_warm / 150e9 / YEAR), e_warm / sun / DAY)),
                "data": {"atmosphere_kg": m_atm, "warm_j": e_warm, "years_150gw": e_warm / 150e9 / YEAR, "sun_days": e_warm / sun / DAY}})
    return out


def doc(C_):
    L = []
    a = L.append
    a("# Deck 6 Machina: engineering math")
    a("")
    a("Made by `Invicta/tools/machina_math.py` on %s (Jordan, 29 Nov 2026: \"I want to apply all realistic and theoretical mathematic "
      "approaches to deck 6\"). Machina is the engineering heart of the whole ship (errata D15), so the sums are for the whole ship unless they "
      "say Deck 6. Every input names its source: a canon sheet, an errata row, `data/standards.json`, a physics or engineering reference value, or "
      "an **assumption**. The numbers are also in `Invicta/data/systems/D6_math.json`." % datetime.date.today().isoformat())
    a("")
    a("**Part A** is real engineering on canon numbers. **Part B** is theoretical physics for the Reactor Halls' systems, given as reference "
      "math only: how time travel, inter-dimensional travel, teleporting and terraforming work is not designed, and nothing here makes it canon.")
    a("")
    a("## Findings")
    a("")
    for c in C_:
        a("- **%s %s.** %s" % (c["id"], c["title"], c["finding"]))
    a("")
    for part, head in (("real", "Part A: real engineering"), ("theory", "Part B: theoretical physics (reference only)")):
        a("## " + head)
        a("")
        for c in [c for c in C_ if c["part"] == part]:
            a("### %s. %s" % (c["id"], c["title"]))
            a("")
            a("| Input | Value | Source |")
            a("|---|---|---|")
            for n, v, s in c["inputs"]:
                a("| %s | %s | %s |" % (n, v, s))
            a("")
            a("Working:")
            a("")
            for s in c["steps"]:
                a("1. " + s)
            a("")
            a("| Result | Value |")
            a("|---|---|")
            for n, v in c["results"]:
                a("| %s | %s |" % (n, v))
            a("")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    C_ = calcs()
    for c in C_:
        print("%s %s" % (c["id"], c["title"]))
        for n, v in c["results"]:
            print("   %-55s %s" % (n, v))
    if a.write:
        data = {"schema": "invicta-atlas/engineering-math@1", "deck": 6, "updated": datetime.date.today().isoformat(),
                "about": "Engineering math for Deck 6 Machina; see tools/machina_math.py and Game/Docs/Machina_Engineering_Math.md",
                "calcs": [{k: c[k] for k in ("id", "part", "title", "finding", "data")} | {"inputs": [list(i) for i in c["inputs"]]} for c in C_]}
        open(os.path.join(APP, "data", "systems", "D6_math.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        text = doc(C_)
        for d in (os.path.join(ROOT, "Game", "Docs"), os.path.join(ROOT, "Docs", "2_Design_Docs")):
            open(os.path.join(d, "Machina_Engineering_Math.md"), "w", encoding="utf-8", newline="\n").write(text)
        print("Wrote data/systems/D6_math.json and Game/Docs/Machina_Engineering_Math.md (and its mirror).")


if __name__ == "__main__":
    main()
