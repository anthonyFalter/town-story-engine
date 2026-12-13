"""horror_town: reusable "In This Town" horror street, houses, barricaded town gate & mountain ridge.

Built with CC0 Kenney 3D models (assets/gltf/town/*.glb + Textures/*_colormap.png) + CC0 ambientCG ground.
Coordinates (studs):
- Town plaza & main street: x in [-16, 16], y in [-14, 24] (inside the town).
- Barricaded town gate & perimeter wall: y = -18, gate opening x in [-8, 8].
  Animate closing doors with prop "town_gate_leaf" at y = -18.
- Outside the gate (foggy wasteland road): y in [-18, -110], where monsters emerge from the mist.
- Mountain ridge backdrop: y ~ -130..-165 so black fog rolls over the mountains.
- Houses & streetlamps line both sides (x = +-30..36) for full 360-degree camera coverage.
Looks: "day" (sunny afternoon), "dark_fog" (moody horror fog + practical warm lamps), "mono_fog" (time-freeze B&W).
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
    "barrier": "roads_colormap.png",
    "iron_": "graveyard_colormap.png",
    "stone_": "graveyard_colormap.png",
    "pillar_": "graveyard_colormap.png",
    "debris": "graveyard_colormap.png",
}


def _tex_for(filename):
    for prefix, tname in _TEX_MAP.items():
        if filename.startswith(prefix):
            return os.path.join(TEX_DIR, tname)
    return os.path.join(TEX_DIR, "suburban_colormap.png")


def _fix_materials(me, tex_path):
    """Ensure every imported Kenney GLB material points to its downloaded CC0 colormap PNG."""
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


def _load_glb_template(filename, cache):
    """Import a CC0 .glb once, bind its CC0 colormap texture, and return its mesh specs."""
    if filename in cache:
        return cache[filename]
    path = os.path.join(TOWN_DIR, filename)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    tex_path = _tex_for(filename)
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
    cache[filename] = meshes
    return meshes


def _place_glb(filename, cache, loc, yaw=0.0, scale=1.0, parent=None, color=None, rough=0.85, occ=False):
    """Instance a cached CC0 .glb at loc (studs), yaw (deg), scale (float or 3-tuple)."""
    meshes = _load_glb_template(filename, cache)
    holder = bpy.data.objects.new(f"ht_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    if parent is not None:
        holder.parent = parent
    mat_ov = mat(f"ht_ov_{color}", color, rough) if color else None
    for name, me, mw in meshes:
        ob = bpy.data.objects.new(f"ht_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
        if mat_ov:
            ob.data = me.copy()
            ob.data.materials.clear()
            ob.data.materials.append(mat_ov)
        if occ:
            ob["occ"] = True
    return holder


def _add_lamp_light(name, loc, energy, color=(1.0, 0.72, 0.40), radius=0.45):
    lt = bpy.data.lights.new(name, "POINT")
    lt.energy = energy
    lt.color = color
    lt.shadow_soft_size = radius
    if hasattr(lt, "use_shadow"):
        lt.use_shadow = True
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def build(rng, lk):
    night = bool(lk.get("night"))
    cache = {}

    # 1. Ground, main street asphalt, sidewalks & town plaza (CC0 ambientCG textures)
    conc_col = "#363c48" if night else "#c2bab0"
    plane("ht_grass", -700, -700, 700, 700, 0.0, S.grass_mat("ht_grass_m"))

    G = Batch("ht_ground")
    G.box((0, -10, 0.03), (22, 260, 0.06), S.asphalt_mat("ht_road"))
    for sx in (-1, 1):
        G.box((sx * 14.5, -10, 0.06), (7.5, 260, 0.12), S.concrete_mat("ht_walk", conc_col))
    # Road lane dashes
    dash_m = mat("ht_dash", "#857a4c" if night else "#facc15", 0.7)
    for y in range(-110, 110, 12):
        G.box((0, y, 0.07), (0.55, 5.0, 0.02), dash_m)
    # Town plaza apron inside the gate
    G.box((0, 4.0, 0.05), (42, 34, 0.09), S.concrete_mat("ht_plaza", conc_col))
    G.build(shadows=False)

    # 2. Town houses lining both sides of the street (scaled 9.5-10.5x so they tower realistically!)
    house_files = ["house_a.glb", "house_b.glb", "house_c.glb", "house_d.glb", "house_f.glb", "house_h.glb"]
    house_spots = [
        # Left side (x = -34, facing +x -> yaw -90)
        (-34, -2, -90, 9.5, 0),
        (-34, 22, -90, 10.0, 1),
        (-34, 46, -90, 9.6, 2),
        (-34, 72, -90, 10.2, 3),
        # Right side (x = +34, facing -x -> yaw 90)
        (34, -2, 90, 9.8, 5),
        (34, 22, 90, 9.5, 2),
        (34, 46, 90, 10.0, 0),
        (34, 72, 90, 9.6, 4),
        # Second-row backdrop houses for wide shots
        (-62, 12, -90, 10.5, 3),
        (62, 14, 90, 10.5, 5),
        (-60, 56, -90, 10.2, 1),
        (60, 58, 90, 10.2, 2),
    ]
    for (x, y, yaw, sc, idx) in house_spots:
        _place_glb(house_files[idx % len(house_files)], cache, (x, y, 0.0), yaw=yaw, scale=sc)

    # 3. Trees & foliage along sidewalks and outer road
    tree_spots = [
        (-21, 9, 7.2, "tree_large.glb"), (21, 10, 7.0, "tree_large.glb"),
        (-22, 34, 7.5, "tree_small.glb"), (22, 36, 7.4, "tree_large.glb"),
        (-22, -32, 7.5, "tree_large.glb"), (22, -36, 7.6, "tree_large.glb"),
        (-25, -58, 8.2, "tree_large.glb"), (25, -62, 8.0, "tree_small.glb"),
    ]
    for (x, y, sc, fn) in tree_spots:
        _place_glb(fn, cache, (x, y, 0.0), yaw=rng.uniform(0, 360), scale=sc)

    # 4. Barricaded Town Gate & Perimeter Wall at y = -18 (gate opening x = -8..8)
    WY = -18.0
    for sx in (-1, 1):
        # Tall gatehouse pillars flanking the opening
        _place_glb("pillar_large.glb", cache, (sx * 8.8, WY, 0.0), yaw=0, scale=(5.2, 5.2, 7.0), color="#27303f")
        # Solid stone perimeter walls + iron fences extending out both sides (no gaps)
        for step in range(1, 12):
            wx = sx * (8.8 + step * 6.8)
            _place_glb("stone_wall.glb", cache, (wx, WY, 0.0), yaw=0, scale=(6.8, 5.0, 6.5), color="#2b3445")
            _place_glb("iron_fence.glb", cache, (wx, WY + 0.1, 6.2), yaw=0, scale=(6.8, 4.5, 4.8), color="#111827")
        # Barricade props & debris near the gate
        _place_glb("barrier.glb", cache, (sx * 11.8, WY + 3.2, 0.0), yaw=sx * 14, scale=5.0, occ=True)
        _place_glb("debris.glb", cache, (sx * 13.5, WY - 3.8, 0.0), yaw=rng.uniform(0, 360), scale=5.0)

    # (No floating overhead gate arch beam — the grounded stone pillars, walls & iron gates frame the exit cleanly.)

    # 5. Distant Mountain Ridge (so pitch-black fog rolls over the mountains)
    mtn_col = "#0d1320" if night else "#4b5e6b"
    mtn_spots = [
        (-160, -140, 42), (-105, -132, 52), (-50, -142, 60),
        (0, -148, 65), (54, -138, 58), (110, -134, 50), (165, -144, 44),
    ]
    for (mx, my, msc) in mtn_spots:
        _place_glb("cliff_mountain.glb", cache, (mx, my, -2.0), yaw=rng.uniform(-25, 25),
                   scale=(msc * 1.5, msc * 1.3, msc * 1.45), color=mtn_col, rough=0.95)

    # 6. Practical Streetlamps (CC0 GLBs scaled to 8.5x + warm motivated PointLights at the exact lamp head)
    lamp_pts = [
        (-13.8, -10.0, 0), (13.8, -10.0, 180),
        (-13.8, 8.0, 0),   (13.8, 8.0, 180),
        (-13.8, 28.0, 0),  (13.8, 28.0, 180),
        (-13.8, -30.0, 0), (13.8, -30.0, 180),
        (-13.8, -52.0, 0), (13.8, -52.0, 180),
    ]
    Bulbs = Batch("ht_lamp_bulbs")
    bulb_mat = emit_mat("ht_bulb_e", "#ffcf87", 5.0 if night else 0.4)
    for idx, (lx, ly, lyaw) in enumerate(lamp_pts):
        _place_glb("streetlamp_curved.glb", cache, (lx, ly, 0.0), yaw=lyaw, scale=8.5, occ=(abs(ly) < 20))
        bx = lx + (1.35 if lx < 0 else -1.35)
        Bulbs.box((bx, ly, 8.15), (0.65, 0.65, 0.30), bulb_mat)
        if night:
            _add_lamp_light(f"ht_lamp_pt_{idx}", (bx, ly, 7.6), energy=820.0, color=(1.0, 0.72, 0.38))
    Bulbs.build(shadows=False)

    # Subtle motivated key/rim fill in dark_fog so character faces stay crisp & readable
    if night:
        _add_lamp_light("ht_fill_plaza", (0.0, 6.0, 11.0), energy=420.0, color=(0.70, 0.80, 1.0), radius=2.5)
        _add_lamp_light("ht_fill_outside", (0.0, -28.0, 10.5), energy=380.0, color=(0.64, 0.76, 1.0), radius=2.5)
        _add_lamp_light("ht_fill_gate", (0.0, -16.0, 10.0), energy=480.0, color=(1.0, 0.80, 0.55), radius=1.5)
