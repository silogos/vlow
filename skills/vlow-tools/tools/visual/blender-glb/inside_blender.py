"""Runs inside Blender: prepare the scene, then export objects, animation, cameras and lights to one GLB file. Notes tell what a GLB cannot hold."""
import json
import runpy
import sys

import bpy

# what the GLB exporter reads from a material; anything else that feeds the surface is lost
KNOWN = {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL", "TEX_IMAGE", "NORMAL_MAP", "MAPPING", "UVMAP", "TEX_COORD", "SEPARATE_COLOR", "COMBINE_COLOR", "VERTEX_COLOR", "ATTRIBUTE",
         "EMISSION", "BSDF_TRANSPARENT", "MIX_SHADER", "ADD_SHADER", "RGB", "VALUE", "GROUP", "GROUP_INPUT", "GROUP_OUTPUT", "FRAME", "REROUTE", "MIX", "MATH", "BACKGROUND", "LIGHT_PATH"}


def linear(hex_color):
    """#RRGGBB -> Blender linear colour"""
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb] + [1]


def shape(o):
    """The points of a mesh as it looks now, to find meshes that change shape."""
    now = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    try:
        me = now.to_mesh()
    except RuntimeError:
        return None
    if me is None:
        return None
    n = len(me.vertices)
    out = [n] + [round(x, 4) for i in range(0, n, max(1, n // 60)) for x in me.vertices[i].co]
    now.to_mesh_clear()
    return out


req = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
sys.path.append(req["live"])
sys.dont_write_bytecode = True
if req["source"].endswith(".py"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps, scene.frame_start, scene.frame_end = req["fps"], 1, max(1, round(req["seconds"] * req["fps"]) + 1)
    runpy.run_path(req["source"], init_globals={"REQUEST": req, "COLORS": {k: linear(v) for k, v in req["colors"].items()}})
scene, notes = bpy.context.scene, []
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = req["width"], req["height"], 100
if req["source"].endswith(".py"):  # one frame more than an mp4, so the last second is complete. A .blend keeps its own speed and frames
    r.fps, r.fps_base, scene.frame_start, scene.frame_end = req["fps"], 1.0, 1, max(1, round(req["seconds"] * req["fps"]) + 1)

SOLID = ("MESH", "CURVE", "SURFACE", "FONT", "META")
first, middle, last = scene.frame_start, (scene.frame_start + scene.frame_end) // 2, scene.frame_end
seen = {o: [] for o in scene.objects if o.type in SOLID}
visible = {o: set() for o in seen}


def rigged(o):
    return (o.type == "MESH" and o.data.shape_keys is not None) or any(m.type == "ARMATURE" for m in o.modifiers)


# ---------- what a GLB cannot hold ----------
for f in (first, (first + middle) // 2, middle, (middle + last) // 2, last):
    scene.frame_set(f)
    for o in seen:
        visible[o].add(not (o.hide_render or o.hide_viewport))
        if visible[o] != {False} and not rigged(o):
            seen[o].append(shape(o))
drawn = [o for o in seen if True in visible[o]]
if not drawn:
    raise SystemExit("the Blender scene has no objects to export")
changing = sorted(o.name for o in drawn if any(s != seen[o][0] for s in seen[o]))
if changing:
    notes.append(f"the shape of these changes during the animation, which a GLB only keeps for bones and shape keys: {', '.join(changing[:12])}")
hiding = sorted(o.name for o in drawn if len(visible[o]) > 1)
if hiding:
    notes.append(f"these hide or appear during the animation, which a GLB does not keep, so they are always there: {', '.join(hiding[:12])}. Do it in the scene with show()")
for m in sorted({s.material for o in drawn for s in o.material_slots if s.material and s.material.use_nodes}, key=lambda m: m.name):
    odd = sorted({n.type.lower().replace("_", " ") for n in m.node_tree.nodes if n.type not in KNOWN})
    if odd:
        notes.append(f"material \"{m.name}\" uses nodes a GLB does not keep ({', '.join(odd)}). Turn it into a picture with bake() from the module live, or use a plain colour")
scene.frame_set(first)

# ---------- modifiers: applied where nothing depends on the original points ----------
deps = bpy.context.evaluated_depsgraph_get()
done = {}
for o in drawn:
    if o.type == "MESH" and o.modifiers and not rigged(o):
        key = o.data.name if o.data.users == 1 else o.name
        done[o] = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        done[o].name = key
    elif o.type == "MESH" and o.data.shape_keys and any(m.type != "ARMATURE" for m in o.modifiers):
        notes.append(f"\"{o.name}\" has shape keys, so its modifiers are not applied")
for o, mesh in done.items():
    o.modifiers.clear()
    o.data = mesh

# ---------- export ----------
for o in drawn:  # hidden only now, on the first frame
    o.hide_render = o.hide_viewport = False
op = bpy.ops.export_scene.gltf
known = {p.identifier for p in op.get_rna_type().properties}
want = dict(export_format="GLB", use_renderable=True, export_yup=True, export_cameras=True, export_lights=True, export_import_convert_lighting_mode="COMPAT", export_extras=True,
            export_animations=True, export_animation_mode="SCENE" if req["clips"] == "scene" else "ACTIONS", export_anim_scene_split_object=False, export_frame_range=req["clips"] == "scene",
            export_anim_slide_to_zero=True, export_force_sampling=True, export_morph=True, export_skins=True, export_optimize_animation_size=True)
op(filepath=req["out"], **{k: v for k, v in want.items() if k in known})
json.dump(notes, open(req["notes"], "w", encoding="utf-8"), ensure_ascii=False)
