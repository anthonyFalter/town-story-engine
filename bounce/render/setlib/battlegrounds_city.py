"""battlegrounds_city: vibrant anime-Roblox neon battlegrounds plaza surrounded by CC0 Kenney City skyscrapers,
glowing cyan-violet combat ring, neon light pillars, and cracked battle ruins.

Coordinates (studs):
- Flat unobstructed combat ring: x in [-18, 18], y in [-18, 16] (camera primarily on +y side).
- Cracked plaza ruins & battle walls along -Y (y = -24..-28) and sides (-X/+X), keeping +Y corridor open.
- Towering stylized skyscrapers & neon billboards form an anime-city skyline around the back & flanks.
- All static environment geometry is prefixed with `set_` so `_anti_clip_cam()` protects every camera angle.
Looks: "battlegrounds_neon" (default), "mono_fog" (impact freeze), "arena_dark".
"""
import math
import os

import bpy
import sets as S
from sets import Batch, mat, plane

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BG_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "battlegrounds")
ARENA_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "arena")
BG_TEX = os.path.join(BG_DIR, "Textures", "colormap.png")
ARENA_TEX = os.path.join(ARENA_DIR, "dungeon_texture.png")


def _fix_materials(me, tex_path, rough=0.72):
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
                node.inputs["Roughness"].default_value = rough


def _load_glb(base_dir, filename, cache, tex_path=BG_TEX, rough=0.72):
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
            _fix_materials(o.data, tex_path, rough=rough)
            for col in list(o.users_collection):
                col.objects.unlink(o)
            meshes.append((o.name, o.data, o.matrix_world.copy()))
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    cache[key] = meshes
    return meshes


