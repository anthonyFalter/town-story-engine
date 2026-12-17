"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import os
import random

import bmesh
import bpy

import sets as S

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)

    def glb(self, rel_path, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, color=None, rough=0.85, emit=0.0):
        """Import a CC0 .glb/.gltf model under assets/gltf/, sanitize non-mesh objects, and parent to self.root."""
        path = os.path.join(ROOT_DIR, rel_path)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        added = [o for o in bpy.data.objects if o not in before]
        holder = bpy.data.objects.new(self.name + "_glb", None)
        bpy.context.scene.collection.objects.link(holder)
        holder.parent = self.root
        holder.location = loc
        holder.rotation_euler = tuple(math.radians(a) for a in rot)
        holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
        mat_override = _m(color, rough, emit) if color else None
        for o in added:
            if o.type in ("LIGHT", "CAMERA", "SPEAKER"):
                bpy.data.objects.remove(o, do_unlink=True)
                continue
            if o.parent is None:
                o.parent = holder
            if mat_override and o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(mat_override)
        return holder


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def candy_red(k):
    """Bright red sour belt ribbon held upright with white sugar crystals (hand candy)."""
    k.box((0.52, 0.16, 1.35), (0, 0, 0.72), "#ef4444", rough=0.3, emit=0.55, bevel=0.05)
    k.box((0.54, 0.18, 0.42), (0, 0.06, 1.35), "#f87171", rot=(-22, 0, 0), rough=0.25, emit=0.45, bevel=0.04)
    for (x, z) in ((-0.15, 0.45), (0.14, 0.65), (-0.1, 0.9), (0.15, 1.1), (0.0, 1.3)):
        k.box((0.07, 0.2, 0.07), (x, 0.0, z), "#ffffff", emit=0.8, bevel=0.01)


def candy_yellow(k):
    """Bright golden-yellow gummy bear candy (hand candy)."""
    c = "#facc15"
    k.box((0.56, 0.45, 0.56), (0, 0, 0.34), c, rough=0.25, emit=0.5, bevel=0.14)         # torso
    k.sphere(0.32, (0, 0, 0.78), c, rough=0.25, emit=0.5)                                # head
    for sx in (-1, 1):
        k.sphere(0.12, (sx * 0.22, 0, 1.05), c, rough=0.25, emit=0.5)                    # ears
        k.sphere(0.14, (sx * 0.28, 0.12, 0.42), c, rough=0.25, emit=0.5)                 # arms
        k.sphere(0.15, (sx * 0.18, 0.12, 0.12), c, rough=0.25, emit=0.5)                 # feet


def jawbreaker_purple(k):
    """Glowing neon purple jawbreaker with bright violet swirl rings (hand candy)."""
    k.sphere(0.46, (0, 0, 0.46), "#9333ea", rough=0.2, emit=1.8)
    k.torus(0.44, 0.06, (0, 0, 0.46), "#e879f9", rot=(35, 25, 0), rough=0.2, emit=3.2)
    k.torus(0.44, 0.05, (0, 0, 0.46), "#c084fc", rot=(-50, -30, 0), rough=0.2, emit=2.6)


def silver_coin(k):
    """Shiny silver coin (hand/counter prop)."""
    k.cyl(0.34, 0.08, (0, 0, 0.04), "#e2e8f0", sides=24, rough=0.15, emit=0.25, bevel=0.02)
    k.cyl(0.24, 0.095, (0, 0, 0.04), "#cbd5e1", sides=24, rough=0.2, bevel=0.01)


def candy_jar(k):
    """Open candy jar bursting with brightly colored gummies and tall swirling lollipops."""
    k.cyl(0.66, 0.16, (0, 0, 0.08), "#cbd5e1", sides=20, rough=0.2, bevel=0.04)          # jar base rim
    k.cyl(0.56, 1.15, (0, 0, 0.68), "#f8fafc", sides=20, rough=0.12, bevel=0.05)         # inner glass core
    k.torus(0.62, 0.06, (0, 0, 1.28), "#e0f2fe", rough=0.15)                             # glass lip
    cols = ("#ef4444", "#facc15", "#38bdf8", "#22c55e", "#f472b6", "#fb923c")
    # Colorful candies packed visibly around and brimming out the top
    for i in range(18):
        a = i * 1.15
        r = 0.52 if i < 12 else 0.28
        z = 0.28 + (i % 4) * 0.28 if i < 12 else 1.28 + (i % 2) * 0.16
        k.sphere(0.22, (r * math.cos(a), r * math.sin(a), z), cols[i % len(cols)], rough=0.25, emit=0.9)
    # Three tall colorful lollipops sticking out of the jar
    for sx, c, ang in ((-0.28, "#f472b6", -14), (0.0, "#38bdf8", 0), (0.28, "#facc15", 14)):
        k.box((0.06, 0.06, 1.0), (sx, 0, 1.75), "#ffffff", rot=(0, ang, 0), bevel=0.01)
        k.cyl(0.32, 0.1, (sx * 1.45, 0, 2.28), c, rot=(90, 0, 0), sides=16, rough=0.2, emit=1.1, bevel=0.03)


def mystery_jar(k):
    """Glowing pulsing purple mystery jar with open ornate glass-cage ribs revealing the blazing purple orb."""
    k.cyl(0.9, 0.3, (0, 0, 0.15), "#1e1b4b", sides=16, rough=0.35, bevel=0.05)           # ornate dark base
    k.torus(0.82, 0.06, (0, 0, 0.34), "#a855f7", rough=0.2, emit=3.2)                    # base neon ring
    # Four dark metallic vertical cage ribs framing the glowing purple orb
    for a in (0, 90, 180, 270):
        rad = math.radians(a)
        k.box((0.1, 0.1, 1.65), (0.72 * math.cos(rad), 0.72 * math.sin(rad), 1.15), "#1e1b4b", bevel=0.02)
    k.sphere(0.58, (0, 0, 1.15), "#a855f7", rough=0.15, emit=4.2)                        # glowing purple jawbreaker orb
    k.torus(0.66, 0.08, (0, 0, 1.15), "#f0abfc", rot=(38, 22, 0), rough=0.2, emit=4.8)   # swirling neon ring 1
    k.torus(0.66, 0.06, (0, 0, 1.15), "#e879f9", rot=(-45, -28, 0), rough=0.2, emit=4.0) # swirling neon ring 2
    k.cyl(0.76, 0.24, (0, 0, 2.08), "#1e1b4b", sides=20, rough=0.3, bevel=0.04)          # top rim/lid
    k.torus(0.72, 0.05, (0, 0, 1.96), "#c084fc", rough=0.2, emit=3.0)
    k.sphere(0.24, (0, 0, 2.34), "#f0abfc", rough=0.15, emit=4.5)                        # glowing finial


def _card_base(k, border_col, bg_col, emit_border=1.5, emit_bg=0.06):
    """Floating holographic playing card (1.35 wide x 1.9 tall), front facing +y, high-contrast manhwa style."""
    k.box((1.35, 0.08, 1.9), (0, 0, 0.95), bg_col, rough=0.25, emit=emit_bg, bevel=0.04)
    k.box((1.44, 0.10, 0.11), (0, 0.02, 1.9), border_col, rough=0.2, emit=emit_border, bevel=0.02)
    k.box((1.44, 0.10, 0.11), (0, 0.02, 0.0), border_col, rough=0.2, emit=emit_border, bevel=0.02)
    for sx in (-1, 1):
        k.box((0.11, 0.10, 1.95), (sx * 0.68, 0.02, 0.95), border_col, rough=0.2, emit=emit_border, bevel=0.02)


def card_flame(k):
    _card_base(k, "#ff5722", "#140502", emit_border=1.6, emit_bg=0.06)
    k.sphere(0.32, (0, 0.07, 0.85), "#fb923c", scale=(0.8, 0.3, 1.35), emit=1.9)
    k.sphere(0.18, (0, 0.09, 0.80), "#fef08a", scale=(0.7, 0.3, 1.2), emit=2.4)


def card_speed(k):
    _card_base(k, "#38bdf8", "#03101c", emit_border=1.6, emit_bg=0.06)
    k.box((0.68, 0.07, 0.14), (0, 0.07, 1.15), "#e0f2fe", rot=(0, -25, 0), emit=2.2)
    k.box((0.68, 0.07, 0.14), (0, 0.07, 0.75), "#38bdf8", rot=(0, -25, 0), emit=2.0)


def card_lightning(k):
    _card_base(k, "#facc15", "#170c02", emit_border=1.6, emit_bg=0.06)
    k.box((0.20, 0.07, 0.65), (-0.08, 0.07, 1.15), "#fef08a", rot=(0, 25, 0), emit=2.3)
    k.box((0.20, 0.07, 0.65), (0.08, 0.07, 0.72), "#facc15", rot=(0, 25, 0), emit=2.3)


def card_zero_gray(k):
    _card_base(k, "#64748b", "#0f172a", emit_border=0.55, emit_bg=0.04)
    # Elongated dim gray "0" with a jagged dark crack across it
    t = k.torus(0.35, 0.095, (0, 0.07, 0.95), "#94a3b8", rot=(90, 0, 0), emit=0.65)
    t.scale = (0.78, 1.0, 1.18)
    k.box((0.95, 0.09, 0.05), (0.04, 0.09, 1.22), "#020617", rot=(0, 34, 0), emit=0.0)
    k.box((0.55, 0.09, 0.04), (-0.18, 0.09, 0.75), "#020617", rot=(0, -28, 0), emit=0.0)


def card_zero_gold(k):
    _card_base(k, "#f59e0b", "#140901", emit_border=1.8, emit_bg=0.05)
    t = k.torus(0.36, 0.11, (0, 0.08, 0.95), "#fde047", rot=(90, 0, 0), emit=2.4)
    t.scale = (0.78, 1.0, 1.20)


def card_zero_giant(k):
    """Towering glowing gold 0 card that materializes above the Shadow Giant's head."""
    _card_base(k, "#f59e0b", "#140901", emit_border=2.0, emit_bg=0.05)
    t = k.torus(0.36, 0.11, (0, 0.08, 0.95), "#fde047", rot=(90, 0, 0), emit=2.6)
    t.scale = (0.78, 1.0, 1.20)
    k.root.scale = (2.8, 2.8, 2.8)


