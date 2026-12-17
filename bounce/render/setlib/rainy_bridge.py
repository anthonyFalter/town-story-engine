"""rainy_bridge: textured riverside town bridge built with real CC0 ambientCG ground textures
and real CC0 Kenney 3D models (houses, trees, streetlamps, iron fences, stone pillars, mountains).
Zero flat untextured house boxes, zero neon bloom washout — clean, crisp Roblox Studio look.
"""
import math
import os
import bpy
import sets as S
from sets import Batch, mat, emit_mat, plane

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOWN_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "town")
TEX_DIR = os.path.join(TOWN_DIR, "Textures")

_TEX_MAP = {
    "house_": "suburban_colormap.png",
    "tree_": "suburban_colormap.png",
    "streetlamp_": "roads_colormap.png",
    "iron_": "graveyard_colormap.png",
    "stone_": "graveyard_colormap.png",
    "pillar_": "graveyard_colormap.png",
    "cliff_": "graveyard_colormap.png",
}


def _tex_for(filename):
    for prefix, tname in _TEX_MAP.items():
        if filename.startswith(prefix):
            return os.path.join(TEX_DIR, tname)
    return os.path.join(TEX_DIR, "suburban_colormap.png")


def _load_glb(filename, cache):
    if filename in cache:
        return cache[filename]
    path = os.path.join(TOWN_DIR, filename)
    if not os.path.exists(path):
        return []
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    tpath = _tex_for(filename)
    img = bpy.data.images.load(tpath, check_existing=True) if os.path.exists(tpath) else None
    meshes = []
    for o in added:
        if o.type == "MESH":
            if img:
                for m in o.data.materials:
                    if m and m.use_nodes:
                        for n in m.node_tree.nodes:
                            if n.type == "TEX_IMAGE":
                                n.image = img
                            elif n.type == "BSDF_PRINCIPLED":
                                n.inputs["Roughness"].default_value = 0.78
            for col in list(o.users_collection):
                col.objects.unlink(o)
            meshes.append((o.name, o.data, o.matrix_world.copy()))
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    cache[filename] = meshes
    return meshes


def _place(filename, cache, loc, yaw=0.0, scale=1.0):
    meshes = _load_glb(filename, cache)
    if not meshes:
        return
    holder = bpy.data.objects.new(f"rb_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    for mname, mdata, mmat in meshes:
        ob = bpy.data.objects.new(mname, mdata)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mmat


def build(rng, lk):
    # Real CC0 ambientCG textures (concrete bridge deck + textured grass riverbank)
    deck_mat = S.concrete_mat("rb_deck_tex", tint="#7b8390")
    curb_mat = S.concrete_mat("rb_curb_tex", tint="#a3acb8")
    grass_mat = S.grass_mat("rb_grass_tex")
    water_mat = mat("rb_water", "#244c7a", 0.25)
    wood = mat("rb_wood", "#7c4a26", 0.72)
    iron = mat("rb_iron", "#1f2937", 0.55)
    soft_lamp = emit_mat("rb_lamp_soft", "#ffdfa0", 1.35)  # warm, NOT blinding neon!

    # River surface below bridge
    plane("rb_river", -450, -450, 450, 450, -4.5, water_mat)

    B = Batch("rb_bridge")
    # Textured stone bridge deck (z=0 top surface)
    B.box((0.0, 0.0, -0.6), (120.0, 15.6, 1.2), deck_mat)
    # Bridge support piers
    for px in (-36, -18, 0, 18, 36):
        B.box((px, 0.0, -3.0), (3.6, 16.4, 5.0), curb_mat)
    # Stone curb along far side (y = -7.3)
    B.box((0.0, -7.3, 0.45), (120.0, 1.2, 0.9), curb_mat)
    # Lonely wooden bench on the bridge (x=0, y=-5.4, facing +y)
    B.box((0.0, -5.4, 1.35), (5.4, 1.5, 0.22), wood)
    B.box((0.0, -6.05, 2.25), (5.4, 0.22, 1.55), wood)
    for bx in (-2.1, 2.1):
        B.box((bx, -5.4, 0.65), (0.25, 1.35, 1.3), iron)

    # Real textured green far riverbank across the river (y = -28..-120)
    B.box((0.0, -65.0, -1.8), (260.0, 74.0, 5.2), grass_mat)

    # Subtle glowing stars in night look (non-blooming crisp pinpoint stars)
    if lk.get("night"):
        star_mat = emit_mat("rb_star", "#e2e8f0", 1.6)
        for _ in range(40):
            B.box((rng.uniform(-150, 150), rng.uniform(-145, -65), rng.uniform(36, 105)),
                  (0.55, 0.55, 0.55), star_mat)
    B.build()

    cache = {}
    # Real CC0 Kenney iron fences & stone pillars along the bridge edge (y = -7.3)
    for fx in range(-48, 49, 6):
        if fx % 12 == 0:
            _place("stone_wall_column.glb", cache, (fx, -7.3, 0.85), yaw=0.0, scale=4.0)
        else:
            _place("iron_fence.glb", cache, (fx, -7.3, 0.85), yaw=0.0, scale=4.5)

    # Real CC0 Kenney curved streetlamps along the bridge
    for lx in (-30, -14, 14, 30):
        _place("streetlamp_curved.glb", cache, (lx, -6.8, 0.85), yaw=0.0, scale=6.2)
        lt = bpy.data.lights.new(f"rb_lp_{lx}", "POINT")
        lt.energy = 650.0
        lt.color = (1.0, 0.82, 0.56)
        lt.shadow_soft_size = 2.2
        ob = bpy.data.objects.new(f"rb_lp_{lx}", lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (lx, -5.4, 8.2)

    # Real CC0 Kenney textured houses lining the green far riverbank (full Roblox town scale!)
    house_files = ("house_a.glb", "house_b.glb", "house_c.glb", "house_d.glb", "house_f.glb", "house_h.glb")
    for idx, hx in enumerate((-52, -36, -20, -4, 12, 28, 44)):
        _place(house_files[idx % len(house_files)], cache, (hx, -36.0 - (idx % 2) * 5.0, 0.8), yaw=0.0, scale=9.5)

    # Real CC0 Kenney trees along the riverbank
    for idx, tx in enumerate((-46, -28, -12, 4, 20, 36, 50)):
        tfile = "tree_large.glb" if idx % 2 == 0 else "tree_small.glb"
        _place(tfile, cache, (tx, -29.0, 0.8), yaw=(idx * 47) % 360, scale=8.5)

    # Real CC0 Kenney mountain cliffs in the distant horizon
    for mx in (-75, 0, 75):
        _place("cliff_mountain.glb", cache, (mx, -92.0, 0.0), yaw=0.0, scale=(24.0, 18.0, 18.0))

    # Clean, gentle front fill (matte, readable, zero glare)
    key = bpy.data.lights.new("rb_fill", "AREA")
    key.energy = 850.0
    key.color = (0.90, 0.94, 1.0) if lk.get("night") else (1.0, 0.95, 0.88)
    key.size = 24.0
    kob = bpy.data.objects.new("rb_fill", key)
    bpy.context.scene.collection.objects.link(kob)
    kob.location = (0.0, 18.0, 12.0)
    kob.rotation_euler = (math.radians(52), 0.0, 0.0)
