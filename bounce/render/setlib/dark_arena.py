"""dark_arena: dark-fantasy stone colosseum arena built with CC0 KayKit Dungeon Remastered GLBs.

Coordinates (studs):
- Combat ring: x in [-18, 18], y in [-18, 14] (actors fight near origin; camera primarily on +y side).
- Back iron gate & archway: y = -26, x = 0.
- Perimeter stone colosseum walls, decorated pillars, crimson banners, tiered spectator stands,
  blazing torches (practical warm PointLights), and battle-scarred rubble wrap the back & sides
  while keeping the +y camera corridor open so no shot clips into walls.
Looks: "arena_dark" (default), "mono_fog" (monochrome impact/swap freeze), "dark_fog".
"""
import math
import os

import bpy
import sets as S
from sets import Batch, mat, plane

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ARENA_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "arena")
TOWN_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "town")
TEX_PATH = os.path.join(ARENA_DIR, "dungeon_texture.png")


def _fix_materials(me, tex_path):
    if not tex_path or not os.path.exists(tex_path):
        return
    img = bpy.data.images.load(tex_path, check_existing=True)
    for m in me.materials:
        if not m or not m.use_nodes:
            continue
        for node in m.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                node.image = img
            elif node.type == "BSDF_PRINCIPLED":
                node.inputs["Roughness"].default_value = 0.78


