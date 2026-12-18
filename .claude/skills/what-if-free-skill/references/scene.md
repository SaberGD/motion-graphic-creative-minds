# Last Bell • animation kit

Open workshop.html in Chrome to choose an actor, expression, facing, pose and background. Export actor PNG gives a transparent 1920 × 1080 cutout with a contact shadow. The shelf below the preview links each Blender source and transparent render. Open index.html to scrub the silent timeline. The final sound mix is separate.

## Source map

- rig.js draws two body builds with four colour and skin presets, 16 poses and six expressions. Change cast to recolour. Each pose stores torso lean in degrees, hip drop, head tilt, then local XY pairs for the far elbow, far hand, near elbow, near hand, far knee, far ankle, near knee and near ankle. The origin is the pelvis. Keep grounded ankles near 143 minus hip drop.
- sets.py builds 13 Blender 5.2 EEVEE files and their plates from geometry and materials. The school exterior, hall, classroom, rooftop and low rooftop view share sunset lighting. Props include the bus, car, passenger plane, desk with chair, locker, books, bag and bench. Open individual blend files for editing. Rebuilding sets.py overwrites those files, so keep custom edits under new names.
- fight.js evaluates pose keys, stages the cast, moves the camera and draws effects. The background geometry is rendered before compositing. Actors are articulated Canvas drawings. There are no Blender character armatures.
- style.md records the reference study. The ZIP excludes the reference videos, recorded audio and desktop libraries.

## Script engine interface

Write UTF-8 JSON following example.json (four seconds) or scene.json (full demo). Use seconds, 30 fps and a 1280 × 720 stage with Y increasing downward. The renderer scales it to 1080p. Use unique scene filenames for independent frame folders.

- duration gives total seconds. actors contains id (ash, brick, plum, moss), dir (1 right or -1 left), size and keys. Each key is [seconds, hipX, pose, expression, risePixels, rollDegrees]. The first key needs an expression. Later null expressions retain the last one. Omitted rise and roll default to zero. Use two identical pose keys to hold a pose. Feet rest at Y 571.
- shots entries are [seconds, centreX, centreY, zoom, endX, endY, endZoom, plate, optionalTiltDegrees]. Start at zero. Keep keys and shots sorted. Plate names are school, roof, low, classroom and hall. Set traffic false to stage actors on the school exterior.
- props entries are [assetName, centreX, centreY, width, facing, start, end]. The width includes transparent padding.
- hits is required and can be empty. Each entry is [seconds, x, y, strength]. Optional speed lists times for radial lines. dust entries are [seconds, x, direction] and arcs entries are [seconds, x, y, direction]. Leave walkOut unset for new scenes. It controls the closing steps in Last Bell.


Available poses are idle, guard, load, dash, jab, cross, block, duck, hit, kick, coil, fly, down, jump, bump and greet. Expressions are neutral, mad, hurt, shock, closed and smile.
