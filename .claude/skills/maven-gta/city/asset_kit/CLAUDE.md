# Coastal City Asset Kit

Use this kit as the asset source for Coastal City shorts. The collection names in `asset-manifest.json` are the exact Blender names to append. The `.blend` includes six static preview scenes accessible from Blender’s Scene selector.

## Start a shot

1. Open the kit in Blender 5.2 with EEVEE to inspect the cast, props, and sets. The preview scenes provide camera and lighting examples. The cartoon paints use three-tone shading that reads clearly under warm directional light.
2. In your shot file, use **File → Append → Coastal-City-Asset-Kit.blend → Collection**. Choose one `SET | …` collection, then the `CHAR | …` and `PROP | …` collections you need. Save your shot as its own `.blend`.
3. Work in meters with Z up. Characters and standalone props face −Y at rest, with roots at ground level. If you use `blender_assets.cats.txt` for the Asset Browser, keep it in the same folder as the kit `.blend`, then add that folder under **Preferences → File Paths → Asset Libraries**.

## Cast

| Collection | Look |
|---|---|
| `CHAR \| Juno` | Tall Black skater with a tied topknot, coral jersey, lavender shorts, and high tops. |
| `CHAR \| Hana` | Petite East Asian arcade technician with a violet bob, round mint glasses, lavender work vest, and a name badge. |
| `CHAR \| Rami` | Broad Middle Eastern marina mechanic with a short beard, curls, and patched rust overalls. |
| `CHAR \| Marisol` | Older Latina pool attendant with silver waves, a coral visor, and a striped windbreaker. |
| `CHAR \| Maya` | Courier with a braid, backpack, and reflective straps. |
| `CHAR \| Arjun` | Water-taxi captain with dark beard, uniform cap, and brass trim. |
| `CHAR \| Nia` | Party guest with curly puffs, gold hoops, and violet dress. |
| `CHAR \| Luis` | Fruit vendor with a moustache and mustard apron. |

Each cast collection has an armature named `RIG | <name>` with 16 FK bones. Move the armature object to place the entire character. Use Pose Mode for `Root`, `Hips`, `Spine`, `Head`, and the named limb bones. `.L` and `.R` follow the character's left and right. The armature object's Custom Properties contain `Blink`, `Mouth Open`, and `Eye Direction`. Animate the values or set a still pose. Use `Hand.L` and `Hand.R` to attach handheld props.

For independent performers, append a character collection and work directly with its rig. Collection instances are useful for repeating scenery. To animate a prop that ships as a scenery instance, use **Make Instances Real** or append its standalone `PROP | …` collection and place it where the scenery instance was.

## Locations

- **Pelican Boardwalk Arcade** has a furnished interior, entry tile, front marquee, and individually hinged entrance doors.
- **Blue Current Marina Workshop** has an open garage, planked jetty, turning crane, and separate hoist pivot. It includes placements for the scooter, cart, and soda machine.
- **Vista Motel Pool Deck** has an inset kidney pool, coping and ladder, a second-floor exterior walk with stairs, and pool furniture. The rescue ring has its own pivot.

## Props and motion setup

The six standalone props are a Tide Runner arcade cabinet, a Tide Soda vending machine, a mint scooter, a service cart, a striped pool lounger, and a pool umbrella. `CONTROL | …` empties sit at the working pivots. The scooter wheels spin about local X, and its steering pivot turns about local Z. The arcade buttons slide along local Z. The dock crane rotates about local Z and its hoist assembly translates along Z.

For the animation pass, ground each contact in the actual shot. Keep planted feet in world space until lift-off, drive wheel rotation from signed travel distance, and use a shared attachment transform when a hand picks up an object. Check a still at contact and a frame on either side. Update the same cut and frame for an object handoff, the active rig, and the camera.
