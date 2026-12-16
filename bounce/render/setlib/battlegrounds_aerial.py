"""battlegrounds_aerial: sprawling aerial city skyline built with CC0 Kenney skyscrapers & glowing streets.
Designed for extreme anime zoom-out shots pulling way outside the city bounds to show catastrophic attack scale.
Clean city skyline only — zero horror giants!
"""
import math
import os
import random

import bpy
import sets as S
from sets import Batch, mat, plane

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BG_DIR = os.path.join(ROOT_DIR, "assets", "gltf", "battlegrounds")
BG_TEX = os.path.join(BG_DIR, "Textures", "colormap.png")


def _load_glb(filename, cache):
    if filename in cache:
        return cache[filename]
    path = os.path.join(BG_DIR, filename)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    added = [o for o in bpy.data.objects if o not in before]
    img = bpy.data.images.load(BG_TEX, check_existing=True) if os.path.exists(BG_TEX) else None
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
                                n.inputs["Roughness"].default_value = 0.72
            for col in list(o.users_collection):
                col.objects.unlink(o)
            meshes.append((o.name, o.data, o.matrix_world.copy()))
        else:
            bpy.data.objects.remove(o, do_unlink=True)
    cache[filename] = meshes
    return meshes


def _place(filename, cache, loc, yaw=0.0, scale=1.0):
    meshes = _load_glb(filename, cache)
    holder = bpy.data.objects.new(f"set_ba_{filename[:-4]}", None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = loc
    holder.rotation_euler = (0.0, 0.0, math.radians(yaw))
    holder.scale = (scale, scale, scale)
    for name, me, mw in meshes:
        ob = bpy.data.objects.new(f"set_ba_{name}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = holder
        ob.matrix_local = mw
    return holder


def build(rng, lk):
    cache = {}
    r = random.Random(2027)
    # Vast surrounding terrain outside city bounds (dark twilight plains + coastline/grid)
    plane("set_ba_outer_land", -900, -900, 900, 900, -0.25, mat("ba_outer", "#0f1424", rough=0.92))
    # City block asphalt base (-130..130)
    plane("set_ba_city_base", -135, -135, 135, 135, 0.0, mat("ba_asphalt", "#192033", rough=0.78))

    # Glowing highway / avenue grid across the city so the city boundary reads clearly from way outside!
    road_glow = mat("ba_road_glow", "#38bdf8", rough=0.35, emit=1.4)
    amber_glow = mat("ba_amber_glow", "#fbbf24", rough=0.35, emit=1.5)
    b_roads = Batch("set_ba_roads")
    for coord in range(-120, 121, 30):
        b_roads.box((coord, 0.0, 0.08), (1.2, 260.0, 0.08), road_glow if coord % 60 == 0 else amber_glow)
        b_roads.box((0.0, coord, 0.08), (260.0, 1.2, 0.08), road_glow if coord % 60 == 0 else amber_glow)
    # City perimeter glowing ring highway (clearly marks city bounds when zooming out!)
    for x0, y0, sx, sy in (
        (0, -132, 266, 2.2), (0, 132, 266, 2.2),
        (-132, 0, 2.2, 266), (132, 0, 2.2, 266),
    ):
        b_roads.box((x0, y0, 0.12), (sx, sy, 0.12), road_glow)
    b_roads.build()

    # Dense downtown skyscraper skyline (leaving central blast plaza [-18..18] open for the detonation!)
    skyscrapers = [
        "building-skyscraper-a.glb", "building-skyscraper-b.glb",
        "building-skyscraper-c.glb", "building-skyscraper-d.glb",
        "building-skyscraper-e.glb",
    ]
    midrise = [
        "building-a.glb", "building-b.glb", "building-d.glb",
        "building-f.glb", "building-h.glb", "building-k.glb",
    ]
    for gx in range(-5, 6):
        for gy in range(-5, 6):
            cx = gx * 22.0 + r.uniform(-2.0, 2.0)
            cy = gy * 22.0 + r.uniform(-2.0, 2.0)
            dist = math.hypot(cx, cy)
            if dist < 24.0:
                continue  # keep central plaza clear for the beam detonation
            if dist < 75.0:
                fn = r.choice(skyscrapers)
                sc = r.uniform(11.0, 17.0)
            else:
                fn = r.choice(midrise)
                sc = r.uniform(9.0, 13.5)
            _place(fn, cache, (cx, cy, 0.0), yaw=r.choice((0, 90, 180, 270)), scale=sc)
