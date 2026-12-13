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


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon "
    "candy_red candy_yellow jawbreaker_purple silver_coin candy_jar mystery_jar "
    "card_flame card_speed card_lightning card_zero_gray card_zero_gold card_zero_giant card_zero_red "
    "boulder town_gate_leaf frozen_dust giant_grab_hand flame_burst vfx_fire_pillar vfx_speed_trail "
    "vfx_lightning_strike vfx_teleport_smoke vfx_impact_dust fog_bank").split()}


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
