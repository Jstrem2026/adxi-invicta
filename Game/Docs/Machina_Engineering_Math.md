# Deck 6 Machina: engineering math

Made by `Invicta/tools/machina_math.py` on 2026-11-29 (Jordan, 29 Nov 2026: "I want to apply all realistic and theoretical mathematic approaches to deck 6"). Machina is the engineering heart of the whole ship (errata D15), so the sums are for the whole ship unless they say Deck 6. Every input names its source: a canon sheet, an errata row, `data/standards.json`, a physics or engineering reference value, or an **assumption**. The numbers are also in `Invicta/data/systems/D6_math.json`.

**Part A** is real engineering on canon numbers. **Part B** is theoretical physics for the Reactor Halls' systems, given as reference math only: how time travel, inter-dimensional travel, teleporting and terraforming work is not designed, and nothing here makes it canon.

## Findings

- **A1 Power budget and Deck 6's share.** The canon sheets agree with each other: the eight loads add to 150 GW and Deck 6's share works out to Sheet S6's 9.07 GW.
- **A2 Grid: Spine Bus, ring main and substations.** "One ring main per city" at 100 kV cannot be a single cable: Deck 6 alone needs about 55,142 A, so the ring main is a bundle of at least 28 parallel circuits (canon: Jordan approved the bundle on 29 Nov 2026, errata D16). In battle the Spine Bus carries about 3.2 million A a line, which copper can do at 1% loss with 253 sq in (0.16 m²) of conductor a line; it does not need superconductors.
- **A3 Heat: radiators and the keel tanks.** Rejecting 150 GW is the biggest single engineering job on the ship. Cool radiators (300 K, 80 °F) would need about 70 sq mi (181 km²) of panel, a fifth of the hull's whole 356 sq mi (921 km²) of skin (canon S0); run hot (1,000 K, 1,340 °F) they need 0.6 sq mi (1.5 km²). So the Twin Vent Pods must run their radiators hot, and the Core Coolant Plant has to pump the heat up to that temperature.
- **A4 Water: one loop for 1.82 million people.** Water is easy for the ship: a day's use is 0.04% of the water aboard, and lifting it to Decks 1 to 5 takes about 44 MW, under 1% of the 10 GW air, water and cooling budget. Water from Decks 7 and 8 comes up the other way, and used water falling back to Deck 6 can drive turbines. Where the 2% make-up comes from is not designed yet.
- **A5 Air: oxygen, carbon dioxide, scrubbers and ducts.** The city air is a huge buffer: with every scrubber off the CO₂ would take about 451 days to reach 1,000 ppm, so an Air Plant breakdown gives the crews months, not minutes, to fix it. Moving the air is the hard part: about 43,127 sq ft (4,007 m²) of duct between the decks and the Air Plant, and the Oxygen Works, scrubbers and fans together use about 429 MW, about 4% of the 10 GW air, water and cooling budget.
- **A6 Fuel: the fusion cores and the Void Reactor.** The fusion numbers are real physics: all six cores at 15 TW burn about 0.24 lb (0.11 kg) of deuterium-tritium a second. The Void Reactor is not: a spoonful of anything holds at most 1.02×10^16 J even if all of its mass turned to energy, and a deck-year needs 28 times that. So Void Ore cannot be a fuel that burns its own mass; it must draw energy from somewhere outside normal physics. That fits canon, which says what Void Ore is remains unknown (Q154).
- **B1 Teleporting (Teleport Core Hall).** A pad cannot work by turning people into energy and back: one trip would take 1.5 years of the ship's power. Moving the pattern costs almost nothing by comparison (2 s of the ship's power). The Teleport Core Hall would work on information, not mass, and physics says the person leaving is not copied: they are moved.
- **B2 Time travel (Temporal Engine Hall).** General relativity allows time machines on paper, but they need negative energy, which no known matter has, in amounts near a third of Jupiter's mass for every metre of throat; Hawking's chronology protection conjecture says nature may forbid them. The Temporal Engine Hall sits beside the Void Reactor, whose energy already lies outside normal physics (A6).
- **B3 Inter-dimensional travel (Dimensional Gate Hall).** If the other dimensions are tiny, reaching them takes about 1.96 billion J for every single particle, far beyond any machine; if they are large (brane worlds) the cost could be small but no one has found them. Canon says the void lies between dimensions and that the Invicta later found a way out; how the Dimensional Gate Hall works is not designed.
- **B4 Planet terraforming (Terraforming Engine Hall).** The ship can never heat a planet with its own power (50,080 years at 150 GW), but the planet's sun delivers the same heat in about 173 days. So a terraforming engine works by steering what a planet already has: trapping sunlight, moving gas and water, seeding life. The math points the design that way; how the Terraforming Engine Hall works is not designed.

