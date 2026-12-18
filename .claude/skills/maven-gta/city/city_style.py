"""Reusable EEVEE materials and props for Cartoon Short V2's coastal city."""

import math
from functools import cache

import bpy
from mathutils import Vector


PALETTE = {
    "ink": "27243E",
    "asphalt": "58516E",
    "concrete": "CBA9A3",
    "cream": "F8DBB8",
    "peach": "E38477",
    "mint": "70C9B7",
    "lavender": "998ED1",
    "glass": "43688D",
    "leaf": "377D74",
    "leaf_light": "70AB84",
    "bark": "905F67",
    "car": "E43966",
    "teal": "387F8A",
    "chrome": "B0DAE2",
    "skin": "B36B58",
    "marigold": "EEA959",
    "sign": "FF965D",
    "sign_cool": "8AE1DA",
}


def color(hex_code):
    def linear(value):
        return value / 12.92 if value < 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    return tuple(linear(int(hex_code[i:i + 2], 16) / 255) for i in (0, 2, 4))


@cache
def paint(name, tone=None, glow=0.0):
    """Create a three-band ink-and-paint material, or a flat emissive sign color."""
    base = color(tone or PALETTE[name])
    material = bpy.data.materials.new(name.replace("_", " ").title())
    material.diffuse_color = (*base, 1)
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    links.new(emission.outputs[0], output.inputs["Surface"])
    if glow:
        emission.inputs["Color"].default_value = (*base, 1)
        emission.inputs["Strength"].default_value = glow
        return material

    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    lighting = nodes.new("ShaderNodeShaderToRGB")
    ramp = nodes.new("ShaderNodeValToRGB")
    links.new(diffuse.outputs[0], lighting.inputs[0])
    links.new(lighting.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], emission.inputs["Color"])
    ramp.color_ramp.interpolation = "CONSTANT"
    shadow, key = ramp.color_ramp.elements
    shadow.position = 0
    shadow.color = (*(base[i] * (0.51, 0.49, 0.68)[i] + (0.009, 0.006, 0.021)[i]
                      for i in range(3)), 1)
    mid = ramp.color_ramp.elements.new(0.18)
    mid.color = (*base, 1)
    key.position = 0.67
    key.color = (*(base[i] * (1.10, 1.03, 0.91)[i] + (0.075, 0.037, 0.016)[i]
                   for i in range(3)), 1)
    if name == "asphalt":
        coordinates = nodes.new("ShaderNodeTexCoord")
        grain = nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 7
        grain.inputs["Detail"].default_value = 2
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.15
        links.new(coordinates.outputs["Object"], grain.inputs["Vector"])
        links.new(ramp.outputs[0], mix.inputs[1])
        links.new(grain.outputs["Fac"], mix.inputs[2])
        links.new(mix.outputs[0], emission.inputs["Color"])
    return material


