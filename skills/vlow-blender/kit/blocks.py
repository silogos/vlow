"""Block world: people, faces, houses, a room and objects made of studded blocks. All characters are original.
Usage: from blocks import *; setup(); then animate(function(t)). An example and the full list are in the vlow-blender skill.
The browser version, with the same function names: vlow-threejs skill, part "three-blocks". Characters face -y, towards the camera."""
import math
import random

import bpy

sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
BLOCK_COLORS = {
    "skin": "#F3B684", "orange": "#FF7A2E", "jeans": "#2E62B8", "hair": "#4A2A1A", "photon": "#FFC91F", "hat": "#FF5A36", "electron": "#3FD981", "electron2": "#1FA35C",
    "white": "#F7F7F2", "black": "#15181F", "gray": "#8D97A8", "gray2": "#4B5568", "grass": "#5CC04A", "brown": "#9A6236", "brown2": "#6E4123", "cream": "#FFE3AE", "red": "#E4483A",
    "blue": "#2F7DE1", "panel": "#1C3F8F", "panel2": "#12296A", "sky": "#7CC8FF", "purple": "#8A5BE0", "pink": "#FF77B0", "leaf": "#2F9E44", "road": "#FFE27A", "silicon": "#2A4E9E", "floor": "#D79A58", "wall": "#8FC7D9",
}
B = {}  # materials already made


# ---------- timing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(t, t0, duration):
    x = clamp((t - t0) / duration)
    return x * x * (3 - 2 * x)


def linear(t, t0, duration):
    return clamp((t - t0) / duration)


def spring(t, t0, duration=0.45):
    """0 -> 1 with a slight overshoot, for objects that appear or land"""
    x = clamp((t - t0) / duration)
    return 0.0 if x <= 0 else 1 - math.exp(-6 * x) * cos(11 * x) if x < 1 else 1.0


def keys(t, points):
    """[(seconds, value), ...] -> a value moving smoothly between them; values may be numbers or tuples"""
    if t <= points[0][0]:
        return points[0][1]
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t < t1:
            k = smooth(t, t0, t1 - t0)
            return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
    return points[-1][1]


def hop(t, t0, duration, height):
    x = (t - t0) / duration
    return 4 * height * x * (1 - x) if 0 < x < 1 else 0.0


# ---------- materials ----------
def rgba(h):
    rgb = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb] + [1]


def material(name, glow=0.0, material_key=None):
    k = material_key or (f"{name}!" if glow else name)
    if k not in B:
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        c = rgba(BLOCK_COLORS.get(name, name))
        n.inputs["Base Color"].default_value, n.inputs["Roughness"].default_value = c, 0.38
        n.inputs["Emission Color"].default_value, n.inputs["Emission Strength"].default_value = c, glow
        B[k] = m
    return B[k]