## Part A: real engineering

### A1. Power budget and Deck 6's share

| Input | Value | Source |
|---|---|---|
| Ship peacetime budget, by load | 150 GW | canon blueprint Sheet 6 (power grid) |
| Net floor, all decks | 1,950.0 km² | canon Sheet S0 (general arrangement) |
| People, all decks | 1,820,000 | canon Sheet S0 (general arrangement) |
| Deck 6 floor and people | 275 km², 160,000 | canon Sheet S6 (Deck 6 Machina) |
| Rule | area loads pro rata by floor area, people loads by population, single-deck loads in full | canon Sheet S6 (Deck 6 Machina) |

Working:

1. Deck 6 share of area = 275 / 1,950.0 = 0.1410
1. Deck 6 share of people = 160,000 / 1.8 million = 0.0879
1. Gravity plates: 40 GW × share = 5.64 GW
1. Homes, hotels and services: 18 GW × share = 1.58 GW
1. Air, water and cooling: 10 GW × share = 1.41 GW
1. Computing and sensors: 5 GW × share = 0.44 GW

| Result | Value |
|---|---|
| Ship peacetime total | 150 GW (canon: 150 GW) |
| Deck 6 draw | 9.07 GW (Sheet S6: 9.07 GW) |
| Homes and services per person | 9.9 kW (canon: about 10 kW) |
| Gravity plates per square foot | 1.91 W/sq ft (20.5 W/m²) |

### A2. Grid: Spine Bus, ring main and substations

| Input | Value | Source |
|---|---|---|
| Spine Bus | 1 MV DC on 3 lines | canon blueprint Sheet 6 (power grid) |
| Ring main | 100 kV, one per city | canon blueprint Sheet 6 (power grid) |
| Zone substations | 10 kV, one per frame zone; 24 hours of batteries | canon blueprint Sheet 6 (power grid); Deck 6 seed (canon) |
| Battle total | about 9.7 TW | canon blueprint Sheet 6 (power grid) |
| Bus length | about 18.6 mi (30 km) | assumption |
| Copper resistivity | 1.68×10^-8 Ω·m | engineering reference |
| Loss allowed in the bus | 1% | assumption |
| Power factor | 0.95 | assumption |
| One 100 kV cable circuit | about 2,000 A | engineering reference |

Working:

1. Current per bus line, peacetime: I = P / (V × lines) = 150 GW / (1 MV × 3) = 50,000 A
1. Current per bus line, battle: 9.7 TW / (1 MV × 3) = 3.2 million A
1. Copper for 1%% loss: A = ρ·L / R, with R = 0.01 × P_line / I²
1. Ring main, Deck 6: I = P / (√3 × V × pf) = 9.07 GW / (√3 × 100 kV × 0.95) = 55,142 A
1. Circuits needed = 55,142 A / 2,000 A = 27.6
1. Per zone substation: 9.07 GW / 64 zones = 142 MW, at 10 kV = 8,616 A
1. Battery energy, Deck 6 = 9.07 GW × 24 h = 218 GWh

| Result | Value |
|---|---|
| Spine Bus line, peacetime | 50,000 A, 3.9 sq in (25 cm²) of copper for 1% loss |
| Spine Bus line, battle | 3.2 million A, 253 sq in (0.16 m²) of copper for 1% loss |
| Deck 6 ring main current | 55,142 A: at least 28 parallel 100 kV circuits |
| Zone substation | 142 MW, 8,616 A at 10 kV |
| Deck 6 batteries for 24 hours | 218 GWh |

### A3. Heat: radiators and the keel tanks

| Input | Value | Source |
|---|---|---|
| Peacetime power, all of it ends as heat | 150 GW | canon blueprint Sheet 6 (power grid) |
| Radiators | the Twin Vent Pods | canon (Core Coolant Plant) |
| Battle heat to keel tanks | at most 1 TW | canon errata B8 |
| Lance shot | 240 s | canon errata B1 |
| Emissivity | 0.9 | engineering reference |
| Water temperature rise in the tanks | 60 K (108 °F) | assumption |

Working:

1. Stefan–Boltzmann: P = ε·σ·A·T⁴, two-sided panel, so A = P / (2·ε·σ·T⁴)
1. At 300 K: A = 181.44 km²
1. At 500 K: A = 23.51 km²
1. At 800 K: A = 3.59 km²
1. At 1000 K: A = 1.47 km²
1. Battle heat for one shot: 1 TW × 240 s = 2.40×10^14 J
1. Water to soak it: m = E / (c·ΔT) = 2.40×10^14 J / (4,186 × 60) = 955.6 million kg

