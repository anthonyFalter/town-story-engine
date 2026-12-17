"""quiet_hospital_room: realistic, matte, textured cozy hospital room built with real CC0
Kenney Furniture 3D models (bedSingle, cabinetBedDrawerTable, chairCushion, desk, computerScreen,
bookcaseOpen, books, bear, doorway) + real CC0 textured floor. Zero floor glare, zero neon bloom!
"""
import math
import os
import sys
import bpy
import sets as S
if os.path.dirname(__file__) not in sys.path:
    sys.path.insert(0, os.path.dirname(__file__))
import _furn
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    # Real CC0 textured matte hospital floor & walls (rough=0.90 -> ZERO white glare blobs!)
    floor_mat = S.concrete_mat("qh_floor_tex", tint="#9aa7b8")
    wall_mat = S.concrete_mat("qh_wall_tex", tint="#cbd5e1")
    wall_low = S.concrete_mat("qh_wall_low_tex", tint="#6c7d92")
    ceil_mat = mat("qh_ceil", "#e2e8f0", 0.92)
    trim_col = mat("qh_trim", "#f1f5f9", 0.65)
    win_night = emit_mat("qh_win_night", "#2b4a78", 1.15)
    star_w = emit_mat("qh_star", "#f8fafc", 1.5)
    city_glow = emit_mat("qh_city", "#ffd580", 1.4)
    metal = mat("qh_metal", "#cbd5e1", 0.50)
    iv_bag = mat("qh_iv", "#bae6fd", 0.35)

    plane("qh_floor_ext", -40, -40, 40, 40, 0.0, floor_mat)

    B = Batch("qh_back")
    # Textured back wall (-y = -7.8)
    B.box((0.0, -7.8, 6.0), (24.0, 0.6, 12.0), wall_mat)
    B.box((0.0, -7.45, 1.8), (24.0, 0.15, 3.6), wall_low)
    B.box((0.0, -7.42, 3.65), (24.0, 0.22, 0.22), trim_col)

    # Tall night window on back-left (soft, non-glowing night sky + stars)
    B.box((-5.4, -7.42, 6.6), (5.6, 0.28, 5.8), trim_col)
    B.box((-5.4, -7.36, 6.6), (5.0, 0.12, 5.2), win_night)
    for sx, sz in [(-7.0, 8.2), (-6.1, 7.6), (-4.4, 8.4), (-3.6, 7.3), (-5.0, 8.0)]:
        B.box((sx, -7.29, sz), (0.12, 0.06, 0.12), star_w)
    for cx in (-7.0, -6.1, -4.6, -3.7):
        B.box((cx, -7.29, 4.6), (0.45, 0.06, 0.55), city_glow)
    B.box((-5.4, -7.25, 6.6), (0.20, 0.18, 5.3), trim_col)
    B.box((-5.4, -7.25, 6.6), (5.1, 0.18, 0.20), trim_col)

    # Simple subtle IV stand beside bed (matte metal, zero glow)
    B.box((-2.8, -5.2, 0.12), (1.3, 1.3, 0.18), metal)
    B.box((-2.8, -5.2, 3.1), (0.12, 0.12, 6.0), metal)
    B.box((-2.8, -5.2, 6.0), (1.0, 0.10, 0.10), metal)
    B.box((-2.4, -5.2, 5.3), (0.40, 0.20, 0.78), iv_bag)
    B.build()

    # Real CC0 Kenney 3D Furniture models (scaled to full Roblox character proportions!)
    from mathutils import Vector
    cache = {}
    bed_objs = _furn.place_furn("bedSingle.glb", cache, (0.0, 0.0, 0.0), yaw=90.0, scale=7.4)
    # Auto-center the bed's exact bounding box onto (-2.2, -3.4, 0.0) so actors lying at (-2.2, -3.4) sit DEAD-CENTER!
    bpy.context.view_layer.update()
    b_meshes = [o for o in bed_objs if o.type == "MESH"]
    b_pts = [o.matrix_world @ Vector(c) for o in b_meshes for c in o.bound_box]
    if b_pts:
        cx = 0.5 * (min(p.x for p in b_pts) + max(p.x for p in b_pts))
        cy = 0.5 * (min(p.y for p in b_pts) + max(p.y for p in b_pts))
        bed_objs[0].location.x += (-2.2 - cx)
        bed_objs[0].location.y += (-3.4 - cy)
    _furn.place_furn("cabinetBedDrawerTable.glb", cache, (6.2, -5.0, 0.0), yaw=0.0, scale=7.2, occ=True)
    _furn.place_furn("bear.glb", cache, (6.2, -5.0, 2.7), yaw=-20.0, scale=5.5, occ=True)
    _furn.place_furn("desk.glb", cache, (7.6, -1.0, 0.0), yaw=-90.0, scale=6.8, occ=True)
    _furn.place_furn("computerScreen.glb", cache, (7.0, -1.0, 3.1), yaw=-90.0, scale=6.8, occ=True)
    _furn.place_furn("chairCushion.glb", cache, (-6.2, -3.2, 0.0), yaw=30.0, scale=6.8, occ=True)
    _furn.place_furn("bookcaseOpen.glb", cache, (-9.2, -6.2, 0.0), yaw=0.0, scale=6.8)
    _furn.place_furn("books.glb", cache, (-9.2, -6.0, 3.5), yaw=0.0, scale=6.4)
    _furn.place_furn("coatRackStanding.glb", cache, (9.2, -6.2, 0.0), yaw=0.0, scale=6.8)

    # Cutaway walls
    left = S.box("qh_wall_l", (-11.8, 0.0, 6.0), (0.5, 16.0, 12.0), wall_mat, bevel=0)
    right = S.box("qh_wall_r", (11.8, 0.0, 6.0), (0.5, 16.0, 12.0), wall_mat, bevel=0)
    front = S.box("qh_wall_f", (0.0, 8.2, 6.0), (24.0, 0.5, 12.0), wall_mat, bevel=0)
    ceil = S.box("qh_ceil_o", (0.0, 0.0, 12.0), (24.0, 16.5, 0.5), ceil_mat, bevel=0)
    S.cutaway([left], (-11.5, 0.0, 0.0), (1, 0, 0))
    S.cutaway([right], (11.5, 0.0, 0.0), (-1, 0, 0))
    S.cutaway([front], (0.0, 7.9, 0.0), (0, -1, 0))
    S.cutaway([ceil], (0.0, 0.0, 11.7), (0, 0, -1))

    # Soft, even, natural indoor lighting (large area lights, moderate energy, ZERO floor hotspot!)
    overhead = bpy.data.lights.new("qh_overhead", "AREA")
    overhead.energy = 900.0
    overhead.color = (0.94, 0.96, 1.0)
    overhead.size = 14.0
    oob = bpy.data.objects.new("qh_overhead", overhead)
    bpy.context.scene.collection.objects.link(oob)
    oob.location = (0.0, -1.0, 10.8)
    oob.rotation_euler = (0.0, 0.0, 0.0)

    warm_lamp = bpy.data.lights.new("qh_warm_side", "POINT")
    warm_lamp.energy = 550.0
    warm_lamp.color = (1.0, 0.84, 0.62)
    warm_lamp.shadow_soft_size = 2.0
    wob = bpy.data.objects.new("qh_warm_side", warm_lamp)
    bpy.context.scene.collection.objects.link(wob)
    wob.location = (4.8, -3.5, 4.8)
