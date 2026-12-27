"""A toy steam engine on a wooden table. The tool blender-glb saves it as a GLB; the scene decides when it drives and how it looks.
Animation, 4 seconds: the engine rolls forward at constant speed. x is forward, y away from the camera, z up."""
import math

import bpy
from live import bake, camera, key, material
from mathutils import Matrix, Vector

SPEED, SECONDS, R = 1.6, REQUEST["seconds"], 0.42
scene = bpy.context.scene

red, dark, brass, cream = (material(n, c, *look) for n, c, look in (
    ("Paint", COLORS["accent-1"], (0.32, 0, 0, 0.6)), ("Iron", (0.02, 0.022, 0.026, 1), (0.42, 0.6)),
    ("Brass", (0.75, 0.42, 0.12, 1), (0.24, 1.0)), ("Cream", (0.78, 0.69, 0.52, 1), (0.45,))))


def put(name, mat, parent, pos=(0, 0, 0), turn=(0, 0, 0), corner=0.0, smooth=True):
    o = bpy.context.object
    o.name, o.location, o.rotation_euler, o.parent = name, pos, [math.radians(a) for a in turn], parent
    o.data.materials.append(mat)
    if corner:
        b = o.modifiers.new("corner", "BEVEL")
        b.width, b.segments, b.limit_method = corner, 4, "ANGLE"
    if smooth:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
        o.modifiers.new("flat", "WEIGHTED_NORMAL").keep_sharp = True  # large faces stay flat next to round corners
    return o


def box(name, size, mat, parent, pos, corner=0.04, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    bpy.context.object.data.transform(Matrix.Diagonal((*size, 1)))
    return put(name, mat, parent, pos, turn, corner)


def tube(name, r, length, mat, parent, pos, turn=(0, 0, 0), top=None, corner=0.02):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r if top is None else top, depth=length)
    return put(name, mat, parent, pos, turn, corner)


def ring(name, r, thick, mat, parent, pos, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=64, minor_segments=16)
    return put(name, mat, parent, pos, turn)


engine = bpy.data.objects.new("Engine", None)
scene.collection.objects.link(engine)
ALONG, ACROSS = (0, 90, 0), (90, 0, 0)

# ---------- body ----------
box("Frame", (3.5, 0.95, 0.2), dark, engine, (0, 0, 0.62), 0.05)
tube("Boiler", 0.56, 2.0, red, engine, (0.55, 0, 1.24), ALONG, corner=0.05)
tube("Smokebox", 0.6, 0.45, dark, engine, (1.6, 0, 1.24), ALONG, corner=0.06)
tube("Door", 0.44, 0.08, dark, engine, (1.86, 0, 1.24), ALONG, corner=0.03)
ring("Door ring", 0.45, 0.025, brass, engine, (1.87, 0, 1.24), ALONG)
tube("Door knob", 0.07, 0.1, brass, engine, (1.94, 0, 1.24), ALONG, corner=0.03)
for i, x in enumerate((-0.1, 0.5, 1.1)):
    ring(f"Band {i}", 0.565, 0.022, brass, engine, (x, 0, 1.24), ALONG)
tube("Chimney", 0.17, 0.62, dark, engine, (1.6, 0, 2.05), top=0.2)
ring("Chimney rim", 0.21, 0.05, brass, engine, (1.6, 0, 2.36))
tube("Dome", 0.24, 0.3, brass, engine, (0.55, 0, 1.86), top=0.2, corner=0.12)
box("Cab", (1.05, 1.16, 1.3), red, engine, (-1.05, 0, 1.35), 0.06)
box("Roof", (1.4, 1.4, 0.12), cream, engine, (-1.05, 0, 2.08), 0.05)
for i, side in enumerate((-1, 1)):
    box(f"Window {i}", (0.56, 0.04, 0.48), dark, engine, (-1.05, side * 0.58, 1.6), 0.05)
    ring(f"Buffer {i}", 0.1, 0.05, brass, engine, (1.86, side * 0.34, 0.62), ALONG)