def card_zero_red(k):
    """Towering glowing CRIMSON-RED 0 card above the monster's head (differentiates monster from Maya's gold 0)."""
    _card_base(k, "#ef4444", "#1a0305", emit_border=2.4, emit_bg=0.08)
    t = k.torus(0.36, 0.11, (0, 0.08, 0.95), "#ff4d4d", rot=(90, 0, 0), emit=3.2)
    t.scale = (0.78, 1.0, 1.20)
    k.root.scale = (2.8, 2.8, 2.8)


def giant_grab_hand(k):
    """Massive gaunt horror monster forearm & open 5-clawed hand reaching down to grab the protagonist."""
    skin = "#3b4252"
    claw = "#0f172a"
    # Massive gaunt wrist & forearm angled down from upper-back
    k.cyl(0.85, 7.5, (0.0, -2.6, 5.2), skin, r2=0.65, rot=(-55, 0, 0), sides=14, rough=0.65, bevel=0.0)
    # Broad bony palm
    k.sphere(1.25, (0.0, 0.2, 2.2), skin, scale=(1.25, 0.55, 1.15), rough=0.65)
    # 5 spread, curved, clawing fingers reaching forward/downward to grab!
    fingers = [
        (-1.35, 0.4, 1.5, -35, -32, 1.7),  # thumb
        (-0.85, 0.5, 0.9, -45, -15, 2.3),  # index
        (-0.20, 0.6, 0.7, -48, -3,  2.6),  # middle
        ( 0.45, 0.5, 0.9, -45,  10, 2.4),  # ring
        ( 1.05, 0.4, 1.3, -40,  24, 1.9),  # pinky
    ]
    for (fx, fy, fz, rx, rz, flen) in fingers:
        # Upper phalanx
        k.cyl(0.24, flen * 0.55, (fx, fy + 0.55, fz - 0.35), skin, r2=0.18, rot=(rx, 0, rz), sides=10, rough=0.65, bevel=0.0)
        # Curled lower phalanx + sharp claw tip curving inward toward Maya
        k.cyl(0.17, flen * 0.55, (fx * 1.12, fy + 1.35, fz - 1.15), skin, r2=0.08, rot=(rx - 35, 0, rz), sides=10, rough=0.65, bevel=0.0)
        k.cyl(0.08, 0.75, (fx * 1.16, fy + 1.72, fz - 1.85), claw, r2=0.01, rot=(rx - 52, 0, rz), sides=8, rough=0.3, bevel=0.0)
    # Eerie moonlight key so the giant clawed hand pops clearly against the dark night
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1200.0
    lt.color = (0.72, 0.84, 1.0)
    ob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0.0, 3.2, 2.5)


def boulder(k):
    """Massive jagged gray-slate rock boulder (CC0 Kenney Nature Kit) with rim light so it's clearly visible."""
    k.glb(os.path.join("assets", "gltf", "town", "boulder_large.glb"),
          loc=(0, 0, 0.0), rot=(12, 18, 25), scale=5.6, color="#78889c", rough=0.80)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1100.0
    lt.color = (0.75, 0.85, 1.0)
    ob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0.0, 4.5, 2.0)