| Result | Value |
|---|---|
| Radiator panel area at 300 K | 70.05 sq mi (181.44 km²) |
| Radiator panel area at 500 K | 9.08 sq mi (23.51 km²) |
| Radiator panel area at 800 K | 1.39 sq mi (3.59 km²) |
| Radiator panel area at 1000 K | 0.57 sq mi (1.47 km²) |
| Keel tank water for one battle shot | 252.4 million US gal (955,566 m³) (0.96 million tonnes) |

### A4. Water: one loop for 1.82 million people

| Input | Value | Source |
|---|---|---|
| People | 1,820,000 | canon Sheet S0 (general arrangement) |
| Water per person | 40 US gal (150 L) a day | data/standards.json |
| Recovery | 98% | engineering reference (ISS) |
| Pipe velocity | 8.2 ft/s (2.5 m/s) | engineering reference |
| Pump efficiency | 80% | engineering reference |
| Water aboard | 0.7 billion tonnes | canon Sheet S0 (general arrangement) mass budget |
| Deck floor heights | Sheet S0 section 7 | canon Sheet S0 (general arrangement) |

Working:

1. Daily flow = 1.8 million × 150 L = 273,000 m³ a day = 3.16 m³/s
1. Make-up at 98% recovery = 5,460 m³ a day
1. Main riser diameter, one pipe: d = √(4Q / πv) = 1.27 m
1. Pumping up from Deck 6 (floor 1,120 m): P = ρ·g·Q·H / η, each deck's share of Q by its people
1. Deck 1 Solenne: lift 2,420 m
1. Deck 2 Halcyon: lift 1,980 m
1. Deck 3 Meridian: lift 1,540 m
1. Deck 4 Bastion: lift 1,100 m
1. Deck 5 Aerion: lift 440 m

| Result | Value |
|---|---|
| Clean water out of the Waterworks | 72.1 million US gal (273,000 m³) a day (3.16 m³/s) |
| Make-up water a day | 1.4 million US gal (5,460 m³) |
| One main riser | 4.2 ft (1.3 m) across |
| Pump power to lift water to the upper decks | 44 MW |
| Days of use in the water aboard | 2,564 |

### A5. Air: oxygen, carbon dioxide, scrubbers and ducts

| Input | Value | Source |
|---|---|---|
| People | 1,820,000 | canon Sheet S0 (general arrangement) |
| Oxygen used | 1.85 lb (0.84 kg) a person a day | engineering reference (NASA BVAD) |
| Carbon dioxide made | 2.29 lb (1.04 kg) a person a day | engineering reference (NASA BVAD) |
| City air | 808 km³ at 1.2 kg/m³ | canon Sheet S0 (general arrangement) |
| CO₂ limit | 1,000 ppm (now 420) | engineering reference (ASHRAE) |
| Oxygen Works share | about 40% (Verdance makes the rest) | bible (Deck 6 seed) |
| Electrolysis efficiency | 70% | assumption |
| Return to supply CO₂ difference | 200 ppm | assumption |
| Duct air speed, fan pressure | 49 ft/s (15 m/s), 2 kPa, fans 70% | engineering reference |

Working:

1. Oxygen a day = 1.8 million × 0.84 kg = 1,529 t; CO₂ a day = 1,893 t
1. CO₂ the city air can take before 1,000 ppm = 580 ppm × 969.72 billion kg × 44/28.97 = 854,237 t
1. Days with every scrubber off = 854,237 t / 1,893 t a day = 451 days
1. Splitting water: 2 × 285.8 kJ per mol O₂ = 17.9 MJ/kg; at 70% the Oxygen Works' 40% share needs 181 MW
1. Scrubbers: 1,893 t CO₂ a day × 3.5 GJ/t = 77 MW
1. Return air to the Air Plant: Q = CO₂ / Δc = 60,100 m³/s; duct area = Q / v = 4,007 m²; fan power = Q·Δp / η = 172 MW

| Result | Value |
|---|---|
| Oxygen used, ship | 1,685 US tons (1,529 t) a day |
| CO₂ to remove, ship | 2,086 US tons (1,893 t) a day |
| Time before CO₂ reaches 1,000 ppm with scrubbers off | 451 days |
| Oxygen Works power | 181 MW |
| Scrubber power | 77 MW |
| Return air flow to the Air Plant | 127.3 million cubic feet a minute (60,100 m³/s) |
| Total duct cross-section | 43,127 sq ft (4,007 m²) |
| Return fan power | 172 MW |

### A6. Fuel: the fusion cores and the Void Reactor

| Input | Value | Source |
|---|---|---|
| Fusion Reactor | 6 cores, 15 TW (2.5 TW each), plus 2 backup cores of 0.5 TW | canon blueprint Sheet 6 (power grid) |
| Void Reactor | a spoonful of Void Ore powers a deck for a year; everyday 150 GW | canon (blueprint, errata B5) |
| D-T fusion | 17.59 MeV per reaction | physics |
| Heat to electricity | 40% | assumption |