def mesh(group, name, vertices, faces, materials, face_materials=(), parent=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.parent = parent
    for material in materials:
        data.materials.append(material)
    for polygon, index in zip(data.polygons, face_materials):
        polygon.material_index = index
    return obj


def box(group, name, location, size, material, bevel=0, parent=None):
    x, y, z = (side / 2 for side in size)
    vertices = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
                (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    faces = [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5),
             (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    obj = mesh(group, name, vertices, faces, [material], parent=parent)
    obj.location = location
    if bevel:
        rounding = obj.modifiers.new("Rounded edges", "BEVEL")
        rounding.width = bevel
        rounding.segments = 2
    return obj


def pivot(group, name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    group.objects.link(obj)
    obj.parent = parent
    obj.location = location
    return obj


def stroke(group, name, points, radius, material, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    curve.use_fill_caps = True
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for point, value in zip(line.points, points):
        point.co = (*value, 1)
    obj = bpy.data.objects.new(name, curve)
    group.objects.link(obj)
    obj.parent = parent
    curve.materials.append(material)
    return obj


def tube(group, name, start, end, radius_start, radius_end, material, parent=None, sides=12):
    start, end = Vector(start), Vector(end)
    axis = (end - start).normalized()
    basis = axis.cross(Vector((0, 1, 0))).normalized()
    if basis.length_squared < 0.1:
        basis = axis.cross(Vector((1, 0, 0))).normalized()
    second = axis.cross(basis)
    vertices = []
    for center, radius in ((start, radius_start), (end, radius_end)):
        for step in range(sides):
            angle = math.tau * step / sides
            vertices.append(center + radius * (math.cos(angle) * basis + math.sin(angle) * second))
    faces = [tuple(reversed(range(sides))), tuple(range(sides, sides * 2))]
    for index in range(sides):
        following = (index + 1) % sides
        faces.append((index, following, following + sides, index + sides))
    return mesh(group, name, vertices, faces, [material], parent=parent)


def oval(group, name, location, size, material, parent=None):
    # Share the immutable sphere mesh among parts with the same paint. Position,
    # scale and animation still belong to each part.
    mesh_name = f"Coastal oval | {material.name}"
    data = bpy.data.meshes.get(mesh_name)
    if data is None:
        base_name = "Coastal oval | unpainted template"
        base = bpy.data.meshes.get(base_name)
        if base is None:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12)
            template = bpy.context.object
            base = template.data
            base.name = base_name
            for polygon in base.polygons:
                polygon.use_smooth = True
            bpy.data.objects.remove(template, do_unlink=True)
        data = base.copy()
        data.name = mesh_name
        data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.scale = size
    return obj


def lettering(group, text, location, size, material, rotation=(math.pi / 2, 0, 0), parent=None):
    data = bpy.data.curves.new(text, "FONT")
    data.body = text
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size
    data.space_character = 1.18
    data.extrude = 0.006
    data.materials.append(material)
    obj = bpy.data.objects.new(text, data)
    group.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def palm(group, location, height, lean, phase):
    """Make a segmented trunk and a separately animatable crown of inked fronds."""
    x, y, z = location
    crown = pivot(group, "Palm crown", (x + lean, y, z + height))
    previous = Vector(location)
    for index in range(1, 13):
        t = index / 12
        point = Vector((x + lean * t * t, y, z + height * t))
        radius = (0.22 - 0.095 * t) * (height / 6) ** 0.5
        tube(group, "Trunk", previous, point, radius * 1.15, radius, paint("bark"), sides=9)
        edge = point.lerp(previous, 0.2)
        tube(group, "Palm ring", edge, point, radius * 1.055, radius * 1.07,
             paint("bark_ring", "6A4B5C"), sides=9)
        previous = point
    oval(group, "Crown base", (0, 0, 0.05), (0.31, 0.31, 0.26), paint("leaf"), crown)

    for index in range(9):
        angle = phase + math.tau * index / 9
        direction = Vector((math.cos(angle), math.sin(angle), 0))
        across = Vector((-direction.y, direction.x, 0))
        length = height * (0.37 + 0.055 * math.sin(index * 4.3))
        lift = 0.95 - 0.24 * (index % 4)
        ribs = []
        for step in range(15):
            t = step / 14
            ribs.append(direction * (length * t) + Vector((0, 0, 0.09 + lift * math.sin(math.pi * t) - 0.76 * t * t)))
        vertices, faces, slots = [], [], []
        for step in range(1, 13):
            t = step / 14
            width = (0.28 + 0.05 * (index % 3)) * math.sin(math.pi * t) ** 0.75
            for side in (-1, 1):
                edge = ribs[step + 1] + across * width * side + Vector((0, 0, -0.10))
                slot = len(vertices)
                vertices.extend((ribs[step - 1], ribs[step], edge, edge.lerp(ribs[step + 2], 0.43)))
                faces.append((slot, slot + 1, slot + 3, slot + 2) if side == -1
                             else (slot + 2, slot + 3, slot + 1, slot))
                slots.append((step + index + int(side > 0)) % 3 == 0)
        mesh(group, "Cut palm leaflets", vertices, faces, [paint("leaf"), paint("leaf_light")], slots, crown)
        stroke(group, "Palm midrib", ribs, 0.021, paint("leaf_light"), crown)
    return crown