def town_gate_leaf(k):
    """Heavy barricaded iron town gate leaf (CC0 Kenney Graveyard Kit) that can animate closed."""
    k.glb(os.path.join("assets", "gltf", "town", "iron_gate.glb"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=(4.5, 4.5, 5.2), color="#1e293b", rough=0.65)
    k.box((7.2, 0.35, 0.45), (0, 0.3, 4.2), "#334155", rough=0.55, bevel=0.04)
    k.box((7.2, 0.35, 0.45), (0, 0.3, 1.6), "#334155", rough=0.55, bevel=0.04)


def frozen_dust(k):
    """Suspended mid-air dust & rubble specks for the 5-second monochrome time-freeze."""
    rng = random.Random(42)
    for _ in range(28):
        x = rng.uniform(-9.0, 9.0)
        y = rng.uniform(-6.0, 6.0)
        z = rng.uniform(0.8, 7.5)
        r = rng.uniform(0.06, 0.16)
        k.sphere(r, (x, y, z), "#e2e8f0", rough=0.8, emit=0.6)


def flame_burst(k):
    """Dramatic manhwa fire blast erupting from a character's hand + glowing fire sparks."""
    k.sphere(0.65, (0, 0.2, 0.55), "#ea580c", scale=(1.0, 1.1, 1.6), emit=4.5)
    k.sphere(0.42, (0.12, 0.25, 0.95), "#facc15", scale=(0.85, 0.9, 1.5), emit=6.5)
    k.sphere(0.28, (-0.15, 0.15, 1.35), "#fef08a", scale=(0.75, 0.75, 1.4), emit=7.5)
    # Swirling flame tongues
    for ang, r, z, h in ((0, 0.55, 0.8, 1.2), (90, 0.5, 1.1, 1.4), (180, 0.55, 0.9, 1.1), (270, 0.45, 1.25, 1.3)):
        rad = math.radians(ang)
        k.cyl(0.18, h, (math.cos(rad) * r, math.sin(rad) * r + 0.2, z), "#f97316", r2=0.02, rot=(18, ang * 0.2, 0), sides=8, emit=5.5, bevel=0.0)


def _glow_mat(name, color, emit=4.0, alpha=0.55):
    """Sleek translucent glowing VFX material (no chunky opaque primitives)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = S.mat(name, color, rough=0.15, emit=emit, spec=0.0)
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    return m


def _apply_glow(ob, name, color, emit=4.0, alpha=0.55):
    ob.data.materials.clear()
    ob.data.materials.append(_glow_mat(name, color, emit, alpha))
    ob.visible_shadow = False
    return ob


def vfx_fire_pillar(k):
    """Sleek translucent manhwa fire vortex + soft glowing heat rings + delicate rising embers + orange PointLight."""
    _apply_glow(k.torus(2.3, 0.11, (0, 0, 0.14), "#ea580c"), "vfx_f_ring1", "#ea580c", 4.5, 0.65)
    _apply_glow(k.torus(1.6, 0.08, (0, 0, 0.22), "#facc15"), "vfx_f_ring2", "#facc15", 6.0, 0.75)
    # Translucent wispy flame ribbons spiraling upward
    for i in range(8):
        a = i * 45.0
        rad = math.radians(a)
        r = 1.75 + 0.25 * math.sin(i * 1.2)
        z = 0.9 + i * 0.55
        ob = k.cyl(0.18, 2.0, (math.cos(rad) * r, math.sin(rad) * r, z), "#f97316",
                   r2=0.01, rot=(22, -18, a), sides=10, bevel=0.0)
        _apply_glow(ob, f"vfx_f_wisp_{i % 2}", "#f97316" if i % 2 == 0 else "#facc15", 5.2, 0.42)
    # Fine glowing ember sparks
    rng = random.Random(11)
    for _ in range(22):
        ang = rng.uniform(0, 6.28)
        rr = rng.uniform(1.2, 3.4)
        ob = k.sphere(rng.uniform(0.05, 0.10), (math.cos(ang) * rr, math.sin(ang) * rr, rng.uniform(0.5, 6.8)), "#fef08a")
        _apply_glow(ob, "vfx_f_ember", "#fef08a", 7.5, 0.85)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1600.0
    lt.color = (1.0, 0.44, 0.10)
    ob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0, 1.5, 3.0)


def vfx_speed_trail(k):
    """Sleek translucent cyan super-speed sonic rings + razor-thin glowing streak lines."""
    for idx, (rx, rad, thick, col, al) in enumerate((
        (-4.5, 1.3, 0.06, "#0284c7", 0.40),
        (-2.0, 1.8, 0.08, "#38bdf8", 0.55),
        (0.3, 2.2, 0.09, "#e0f2fe", 0.65),
    )):
        _apply_glow(k.torus(rad, thick, (rx, 0, 2.4), col, rot=(0, 90, 0)), f"vfx_sp_r{idx}", col, 5.2, al)
    for i, (ly, lz, len_x) in enumerate([
        (-0.9, 1.3, 12.0), (0.9, 1.9, 10.5), (-0.4, 2.7, 13.5), (0.6, 3.4, 11.0),
        (-1.1, 2.2, 9.5), (1.1, 2.6, 12.5), (0.0, 3.9, 9.0),
    ]):
        ob = k.box((len_x, 0.045, 0.045), (-2.0 - (i % 3) * 1.0, ly, lz), "#7dd3fc", bevel=0.0)
        _apply_glow(ob, f"vfx_sp_l{i % 2}", "#7dd3fc" if i % 2 else "#e0f2fe", 6.2, 0.55)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1400.0
    lt.color = (0.18, 0.78, 1.0)
    ob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0, 1.5, 3.0)


def vfx_lightning_strike(k):
    """Sleek razor-sharp jagged lightning bolts (bright white-gold core + translucent electric halo) + ground ring."""
    _apply_glow(k.torus(2.4, 0.10, (0, 0, 0.14), "#facc15"), "vfx_lt_r1", "#facc15", 6.0, 0.60)
    _apply_glow(k.torus(1.5, 0.06, (0, 0, 0.20), "#fef9c3"), "vfx_lt_r2", "#fef9c3", 8.0, 0.80)
    bolt_paths = [
        [(-1.5, -0.4, 18.0), (-0.9, -0.2, 13.5), (-2.0, -0.5, 9.2), (-1.1, -0.3, 4.8), (-1.7, -0.2, 0.2)],
        [(1.6, -0.3, 18.0), (2.2, -0.1, 13.0), (1.2, -0.4, 8.6), (2.0, -0.2, 4.2), (1.4, 0.0, 0.2)],
        [(0.2, -1.5, 19.0), (-0.5, -1.3, 14.0), (0.7, -1.4, 9.5), (-0.2, -1.2, 5.0), (0.3, -1.1, 0.2)],
    ]
    for path in bolt_paths:
        for p0, p1 in zip(path, path[1:]):
            mx, my, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2
            dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            ry = math.degrees(math.atan2(dx, dz))
            rx = -math.degrees(math.atan2(dy, math.sqrt(dx * dx + dz * dz)))
            _apply_glow(k.cyl(0.08, dist + 0.15, (mx, my, mz), "#ffffff", r2=0.07, rot=(rx, ry, 0), sides=6, bevel=0.0),
                        "vfx_lt_core", "#fef9c3", 9.5, 0.95)
            _apply_glow(k.cyl(0.24, dist + 0.15, (mx, my, mz), "#facc15", r2=0.20, rot=(rx, ry, 0), sides=6, bevel=0.0),
                        "vfx_lt_halo", "#facc15", 4.5, 0.28)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 2200.0
    lt.color = (1.0, 0.94, 0.45)
    ob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0, 1.2, 4.5)


def fog_bank(k):
    """Soft layered translucent drifting ground mist (Alpha BLEND, shadowless, moody horror fog)."""
    for idx, (x, y, z, rx, ry, rz, al) in enumerate((
        (-5.5, 0.0, 1.4, 5.2, 3.2, 1.8, 0.20),
        (0.0, 0.6, 1.8, 6.0, 3.6, 2.2, 0.24),
        (5.5, -0.4, 1.3, 5.0, 3.0, 1.7, 0.18),
        (-2.6, -1.4, 2.6, 4.4, 2.8, 1.9, 0.16),
        (2.8, 1.2, 2.4, 4.6, 2.8, 1.8, 0.16),
    )):
        ob = k.sphere(1.0, (x, y, z), "#1e293b", scale=(rx, ry, rz), rough=1.0)
        _apply_glow(ob, f"vfx_fog_{idx % 2}", "#243247" if idx % 2 == 0 else "#182233", 0.25, al)


def vfx_teleport_smoke(k):
    """Supernatural dark-violet & slate billowing smoke burst for monster vanish / materialize."""
    rng = random.Random(77)
    for i in range(12):
        ang = i * 30.0
        rad = math.radians(ang)
        r = rng.uniform(1.5, 4.5)
        z = rng.uniform(1.5, 16.0)
        ob = k.sphere(rng.uniform(2.0, 3.8), (math.cos(rad) * r, math.sin(rad) * r, z), "#1e1b2e",
                      scale=(1.2, 1.0, 1.35), rough=1.0)
        _apply_glow(ob, f"vfx_tp_{i % 2}", "#1b162b" if i % 2 == 0 else "#312e81", 0.45 if i % 2 else 0.18, 0.34)


def vfx_impact_dust(k):
    """Billowing ground dust cloud around the crashed boulder."""
    for idx, (x, y, z, rx, rz, al) in enumerate((
        (-3.2, 0.4, 1.0, 3.2, 1.4, 0.24),
        (3.2, -0.3, 1.1, 3.4, 1.5, 0.22),
        (0.0, 2.4, 0.9, 3.8, 1.3, 0.20),
        (0.0, -2.4, 1.2, 3.6, 1.5, 0.22),
    )):
        ob = k.sphere(1.0, (x, y, z), "#64748b", scale=(rx, rx * 0.85, rz), rough=1.0)
        _apply_glow(ob, f"vfx_dust_{idx % 2}", "#475569", 0.15, al)


# ------------------------------------------------------------------ Dark Fantasy 1 HP Kit

def _hp_bar_panel(k, png_name, width=3.4, height=1.15, emit_str=2.6, light_col=None, light_energy=0.0):
    """Crisp glowing 3D floating health bar panel using a pre-rendered RGBA PNG in assets/generated/hp_bars/."""
    tex_path = os.path.join(ROOT_DIR, "assets", "generated", "hp_bars", png_name)
    mname = "hp_mat_" + png_name[:-4]
    if mname in bpy.data.materials:
        mat = bpy.data.materials[mname]
    else:
        mat = bpy.data.materials.new(mname)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = emit_str
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(tex_path, check_existing=True)
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            pass
        mat["no_haze"] = True

    # Build a vertical quad facing +Y with exact UVs (visible from both front and back angles)
    hw, hh = width * 0.5, height * 0.5
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, 0.0, 0.0))
    v1 = bm.verts.new((hw, 0.0, 0.0))
    v2 = bm.verts.new((hw, 0.0, height))
    v3 = bm.verts.new((-hw, 0.0, height))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Viewed from +Y looking toward -Y: +X is screen-left, -X is screen-right -> flip U so text reads left-to-right!
    uvs = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    me = bpy.data.meshes.new(k.name + "_quad")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(k.name + "_panel", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.visible_shadow = False

    if light_col and light_energy > 0:
        lt = bpy.data.lights.new(k.name + "_pt", "POINT")
        lt.energy = light_energy
        lt.color = light_col
        lob = bpy.data.objects.new(k.name + "_pt", lt)
        bpy.context.scene.collection.objects.link(lob)
        lob.parent = k.root
        lob.location = (0.0, 1.0, hh)


def hp_9999_red(k):
    _hp_bar_panel(k, "hp_9999_red.png", width=5.6, height=1.86, emit_str=3.2, light_col=(1.0, 0.22, 0.22), light_energy=1400.0)


def hp_9999_gold(k):
    _hp_bar_panel(k, "hp_9999_gold.png", width=4.6, height=1.52, emit_str=3.8, light_col=(1.0, 0.82, 0.20), light_energy=1800.0)


def hp_1_gray(k):
    _hp_bar_panel(k, "hp_1_gray.png", width=2.4, height=0.80, emit_str=1.6, light_col=(0.60, 0.70, 0.85), light_energy=250.0)


def hp_1_red(k):
    _hp_bar_panel(k, "hp_1_red.png", width=3.0, height=1.00, emit_str=2.5, light_col=(1.0, 0.25, 0.25), light_energy=600.0)


def hp_400_blue(k):
    _hp_bar_panel(k, "hp_400_blue.png", width=3.1, height=1.03, emit_str=2.6, light_col=(0.25, 0.78, 1.0), light_energy=600.0)


def hp_1200_purple(k):
    _hp_bar_panel(k, "hp_1200_purple.png", width=3.4, height=1.13, emit_str=2.8, light_col=(0.75, 0.40, 1.0), light_energy=800.0)


def flaming_greatsword(k):
    """Giant CC0 KayKit 2H Greatsword glowing with molten fire + swirling flame aura."""
    k.glb(os.path.join("assets", "gltf", "arena", "sword_2handed.gltf"),
          loc=(0, 0, 1.4), rot=(0, 0, 0), scale=3.2, color="#ff4500", rough=0.22, emit=4.8)
    for i in range(6):
        z = 1.2 + i * 0.95
        ang = i * 60.0
        ob = k.cyl(0.32, 1.35, (math.cos(math.radians(ang)) * 0.35, math.sin(math.radians(ang)) * 0.35, z),
                   "#fb923c", r2=0.02, rot=(18, -14, ang), sides=8, bevel=0.0)
        _apply_glow(ob, f"vfx_sw_f{i % 2}", "#f97316" if i % 2 == 0 else "#facc15", 6.2, 0.48)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 2000.0
    lt.color = (1.0, 0.42, 0.08)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 1.2, 3.8)


def vfx_sword_sparks(k):
    """Sleek radial golden-orange spark burst where Noah catches the giant flaming greatsword."""
    _apply_glow(k.sphere(0.22, (0, 0, 0), "#ffffff"), "vfx_sp_core", "#fef9c3", 8.0, 0.88)
    _apply_glow(k.torus(0.95, 0.045, (0, 0, 0), "#facc15", rot=(75, 15, 0)), "vfx_sp_ring", "#facc15", 6.5, 0.65)
    rng = random.Random(99)
    for i in range(16):
        az = i * 22.5 + rng.uniform(-6, 6)
        el = rng.uniform(-40, 50)
        dist = rng.uniform(0.65, 1.85)
        rad_a, rad_e = math.radians(az), math.radians(el)
        px = math.cos(rad_a) * math.cos(rad_e) * dist
        py = math.sin(rad_a) * math.cos(rad_e) * dist
        pz = math.sin(rad_e) * dist
        ob = k.cyl(0.028, rng.uniform(0.55, 1.15), (px, py, pz), "#fef08a", r2=0.006,
                   rot=(90 - el, 0, az + 90), sides=6, bevel=0.0)
        _apply_glow(ob, f"vfx_spk_{i % 2}", "#fef08a" if i % 2 == 0 else "#fb923c", 7.5, 0.85)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 2000.0
    lt.color = (1.0, 0.78, 0.28)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 1.0, 0.4)


def vfx_energy_blast(k):
    """Blazing violet-cyan anime energy beam + concentric shockwave rings."""
    _apply_glow(k.cyl(0.55, 12.0, (0, 6.0, 0), "#ffffff", r2=0.65, rot=(90, 0, 0), sides=12, bevel=0.0),
                "vfx_eb_core", "#f5f3ff", 9.0, 0.90)
    _apply_glow(k.cyl(1.15, 12.2, (0, 6.0, 0), "#a855f7", r2=1.45, rot=(90, 0, 0), sides=12, bevel=0.0),
                "vfx_eb_halo", "#a855f7", 5.5, 0.36)
    for idx, y in enumerate((1.0, 3.8, 7.2, 10.5)):
        _apply_glow(k.torus(1.3 + idx * 0.25, 0.08, (0, y, 0), "#38bdf8", rot=(90, 0, 0)),
                    f"vfx_eb_r{idx}", "#38bdf8" if idx % 2 else "#c084fc", 7.0, 0.70)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 2000.0
    lt.color = (0.65, 0.42, 1.0)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 3.5, 0.5)


def vfx_rain(k):
    """Dramatic falling slanted silver-blue rain streaks for Noah walking alone in the rain."""
    rng = random.Random(314)
    for i in range(55):
        x = rng.uniform(-10.0, 10.0)
        y = rng.uniform(-6.0, 8.0)
        z = rng.uniform(1.0, 14.0)
        ob = k.cyl(0.018, rng.uniform(1.4, 2.5), (x, y, z), "#bae6fd", r2=0.012, rot=(0, 8, 0), sides=5, bevel=0.0)
        _apply_glow(ob, "vfx_rain_drop", "#bae6fd", 1.8, 0.42)


def vfx_swap_lightning(k):
    """Crackling horizontal gold-and-crimson lightning arc connecting the two swapping health bars."""
    pts = [(-6.0, 0.0, 0.0), (-3.8, 0.4, 0.8), (-1.5, -0.3, -0.5), (1.2, 0.3, 0.9), (3.6, -0.2, -0.4), (6.0, 0.0, 0.0)]
    for idx, (p0, p1) in enumerate(zip(pts, pts[1:])):
        mx, my, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        ry = math.degrees(math.atan2(dx, dz))
        rx = -math.degrees(math.atan2(dy, math.sqrt(dx * dx + dz * dz)))
        _apply_glow(k.cyl(0.11, dist + 0.15, (mx, my, mz), "#ffffff", r2=0.10, rot=(rx, ry, 0), sides=6, bevel=0.0),
                    "vfx_swl_core", "#fef9c3", 10.0, 0.96)
        _apply_glow(k.cyl(0.32, dist + 0.15, (mx, my, mz), "#facc15", r2=0.28, rot=(rx, ry, 0), sides=6, bevel=0.0),
                    f"vfx_swl_halo{idx % 2}", "#facc15" if idx % 2 == 0 else "#ef4444", 6.0, 0.35)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 3200.0
    lt.color = (1.0, 0.88, 0.35)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 2.0, 0.0)


def vfx_gold_aura(k):
    """Sleek golden 9,999 HP shockwave rings + outer rising flame wisps + floating golden sparks (never obscures character!)."""
    _apply_glow(k.torus(2.6, 0.12, (0, 0, 0.16), "#facc15"), "vfx_ga_r1", "#facc15", 5.5, 0.75)
    _apply_glow(k.torus(3.8, 0.08, (0, 0, 0.24), "#fef08a"), "vfx_ga_r2", "#fef08a", 6.5, 0.60)
    # Thin golden energy ribbons spiraling OUTSIDE the character (radius 2.7, zero face occlusion!)
    for i in range(6):
        a = i * 60.0
        rad = math.radians(a)
        ob = k.cyl(0.09, 2.8, (math.cos(rad) * 2.7, math.sin(rad) * 2.7, 1.8 + (i % 3) * 0.9),
                   "#fde047", r2=0.015, rot=(16, -12, a), sides=8, bevel=0.0)
        _apply_glow(ob, f"vfx_ga_w{i % 2}", "#fde047" if i % 2 == 0 else "#f59e0b", 5.5, 0.42)
    rng = random.Random(777)
    for _ in range(22):
        ang = rng.uniform(0, 6.28)
        rr = rng.uniform(2.0, 3.9)
        ob = k.sphere(rng.uniform(0.05, 0.10), (math.cos(ang) * rr, math.sin(ang) * rr, rng.uniform(0.6, 6.5)), "#fef9c3")
        _apply_glow(ob, "vfx_ga_sp", "#fef9c3", 7.0, 0.85)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 2000.0
    lt.color = (1.0, 0.84, 0.24)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 2.5, 3.6)


def vfx_sword_shatter(k):
    """Exploding glowing molten blade shards & golden-crimson dust burst when Noah flicks the sword."""
    rng = random.Random(555)
    for i in range(24):
        ang = rng.uniform(0, 6.28)
        r = rng.uniform(0.4, 3.8)
        z = rng.uniform(-1.5, 3.2)
        sx = rng.uniform(0.12, 0.42)
        sz = rng.uniform(0.25, 0.85)
        ob = k.box((sx, 0.08, sz), (math.cos(ang) * r, math.sin(ang) * r, z), "#f97316",
                   rot=(rng.uniform(-60, 60), rng.uniform(-60, 60), rng.uniform(0, 360)), bevel=0.01)
        _apply_glow(ob, f"vfx_sh_{i % 3}", ("#ff4500", "#facc15", "#e2e8f0")[i % 3], 6.5, 0.88)
    _apply_glow(k.torus(2.2, 0.10, (0, 0, 0.5), "#fef08a", rot=(65, 20, 0)), "vfx_sh_r", "#fef08a", 8.0, 0.72)


# ------------------------------------------------------------------ F-Rank Stick / Battlegrounds Kit

def _rank_badge_panel(k, png_name, width=3.2, height=1.06, emit_str=2.8, light_col=None, light_energy=0.0):
    """Crisp glowing 3D floating rank badge using pre-rendered RGBA PNG in assets/generated/rank_badges/."""
    tex_path = os.path.join(ROOT_DIR, "assets", "generated", "rank_badges", png_name)
    mname = "rb_mat_" + png_name[:-4]
    if mname in bpy.data.materials:
        mat = bpy.data.materials[mname]
    else:
        mat = bpy.data.materials.new(mname)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = emit_str
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(tex_path, check_existing=True)
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            pass
        mat["no_haze"] = True

    hw, hh = width * 0.5, height * 0.5
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, 0.0, 0.0))
    v1 = bm.verts.new((hw, 0.0, 0.0))
    v2 = bm.verts.new((hw, 0.0, height))
    v3 = bm.verts.new((-hw, 0.0, height))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Flipped UVs so text reads left-to-right when viewed from +Y
    uvs = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    me = bpy.data.meshes.new(k.name + "_quad")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(k.name + "_panel", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.visible_shadow = False

    if light_col and light_energy > 0:
        lt = bpy.data.lights.new(k.name + "_pt", "POINT")
        lt.energy = light_energy
        lt.color = light_col
        lob = bpy.data.objects.new(k.name + "_pt", lt)
        bpy.context.scene.collection.objects.link(lob)
        lob.parent = k.root
        lob.location = (0.0, 1.0, hh)


def badge_f_rank(k):
    _rank_badge_panel(k, "badge_f_rank.png", width=2.8, height=0.93, emit_str=1.25)


def num_zero(k):
    _rank_badge_panel(k, "num_zero.png", width=1.6, height=1.14, emit_str=1.55,
                      light_col=(0.88, 0.94, 1.0), light_energy=180.0)


def num_999(k):
    _rank_badge_panel(k, "num_999.png", width=3.4, height=1.52, emit_str=2.8,
                      light_col=(1.0, 0.16, 0.18), light_energy=950.0)


def num_1000_gold(k):
    _rank_badge_panel(k, "num_1000_gold.png", width=4.0, height=1.58, emit_str=3.6,
                      light_col=(1.0, 0.84, 0.22), light_energy=1800.0)


def tag_pain_absorbed(k):
    _rank_badge_panel(k, "tag_pain_absorbed.png", width=4.8, height=1.90, emit_str=3.4,
                      light_col=(1.0, 0.84, 0.22), light_energy=1600.0)


def ui_limit_reached(k):
    _rank_badge_panel(k, "ui_limit_reached.png", width=5.6, height=2.08, emit_str=3.6,
                      light_col=(0.76, 0.28, 1.0), light_energy=1800.0)


def backpack(k):
    """Chunky Roblox-style dark slate school backpack."""
    k.box((1.35, 0.72, 1.55), (0, 0, 0.78), "#1e293b", rough=0.65, bevel=0.10)
    k.box((1.10, 0.28, 0.72), (0, 0.42, 0.50), "#334155", rough=0.60, bevel=0.07)
    k.box((0.96, 0.06, 0.08), (0, 0.56, 0.78), "#94a3b8", rough=0.35, bevel=0.01)
    k.box((0.32, 0.14, 0.22), (0, 0, 1.62), "#0f172a", rough=0.65, bevel=0.04)


def clock_80_white(k):
    _rank_badge_panel(k, "clock_80_white.png", width=2.8, height=1.02, emit_str=0.95)


def clock_76_white(k):
    _rank_badge_panel(k, "clock_76_white.png", width=2.8, height=1.02, emit_str=0.95)


def clock_84_white(k):
    _rank_badge_panel(k, "clock_84_white.png", width=2.8, height=1.02, emit_str=0.95)


def clock_80_red(k):
    _rank_badge_panel(k, "clock_80_red.png", width=2.8, height=1.02, emit_str=1.05)


def clock_01_red(k):
    _rank_badge_panel(k, "clock_01_red.png", width=2.8, height=1.02, emit_str=1.05)


def clock_80_gold(k):
    _rank_badge_panel(k, "clock_80_gold.png", width=3.0, height=1.10, emit_str=1.10)


def clock_00_red(k):
    _rank_badge_panel(k, "clock_00_red.png", width=2.9, height=1.05, emit_str=1.05)


def clock_02_up(k):
    _rank_badge_panel(k, "clock_02_up.png", width=3.1, height=1.10, emit_str=1.10)


def clock_05_up(k):
    _rank_badge_panel(k, "clock_05_up.png", width=3.1, height=1.10, emit_str=1.10)


def clock_countup(k):
    """Animated live ticking timer: 00:01 (red) -> 00:02 -> 00:03 -> 00:04 -> 00:05 (gold) via frame handler."""
    seq = [
        (0, "clock_01_red.png"),
        (46, "clock_02_up.png"),
        (68, "clock_03_up.png"),
        (90, "clock_04_up.png"),
        (112, "clock_05_up.png"),
    ]
    base_dir = os.path.join(ROOT_DIR, "assets", "generated", "rank_badges")
    imgs = [(fr, bpy.data.images.load(os.path.join(base_dir, fn), check_existing=True)) for fr, fn in seq]

    mat = bpy.data.materials.new(k.name + "_cu_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.05
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = imgs[0][1]
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    mat["no_haze"] = True

    width, height = 3.1, 1.12
    hw = width * 0.5
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, 0.0, 0.0))
    v1 = bm.verts.new((hw, 0.0, 0.0))
    v2 = bm.verts.new((hw, 0.0, height))
    v3 = bm.verts.new((-hw, 0.0, height))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for loop, uv in zip(f.loops, [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)]):
        loop[uv_layer].uv = uv
    me = bpy.data.meshes.new(k.name + "_cu_quad")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(k.name + "_cu_panel", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.visible_shadow = False

    def _on_frame(scene, _depsgraph=None):
        f_cur = scene.frame_current
        chosen = imgs[0][1]
        for f_start, im in imgs:
            if f_cur >= f_start:
                chosen = im
        if tex.image != chosen:
            tex.image = chosen

    bpy.app.handlers.frame_change_pre.append(_on_frame)


def vfx_black_hands(k):
    """Subtle non-glowing dark charcoal mist wisps (no bomb spheres, no neon rings)."""
    for side in (-1.35, 1.35):
        for dx, dy, dz, r in [(-0.18, 0.15, 0.18, 0.10), (0.16, -0.10, 0.36, 0.08), (0.02, 0.20, 0.52, 0.07)]:
            k.sphere(r, (side + dx, 0.40 + dy, 2.25 + dz), "#141418", rough=0.95)


def life_orb_gold(k):
    """Radiant golden life orb that arcs from Noah's hand and drops into Mom's chest."""
    _apply_glow(k.sphere(0.56, (0, 0, 0), "#fef9c3"), "orb_core", "#fef9c3", 7.2, 0.98)
    _apply_glow(k.sphere(0.92, (0, 0, 0), "#facc15"), "orb_halo", "#facc15", 3.8, 0.42)
    _apply_glow(k.torus(1.02, 0.06, (0, 0, 0), "#fde047", rot=(65, 25, 0)), "orb_r1", "#fde047", 4.8, 0.78)
    lt = bpy.data.lights.new(k.name + "_orbpt", "POINT")
    lt.energy = 1500.0
    lt.color = (1.0, 0.85, 0.28)
    lob = bpy.data.objects.new(k.name + "_orbpt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 0, 0.2)


def mom_gold_glow(k):
    """Warm golden healing glow enveloping Mom on the bed after the life orb enters her chest."""
    _apply_glow(k.torus(1.9, 0.08, (0, 0, 0.15), "#fde047", rot=(0, 0, 0)), "mg_r1", "#fde047", 4.2, 0.65)
    _apply_glow(k.torus(2.8, 0.06, (0, 0, 0.25), "#fef08a", rot=(0, 0, 0)), "mg_r2", "#fef08a", 3.8, 0.48)
    rng = random.Random(909)
    for _ in range(18):
        ang = rng.uniform(0, 6.28)
        rr = rng.uniform(0.6, 2.4)
        ob = k.sphere(rng.uniform(0.05, 0.11), (math.cos(ang) * rr, math.sin(ang) * rr * 0.7, rng.uniform(0.2, 2.6)), "#fef9c3")
        _apply_glow(ob, "mg_sp", "#fef08a", 5.5, 0.85)
    lt = bpy.data.lights.new(k.name + "_mgpt", "POINT")
    lt.energy = 1800.0
    lt.color = (1.0, 0.84, 0.32)
    lt.shadow_soft_size = 1.6
    lob = bpy.data.objects.new(k.name + "_mgpt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 0, 1.4)


def hand_rune(k):
    """Glowing mystical gold-and-violet rune tattoos etched flush onto all 4 faces of Noah's black forearm."""
    # R6 arm is 1.0 x 1.0 x 2.0 (z in [-2.0, 0.0]). At grip z=-1.42, local z in [-0.45, +0.45] sits right on the forearm.
    # Flush offset = 0.514 (just 0.014 studs outside the 0.50 arm skin so it hugs the forearm like a real tattoo).
    f = 0.514
    t = 0.022  # paper-thin etched tattoo thickness
    # Thin glowing wrist & upper-forearm rune band collars hugging the arm
    for bz, col, mname in ((-0.36, "#f59e0b", "rt_band_g"), (0.34, "#a855f7", "rt_band_v")):
        for sx in (-f, f):
            _apply_glow(k.box((t, 1.03, 0.036), (sx, 0.0, bz), col, bevel=0.0), mname, col, 2.2, 0.96)
        for sy in (-f, f):
            _apply_glow(k.box((1.03, t, 0.036), (0.0, sy, bz), col, bevel=0.0), mname, col, 2.2, 0.96)
    # Etched arcane rune glyph (vertical spine + diamond sigil + angled Nordic chevrons) on all 4 forearm faces
    for face_axis, sign in (("y", 1), ("y", -1), ("x", 1), ("x", -1)):
        def _bar(u, z, w, h, tilt_deg, col, mname):
            if face_axis == "y":
                ob = k.box((w, t, h), (u, sign * f, z), col, rot=(0, tilt_deg, 0), bevel=0.0)
            else:
                ob = k.box((t, w, h), (sign * f, u, z), col, rot=(tilt_deg, 0, 0), bevel=0.0)
            _apply_glow(ob, mname, col, 2.5, 0.98)
        # Central vertical rune spine
        _bar(0.0, -0.01, 0.034, 0.62, 0, "#facc15", "rt_gold")
        # Diamond sigil in middle of forearm
        _bar(0.0, 0.10, 0.28, 0.032, 42, "#a855f7", "rt_viol")
        _bar(0.0, 0.10, 0.28, 0.032, -42, "#a855f7", "rt_viol")
        _bar(0.0, -0.10, 0.28, 0.032, 42, "#f59e0b", "rt_gold2")
        _bar(0.0, -0.10, 0.28, 0.032, -42, "#f59e0b", "rt_gold2")
        # Upper & lower arcane chevron strokes (runic branches)
        _bar(0.11, 0.22, 0.20, 0.028, 32, "#f59e0b", "rt_gold2")
        _bar(-0.11, 0.22, 0.20, 0.028, -32, "#f59e0b", "rt_gold2")
        _bar(0.11, -0.24, 0.20, 0.028, -32, "#a855f7", "rt_viol")
        _bar(-0.11, -0.24, 0.20, 0.028, 32, "#a855f7", "rt_viol")
        # Tiny glowing rune core dot
        _bar(0.0, 0.0, 0.06, 0.06, 45, "#fef08a", "rt_core")
    lt = bpy.data.lights.new(k.name + "_hrpt", "POINT")
    lt.energy = 65.0
    lt.color = (0.96, 0.80, 1.0)
    lob = bpy.data.objects.new(k.name + "_hrpt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 0.65, 0.0)


def badge_f_absorb(k):
    _rank_badge_panel(k, "badge_f_absorb.png", width=3.6, height=1.20, emit_str=1.35)


def badge_s_rank(k):
    _rank_badge_panel(k, "badge_s_rank.png", width=3.0, height=1.00, emit_str=1.45)


def badge_legendary(k):
    _rank_badge_panel(k, "badge_legendary.png", width=3.6, height=1.20, emit_str=1.50)


def badge_mythic(k):
    _rank_badge_panel(k, "badge_mythic.png", width=3.8, height=1.26, emit_str=1.55)


def badge_unknown(k):
    _rank_badge_panel(k, "badge_unknown.png", width=4.2, height=1.40, emit_str=1.65)


def wooden_stick(k):
    """Approved CC0 1.0 KayKit crooked wooden stick (wand.gltf, real texture, scaled to 2.3 studs for R6 fist)."""
    k.glb(os.path.join("assets", "gltf", "stick_cc0_candidates", "wand.gltf"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=2.4, rough=0.82)


def wooden_stick_cracked(k):
    """Approved CC0 KayKit crooked wooden stick splitting open with crisp golden-cyan seal cracks."""
    wooden_stick(k)
    for z, ry, col in ((0.70, 14, "#22d3ee"), (1.15, -16, "#facc15"), (1.50, 14, "#22d3ee")):
        k.box((0.04, 0.20, 0.34), (0.0, 0.0, z), col, rot=(0, ry, 18), emit=1.6, bevel=0.0)


def lightning_katana(k):
    """Approved CC0 1.0 Quaternius curved katana/blade (Sword_2.glb, scaled to 3.65 studs for R6 fist)."""
    k.glb(os.path.join("assets", "gltf", "weapons_cc0_candidates", "katana_sword2.glb"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=0.68, rough=0.28)


def dragon_axe(k):
    """Approved CC0 1.0 Quaternius Golden Double Battleaxe (Axe_Double_Golden.glb, scaled to 3.76 studs for R6 fist)."""
    k.glb(os.path.join("assets", "gltf", "weapons_cc0_candidates", "axe_double_golden.glb"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=1.75, rough=0.28)


def mythic_greatsword(k):
    """Approved CC0 1.0 Quaternius crimson Claymore (Claymore.glb, scaled to 4.48 studs for R6 fist)."""
    k.glb(os.path.join("assets", "gltf", "weapons_cc0_candidates", "mythic_claymore.glb"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=0.68, rough=0.26)


def world_eater_blade(k):
    """Approved CC0 1.0 Quaternius ornate Golden Sword (Sword_Golden.glb, scaled to 4.77 studs for R6 fist)."""
    k.glb(os.path.join("assets", "gltf", "weapons_cc0_candidates", "world_eater_golden.glb"),
          loc=(0, 0, 0.0), rot=(0, 0, 0), scale=0.80, rough=0.24)


def awakening_crystal(k):
    """Clean toy-like Roblox Awakening Crystal on a stepped stone pedestal (crisp, zero bloom washout)."""
    k.cyl(2.5, 0.65, (0, 0, 0.32), "#475569", r2=2.2, sides=6, rough=0.55, bevel=0.04)
    k.cyl(1.9, 0.70, (0, 0, 1.0), "#334155", r2=1.65, sides=6, rough=0.50, bevel=0.04)
    k.torus(2.25, 0.06, (0, 0, 0.68), "#38bdf8", emit=0.9)
    k.cyl(1.10, 4.2, (0, 0, 4.3), "#38bdf8", r2=0.04, sides=6, rough=0.22, emit=0.8, bevel=0.0)
    k.cyl(0.04, 2.1, (0, 0, 3.2), "#6366f1", r2=1.10, sides=6, rough=0.22, emit=0.7, bevel=0.0)
    for i in range(4):
        a = math.radians(i * 90.0 + 45.0)
        k.cyl(0.18, 1.1, (math.cos(a) * 2.0, math.sin(a) * 2.0, 4.6 + (i % 2) * 0.8),
              "#7dd3fc", r2=0.02, rot=(12, -10, i * 90), sides=5, rough=0.25, emit=0.8, bevel=0.0)


def vfx_mythic_charge(k):
    """Sleek violet-crimson Mythic energy rings & wisps around Jax (subtle, never obscures character)."""
    _apply_glow(k.torus(2.6, 0.08, (0, 0, 0.16), "#d946ef"), "vfx_mc_r1", "#d946ef", 2.2, 0.65)
    _apply_glow(k.torus(3.8, 0.06, (0, 0, 0.24), "#f43f5e"), "vfx_mc_r2", "#f43f5e", 2.4, 0.55)
    for i in range(6):
        a = i * 60.0
        rad = math.radians(a)
        col = "#d946ef" if i % 2 == 0 else "#f43f5e"
        ob = k.cyl(0.06, 2.6, (math.cos(rad) * 2.8, math.sin(rad) * 2.8, 1.8 + (i % 3) * 0.7),
                   col, r2=0.01, rot=(18, -14, a), sides=8, bevel=0.0)
        _apply_glow(ob, f"vfx_mc_w{i % 2}", col, 2.4, 0.42)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 600.0
    lt.color = (0.88, 0.25, 0.95)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 2.2, 3.8)


def vfx_absorb_vortex(k):
    """Sleek inward-spiraling cyan-gold energy siphon pulling the beam into Kai's stick."""
    for idx, (rad, thick, y, col) in enumerate((
        (0.50, 0.04, 0.0, "#fef08a"),
        (1.05, 0.05, 0.8, "#22d3ee"),
        (1.75, 0.05, 1.9, "#a855f7"),
        (2.40, 0.06, 3.2, "#f43f5e"),
    )):
        _apply_glow(k.torus(rad, thick, (0, y, 0), col, rot=(90, 0, idx * 30)),
                    f"vfx_av_r{idx}", col, 2.6, 0.72)
    for i in range(6):
        a = i * 60.0
        rad = math.radians(a)
        col = "#22d3ee" if i % 2 == 0 else "#facc15"
        ob = k.cyl(0.04, 2.8, (math.cos(rad) * 1.0, 1.4, math.sin(rad) * 1.0),
                   col, r2=0.01, rot=(72, 0, a), sides=6, bevel=0.0)
        _apply_glow(ob, f"vfx_av_s{i % 2}", col, 2.8, 0.65)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 550.0
    lt.color = (0.35, 0.90, 1.0)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 1.4, 0.4)


def sky_raid_portal(k):
    """Colossal rotating crimson-violet ringed ??? RAID PORTAL tearing open the sky (crisp silhouette)."""
    k.cyl(7.2, 0.35, (0, -0.3, 0), "#090412", rot=(90, 0, 0), sides=24, rough=0.95, bevel=0.0)
    _apply_glow(k.torus(7.6, 0.42, (0, 0.0, 0), "#ff1e56", rot=(90, 0, 0)), "srp_r1", "#ff1e56", 2.8, 0.88)
    _apply_glow(k.torus(8.9, 0.28, (0, 0.15, 0), "#a855f7", rot=(90, 0, 0)), "srp_r2", "#a855f7", 2.4, 0.75)
    _apply_glow(k.torus(10.2, 0.18, (0, 0.25, 0), "#f43f5e", rot=(90, 0, 0)), "srp_r3", "#f43f5e", 2.0, 0.60)
    for i in range(10):
        a = i * 36.0
        rad = math.radians(a)
        col = "#ff1e56" if i % 2 == 0 else "#c084fc"
        ob = k.cyl(0.16, 3.6, (math.cos(rad) * 9.5, 0.1, math.sin(rad) * 9.5),
                   col, r2=0.02, rot=(0, 90 - a, 0), sides=6, bevel=0.0)
        _apply_glow(ob, f"srp_ray_{i % 2}", col, 2.8, 0.70)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1200.0
    lt.color = (1.0, 0.22, 0.45)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 5.0, 0)


def vfx_city_explosion(k):
    """Colossal anime city-scale explosion dome + towering plasma beam pillar + concentric shockwave rings."""
    # Inner white-violet detonation dome
    _apply_glow(k.sphere(16.0, (0, 0, 4.0), "#f5f3ff", scale=(1.0, 1.0, 0.85)), "ce_core", "#f5f3ff", 3.6, 0.88)
    _apply_glow(k.sphere(22.0, (0, 0, 5.0), "#c026d3", scale=(1.0, 1.0, 0.90)), "ce_outer", "#c026d3", 2.8, 0.45)
    # Towering sky-piercing plasma pillar
    _apply_glow(k.cyl(6.5, 85.0, (0, 0, 42.0), "#e879f9", r2=9.5, sides=16, bevel=0.0), "ce_pillar", "#e879f9", 3.2, 0.58)
    _apply_glow(k.cyl(3.2, 90.0, (0, 0, 45.0), "#ffffff", r2=4.5, sides=12, bevel=0.0), "ce_beam", "#ffffff", 4.2, 0.85)
    # Massive expanding horizontal shockwave rings
    _apply_glow(k.torus(28.0, 1.4, (0, 0, 3.0), "#f43f5e"), "ce_r1", "#f43f5e", 3.2, 0.78)
    _apply_glow(k.torus(38.0, 0.9, (0, 0, 8.0), "#a855f7"), "ce_r2", "#a855f7", 2.8, 0.62)
    _apply_glow(k.torus(20.0, 1.1, (0, 0, 26.0), "#38bdf8"), "ce_r3", "#38bdf8", 3.0, 0.68)


def vfx_charge_orb(k):
    """Growing violet-crimson plasma sphere + inward energy needles centered at the tip of Jax's raised sword (NO floor rings!)."""
    _apply_glow(k.sphere(0.65, (0, 0, 0), "#ffffff"), "co_core", "#ffffff", 4.5, 0.94)
    _apply_glow(k.sphere(1.05, (0, 0, 0), "#d946ef"), "co_halo", "#d946ef", 3.0, 0.48)
    _apply_glow(k.torus(1.35, 0.055, (0, 0, 0), "#f43f5e", rot=(35, 25, 0)), "co_r1", "#f43f5e", 3.4, 0.75)
    _apply_glow(k.torus(1.55, 0.045, (0, 0, 0), "#c084fc", rot=(-45, 55, 0)), "co_r2", "#c084fc", 3.2, 0.68)
    rng = random.Random(88)
    for i in range(12):
        az = i * 30.0
        el = rng.uniform(-55, 55)
        rad_a, rad_e = math.radians(az), math.radians(el)
        dist = 2.0
        px = math.cos(rad_a) * math.cos(rad_e) * dist
        py = math.sin(rad_a) * math.cos(rad_e) * dist
        pz = math.sin(rad_e) * dist
        ob = k.cyl(0.035, 1.8, (px, py, pz), "#f5d0fe", r2=0.006, rot=(90 - el, 0, az + 90), sides=6, bevel=0.0)
        _apply_glow(ob, f"co_n{i % 2}", "#f5d0fe" if i % 2 == 0 else "#f43f5e", 3.6, 0.80)


def vfx_sky_beam(k):
    """Angled downward plasma beam shooting straight OUT of Jax's sword tip (origin at 0,0,0 -> shoots along +Y, pitchable via path!)."""
    # Muzzle flash flare right at the sword tip (0, 0, 0)
    _apply_glow(k.sphere(0.95, (0, 0.2, 0), "#ffffff"), "sb_muz", "#ffffff", 4.5, 0.92)
    _apply_glow(k.torus(1.5, 0.09, (0, 0.6, 0), "#f43f5e", rot=(90, 0, 0)), "sb_r0", "#f43f5e", 3.8, 0.85)
    # Long 34-stud beam extending strictly forward along +Y (from y=0 to y=34)
    _apply_glow(k.cyl(0.55, 34.0, (0, 17.0, 0), "#ffffff", r2=0.85, rot=(90, 0, 0), sides=12, bevel=0.0),
                "sb_core", "#ffffff", 4.8, 0.94)
    _apply_glow(k.cyl(1.15, 34.2, (0, 17.1, 0), "#d946ef", r2=1.85, rot=(90, 0, 0), sides=12, bevel=0.0),
                "sb_outer", "#d946ef", 3.2, 0.45)
    for idx, y in enumerate((4.0, 10.5, 18.0, 26.0)):
        _apply_glow(k.torus(1.4 + idx * 0.35, 0.08, (0, y, 0), "#f43f5e", rot=(90, 0, 0)),
                    f"sb_r{idx + 1}", "#f43f5e" if idx % 2 else "#e879f9", 3.6, 0.72)


def _nuke_fireball_mat(name="nuke_fireball_shader"):
    """Terrifying anime nuclear fireball shader: procedural noisy magma/plasma ramp (blinding white -> searing yellow -> molten crimson -> charred black cracks)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 5.2
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3.8
    tex.inputs["Detail"].default_value = 9.0
    tex.inputs["Roughness"].default_value = 0.72
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.28
    cr.elements[0].color = (0.05, 0.01, 0.01, 1.0)    # charred black nuclear veins
    cr.elements[1].position = 0.74
    cr.elements[1].color = (1.0, 0.98, 0.86, 1.0)     # blinding incandescent white-yellow core
    e1 = cr.elements.new(0.44)
    e1.color = (0.92, 0.08, 0.02, 1.0)                # deep terrifying nuclear crimson
    e2 = cr.elements.new(0.58)
    e2.color = (1.0, 0.42, 0.02, 1.0)                 # searing orange fireball
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m["no_haze"] = True
    return m


def _nuke_ash_mat(name="nuke_ash_backlit"):
    """Apocalyptic volcanic mushroom ash shader: dark boiling charcoal core with glowing molten crimson-orange rim so it pops terrifyingly against the night sky."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.4
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.8
    nz.inputs["Detail"].default_value = 6.0
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.55
    nt.links.new(lw.outputs["Facing"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.35
    cr.elements[0].color = (0.06, 0.03, 0.05, 1.0)    # heavy dark volcanic ash core
    cr.elements[1].position = 0.88
    cr.elements[1].color = (1.0, 0.36, 0.04, 1.0)     # searing molten orange backlit edge!
    e1 = cr.elements.new(0.62)
    e1.color = (0.48, 0.07, 0.03, 1.0)                # deep ember crimson midtone
    nt.links.new(add.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    m["no_haze"] = True
    return m


def _fresnel_dome_mat(name="nuke_shockwave_dome"):
    """Crisp anime Fresnel refractive shockwave bubble (transparent center, razor-sharp glowing white-orange rim)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.88, 0.68, 1.0)
    em.inputs["Strength"].default_value = 3.8
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.95, 0.95, 0.95, 1.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    return m


def vfx_nuke_explosion(k):
    """Terrifying 4-layer anime nuclear explosion:
    1. Massive boiling incandescent nuclear fireball ORB (radius 56 studs, towering way above skyscrapers!)
    2. Towering backlit volcanic mushroom stem & colossal 125-stud-wide boiling mushroom cap with molten underbelly
    3. Expanding Fresnel anime Mach shockwave dome + iconic white Wilson condensation collar ring
    4. Ground-hugging Mach blast wave ring + intense nuclear point light casting skyscraper shadows!"""
    fb_mat = _nuke_fireball_mat()
    ash_mat = _nuke_ash_mat()
    dome_mat = _fresnel_dome_mat()

    # 1. MASSIVE BOILING NUCLEAR FIREBALL ORB (main sphere + 12 irregular boiling plasma blisters)
    orb = k.sphere(56.0, (0, 0, 34.0), "#ff4500", scale=(1.04, 1.04, 0.90))
    orb.data.materials.clear()
    orb.data.materials.append(fb_mat)
    orb.visible_shadow = False
    orb.name = k.name + "_nuke_orb"
    rng = random.Random(1945)
    for i in range(12):
        a = math.radians(i * 30.0 + rng.uniform(-10, 10))
        rr = rng.uniform(32.0, 46.0)
        blister = k.sphere(rng.uniform(18.0, 28.0), (math.cos(a) * rr, math.sin(a) * rr, rng.uniform(18.0, 48.0)), "#ff4500")
        blister.data.materials.clear()
        blister.data.materials.append(fb_mat)
        blister.visible_shadow = False

    # 2. TOWERING NUCLEAR MUSHROOM STEM & COLOSSAL CAP (backlit glowing volcanic ash + molten fireball underbelly!)
    stem_holder = bpy.data.objects.new(k.name + "_nuke_cloud", None)
    bpy.context.scene.collection.objects.link(stem_holder)
    stem_holder.parent = k.root
    for z in (56.0, 74.0, 92.0):
        for j in range(6):
            a = math.radians(j * 60.0 + z * 2.0)
            p = k.sphere(17.0, (math.cos(a) * 12.0, math.sin(a) * 12.0, z), "#16111c")
            p.data.materials.clear()
            p.data.materials.append(fb_mat if z < 65.0 else ash_mat)
            p.parent = stem_holder
            p.visible_shadow = False
    # Colossal boiling mushroom cap (z = 104..148, ~125 studs wide!)
    cap_core = k.sphere(46.0, (0, 0, 122.0), "#16111c", scale=(1.55, 1.55, 0.65))
    cap_core.data.materials.clear()
    cap_core.data.materials.append(ash_mat)
    cap_core.parent = stem_holder
    cap_core.visible_shadow = False
    for i in range(12):
        a = math.radians(i * 30.0)
        # Fiery molten glowing underside puffs of the mushroom cap
        u_puff = k.sphere(22.0, (math.cos(a) * 48.0, math.sin(a) * 48.0, 108.0), "#ff4500", scale=(1.25, 1.25, 0.72))
        u_puff.data.materials.clear()
        u_puff.data.materials.append(fb_mat)
        u_puff.parent = stem_holder
        u_puff.visible_shadow = False
        # Dark backlit volcanic ash upper puffs curling over the top
        t_puff = k.sphere(24.0, (math.cos(a) * 56.0, math.sin(a) * 56.0, 128.0), "#16111c", scale=(1.18, 1.18, 0.78))
        t_puff.data.materials.clear()
        t_puff.data.materials.append(ash_mat)
        t_puff.parent = stem_holder
        t_puff.visible_shadow = False

    # 3. EXPANDING FRESNEL MACH SHOCKWAVE DOME (swallows skyscrapers!)
    dome = k.sphere(82.0, (0, 0, 4.0), "#ffffff", scale=(1.0, 1.0, 0.76))
    dome.data.materials.clear()
    dome.data.materials.append(dome_mat)
    dome.visible_shadow = False
    dome.name = k.name + "_nuke_dome"

    # 4. GROUND-HUGGING BLAST WAVE RING + ICONIC WHITE WILSON CONDENSATION COLLAR RING AROUND STEM!
    r1 = _apply_glow(k.torus(76.0, 4.0, (0, 0, 6.0), "#ff6b35"), "nk_r1", "#ff6b35", 4.2, 0.85)
    r1.name = k.name + "_nuke_ring1"
    r2 = _apply_glow(k.torus(66.0, 2.8, (0, 0, 72.0), "#fef9c3"), "nk_r2", "#fef9c3", 3.8, 0.72)
    r2.name = k.name + "_nuke_ring2"

    # Terrifying nuclear flash light illuminating the surrounding skyscrapers & casting radial shadows
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 180000.0
    lt.color = (1.0, 0.42, 0.14)
    lt.shadow_soft_size = 10.0
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 0, 64.0)


def _slash_arc(k, color, edge_col):
    """Sleek, razor-sharp curved crescent anime blade-slash ribbon built with bmesh (Moon Animator / Battlegrounds style)."""
    bm = bmesh.new()
    segs = 18
    r_in, r_out = 1.65, 2.45
    span = math.radians(145.0)
    verts_in, verts_out = [], []
    for i in range(segs + 1):
        u = i / float(segs)
        ang = -span * 0.5 + span * u
        taper = math.sin(math.pi * u)  # razor-sharp tips at both ends, sleek arc in middle!
        ri = r_in + (r_out - r_in) * (1.0 - taper) * 0.70
        ro = r_out + 0.25 * taper
        verts_in.append(bm.verts.new((math.cos(ang) * ri, math.sin(ang) * ri, 0.0)))
        verts_out.append(bm.verts.new((math.cos(ang) * ro, math.sin(ang) * ro, 0.08 * taper)))
    for i in range(segs):
        bm.faces.new((verts_in[i], verts_out[i], verts_out[i + 1], verts_in[i + 1]))
    me = bpy.data.meshes.new(k.name + "_crescent")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(k.name + "_arc", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    _apply_glow(ob, "slash_" + color[1:], color, 3.6, 0.85)
    # Razor-bright inner white-hot core streak
    bm2 = bmesh.new()
    v1, v2 = [], []
    for i in range(segs + 1):
        u = i / float(segs)
        ang = -span * 0.45 + span * 0.9 * u
        taper = math.sin(math.pi * u)
        v1.append(bm2.verts.new((math.cos(ang) * (r_out - 0.28 * taper), math.sin(ang) * (r_out - 0.28 * taper), 0.04)))
        v2.append(bm2.verts.new((math.cos(ang) * (r_out + 0.18 * taper), math.sin(ang) * (r_out + 0.18 * taper), 0.10)))
    for i in range(segs):
        bm2.faces.new((v1[i], v2[i], v2[i + 1], v1[i + 1]))
    me2 = bpy.data.meshes.new(k.name + "_core")
    bm2.to_mesh(me2)
    bm2.free()
    ob2 = bpy.data.objects.new(k.name + "_core", me2)
    bpy.context.scene.collection.objects.link(ob2)
    ob2.parent = k.root
    _apply_glow(ob2, "slash_core_" + edge_col[1:], edge_col, 4.8, 0.94)


def vfx_slash_cyan(k):
    _slash_arc(k, "#0ea5e9", "#e0f2fe")


def vfx_slash_crimson(k):
    _slash_arc(k, "#e11d48", "#fce7f3")


def vfx_slash_gold(k):
    _slash_arc(k, "#f59e0b", "#fef9c3")


def vfx_ground_debris(k):
    """Exploding angular stone debris chunks erupting out of the ground on heavy slams & launches."""
    rng = random.Random(404)
    for i in range(14):
        ang = math.radians(i * (360.0 / 14.0) + rng.uniform(-12, 12))
        r = rng.uniform(1.2, 4.2)
        z = rng.uniform(0.6, 3.8)
        sz = rng.uniform(0.35, 0.85)
        k.box((sz, sz * 0.75, sz * 0.6), (math.cos(ang) * r, math.sin(ang) * r, z), "#475569",
              rot=(rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(0, 360)), rough=0.88, bevel=0.05)


def vfx_sky_rift(k):
    """Stage 2 Boss-Tier Portal Buildup: jagged glowing crimson-violet dimensional crack tearing open across the dark sky!"""
    # Main jagged lightning fissure slicing vertically/diagonally through the sky (spans ~24 studs)
    pts = [
        (0.0, 0.0, -12.0), (-1.4, 0.0, -8.5), (1.1, 0.0, -4.8), (-0.8, 0.0, -1.0),
        (1.6, 0.0, 2.8), (-1.2, 0.0, 6.8), (0.9, 0.0, 10.5), (-0.3, 0.0, 13.5),
    ]
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dx, dz = p1[0] - p0[0], p1[2] - p0[2]
        L = math.hypot(dx, dz)
        mx, mz = (p0[0] + p1[0]) * 0.5, (p0[2] + p1[2]) * 0.5
        ang = math.degrees(math.atan2(dx, dz))
        # Outer crimson-magenta fracture aura
        ob_out = k.box((0.95, 0.45, L + 0.5), (mx, 0.0, mz), "#ff1e56", rot=(0, ang, 0), bevel=0.0)
        _apply_glow(ob_out, f"rift_o{i}", "#ff1e56", 4.8, 0.88)
        # Razor-bright white-pink inner dimensional tear core
        ob_in = k.box((0.36, 0.55, L + 0.3), (mx, 0.1, mz), "#fff1f2", rot=(0, ang, 0), bevel=0.0)
        _apply_glow(ob_in, f"rift_i{i}", "#fff1f2", 6.5, 0.96)
    # Spider-webbing side fracture branches shooting out from the crack
    branches = [
        ((-0.8, 0.0, -1.0), (-5.5, 0.0, -3.2)),
        ((1.6, 0.0, 2.8), (6.4, 0.0, 5.4)),
        ((-1.2, 0.0, 6.8), (-5.8, 0.0, 9.2)),
        ((1.1, 0.0, -4.8), (5.2, 0.0, -7.0)),
    ]
    for j, (p0, p1) in enumerate(branches):
        dx, dz = p1[0] - p0[0], p1[2] - p0[2]
        L = math.hypot(dx, dz)
        mx, mz = (p0[0] + p1[0]) * 0.5, (p0[2] + p1[2]) * 0.5
        ang = math.degrees(math.atan2(dx, dz))
        ob = k.box((0.42, 0.30, L), (mx, 0.0, mz), "#c026d3", rot=(0, ang, 0), bevel=0.0)
        _apply_glow(ob, f"rift_b{j}", "#e879f9" if j % 2 else "#ff1e56", 4.5, 0.85)
    # Ominous crimson lightning flash point light illuminating the skyscrapers below
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 1600.0
    lt.color = (1.0, 0.14, 0.34)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0, 6.0, 1.0)


def _bind_food_tex(holder):
    tex_path = os.path.join(ROOT_DIR, "assets", "gltf", "food", "Textures", "colormap.png")
    if not os.path.exists(tex_path):
        return
    img = bpy.data.images.load(tex_path, check_existing=True)
    for o in [holder] + list(holder.children_recursive):
        if o.type == "MESH" and o.data:
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == "TEX_IMAGE":
                            n.image = img
                        elif n.type == "BSDF_PRINCIPLED":
                            n.inputs["Roughness"].default_value = 0.55


def cookie_plate(k):
    """Hand-held ceramic plate stacked with chocolate-chip cookies (Kenney CC0 food GLBs)."""
    h_p = k.glb("assets/gltf/food/plate.glb", loc=(0.0, 0.0, 0.0), scale=2.0)
    _bind_food_tex(h_p)
    for cx, cy, cz, yaw in ((-0.26, -0.14, 0.16, 15), (0.26, -0.10, 0.16, -25), (0.0, 0.22, 0.16, 40), (0.0, 0.0, 0.30, 5)):
        h_c = k.glb("assets/gltf/food/cookie.glb", loc=(cx, cy, cz), rot=(0, 0, yaw), scale=2.2)
        _bind_food_tex(h_c)


def broken_blue_mug(k):
    """Shattered favorite blue ceramic mug on the kitchen floor with ceramic shards and dark spill puddle."""
    # Dark coffee/tea spill puddle on floor
    k.cyl(1.35, 0.04, (0.1, 0.0, 0.02), "#3b2314", sides=20, rough=0.12, bevel=0.0)
    # Tilted blue mug (Kenney CC0 mug.glb overridden to vibrant cobalt blue ceramic)
    k.glb("assets/gltf/food/mug.glb", loc=(-0.25, 0.10, 0.36), rot=(82, 18, -32), scale=2.6, color="#2563eb", rough=0.18)
    # Scattered broken blue ceramic shards + white inner fracture edges
    shards = [
        (0.85, -0.45, 0.08, (0.48, 0.32, 0.08), (12, 8, 35), "#2563eb"),
        (0.55, 0.62, 0.07, (0.38, 0.26, 0.07), (-8, 15, -42), "#3b82f6"),
        (-0.88, -0.52, 0.07, (0.44, 0.28, 0.07), (10, -14, 65), "#1d4ed8"),
        (0.20, -0.82, 0.06, (0.30, 0.22, 0.06), (6, 12, 18), "#e2e8f0"),
        (-0.62, 0.78, 0.06, (0.32, 0.20, 0.06), (-12, -8, -70), "#60a5fa"),
        (1.05, 0.25, 0.05, (0.24, 0.18, 0.05), (4, 6, 110), "#2563eb"),
    ]
    for x, y, z, sz, rot, col in shards:
        k.box(sz, (x, y, z), col, rot=rot, rough=0.22, bevel=0.02)


def grocery_bag(k):
    """Paper grocery bag with groceries peeking out (Kenney CC0 food GLB)."""
    h_b = k.glb("assets/gltf/food/bag.glb", loc=(0.0, 0.0, 0.0), scale=2.8)
    _bind_food_tex(h_b)
    # Subtle colorful groceries peeking out top (greens + baguette + milk carton)
    k.cyl(0.18, 0.95, (-0.22, 0.06, 1.65), "#d97706", rot=(12, -16, 0), sides=12, rough=0.7)
    k.sphere(0.24, (0.22, -0.05, 1.68), "#22c55e", scale=(1.1, 0.9, 1.2), rough=0.75)
    k.box((0.36, 0.36, 0.55), (0.05, 0.18, 1.60), "#f8fafc", rot=(0, 8, 15), rough=0.35, bevel=0.03)


def bedroom_door_leaf(k):
    """Detailed dark-wood paneled bedroom door hinged at x=0 (width 4.0, height 7.6) with brass knob & deadbolt."""
    wood = "#5c3a21"
    panel = "#4a2e1a"
    brass = "#facc15"
    # Main door slab (x from 0 to 4.0 so hinge is at x=0)
    k.box((4.0, 0.26, 7.6), (2.0, 0.0, 3.8), wood, rough=0.52, bevel=0.04)
    # Recessed decorative upper and lower wood panels on both sides
    for sy in (-0.12, 0.12):
        k.box((2.8, 0.06, 2.7), (2.0, sy, 5.55), panel, rough=0.58, bevel=0.02)
        k.box((2.8, 0.06, 2.5), (2.0, sy, 1.95), panel, rough=0.58, bevel=0.02)
    # Brass doorknob + lock deadbolt on right edge (x = 3.5)
    for sy in (-0.24, 0.24):
        k.sphere(0.16, (3.45, sy, 3.55), brass, rough=0.22)
        k.cyl(0.12, 0.08, (3.45, sy * 0.72, 4.15), brass, rot=(90, 0, 0), sides=16, rough=0.25)


def vfx_knock_ripple(k):
    """Expanding eerie sonic shock-ring ripple bursting from a door or window glass on every KNOCK!"""
    r1 = k.torus(1.35, 0.045, (0.0, 0.0, 0.0), "#f8fafc", rot=(90, 0, 0), seg=32, ring=8)
    _apply_glow(r1, "knock_r1", "#f8fafc", 2.4, 0.78)
    r2 = k.torus(2.05, 0.032, (0.0, 0.04, 0.0), "#ef4444", rot=(90, 0, 0), seg=32, ring=8)
    _apply_glow(r2, "knock_r2", "#ef4444", 2.1, 0.58)
    lt = bpy.data.lights.new(k.name + "_pt", "POINT")
    lt.energy = 35.0
    lt.color = (1.0, 0.78, 0.78)
    lob = bpy.data.objects.new(k.name + "_pt", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0.0, 0.4, 0.0)


def vfx_dust_motes(k):
    """Subtle floating atmospheric dust motes drifting in moonlight or porch-light beams."""
    rng = random.Random(2026)
    for i in range(16):
        px = rng.uniform(-6.5, 6.5)
        py = rng.uniform(-4.5, 3.0)
        pz = rng.uniform(4.2, 8.2)
        r = rng.uniform(0.016, 0.032)
        ob = k.sphere(r, (px, py, pz), "#cbd5e1", rough=0.2)
        _apply_glow(ob, f"mote_{i}", "#94a3b8", 1.1, 0.35)


def vfx_shadow_tendrils(k):
    """Creeping pitch-black shadow smoke & jagged dark tendrils rising behind the Doppelganger."""
    dark_m = S.mat("vfx_sh_dark", "#050308", 0.95)
    # Writhing dark tendrils curving upward behind the antagonist
    specs = [
        (-1.4, -0.8, 1.8, (0.36, 0.36, 3.6), (8, -18, 12)),
        (1.5, -0.9, 2.1, (0.34, 0.34, 4.0), (-6, 20, -10)),
        (-2.2, -1.1, 2.8, (0.28, 0.28, 3.8), (12, -28, 22)),
        (2.3, -1.0, 2.6, (0.26, 0.26, 3.5), (-10, 26, -18)),
        (0.0, -1.2, 3.6, (0.45, 0.35, 4.2), (6, 0, 0)),
        (-0.8, -1.0, 4.4, (0.24, 0.24, 2.8), (-14, -15, 8)),
        (0.9, -1.0, 4.3, (0.24, 0.24, 2.8), (14, 15, -8)),
    ]
    for i, (x, y, z, sz, rot) in enumerate(specs):
        ob = k.box(sz, (x, y, z), "#050308", rot=rot, rough=0.95, bevel=0.08)
        ob.data.materials.clear()
        ob.data.materials.append(dark_m)
    # Dark shadowy mist clouds at feet/shoulders
    for j, (x, y, z, r) in enumerate(((-1.2, -0.6, 0.9, 1.3), (1.2, -0.6, 1.0, 1.3), (0.0, -0.9, 2.6, 1.6))):
        ob = k.sphere(r, (x, y, z), "#06040a", scale=(1.2, 0.7, 1.1), rough=0.95)
        _apply_glow(ob, f"sh_mist_{j}", "#09040e", 0.15, 0.55)
    # Subtle eerie under-chin crimson/cold dread rim light
    lt = bpy.data.lights.new(k.name + "_dread", "POINT")
    lt.energy = 85.0
    lt.color = (0.95, 0.14, 0.18)
    lob = bpy.data.objects.new(k.name + "_dread", lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.parent = k.root
    lob.location = (0.0, 1.4, 2.2)


def vfx_knock_dust(k):
    """Grounded horror plaster/dust puff bursting off a struck door or window frame (no neon rings)."""
    rng = random.Random(77)
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0
        dist = rng.uniform(0.35, 1.15)
        px = math.cos(ang) * dist
        pz = math.sin(ang) * dist
        r = rng.uniform(0.14, 0.28)
        ob = k.sphere(r, (px, 0.12, pz), "#94a3b8", scale=(1.1, 0.45, 1.1), rough=0.9)
        _apply_glow(ob, f"kdust_{i}", "#64748b", 0.35, 0.38)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "candy_red candy_yellow jawbreaker_purple silver_coin candy_jar mystery_jar "
    "card_flame card_speed card_lightning card_zero_gray card_zero_gold card_zero_giant card_zero_red "
    "boulder town_gate_leaf frozen_dust giant_grab_hand flame_burst vfx_fire_pillar vfx_speed_trail "
    "vfx_lightning_strike vfx_teleport_smoke vfx_impact_dust fog_bank "
    "hp_9999_red hp_9999_gold hp_1_gray hp_1_red hp_400_blue hp_1200_purple flaming_greatsword "
    "vfx_sword_sparks vfx_energy_blast vfx_rain vfx_swap_lightning vfx_gold_aura vfx_sword_shatter "
    "badge_f_rank badge_f_absorb badge_s_rank badge_legendary badge_mythic badge_unknown "
    "wooden_stick wooden_stick_cracked lightning_katana dragon_axe mythic_greatsword world_eater_blade "
    "awakening_crystal vfx_mythic_charge vfx_absorb_vortex sky_raid_portal vfx_city_explosion "
    "vfx_charge_orb vfx_sky_beam vfx_nuke_explosion vfx_slash_cyan vfx_slash_crimson vfx_slash_gold "
    "vfx_ground_debris vfx_sky_rift "
    "cookie_plate broken_blue_mug grocery_bag bedroom_door_leaf vfx_knock_ripple vfx_dust_motes "
    "vfx_shadow_tendrils vfx_knock_dust "
    "num_zero num_999 num_1000_gold tag_pain_absorbed ui_limit_reached backpack "
    "clock_80_white clock_76_white clock_84_white clock_80_red clock_01_red clock_80_gold clock_00_red clock_02_up clock_05_up clock_countup vfx_black_hands "
    "life_orb_gold mom_gold_glow hand_rune").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
