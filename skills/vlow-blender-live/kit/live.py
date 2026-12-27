"""Helpers for Blender scripts whose result is drawn live. The tool blender-glb puts this folder on the path: `from live import *`.
Optional: any way of building a model in Blender works."""
import math

import bpy
import numpy as np
from mathutils import Matrix


def _node(tree, kind):
    return next((n for n in tree.nodes if n.type == kind), None)


def material(name, color, rough=0.5, metal=0.0, glow=0.0, coat=0.0):
    """A plain material every part of which survives the export. color: COLORS["accent-1"] or (r, g, b, 1), linear."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    inputs = _node(m.node_tree, "BSDF_PRINCIPLED").inputs
    inputs["Base Color"].default_value, inputs["Roughness"].default_value, inputs["Metallic"].default_value = color, rough, metal
    inputs["Emission Color"].default_value, inputs["Emission Strength"].default_value = color, glow
    inputs["Coat Weight"].default_value = coat
    return m


def camera(name, pos, target, lens=50, parent=None):
    """A camera at `pos` looking at `target`, a point or an object. With an object it keeps following it. Animate it like any object."""
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    c.data.lens, c.data.clip_start, c.data.clip_end, c.location, c.parent = lens, 0.05, 900, pos, parent
    scene = bpy.context.scene
    scene.collection.objects.link(c)
    if not isinstance(target, bpy.types.Object):
        point, target = target, bpy.data.objects.new(name + " target", None)
        target.location, target.parent = point, parent
        scene.collection.objects.link(target)
    t = c.constraints.new("TRACK_TO")
    t.target, t.track_axis, t.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
    scene.camera = scene.camera or c
    return c


def key(o, path, *points, line=False):
    """key(o, "location", (0.0, (0, 0, 0)), (1.5, (4, 0, 0))): keyframes in seconds. line: constant speed instead of easing."""
    scene = bpy.context.scene
    for t, value in points:
        setattr(o, path, value)
        o.keyframe_insert(path, frame=1 + t * scene.render.fps)
    action, slot = o.animation_data.action, getattr(o.animation_data, "action_slot", None)
    curves = action.layers[0].strips[0].channelbag(slot).fcurves if slot else action.fcurves
    for c in curves:
        if c.data_path == path:
            for k in c.keyframe_points:
                k.interpolation = "LINEAR" if line else "BEZIER"


def bake(objects, size=1024, light=False, samples=16):
    """Turn what only Blender can calculate into pictures on the objects, before the export.

    light=False: procedural colour, roughness and bumps become pictures; the light stays live.
    light=True: colour together with all light and soft shadows becomes one picture. For things that do not move, such as a room or the ground;
    the live light no longer changes them. Raise `samples` until the picture has no noise."""
    scene = bpy.context.scene
    old, scene.render.engine = scene.render.engine, "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.render.bake.margin = samples if light else 1, False, 8
    for o in objects if isinstance(objects, (list, tuple)) else [objects]:
        _bake(o, size, light)
    scene.render.engine = old


def _bake(o, size, light):
    view = bpy.context.view_layer
    for x in view.objects:
        x.select_set(False)
    o.select_set(True)
    view.objects.active = o
    if o.type != "MESH" or o.modifiers:
        bpy.ops.object.convert(target="MESH")
    if o.data.users > 1:
        o.data = o.data.copy()
    uv = o.data.uv_layers.new(name="live")
    if uv is None:
        raise SystemExit(f"\"{o.name}\" already has 8 UV maps, bake() needs one more")
    o.data.uv_layers.active = uv
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    mats = [s.material for s in o.material_slots if s.material]
    if not mats:
        raise SystemExit(f"\"{o.name}\" has no material to bake")
    if not light:  # this object's own copies, because baking the colour rewires them
        for s in o.material_slots:
            s.material = s.material and s.material.copy()
        mats = [s.material for s in o.material_slots if s.material]
    surfaces = [_node(m.node_tree, "BSDF_PRINCIPLED") for m in mats]
    if not light and None in surfaces:
        raise SystemExit(f"bake() needs a Principled BSDF in every material of \"{o.name}\", or light=True")

    def picture(part, kind, data, **more):
        image = bpy.data.images.new(f"{o.name} {part}", size, size, alpha=False, is_data=data)
        for m in mats:
            n = m.node_tree.nodes.new("ShaderNodeTexImage")
            n.image, m.node_tree.nodes.active = image, n
        bpy.ops.object.bake(type=kind, uv_layer="live", use_clear=True, **more)
        image.pack()
        return image

    pictures = {}
    if light:
        pictures["color"] = picture("light", "COMBINED", False)
    else:
        for part, socket, kind in (("rough", "Roughness", "ROUGHNESS"), ("bumps", "Normal", "NORMAL")):
            if any(p.inputs[socket].is_linked for p in surfaces):
                pictures[part] = picture(part, kind, True)
        for m, p in zip(mats, surfaces):  # the colour alone, also of metal: shown as light for a moment
            glow, out, base = m.node_tree.nodes.new("ShaderNodeEmission"), _node(m.node_tree, "OUTPUT_MATERIAL"), p.inputs["Base Color"]
            glow.inputs["Color"].default_value = base.default_value
            if base.is_linked:
                m.node_tree.links.new(base.links[0].from_socket, glow.inputs["Color"])
            m.node_tree.links.new(glow.outputs[0], out.inputs["Surface"])
        pictures["color"] = picture("color", "EMIT", False)

    plain = [None if p is None else {k: p.inputs[k].default_value for k in ("Roughness", "Metallic")} for p in surfaces]
    m = bpy.data.materials.new(o.name)
    m.use_nodes = True
    tree, out = m.node_tree, _node(m.node_tree, "OUTPUT_MATERIAL")
    surface = _node(tree, "BSDF_PRINCIPLED")

    def texture(image):
        n = tree.nodes.new("ShaderNodeTexImage")
        n.image = image
        return n.outputs["Color"]

    if light:
        shine = tree.nodes.new("ShaderNodeEmission")  # the exporter turns a bare Emission into a material without live light
        tree.links.new(texture(pictures["color"]), shine.inputs["Color"])
        tree.links.new(shine.outputs[0], out.inputs["Surface"])
        tree.nodes.remove(surface)
    else:
        surface.inputs["Roughness"].default_value, surface.inputs["Metallic"].default_value = plain[0]["Roughness"], plain[0]["Metallic"]
        tree.links.new(texture(pictures["color"]), surface.inputs["Base Color"])
        if "rough" in pictures:
            split = tree.nodes.new("ShaderNodeSeparateColor")
            tree.links.new(texture(pictures["rough"]), split.inputs[0])
            tree.links.new(split.outputs[1], surface.inputs["Roughness"])
        if "bumps" in pictures:
            bumps = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(texture(pictures["bumps"]), bumps.inputs["Color"])
            tree.links.new(bumps.outputs[0], surface.inputs["Normal"])
    o.data.materials.clear()
    o.data.materials.append(m)
    for layer in [l for l in o.data.uv_layers if l.name != "live"]:
        o.data.uv_layers.remove(layer)


# ---------- many objects as one ----------
_colours, _kept = {}, {}  # material -> its colour as light, for baking; material -> what the model keeps of it


def merge(objects, name, to=None, detail=0.0):
    """Join objects into one, and keep the calculated colour of every material in the points of the mesh. No pictures, so it is quick and the file stays small.

    A set of a thousand objects draws many times faster this way. Every material stays separate under its own name. Fine bumps from a Noise Texture are kept as `grain`.
    A picture that is plugged straight into Base Color stays a picture, wherever its coordinates come from, so cloth patterns and tiles stay sharp.
    Other patterns are as fine as the mesh: use bake() when that is too coarse. detail: distance between points on large flat faces, such as walls and ground, so their stains are kept;
    a function of the place, such as lambda p: max(0.12, p.length * 0.05), saves points far away.
    to: the empty or object the result belongs to; its own axes are used, so the scene can put the part on a moving pivot. The originals are removed."""
    view, scene = bpy.context.view_layer, bpy.context.scene
    objects = [o for o in objects if o.type in ("MESH", "CURVE", "SURFACE", "FONT", "META")]
    view.update()
    if detail:
        for o in objects:
            if o.type == "MESH" and len(o.data.polygons) < 500:
                _divide(o, detail)
    view.update()
    deps, home, made = bpy.context.evaluated_depsgraph_get(), to.matrix_world.inverted() if to else Matrix(), []
    for o in objects:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        if not me or not me.polygons:
            continue
        place = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", place)
        me.attributes.new("live_rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", place)  # where the point was in its own object, for the patterns
        m = home @ o.matrix_world
        me.transform(m)
        if m.determinant() < 0:
            me.flip_normals()
        if not me.materials or None in list(me.materials):
            raise SystemExit(f"merge(): \"{o.name}\" has no material")
        made.append(bpy.data.objects.new(name, me))
        scene.collection.objects.link(made[-1])
    if not made:
        raise SystemExit(f"merge(): nothing to join for \"{name}\"")
    for o in objects:
        bpy.data.objects.remove(o)
    view.update()
    for x in scene.objects:
        x.select_set(x in made)
    view.objects.active = made[0]
    if len(made) > 1:
        bpy.ops.object.join()
    o = view.objects.active
    o.name = o.data.name = name
    for old in list(o.data.color_attributes):
        o.data.color_attributes.remove(old)
    o.data.color_attributes.new("live_color", "BYTE_COLOR", "POINT")
    o.data.color_attributes.active_color_index = 0
    used = [s.material for s in o.material_slots]
    old, scene.render.engine, scene.cycles.samples = scene.render.engine, "CYCLES", 1
    for s, m in zip(o.material_slots, used):
        s.material = _colour(m)
    bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
    if any(_picture(m) for m in used):
        _coordinates(o, used)
    else:
        for u in list(o.data.uv_layers):
            o.data.uv_layers.remove(u)
    scene.render.engine = old
    for s, m in zip(o.material_slots, used):
        s.material = _keep(m)
    o.data.attributes.remove(o.data.attributes["live_rest"])
    return o


def _picture(m):
    """The Image Texture that is plugged straight into the Base Color, or None"""
    p = _node(m.node_tree, "BSDF_PRINCIPLED")
    n = p.inputs["Base Color"].links[0].from_node if p and p.inputs["Base Color"].is_linked else None
    return n if n and n.type == "TEX_IMAGE" and n.image else None


def _coordinates(o, used):
    """Turn the calculated coordinates of every picture into a normal UV map, one for the whole object"""
    me, far = o.data, 100.0  # a bake cannot hold negative numbers
    spot = me.color_attributes.new("live_spot", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = spot
    for s, m in zip(o.material_slots, used):
        s.material = _colour(m, far)
    bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
    n = len(me.loops)
    a, slot, start, count = np.empty(n * 4, np.float32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    me.color_attributes["live_spot"].data.foreach_get("color", a)
    for k, v in (("material_index", slot), ("loop_start", start), ("loop_total", count)):
        me.polygons.foreach_get(k, v)
    uv = a.reshape(-1, 4)[:, :2] - far
    for i, m in enumerate(used):
        g = _picture(m)
        if g and any(q.type == "MATH" and q.operation == "ARCTAN2" for q in m.node_tree.nodes):  # wraps around: faces across the seam belong to one side
            mine = np.flatnonzero(slot == i)
            turn = np.ptp(np.concatenate([uv[start[f]:start[f] + count[f], 0] for f in mine])) if len(mine) else 0
            for f in mine:
                r = slice(start[f], start[f] + count[f])
                u = uv[r, 0]
                if np.ptp(u) > turn / 2:
                    uv[r, 0] = np.where(u < u.max() - turn / 2, u + turn, u)
    me.color_attributes.remove(me.color_attributes["live_spot"])
    for u in list(me.uv_layers):
        me.uv_layers.remove(u)
    me.uv_layers.new(name="live_uv").data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.color_attributes.active_color = me.color_attributes["live_color"]


def _divide(o, step):
    """More points on edges longer than `step`, before the modifiers"""
    import bmesh
    world = o.matrix_world.copy()

    def long(e):
        a, b = (world @ v.co for v in e.verts)
        return (a - b).length > (step((a + b) / 2) if callable(step) else step)
    m = bmesh.new()
    m.from_mesh(o.data)
    many = len(m.verts)
    for _ in range(12):
        edges = [e for e in m.edges if long(e)]
        if not edges or len(m.verts) > 60000:
            break
        bmesh.ops.subdivide_edges(m, edges=edges, cuts=1, use_grid_fill=True)
    if len(m.verts) > many:
        if o.data.users > 1:
            o.data = o.data.copy()
        m.to_mesh(o.data)
    m.free()


def _colour(m, spot=0):
    """A copy of the material that shines with its base colour, with patterns that stay where they were before joining. spot: shine with the coordinates of its picture, plus this number"""
    if (m, spot) not in _colours:
        c = m.copy()
        t, link = c.node_tree, c.node_tree.links.new
        p, out = _node(t, "BSDF_PRINCIPLED"), _node(t, "OUTPUT_MATERIAL")
        if not p:
            raise SystemExit(f"merge() needs a Principled BSDF in the material \"{m.name}\"")
        for n in [n for n in t.nodes if n.type == "TEX_COORD"]:
            rest = t.nodes.new("ShaderNodeAttribute")
            rest.attribute_name = "live_rest"
            for l in [l for l in t.links if l.from_node == n and l.from_socket.name == "Object"]:
                link(rest.outputs["Vector"], l.to_socket)
        glow, base = t.nodes.new("ShaderNodeEmission"), p.inputs["Base Color"]
        glow.inputs["Color"].default_value = base.default_value
        g = _picture(c)
        if g and spot:
            plus = t.nodes.new("ShaderNodeVectorMath")
            plus.inputs[1].default_value = (spot, spot, 0)
            link(g.inputs["Vector"].links[0].from_socket if g.inputs["Vector"].is_linked else t.nodes.new("ShaderNodeUVMap").outputs[0], plus.inputs[0])
            link(plus.outputs[0], glow.inputs["Color"])
        elif g or spot:  # the picture keeps its own colours, so its points stay white
            glow.inputs["Color"].default_value = (1, 1, 1, 1)
        elif base.is_linked:
            link(base.links[0].from_socket, glow.inputs["Color"])
        link(glow.outputs[0], out.inputs["Surface"])
        _colours[m, spot] = c
    return _colours[m, spot]


def grain(m):
    """Fine bumps of a material made with Noise Texture and Bump -> [strength, size], or None. As a custom property "grain" of a material the scene draws them."""
    p = _node(m.node_tree, "BSDF_PRINCIPLED")
    bump = p.inputs["Normal"].links[0].from_node if p and p.inputs["Normal"].is_linked else None
    noise = bump.inputs["Height"].links[0].from_node if bump and bump.type == "BUMP" and bump.inputs["Height"].is_linked else None
    if not noise or noise.type != "TEX_NOISE":
        return None
    size = noise.inputs["Scale"].default_value
    slope = bump.inputs["Distance"].default_value * size
    return [round(bump.inputs["Strength"].default_value * slope / math.sqrt(1 + slope * slope), 4), size]


def _keep(m):
    if m not in _kept:
        name, p = m.name, _node(m.node_tree, "BSDF_PRINCIPLED")
        m.name = name + " source"
        k = bpy.data.materials.new(name)
        k.use_nodes = True
        q, g = _node(k.node_tree, "BSDF_PRINCIPLED"), _picture(m)
        points = k.node_tree.nodes.new("ShaderNodeTexImage" if g else "ShaderNodeVertexColor")
        if g:
            points.image, points.extension, points.interpolation = g.image, g.extension, g.interpolation
        else:
            points.layer_name = "live_color"
        k.node_tree.links.new(points.outputs["Color"], q.inputs["Base Color"])
        for i in ("Roughness", "Metallic", "Emission Color", "Emission Strength", "Alpha", "Coat Weight"):
            q.inputs[i].default_value = p.inputs[i].default_value
        if grain(m):
            k["grain"] = grain(m)
        _kept[m] = k
    return _kept[m]
