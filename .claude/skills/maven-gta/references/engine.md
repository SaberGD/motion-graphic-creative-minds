# engine.py: the API a short's build.py uses

```python
sys.path.insert(0, r"C:/Users/Orbit/.claude/skills/maven-gta/city")
import engine as E
TL = E.use_timeline(HERE / "timeline.json")     # call first: sets frames/events for every helper
```

## Timeline (`timeline.json`)

```json
{"fps": 30, "frames": 870,
 "shots": [[1, "slot"], [70, "press"]],
 "events": {"press": 76, "impact": 299, "gate": 302},
 "cams": {"press": {"lens": 22, "space": "machine", "pos": [[1.25,-0.12,1.28],[1.15,-0.18,1.30]],
                    "look": [[0.25,-0.70,1.22],[0.25,-0.72,1.25]], "shake": [0, 0.03]}}}
```

- Frame = round(t × 30) + 1.
- **Shots:** each shot runs to the next shot's first frame. Key shots to the voice: a cut a few frames before the word it shows.
- **Events:** key them to words from `vo/timing.json`. An action lands on its word, for example the kick on "kick".
- **Cameras:** `space` is `machine` (`L`), `marina` (`Mw`), `pool` (`Pw`) or `world`. Each camera eases from `pos[0]` to `pos[-1]` while aiming `look`. `shake: [offset, amp]` adds a decaying shake from shot start + offset.

## Scene

| Call | Does |
|---|---|
| `E.setup_scene(name, prefix)` | factory scene: EEVEE, 16 samples, 1080×1920, JPEG 94, frames to `//frames/<prefix>####` |
| `E.append(scene, sets=[...], cast=[...], props=[...])` | appends kit collections, moves marina/pool to their offsets, returns `{collection name: collection}`. The soda prop is always loaded for `hero_machine` |
| `E.sky(scene)` | dusk world, sun disc, painted clouds, warm side sun, neon glow compositor |
| `E.cameras_from(scene, TL, extra={shot: fn(cam, f0, f1)})` | one camera per shot, bound to markers. Use `extra` for a hand-animated camera (tracking a walker) |
| `E.save_and_preview(scene, blend, frames)` | saves, then renders preview stills `out/preview/p-####.jpg` |

## Machine (arcade)

- `root, flap, group = E.hero_machine(scene, cols["PROP | Tide Soda Vending Machine"])` replaces the set's "Boardwalk soda 2" with an animatable copy.
- `E.animate_machine(root, flap)` adds the shudder at `events.impact` and opens the flap at `events.flap`. Add keys with `E.key_rot(flap, f, (rad, 0, 0))` to reopen it later (−88° is open).
- `E.bill_slot(group, root)` adds the bill slot and bezel under the selector.
- `E.animate_doors()` swings the arcade doors at `events.doors`.

## Rigs

```python
r = E.Rig(scene, "Hana", ctl)            # IK feet (world) + IK hands (rig-local), calibrated poles
r.place(Vector((x, y, 0)), heading)      # heading: E.heading_of(direction) ; E.FACE_MACHINE faces the machine
r.set_feet_rest(where, heading)          # plant both feet under the rig
r.key_all(f)                             # key rig, feet, hands at f
r.hands["R"].location = r.to_local(world_point)   # reach (wrist target; fingertips are ~0.1 m beyond)
r.bone_rot("Head", f, (x, y, z))         # radians; X = nod (negative looks down), Y = yaw
r.face(f, blink=, mouth=, eyes=)         # 0..1, 0..1, -1..1
E.blink(r, [frames])
last = E.walk(r, E.Path2([pts...]), f0, f1, step=9, swing=7)   # distance-driven walk with planted feet
```

- **Feet stay planted:** `walk` lands each foot where the hip will be and never slides. Read landing frames back for footstep sounds; they come every `step` frames from about f0+10.
- **Crouch:** lower the rig (`place(spot + (0, 0, -0.42))`) and keep the feet at ground with `set_feet_rest(spot)`.
- **Hand-held props:** take `hand_m = rig.matrix_world @ pose.bones["Hand.R"].matrix` at the grab frame and store `offset = hand_m.inverted() @ prop_world`. Then key `hand_m(f) @ offset` every frame. `build_full.animate_juno` and `animate_rami` show the full pattern.

## Effects

| Call | Notes |
|---|---|
| `E.can_gush(scene, group)` | 62 cans out of the hatch from `events.gate`: ballistic, bounce, roll, pile around the shins. Simulated about 170 frames, then held |
| `E.can_stream(group, protos, name, points, f0, f1, n, speed, seed, spread=, fall_off=, settle=, visible=(fa, fb))` | cans rolling on their side along a ground path, released f0..f1. `fall_off` drops them off the end, `settle` stops the last ones at given points, `visible` hides them outside a shot |
| `E.can_pile(group, protos, center, n_max, radius, height, seed)` | static heap, outer shell only (about 1000 cans for r 1.25, h 1.2). Show it with `E.show_between` |
| `protos = E.can_meshes(group)` | make once, then delete the protos after the last `new_can`/stream/pile (`bpy.data.objects.remove`) |
| `E.wrench(group)`, `E.dollar(group)`, `E.fruit_cart(group)` | props. The fruit cart sits at `build_full.CART_AT`; move it with `cart.location` |
| `E.show_between(objs, fa, fb)` | visible only in [fa, fb] |

## Must-dos

- **Render-time hiding:** `ctl.hide_render = True` for the IK empties collection.
- **Frame count:** set `scene.frame_end` (`save_and_preview` does it from the timeline).
- **Never leave a shot whose camera is behind the characters:** they face the machine and you see only backs. See production.md.