def _load_glb(base_dir, filename, cache, tex_path=TEX_PATH):
    key = (base_dir, filename)
    if key in cache:
        return cache[key]
    path = os.path.join(base_dir, filename)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    meshes = []
    for o in added:
        if o.type in ("LIGHT", "CAMERA", "SPEAKER"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type == "MESH":
            _fix_materials(o.data, tex_path)
            for col in list(o.users_collection):
                col.objects.unlink(o)
            meshes.append((o.name, o.data, o.matrix_world.copy()))
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    cache[key] = meshes
    return meshes


def _place(base_dir, filename, cache, loc, yaw=0.0, scale=1.0, color=None, rough=0.82, tex_path=TEX_PATH):
    meshes = _load_glb(base_dir, filename, cache, tex_path=tex_path)
    holder = bpy.data.objects.new(f"set_da_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    mat_ov = mat(f"da_ov_{color}", color, rough) if color else None
    for name, me, mw in meshes:
        ob = bpy.data.objects.new(f"set_da_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
        if mat_ov:
            ob.data = me.copy()
            ob.data.materials.clear()
            ob.data.materials.append(mat_ov)
    return holder


def _torch_light(name, loc, energy=2200.0, color=(1.0, 0.48, 0.16)):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = 0.85
    if hasattr(lt, "use_shadow"):
        lt.use_shadow = True
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def build(rng, lk):
    cache = {}
    # 1. Vast dark stone ground plane so no void is ever visible
    ground_mat = S.concrete_mat("da_ground", "#262a36")
    plane("set_da_floor_base", -180, -180, 180, 180, -0.08, ground_mat)

    # 2. Modular CC0 stone arena floor tiles covering the combat ring (-26..26)
    tile_scale = 2.6   # 4.0 * 2.6 = 10.4 studs per tile
    step = 10.4
    for gx in range(-2, 3):
        for gy in range(-2, 3):
            is_outer = (abs(gx) == 2 or abs(gy) == 2)
            fn = "floor_tile_large_rocks.glb" if (is_outer and (gx + gy) % 2 == 0) else "floor_tile_large.glb"
            _place(ARENA_DIR, fn, cache, (gx * step, gy * step, 0.0), yaw=(gx * 90) % 360, scale=tile_scale)

    # 3. Carved obsidian-crimson battle ring border in the center
    ring_mat = mat("da_ring", "#3a1b24", rough=0.65, emit=0.25)
    b_ring = Batch("set_da_ring")
    R_in = 14.5
    segs = 24
    for i in range(segs):
        a = 2 * math.pi * i / segs
        x = math.cos(a) * R_in
        y = math.sin(a) * R_in
        b_ring.box((x, y, 0.04), (3.8, 0.55, 0.08), ring_mat, yaw=math.degrees(a) + 90)
    b_ring.build()

    # 4. Two-tier circular colosseum walls around back (-Y) and sides (-X, +X), leaving +Y corridor open for cameras
    # Angles in degrees: 0 = +X, 90 = +Y (open camera side), 180 = -X, 270 = -Y (back gate)
    R_wall = 28.0
    wall_scale = 2.6   # 4.0 * 2.6 = 10.4 wide x 10.4 tall
    n_arc = 16
    for i in range(n_arc):
        ang_deg = i * (360.0 / n_arc)
        # Keep camera corridor on +Y (ang in 55..125 deg) open so front/low/wide cameras never clip
        if 55.0 <= ang_deg <= 125.0:
            continue
        rad = math.radians(ang_deg)
        wx = math.cos(rad) * R_wall
        wy = math.sin(rad) * R_wall
        face_yaw = ang_deg + 90.0  # wall normal faces inward toward origin

        # Back center (around 270 deg) = Iron Arena Gate!
        if 258.0 <= ang_deg <= 282.0:
            _place(ARENA_DIR, "wall_gated.glb", cache, (wx, wy, 0.0), yaw=face_yaw, scale=wall_scale)
            _place(TOWN_DIR, "iron_gate.glb", cache, (wx, wy + 1.2, 0.0), yaw=0.0, scale=(4.6, 4.6, 5.0),
                   color="#1e293b", rough=0.6, tex_path=os.path.join(TOWN_DIR, "Textures", "graveyard_colormap.png"))
        else:
            fn = "wall_arched.glb" if i % 2 == 0 else "wall_cracked.glb"
            _place(ARENA_DIR, fn, cache, (wx, wy, 0.0), yaw=face_yaw, scale=wall_scale)

        # Second upper colosseum wall tier
        _place(ARENA_DIR, "wall_arched.glb", cache, (wx, wy, 10.4), yaw=face_yaw, scale=wall_scale)

        # Decorated pillar between segments
        p_ang = ang_deg + (180.0 / n_arc)
        p_rad = math.radians(p_ang)
        px = math.cos(p_rad) * (R_wall - 1.2)
        py = math.sin(p_rad) * (R_wall - 1.2)
        _place(ARENA_DIR, "pillar_decorated.glb", cache, (px, py, 0.0), yaw=p_ang + 90.0, scale=2.6)
        _place(ARENA_DIR, "column.glb", cache, (px, py, 10.4), yaw=p_ang + 90.0, scale=2.5)

        # Crimson tyrant banners & blazing torches on alternating walls
        if i % 2 == 0 and not (258.0 <= ang_deg <= 282.0):
            bx = math.cos(rad) * (R_wall - 2.2)
            by = math.sin(rad) * (R_wall - 2.2)
            _place(ARENA_DIR, "banner_red.glb", cache, (bx, by, 3.8), yaw=face_yaw, scale=2.2)
            tx = math.cos(p_rad) * (R_wall - 3.0)
            ty = math.sin(p_rad) * (R_wall - 3.0)
            _place(ARENA_DIR, "torch_lit.glb", cache, (tx, ty, 6.2), yaw=p_ang + 90.0, scale=2.4)
            _torch_light(f"da_torch_{i}", (tx * 0.92, ty * 0.92, 7.6), energy=2600.0, color=(1.0, 0.45, 0.14))

    # 5. Tiered stone spectator stands on left (-X) and right (+X) sides for elites & panicking crowd
    for sx, yaw in ((-21.5, -90.0), (21.5, 90.0)):
        for sy in (-12.0, 0.0):
            _place(ARENA_DIR, "stairs_wide.glb", cache, (sx, sy, 0.0), yaw=yaw, scale=1.7)

    # 6. Battle-scarred rubble around outer edge of arena
    for rx, ry, ryaw, rsc in (
        (-16.5, -17.0, 25, 2.2), (17.0, -16.5, -40, 2.4),
        (-19.0, 7.5, 110, 2.0), (19.0, 8.0, -75, 2.1),
        (-9.5, -22.5, 15, 2.3), (10.0, -22.0, -20, 2.0),
    ):
        _place(ARENA_DIR, "rubble_large.glb", cache, (rx, ry, 0.0), yaw=ryaw, scale=rsc)

    # 7. Dramatic arena overhead moonlight + rim fill so characters & faces pop cleanly
    _torch_light("da_hero_rim_l", (-12.0, -10.0, 14.0), energy=3200.0, color=(0.55, 0.65, 1.0))
    _torch_light("da_hero_rim_r", (12.0, -10.0, 14.0), energy=3200.0, color=(1.0, 0.45, 0.25))
