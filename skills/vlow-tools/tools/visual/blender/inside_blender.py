"""Runs inside Blender: prepare the scene, set the output size, render to PNG."""
import json
import runpy
import sys

import bpy


def linear(hex_color):
    """#RRGGBB -> Blender linear colour"""
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb] + [1]


req = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
if req["source"].endswith(".py"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps, scene.frame_start, scene.frame_end = req["fps"], 1, max(1, round(req["seconds"] * req["fps"]))
    scene.view_settings.view_transform = "Standard"  # colours match their hex codes
    runpy.run_path(req["source"], init_globals={"REQUEST": req, "COLORS": {k: linear(v) for k, v in req["colors"].items()}})
scene = bpy.context.scene
if not scene.world:  # soft ambient light
    scene.world = bpy.data.worlds.new("light")
    scene.world.use_nodes = True
    sky = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    sky.inputs["Color"].default_value, sky.inputs["Strength"].default_value = (1, 1, 1, 1), 0.35
if not scene.camera:
    raise SystemExit("the Blender scene has no camera (scene.camera)")
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = req["width"] // 2 * 2, req["height"] // 2 * 2, 100, req["fps"]
scene.frame_start, scene.frame_end = 1, max(1, round(req["seconds"] * req["fps"]))
if hasattr(r.image_settings, "media_type"):
    r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"
still = req["format"] == "png"
r.film_transparent = req["cutout"]
r.image_settings.color_mode = "RGBA" if r.film_transparent else "RGB"
r.filepath = req["frames"]
if still:
    scene.frame_set(int(req.get("frame", 1)))
    r.filepath += "0001.png"
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