def material_inputs(k):
    return next(n for n in B[k].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs


# ---------- objects ----------
def attach(data, pos=(0, 0, 0), mat=None, parent=None, name="mesh"):
    o = bpy.data.objects.new(name, data)
    o.location, o.parent = pos, parent
    if mat:
        data.materials.append(material(mat) if isinstance(mat, str) else mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def pivot(pos=(0, 0, 0), parent=None):
    return attach(None, pos, None, parent, "pivot")


def box(size, pos, mat, parent=None, corner=0.05, studs=0):
    """studs = distance between studs on top, 0 for no studs"""
    x, y, z = (u / 2 for u in size)
    me = bpy.data.meshes.new("box")
    me.from_pydata([(a, b, c) for c in (-z, z) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))], [],
                   [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = attach(me, pos, mat, parent)
    if corner:
        b = o.modifiers.new("corner", "BEVEL")
        b.width, b.segments = min(corner, x, y, z), 3
        me.shade_smooth()
        o.modifiers.new("flat_normals", "WEIGHTED_NORMAL")
    if studs:
        v, f, r, h, n = [], [], studs * 0.3, studs * 0.18, 12
        for i in range(max(1, int(2 * x / studs + 1e-6))):
            for j in range(max(1, int(2 * y / studs + 1e-6))):
                cx = (i - (max(1, int(2 * x / studs + 1e-6)) - 1) / 2) * studs
                cy = (j - (max(1, int(2 * y / studs + 1e-6)) - 1) / 2) * studs
                k = len(v)
                v += [(cx + r * cos(a * 2 * pi / n), cy + r * sin(a * 2 * pi / n), z + dz) for dz in (-0.01, h) for a in range(n)]
                f += [tuple(range(k + n, k + 2 * n))] + [(k + a, k + (a + 1) % n, k + n + (a + 1) % n, k + n + a) for a in range(n)]
        m2 = bpy.data.meshes.new("studs")
        m2.from_pydata(v, [], f)
        attach(m2, (0, 0, 0), mat, o)
    return o


def ball(r, pos, mat, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r)
    o = bpy.context.object
    o.data.shade_smooth()
    o.data.materials.append(material(mat) if isinstance(mat, str) else mat)
    o.location, o.parent, o.scale = pos, parent, scale
    return o


def line(line_points, thickness, mat, parent=None, pos=(0, 0, 0)):
    c = bpy.data.curves.new("line", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", thickness, 3, True
    s = c.splines.new("POLY")
    s.points.add(len(line_points) - 1)
    for p, q in zip(s.points, line_points):
        p.co = (*q, 1)
    return attach(c, pos, mat, parent)


def text(content, size, pos, mat, parent=None, rotation=(90, 0, 0), thickness=0.04):
    c = bpy.data.curves.new("text", "FONT")
    c.body, c.size, c.extrude, c.offset, c.align_x, c.align_y = content, size, thickness, size * 0.025, "CENTER", "CENTER"
    o = attach(c, pos, mat, parent)
    o.rotation_euler = [rad(a) for a in rotation]
    return o


def show(o, yes):
    for x in (o, *o.children_recursive):
        x.hide_render = not yes


# ---------- faces and people ----------
class Face:
    """Eyes and mouth on the front of any object. s = face size"""
    def __init__(self, parent, pos, s=1.0, mat="black"):
        self.o = pivot(pos, parent)
        self.o.scale = (s, s, s)
        self.eyes = [ball(0.1, (x, 0, 0.1), mat, self.o, (0.75, 0.35, 1.15)) for x in (-0.17, 0.17)]
        self.glints = [ball(0.03, (x + 0.02, -0.04, 0.15), "white", self.o) for x in (-0.17, 0.17)]
        self.brows = [box((0.17, 0.05, 0.045), (x, -0.01, 0.29), mat, self.o, 0.015) for x in (-0.17, 0.17)]
        arc = lambda k: [(0.15 * cos(a), 0, k * 0.1 * sin(a)) for a in [pi * i / 10 for i in range(11)]]
        self.mouths = {"smile": line(arc(-1), 0.026, mat, self.o, (0, -0.01, -0.1)), "sad": line(arc(1), 0.026, mat, self.o, (0, -0.01, -0.2)),
                         "flat": line([(-0.12, 0, 0), (0.12, 0, 0)], 0.026, mat, self.o, (0, -0.01, -0.14)), "o": ball(0.09, (0, 0, -0.15), mat, self.o, (0.9, 0.35, 1.2))}
        self.set("smile")

    def set(self, mouth="smile", eyes=1.0, brows=0.0, look=(0, 0)):
        """eyes: 1 open, 0.1 closed. brows: degrees, positive = sad, negative = angry"""
        for k, o in self.mouths.items():
            o.scale = (0.9, 0.35, 1.2) if k == mouth == "o" else (1, 1, 1) if k == mouth else (0, 0, 0)
        for i, x in enumerate((-0.17, 0.17)):
            self.eyes[i].scale, self.eyes[i].location = (0.75, 0.35, 1.15 * eyes), (x + look[0], 0, 0.1 + look[1])
            self.glints[i].scale, self.glints[i].location = ([1 if eyes > 0.6 else 0] * 3), (x + 0.02 + look[0], -0.04, 0.14 + look[1])
            self.brows[i].rotation_euler = (0, rad(brows) * (-1 if i == 0 else 1), 0)


class Person:
    def __init__(self, skin="skin", shirt="orange", pants="jeans", pos=(0, 0, 0), scale=1.0, hair=None, hat=None, sign=None):
        self.o = pivot(pos)
        self.o.scale = (scale,) * 3
        self.body = pivot((0, 0, 1), self.o)
        box((1, 0.52, 1), (0, 0, 0.5), shirt, self.body, 0.05)
        self.head = pivot((0, 0, 1.0), self.body)
        box((0.76, 0.68, 0.7), (0, 0, 0.37), skin, self.head, 0.14)
        self.face = Face(self.head, (0, -0.345, 0.36))
        self.arms = [pivot((x, 0, 0.9), self.body) for x in (-0.75, 0.75)]
        self.legs = [pivot((x, 0, 0), self.body) for x in (-0.255, 0.255)]
        for p in self.arms:
            box((0.46, 0.48, 0.5), (0, 0, -0.16), shirt, p, 0.05)
            box((0.44, 0.46, 0.5), (0, 0, -0.64), skin, p, 0.05)
        for p in self.legs:
            box((0.48, 0.5, 1), (0, 0, -0.5), pants, p, 0.05)
        if hair:
            box((0.84, 0.76, 0.2), (0, 0.02, 0.76), hair, self.head, 0.05)
            box((0.84, 0.2, 0.5), (0, 0.32, 0.5), hair, self.head, 0.05)
            for x, z in ((-0.26, 0.92), (0.02, 0.96), (0.26, 0.9)):
                box((0.24, 0.4, 0.2), (x, -0.08, z), hair, self.head, 0.05)
        if hat:
            box((0.82, 0.76, 0.22), (0, 0, 0.78), hat, self.head, 0.06)
            box((0.7, 0.36, 0.07), (0, -0.5, 0.72), hat, self.head, 0.03)
        if sign == "–":   # negative charge
            box((0.5, 0.05, 0.15), (0, -0.27, 0.52), "white", self.body, 0.02)
        elif sign:
            text(sign, 0.62, (0, -0.28, 0.5), "white", self.body, thickness=0.02)
        self.rest = [(p, p.location.copy()) for p in (*self.arms, *self.legs, self.head)]

    def pose(self, body=(0, 0, 0), head=(0, 0, 0), arms=(0, 0), spread=(0, 0), legs=(0, 0), hips=1.0):
        """degrees. arms and legs: positive = forward. spread: arms away from the body. left first, then right"""
        for p, l in self.rest:
            p.location = l
        self.body.location = (0, 0, hips)
        self.body.rotation_euler, self.head.rotation_euler = [rad(a) for a in body], [rad(a) for a in head]
        for i, s in enumerate((1, -1)):
            self.arms[i].rotation_euler, self.legs[i].rotation_euler = (rad(-arms[i]), rad(s * spread[i] * (-1 if arms[i] > 90 else 1)), 0), (rad(-legs[i]), 0, 0)

    def run(self, t, speed=2.2, swing=55, panic=False, lean=-10):
        a = swing * sin(t * speed * 2 * pi)
        swing_arms = (165 + 20 * sin(t * 40), 165 + 20 * cos(t * 37)) if panic else (-a, a)
        self.pose(body=(-lean, 0, 0), arms=swing_arms, spread=(12, 12), legs=(a, -a), hips=1 + 0.07 * abs(sin(t * speed * 2 * pi)))

    def collapse(self, u, floor=0.0):
        """u = seconds since falling apart: the body drops, arms, legs and head fly off"""
        self.pose()
        g, z = 13.0, max(0.27, 1 - 6.5 * u * u)
        self.body.location, self.body.rotation_euler = (0, 0, z), (rad(-88 * clamp(u / 0.36)), 0, rad(14 * clamp(u / 0.36)))
        inverse = self.body.rotation_euler.to_matrix().inverted()
        for (p, l), (vx, vy, vz, r) in zip(self.rest, ((-2.2, -0.9, 3.2, 300), (2.4, -0.5, 3.6, -340), (-1.2, -1.5, 1.6, 200), (1.3, -1.4, 1.9, -160), (0.35, -1.7, 5.0, 330))):
            head = p is self.head
            w = min(u, 1.15 if head else 0.85)
            zz = max(0.03 if head else 0.24, 1 + l.z + vz * u - g / 2 * u * u)
            d = self.body.location.copy()
            p.location = inverse @ (type(d)((l.x + vx * w, vy * w, zz)) - d)
            rotation = type(self.body.rotation_euler)((rad(0 if head else r * w * 0.5), rad(360 * clamp(u / 0.7) if head else r * w), rad(20 * w)))
            p.rotation_euler = (inverse @ rotation.to_matrix()).to_euler()


# ---------- places ----------
def setup(sky="sky", ambient=0.75, sun=3.2, direction=(48, 0, 32)):
    s = bpy.context.scene
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            s.render.engine = e
            break
        except TypeError:
            pass
    s.eevee.taa_render_samples = 16
    s.world = bpy.data.worlds.new("sky")
    s.world.use_nodes = True
    # only the camera sees the sky colour; objects get neutral light so they do not turn blue
    nodes, link = s.world.node_tree.nodes, s.world.node_tree.links.new
    lamp, output = next(n for n in nodes if n.type == "BACKGROUND"), next(n for n in nodes if n.type == "OUTPUT_WORLD")
    backdrop, mix, rays = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeLightPath")
    link(rays.outputs["Is Camera Ray"], mix.inputs[0]); link(lamp.outputs[0], mix.inputs[1]); link(backdrop.outputs[0], mix.inputs[2]); link(mix.outputs[0], output.inputs[0])
    backdrop.inputs["Color"].default_value = rgba(BLOCK_COLORS.get(sky, sky))
    lamp.inputs["Color"].default_value = [0.55 + 0.45 * c for c in rgba(BLOCK_COLORS.get(sky, sky))[:3]] + [1]
    n = {"Color": backdrop.inputs["Color"], "Strength": lamp.inputs["Strength"], "Tint": lamp.inputs["Color"]}
    n["Strength"].default_value = ambient
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.angle, l.color = sun, rad(6), (1, 0.95, 0.87)
    o = attach(l)
    o.rotation_euler = [rad(a) for a in direction]
    c = bpy.data.cameras.new("camera")
    s.camera = attach(c, name="camera")
    return s, n, l


def aim(pos, target, lens=40, shake=0.0, t=0.0):
    from mathutils import Vector
    c = bpy.context.scene.camera
    g = [shake * sin(t * 71), 0, shake * cos(t * 83)]
    c.location = [a + b for a, b in zip(pos, g)]
    c.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens


def animate(fn):
    def h(s, *_):
        fn((s.frame_current - 1) / s.render.fps)
    bpy.app.handlers.frame_change_pre.append(h)
    fn(0.0)


def cloud(pos, s=1.0):
    o = pivot(pos)
    o.scale = (s,) * 3
    for x, z, w, h in ((0, 0, 2.6, 0.7), (-0.4, 0.5, 1.2, 0.7), (0.6, 0.35, 1, 0.5)):
        box((w, 0.9, h), (x, 0, z), "white", o, 0.12)
    return o


def tree(pos, s=1.0):
    o = pivot(pos)
    o.scale = (s,) * 3
    box((0.5, 0.5, 1.6), (0, 0, 0.8), "brown2", o)
    box((2, 2, 1.1), (0, 0, 2), "leaf", o, 0.08, 0.5)
    box((1.3, 1.3, 0.8), (0, 0, 2.95), "leaf", o, 0.08, 0.5)
    return o


def solar_panel(parent, pos=(0, 0, 0), w=3.2, h=2.0):
    o = pivot(pos, parent)
    box((w, 0.16, h), (0, 0, 0), "white", o, 0.05)
    k, b = 4, 3
    for i in range(k):
        for j in range(b):
            box((w / k - 0.1, 0.06, h / b - 0.1), ((i + 0.5) * w / k - w / 2, -0.09, (j + 0.5) * h / b - h / 2), "panel", o, 0.03)
    return o


class Sun:
    """A block sun with dark glasses, may have legs and arms"""
    def __init__(self, pos, s=1.0, limbs=False):
        self.o = pivot(pos)
        self.o.scale = (s,) * 3
        self.body = pivot((0, 0, 0), self.o)
        box((2, 1, 2), (0, 0, 0), material("photon", 0.75), self.body, 0.18)
        self.rays = pivot((0, 0.1, 0), self.body)
        for i in range(8):
            a = i * pi / 4
            r = box((0.34, 0.34, 0.6), (1.75 * sin(a), 0, 1.75 * cos(a)), material("orange", 0.6), self.rays, 0.06)
            r.rotation_euler = (0, a, 0)
        self.face = Face(self.body, (0, -0.52, 0), 2.1)
        for x in (-0.37, 0.37):
            box((0.66, 0.1, 0.44), (x, -0.62, 0.24), "black", self.body, 0.05)
        box((1.5, 0.08, 0.09), (0, -0.6, 0.42), "black", self.body, 0.02)
        self.legs, self.arms = [], []
        if limbs:
            for x in (-0.45, 0.45):
                p = pivot((x, 0, -0.95), self.body)
                box((0.4, 0.4, 1), (0, 0, -0.5), "orange", p)
                self.legs.append(p)
            for x in (-1.2, 1.2):
                p = pivot((x, -0.1, 0.1), self.body)
                box((0.36, 0.36, 1), (0, 0, -0.45), "orange", p)
                self.arms.append(p)


class Wallet:
    """A wallet that opens; only a moth inside"""
    def __init__(self, parent, pos, moths=1):
        self.o = pivot(pos, parent)
        self.sides = [pivot((0, 0, -0.25), self.o) for _ in range(2)]
        for p in self.sides:
            box((0.8, 0.07, 0.55), (0, 0, 0.27), "brown", p, 0.03)
        self.moths = []
        for _ in range(moths):
            n = pivot((0, 0, 0))
            box((0.09, 0.09, 0.26), (0, 0, 0), "brown2", n, 0.03)
            wings = [pivot((0, 0, 0), n) for _ in range(2)]
            for s, p in zip((-1, 1), wings):
                box((0.3, 0.04, 0.26), (s * 0.19, 0, 0.03), "cream", p, 0.02)
            self.moths.append((n, wings))

    def open(self, k, t, flying, origin):
        """k: 0 closed, 1 open. flying: seconds since the moth left"""
        for s, p in zip((-1, 1), self.sides):
            p.rotation_euler = (rad(s * 32 * k), 0, 0)
        for i, (n, wings) in enumerate(self.moths):
            u = flying - i * 0.25
            show(n, u > 0)
            n.location = (origin[0] + (0.7 * sin(u * 4 + i * 2) + 0.5 * u * (1 if i else -1)), origin[1] - 0.25, origin[2] + 0.3 + 0.95 * u + 0.15 * sin(u * 11))
            for s, p in zip((-1, 1), wings):
                p.rotation_euler = (0, rad(s * 55 * sin(t * 45)), 0)


class Room:
    """A room. light(k) sets the hanging lamp"""
    def __init__(self):
        box((13, 8, 0.4), (0, 1, -0.2), "floor", None, 0.03, 0.5)
        box((13, 0.4, 7), (0, 4.6, 3.3), "wall", None, 0.03)
        box((13, 0.42, 0.5), (0, 4.45, 0.25), "white", None, 0.05)
        box((2.6, 0.2, 2.1), (-3.6, 4.4, 3.3), "white")                      # night window
        box((2.3, 0.1, 1.8), (-3.6, 4.28, 3.3), material("#1B2A5C", 0.25), None, 0.02)
        box((0.14, 0.14, 1.8), (-3.6, 4.2, 3.3), "white"); box((2.3, 0.14, 0.14), (-3.6, 4.2, 3.3), "white")
        box((0.32, 0.08, 0.32), (-3.05, 4.2, 3.8), material("cream", 1.2), None, 0.05)
        box((3.4, 2, 0.6), (3.9, 3.1, 0.5), "brown", None, 0.06)            # bed
        box((3.3, 1.9, 0.4), (3.9, 3.1, 0.95), "red", None, 0.12); box((0.8, 1.5, 0.35), (5, 3.1, 1.25), "white", None, 0.12)
        box((0.25, 2, 1.7), (5.7, 3.1, 0.9), "brown2")
        box((1.5, 1.2, 0.18), (-4.6, 2.6, 1.35), "brown", None, 0.04)       # desk
        for x in (-5.2, -4):
            box((0.2, 1, 1.3), (x, 2.6, 0.65), "brown2")
        box((0.6, 0.5, 0.75), (-4.6, 2.6, 1.8), "purple"); box((1.7, 0.1, 1.2), (0.9, 4.38, 3.9), "cream", None, 0.03); box((0.9, 0.06, 0.6), (0.9, 4.3, 3.9), "pink", None, 0.03)
        self.cord = pivot((-1.6, 0.9, 6.8))
        box((0.07, 0.07, 1.5), (0, 0, -0.75), "black", self.cord, 0)
        box((0.5, 0.5, 0.25), (0, 0, -1.55), "gray2", self.cord, 0.05); box((1.3, 1.3, 0.35), (0, 0, -1.8), "red", self.cord, 0.08)
        ball(0.36, (0, 0, -2.1), material("#FFE9A8", 0.0, "bulb"), self.cord)
        l = bpy.data.lights.new("lamp", "POINT")
        l.color, l.shadow_soft_size = (1, 0.83, 0.55), 0.5
        self.lamp = l
        attach(l, (0, 0, -2.7), None, self.cord)

    def light(self, k):
        self.lamp.energy = 420 * k
        material_inputs("bulb")["Emission Strength"].default_value = 3.5 * k