def _place(base_dir, filename, cache, loc, yaw=0.0, scale=1.0, color=None, rough=0.72, tex_path=BG_TEX):
    meshes = _load_glb(base_dir, filename, cache, tex_path=tex_path, rough=rough)
    holder = bpy.data.objects.new(f"set_bg_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    mat_ov = mat(f"bg_ov_{color}", color, rough) if color else None
    for name, me, mw in meshes:
        ob = bpy.data.objects.new(f"set_bg_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
        if mat_ov:
            ob.data = me.copy()
            ob.data.materials.clear()
            ob.data.materials.append(mat_ov)
    return holder


def _neon_light(name, loc, energy=2600.0, color=(0.22, 0.78, 1.0)):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = 1.2
    if hasattr(lt, "use_shadow"):
        lt.use_shadow = True
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def build(rng, lk):
    cache = {}
    # 1. Vast dark slate-indigo plaza floor so no void is ever visible
    ground_mat = S.concrete_mat("bg_ground", "#1e2436")
    plane("set_bg_floor_base", -220, -220, 220, 220, -0.06, ground_mat)

    # 2. Central battlegrounds tiled plaza slabs (-22..22)
    tile_mat_a = mat("bg_tile_a", "#262f47", rough=0.58)
    tile_mat_b = mat("bg_tile_b", "#1c2336", rough=0.62)
    b_floor = Batch("set_bg_plaza_tiles")
    for gx in range(-4, 5):
        for gy in range(-4, 5):
            m = tile_mat_a if (gx + gy) % 2 == 0 else tile_mat_b
            b_floor.box((gx * 6.0, gy * 6.0, -0.01), (5.75, 5.75, 0.05), m)
    b_floor.build()

    # 3. Subtle glowing cyan & violet combat rings + radial plaza lines (crisp trim, zero bloom washout)
    cyan_glow = mat("bg_neon_cyan", "#22d3ee", rough=0.35, emit=1.1)
    violet_glow = mat("bg_neon_violet", "#a855f7", rough=0.35, emit=1.0)
    b_rings = Batch("set_bg_neon_rings")
    for r_ring, m_ring, segs, w_seg in (
        (6.8, cyan_glow, 24, 1.85),
        (14.8, violet_glow, 32, 3.0),
        (23.5, cyan_glow, 36, 4.1),
    ):
        for i in range(segs):
            a = 2 * math.pi * i / segs
            b_rings.box((math.cos(a) * r_ring, math.sin(a) * r_ring, 0.04),
                        (w_seg, 0.28, 0.06), m_ring, yaw=math.degrees(a) + 90.0)
    # 4 cardinal glowing plaza strips leading toward the center
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        b_rings.box((math.cos(rad) * 15.2, math.sin(rad) * 15.2, 0.04),
                    (14.5, 0.32, 0.06), cyan_glow, yaw=ang_deg)
    b_rings.build()

    # 4. Cracked plaza perimeter walls, decorated pillars & battle rubble (keeping +Y camera corridor open!)
    R_wall = 28.5
    wall_scale = 2.4
    n_arc = 14
    for i in range(n_arc):
        ang_deg = i * (360.0 / n_arc)
        if 45.0 <= ang_deg <= 135.0:
            continue
        rad = math.radians(ang_deg)
        wx = math.cos(rad) * R_wall
        wy = math.sin(rad) * R_wall
        face_yaw = ang_deg + 90.0
        fn = "wall_cracked.glb" if i % 2 == 0 else "wall_arched.glb"
        _place(ARENA_DIR, fn, cache, (wx, wy, 0.0), yaw=face_yaw, scale=wall_scale,
               color="#252c40", rough=0.75, tex_path=ARENA_TEX)

        # Neon-trimmed plaza pillars between wall sections
        p_ang = ang_deg + (180.0 / n_arc)
        p_rad = math.radians(p_ang)
        px = math.cos(p_rad) * (R_wall - 1.5)
        py = math.sin(p_rad) * (R_wall - 1.5)
        _place(ARENA_DIR, "pillar_decorated.glb", cache, (px, py, 0.0), yaw=p_ang + 90.0, scale=2.5,
               color="#1f2937", rough=0.65, tex_path=ARENA_TEX)

    # Tall sleek neon light pylons framing the plaza
    pylon_dark = mat("bg_pylon_dark", "#141928", rough=0.45)
    b_pylons = Batch("set_bg_neon_pylons")
    pylon_coords = [
        (-19.5, -18.5, cyan_glow), (19.5, -18.5, cyan_glow),
        (-24.0, -4.0, violet_glow), (24.0, -4.0, violet_glow),
        (-12.0, -25.0, violet_glow), (12.0, -25.0, violet_glow),
        (-22.5, 11.0, cyan_glow), (22.5, 11.0, cyan_glow),
    ]
    for px, py, glow_m in pylon_coords:
        b_pylons.box((px, py, 6.5), (1.3, 1.3, 13.0), pylon_dark)
        b_pylons.box((px, py + 0.68, 6.8), (0.35, 0.14, 11.2), glow_m)
        b_pylons.box((px, py - 0.68, 6.8), (0.35, 0.14, 11.2), glow_m)
        b_pylons.box((px, py, 13.2), (1.8, 1.8, 0.45), glow_m)
    b_pylons.build()

    # Battle-scarred rubble & crumbling outer ruins (used for Jax cornering Mia & post-blast debris)
    for rx, ry, ryaw, rsc in (
        (-16.0, -17.5, 22, 2.2), (16.5, -17.0, -35, 2.3),
        (-18.5, 6.5, 105, 1.9), (18.5, 7.0, -70, 2.0),
        (-8.5, -22.5, 14, 2.2), (9.0, -22.0, -18, 2.1),
    ):
        _place(ARENA_DIR, "rubble_large.glb", cache, (rx, ry, 0.0), yaw=ryaw, scale=rsc,
               color="#2a3247", rough=0.82, tex_path=ARENA_TEX)

    # 5. Stylized CC0 Kenney City skyscrapers wrapping the skyline (-Y back and -X/+X flanks)
    skyscrapers = [
        ("building-skyscraper-a.glb", -46.0, -56.0, 15, 18.0),
        ("building-skyscraper-b.glb", -20.0, -64.0, 0, 21.0),
        ("building-skyscraper-c.glb", 6.0, -68.0, 90, 22.0),
        ("building-skyscraper-d.glb", 32.0, -60.0, -15, 19.5),
        ("building-skyscraper-e.glb", 54.0, -48.0, -45, 17.5),
        ("building-skyscraper-b.glb", -62.0, -28.0, 65, 17.0),
        ("building-skyscraper-d.glb", 62.0, -24.0, -65, 18.0),
        ("building-skyscraper-a.glb", -60.0, 6.0, 85, 15.5),
        ("building-skyscraper-c.glb", 60.0, 10.0, -85, 16.0),
        ("building-a.glb", -38.0, -38.0, 20, 15.0),
        ("building-b.glb", 38.0, -38.0, -20, 15.0),
        ("building-d.glb", -45.0, -12.0, 80, 14.0),
        ("building-f.glb", 45.0, -12.0, -80, 14.0),
        ("building-h.glb", -14.0, -44.0, 0, 14.5),
        ("building-k.glb", 16.0, -44.0, 180, 14.5),
    ]
    for fn, bx, by, byaw, bsc in skyscrapers:
        _place(BG_DIR, fn, cache, (bx, by, 0.0), yaw=byaw, scale=bsc, tex_path=BG_TEX, rough=0.68)

    # Subtle rooftop neon accents on the skyline
    pink_glow = mat("bg_neon_pink", "#f43f5e", rough=0.35, emit=1.3)
    b_signs = Batch("set_bg_skyline_neon")
    for sx, sy, sz, sw, sh, syaw, sm in (
        (-20.0, -52.0, 26.0, 14.0, 1.4, 0, cyan_glow),
        (6.0, -55.0, 32.0, 16.0, 1.6, 0, violet_glow),
        (32.0, -49.0, 22.0, 12.0, 1.3, -15, pink_glow),
        (-42.0, -45.0, 20.0, 12.0, 1.3, 25, cyan_glow),
        (-48.0, -18.0, 18.0, 11.0, 1.2, 75, violet_glow),
        (48.0, -18.0, 18.0, 11.0, 1.2, -75, pink_glow),
    ):
        b_signs.box((sx, sy, sz), (sw, 0.4, sh), sm, yaw=syaw)
    b_signs.build()

    # 6. Balanced twilight rim & front fill lights (clean separation without blowing out colors)
    _neon_light("bg_rim_cyan_l", (-16.0, -12.0, 14.0), energy=1200.0, color=(0.55, 0.85, 1.0))
    _neon_light("bg_rim_violet_r", (16.0, -12.0, 14.0), energy=1200.0, color=(0.82, 0.65, 1.0))
    _neon_light("bg_front_fill", (0.0, 16.0, 12.0), energy=1100.0, color=(0.94, 0.96, 1.0))