box("Bumper", (0.14, 1.2, 0.26), red, engine, (1.78, 0, 0.62), 0.04)
tube("Lamp", 0.13, 0.2, brass, engine, (1.86, 0, 1.92), ALONG, corner=0.03)

# ---------- wheels: turning exactly as far as the engine rolls ----------
turns = SPEED * SECONDS / R
for i, x in enumerate((-1.05, 0.05, 1.15)):
    axle = bpy.data.objects.new(f"Axle {i}", None)
    scene.collection.objects.link(axle)
    axle.parent, axle.location = engine, (x, 0, R)
    for side in (-1, 1):
        y = side * 0.62
        ring("Tyre", R - 0.05, 0.05, dark, axle, (0, y, 0), ACROSS)
        tube("Hub", 0.1, 0.14, brass, axle, (0, y, 0), ACROSS)
        for k in range(8):
            a = k * math.tau / 8
            box("Spoke", (R - 0.1, 0.05, 0.045), red, axle, (math.cos(a) * R * 0.45, y, math.sin(a) * R * 0.45), 0.012, (0, -math.degrees(a), 0))
        tube("Pin", 0.045, 0.16, brass, axle, (0, side * 0.7, 0.22), ACROSS)
    key(axle, "rotation_euler", (0, (0, 0, 0)), (SECONDS, (0, turns, 0)), line=True)
for side in (-1, 1):  # the rod joins the pins, so it goes round without turning
    rod = box("Rod", (2.4, 0.05, 0.09), brass, engine, (0.05, side * 0.76, R + 0.22), 0.02)
    for n in range(int(SECONDS * 30) + 1):
        a = turns * n / (SECONDS * 30)
        rod.location = (0.05 + 0.22 * math.sin(a), side * 0.76, R + 0.22 * math.cos(a))
        rod.keyframe_insert("location", frame=1 + n)
key(engine, "location", (0, (0, 0, 0.13)), (SECONDS, (SPEED * SECONDS, 0, 0.13)), line=True)

# ---------- track and table ----------
LENGTH = 40
for side in (-1, 1):
    box("Rail", (LENGTH, 0.09, 0.09), dark, None, (6, side * 0.62, 0.085), 0.02)
sleeper = box("Sleeper", (0.26, 1.75, 0.08), cream, None, (0, 0, 0.0), 0.02)
sleeper["note"] = "one is enough: the scene repeats it with copies()"

table = box("Table", (LENGTH, 16, 0.4), material("Wood", (0.5, 0.3, 0.15, 1), 0.45), None, (6, 3, -0.24), 0)
tree = table.data.materials[0].node_tree  # wood grain exists only as Blender nodes, so bake() turns it into a picture
surface = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
place, stretch, grain, tint = (tree.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
stretch.inputs["Scale"].default_value = (0.35, 5.0, 1.0)
grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value, grain.inputs["Distortion"].default_value = 1.6, 8.0, 0.6
tint.color_ramp.elements[0].position, tint.color_ramp.elements[0].color = 0.32, (0.21, 0.095, 0.035, 1)
tint.color_ramp.elements[1].position, tint.color_ramp.elements[1].color = 0.7, (0.52, 0.29, 0.13, 1)
for a, b in ((place.outputs["Object"], stretch.inputs["Vector"]), (stretch.outputs[0], grain.inputs["Vector"]), (grain.outputs[0], tint.inputs["Fac"]), (tint.outputs["Color"], surface.inputs["Base Color"])):
    tree.links.new(a, b)
bake(table, 4096)

# ---------- camera: a slow move along the front, used by the scene as "Low" ----------
nose = bpy.data.objects.new("Nose", None)
scene.collection.objects.link(nose)
nose.location = (0.5, 0, 0.95)
low = camera("Low", (6.0, -7.4, 1.0), nose, 42)
key(low, "location", (0, (6.0, -7.4, 1.0)), (SECONDS, (7.4, -5.2, 1.9)))
