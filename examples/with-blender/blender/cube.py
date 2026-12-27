"""A turning cube. Blender starts from an empty scene; size, fps and animation length come from video.json.
COLORS holds the colours of the project's theme. The background is the card colour automatically."""
import math

import bpy

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16  # raise it for a smoother result


def material(name, color, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = color
    node.inputs["Roughness"].default_value = 0.45
    node.inputs["Emission Color"].default_value = color
    node.inputs["Emission Strength"].default_value = glow
    return m


bpy.ops.mesh.primitive_cube_add(size=2)
cube = bpy.context.object
cube.data.materials.append(material("fill", COLORS["accent-2"]))
bevel = cube.modifiers.new("corner", "BEVEL")
bevel.width, bevel.segments = 0.12, 5
cube.rotation_euler = (0.4, 0, 0)
cube.keyframe_insert("rotation_euler", frame=scene.frame_start)
cube.rotation_euler = (0.4, 0, math.tau)
cube.keyframe_insert("rotation_euler", frame=scene.frame_end)

bpy.ops.mesh.primitive_torus_add(major_radius=2.3, minor_radius=0.035, major_segments=96, rotation=(0.35, 0.2, 0))
bpy.context.object.data.materials.append(material("ring", COLORS["accent-1"], 0.3))

for place, power, size in (((4, -5, 6), 700, 4), ((-5, -3, 1), 250, 5)):
    lamp = bpy.data.lights.new("lamp", "AREA")
    lamp.energy, lamp.size = power, size
    obj = bpy.data.objects.new("lamp", lamp)
    obj.location = place
    obj.rotation_euler = (-obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(obj)

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
camera.location = (0, -8.5, 2.6)
camera.rotation_euler = (-camera.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(camera)
scene.camera = camera