Working:

1. D-T fuel energy = 17.59 MeV / 5 u = 3.39×10^14 J/kg
1. Fuel at full fusion power = 15 TW / 0.40 / 3.39×10^14 = 0 kg/s
1. A deck-year of Deck 6 power = 9.07 GW × 1 year = 2.86×10^17 J
1. Mass that equals: m = E / c² = 3.19 kg
1. A spoonful even of osmium = 5 mL × 22,590 kg/m³ = 113 g, whose whole mass-energy is 1.02×10^16 J

| Result | Value |
|---|---|
| Fusion fuel at full power (all six cores) | 0.24 lb (0.110 kg) a second, 10.5 US tons (9.5 t) a day |
| Fusion fuel in a 4-minute Lance shot | 58 lb (27 kg) |
| Mass-energy of one Deck 6 year | 3.19 kg |
| Void Ore energy against its own mass | at least 28 times |

## Part B: theoretical physics (reference only)

### B1. Teleporting (Teleport Core Hall)

| Input | Value | Source |
|---|---|---|
| A person | 176 lb (80 kg) | assumption |
| Bits to describe a body | about 10^32 (estimates run 10^28 to 10^32) | physics literature (order of magnitude) |
| Temperature | 300 K (80 °F) | assumption |

Working:

1. If a pad turned a person into energy: E = m·c² = 7.19×10^18 J, 1.5 years of the ship's whole 150 GW
1. Least energy to handle the data (Landauer): E = N·k·T·ln 2 = 287.10 billion J, 1.9 seconds of 150 GW
1. Quantum teleportation sends a state with 2 classical bits per qubit and shared entanglement; the no-cloning theorem means the original state is destroyed as the copy is made

| Result | Value |
|---|---|
| Energy if a person were turned into energy | 7.19×10^18 J |
| Least energy to process one person's data | 287.10 billion J |

### B2. Time travel (Temporal Engine Hall)

| Input | Value | Source |
|---|---|---|
| Model | a traversable wormhole with one mouth moved at high speed (Morris, Thorne and Yurtsever, 1988) | physics |
| Throat radius | 3.3 ft (1 m) | assumption |
| Speed of the moving mouth | 0.99 c | assumption |

Working:

1. Negative (exotic) mass to hold a throat open is of order m ≈ r·c² / 2G = 6.73×10^26 kg for a 1 m throat (Jupiter is 1.9×10^27 kg)
1. Time dilation: γ = 1 / √(1 − v²/c²) = 7.09
1. A mouth carried at 0.99 c for 1 year of its own time comes back 6.09 years behind the other mouth

| Result | Value |
|---|---|
| Exotic mass for a 1 m wormhole | about 6.73×10^26 kg, negative |
| Time offset per year at 0.99 c | 6.09 years |

### B3. Inter-dimensional travel (Dimensional Gate Hall)

| Input | Value | Source |
|---|---|---|
| Model | extra dimensions (Kaluza–Klein, brane worlds); canon: the void lies between dimensions | physics; canon story |
| Sizes tried | Planck length 1.6×10^-35 m, 10^-18 m, 50 µm | physics (50 µm is about the smallest tested by gravity experiments) |

Working:

1. Energy to reach a dimension of size L is about E = ħc / L
1. L = 1.62×10^-35 m: E = 1.96 billion J per particle
1. L = 1.00×10^-18 m: E = 3.16×10^-8 J per particle
1. L = 5.00×10^-5 m: E = 6.32×10^-22 J per particle

| Result | Value |
|---|---|
| Planck-size dimension | 1.96 billion J per particle (the LHC reaches 2×10^-6 J) |

### B4. Planet terraforming (Terraforming Engine Hall)

| Input | Value | Source |
|---|---|---|
| Example planet | Mars: radius 2,106 mi (3,390 km), gravity 0.38 g | physics |
| Goal | one Earth atmosphere (101.3 kPa), warmed by 60 K (108 °F) | assumption |
| Sunlight at Mars | 586 W/m², 25% reflected | physics |

Working:

1. Air needed = p·A / g = 101,325 × 1.44×10^14 / 3.721 = 3.93×10^18 kg
1. Heat to warm it 60 K = m·c·ΔT = 2.37×10^23 J
1. With the ship's 150 GW: 50,080 years; with the fusion cores' 15 TW: 501 years
1. Sunlight Mars absorbs = 1.59×10^16 W, which delivers that heat in 173 days

| Result | Value |
|---|---|
| Atmosphere to make | 3.93×10^18 kg |
| Heat to warm it | 2.37×10^23 J |
| Time on the ship's own power | 50,080 years |
| Time on sunlight | 173 days |

