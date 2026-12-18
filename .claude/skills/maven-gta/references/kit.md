# The Coastal City kit: what can be shown

Original seaside cartoon city with three-tone paints under a warm dusk sun. The library is `city/asset_kit/out/Coastal-City-Asset-Kit.blend`, with previews in `city/asset_kit/out/preview/`. Look at them before writing beats. Units are meters, Z is up, and characters and props face −Y at rest.

## Cast (`CHAR | <name>`, rig `RIG | <name>`)

| Name | Look | Natural place / job |
|---|---|---|
| Juno | Tall Black skater: topknot, coral #27 jersey, lavender shorts, knee pads, high tops | the "you" stand-in at the arcade |
| Hana | Petite East Asian arcade tech: violet bob, round mint glasses, lavender vest, name badge | arcade tech; fixes things her way |
| Rami | Broad Middle Eastern mechanic: short beard, curls, patched rust overalls | Blue Current marina workshop |
| Marisol | Older Latina pool attendant: silver waves, coral visor, striped windbreaker | Vista Motel pool |
| Maya | Courier: braid, backpack, reflective straps | runs deliveries across town |
| Arjun | Water-taxi captain: dark beard, uniform cap, brass trim | marina / water taxi |
| Nia | Party guest: curly puffs, gold hoops, violet dress | parties, the pool deck |
| Luis | Fruit vendor: moustache, mustard apron | boardwalk fruit cart |

Each rig has 16 FK bones (`Root Hips Spine Head`, `UpperArm/Forearm/Hand.L/R`, `Thigh/Shin/Foot.L/R`) and the custom props `Blink`, `Mouth Open` and `Eye Direction` (−1 to 1, left/right). `engine.Rig` adds IK feet and hands on top. The characters don't speak: mouths open only for reactions.

## Sets and their coordinate frames

### Pelican Boardwalk Arcade: `sets=["arcade"]`, at the origin. Use machine-local `E.L(x, y, z)`.
- **Hero soda machine:** the One Kick machine at world (4.39, −0.13), turned −0.14 rad. In `L()` its front faces −Y.
  - Selector button: `L(0.284, −0.36, 1.105)`
  - Hatch and flap: `L(0, −0.30, 0.33)`
  - Bill slot (added by `bill_slot`): `L(0.284, −0.33, 0.905)`
- **Standing marks:** `E.JUNO_SPOT = (0.30, −0.80)` and `E.HANA_SPOT = (−0.24, −0.96)`, facing the machine (`E.FACE_MACHINE`).
- **Doors:** the arcade entrance is around world (2.2, 0). The doors are `CONTROL | Left/Right arcade door` (`E.animate_doors()` swings them at `events.doors`). The furnished interior has Tide Runner cabinets.
- **Boardwalk:** runs toward −Y and its edge is at about `L(*, −6.5)`. Past it is the beach, lower down: cans "roll off" here. The corner palm planter is at `L(1.6–3.3, −2.8 to −1.3)`.
- **Facade:** the corner tower is at `L(0.4–1.0, >0.6)` and the shop window wall runs along `L(*, 0.4–1.0)`.

### Blue Current Marina Workshop: `sets=["marina"]`, appended at world X+40. Use `E.Mw(x, y, z)`.
- **Jetty planks:** x −2.0 to 0.1, y −5.4 to 10.3. The water is at x < −2.2, with fenders and bollards along the edge.
- **Garage interior:** x 1.03 to 5.12, y 2.4 to 7.45, with the opening along y ≈ 2.4. The left pillar is at x 0.8–1.47 and the right service bay at x ≥ 5.12. **Put cameras inside the opening** (for example `Mw(3.6, 1.4, 1.1)`), because outside it the pillar fills the frame.
- **Dock crane:** slew `CONTROL | Dock crane slew` at (−0.14, 6.16), hook `CONTROL | Dock crane hook`.
- **Props placed in the set:**
  - Scooter (3.07, −1.48), the "Parked mint dock scooter".
  - Tool cart (2.14, 3.18).
  - Dockside soda machine (8.4, 1.94).
  - To animate one, hide the instance and append the standalone `PROP | …` (One Kick's hero scooter sits at `Mw(3.25, 4.45)`).

### Vista Motel Pool Deck: `sets=["pool"]`, appended at world X−40. Use `E.Pw(x, y, z)`.
- **Deck:** x −7 to 7, y −5.2 to 4.1.
- **Pool water:** x −3 to 3, y −2.2 to 1.05, with its surface at z −0.11 and the coping at z 0.11.
- **Motel block:** y 5.7 to 9.5, with doors at y 5.6. The upstairs balcony floor is at z 2.8–3.0, y 4.25–5.7, and the stair rail is at x 6.8.
- **Loungers** at (−4.74, −2.04), (−4.38, −0.51), (4.49, −2.59), (4.13, −0.97).
- **Parasols** at (−5.13, 0.91) and (4.91, 0.49).
- **Poolside soda machine** at (−5.98, 4.02). **Rescue ring** `CONTROL | Pool rescue ring` at (3.52, 3.77, 1.18).

Run `scripts/probe.py <set> [--near X Y R]` for exact bounds before placing a camera or a path.

## Props (`PROP | …`) and their controls

| Prop | Controls |
|---|---|
| Tide Soda Vending Machine | `Soda dispensing flap`. `E.hero_machine()` makes an animatable copy with a dark hatch cavity |
| Tide Runner Cabinet | `Arcade button 1–3` (slide on local Z), `Arcade joystick` |
| Mint Dock Scooter | `Scooter Front/Rear wheel` (spin about local X, drive from distance), `Scooter steering` (local Z), `Scooter seat hinge` |
| Marina Service Cart | four `Cart caster`s, `Toolbox lid hinge` |
| Striped Pool Lounger | `Lounger backrest` |
| Pool Umbrella | `Umbrella canopy` |

## Built in code, ready to reuse (engine)

| Item | Helper |
|---|---|
| Tide cans (four colours) | `E.can_meshes` |
| Can gush from the hatch | `E.can_gush` |
| Cans rolling along a path | `E.can_stream` |
| Can heap | `E.can_pile` |
| Wrench / spanner | `E.wrench` |
| Dollar bill | `E.dollar` |
| Bill slot | `E.bill_slot` |
| Luis's fruit cart with oranges | `E.fruit_cart` |
| Dusk sky, clouds and the sun disc | `E.sky` |

Older shorts in `city/` also have builders you can lift:
- `delivery/places.py`: bakery, produce market, drawbridge, water taxi with a party deck, cake.
- `mission/sets.py`: utility pickup, depot gate, flooded road, tram lane, maintenance tunnel, relay.
- `build_demo.py`: coral roadster with a driver, Art Deco streetscape.
