"""rainy_bridge: vibrant, richly dressed riverside town bridge with iconic Town Clock Tower landmark.

Designed after high-retention Roblox storytelling standards (wide, readable, colorful, zero dead black void):
- Stone bridge deck with warm amber vintage streetlamps & colorful 3D flower boxes along the railing
- Lonely wooden bench at (0, -5.4) facing +y
- Reflective sapphire-indigo river below
- Lush green far riverbank lined with colorful pastel houses, white window frames, trees, and a tall
  white Town Clock Tower centered across the river so every wide shot feels anchored in a living town.
Works beautifully in "day", "dusk" (golden-peach sunset), and "starry_night" (luminous indigo night).
"""
import math
import os
import bpy
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    deck_stone = _noise_mat("rb_deck", "#475569", "#64748b", scale=18.0, rough=0.32, bump=0.14, detail=6)
    curb_stone = mat("rb_curb", "#94a3b8", 0.55)
    iron = mat("rb_iron", "#1e293b", 0.35)
    wood = mat("rb_wood", "#7c4a26", 0.48)
    water = mat("rb_water", "#1e3a6e", 0.12)
    grass = _noise_mat("rb_grass", "#388e3c", "#4caf50", scale=14.0, rough=0.72, bump=0.12, detail=5)
    hill_col = mat("rb_hill", "#2d6a4f", 0.82)
    amber_glass = emit_mat("rb_lantern_glow", "#ffd166", 7.5)
    win_glow = emit_mat("rb_win_glow", "#ffe08a", 3.5)
    white_trim = mat("rb_white", "#f8fafc", 0.45)
    clock_gold = emit_mat("rb_clock_gold", "#fde047", 2.2)
    trunk = mat("rb_trunk", "#5c3a21", 0.8)
    leaf_green = mat("rb_leaf_g", "#2e7d32", 0.72)
    leaf_pink = mat("rb_leaf_p", "#f48fb1", 0.68)
    flower_cols = [
        mat("rb_fl_pink", "#f472b6", 0.5),
        mat("rb_fl_yel", "#facc15", 0.5),
        mat("rb_fl_wht", "#f8fafc", 0.5),
    ]
    house_cols = [
        mat("rb_h_blue", "#60a5fa", 0.65),
        mat("rb_h_peach", "#fb923c", 0.65),
        mat("rb_h_lav", "#a78bfa", 0.65),
        mat("rb_h_mint", "#34d399", 0.65),
        mat("rb_h_yel", "#fbbf24", 0.65),
    ]
    roof_cols = [
        mat("rb_r_slate", "#334155", 0.65),
        mat("rb_r_red", "#b91c1c", 0.65),
        mat("rb_r_teal", "#0f766e", 0.65),
    ]

    # Reflective river water below the bridge
    plane("rb_river", -450, -450, 450, 450, -5.0, water)

    B = Batch("rb_bridge")
    # Main bridge deck (z=0 top surface)
    B.box((0.0, 0.0, -0.6), (120.0, 15.6, 1.2), deck_stone)
    # Stone arches / piers into water
    for px in (-36, -18, 0, 18, 36):
        B.box((px, 0.0, -3.2), (3.6, 16.4, 5.4), curb_stone)

    # Far side stone curb + wrought iron railing (y = -7.3)
    B.box((0.0, -7.3, 0.45), (120.0, 1.1, 0.9), curb_stone)
    B.box((0.0, -7.3, 3.1), (120.0, 0.25, 0.22), iron)
    B.box((0.0, -7.3, 1.85), (120.0, 0.16, 0.14), iron)
    for x in range(-48, 49, 2):
        if x % 12 != 0:
            B.box((x, -7.3, 1.95), (0.14, 0.14, 2.2), iron)

    # Stone lantern pillars + vintage amber streetlamps + colorful flower boxes along bridge
    for idx, lx in enumerate((-36, -24, -12, 0, 12, 24, 36)):
        B.box((lx, -7.3, 1.7), (1.5, 1.5, 3.4), curb_stone)
        B.box((lx, -7.3, 3.55), (1.8, 1.8, 0.35), curb_stone)
        B.box((lx, -7.3, 6.2), (0.28, 0.28, 5.2), iron)
        B.box((lx, -7.3, 9.0), (1.05, 1.05, 0.22), iron)
        B.box((lx, -7.3, 9.7), (0.85, 0.85, 1.25), amber_glass)
        B.box((lx, -7.3, 10.45), (1.25, 1.25, 0.32), iron)
        # Flower planter box next to each pillar (except center bench)
        if lx != 0:
            fx = lx + 3.6
            B.box((fx, -6.5, 0.6), (2.4, 1.0, 1.2), wood)
            B.box((fx, -6.5, 1.3), (2.1, 0.8, 0.35), leaf_green)
            for k in range(-2, 3):
                B.box((fx + k * 0.42, -6.45, 1.62), (0.28, 0.28, 0.32), flower_cols[(idx + k) % 3])

    # Lonely wooden bench on the bridge (x=0, y=-5.4, facing +y)
    B.box((0.0, -5.4, 1.35), (5.4, 1.5, 0.22), wood)
    B.box((0.0, -6.05, 2.25), (5.4, 0.22, 1.55), wood)
    for bx in (-2.1, 2.1):
        B.box((bx, -5.4, 0.65), (0.25, 1.35, 1.3), iron)

    # Lush green far riverbank across the river (y = -32..-90)
    B.box((0.0, -58.0, -2.0), (260.0, 56.0, 5.5), grass)
    # Rolling green hills in the far distance so horizon feels alive
    for hx, hy, hw, hh in [(-68, -96, 75, 24), (0, -108, 95, 32), (70, -94, 75, 26)]:
        B.box((hx, hy, hh * 0.45 - 4.0), (hw, 32.0, hh), hill_col)

    # ICONIC LANDMARK: White Town Hall Clock Tower dead-center across the river (x=0, y=-44)
    B.box((0.0, -44.0, 7.5), (14.0, 10.0, 13.0), white_trim)
    B.box((0.0, -44.0, 21.0), (7.6, 7.6, 15.0), white_trim)
    B.box((0.0, -44.0, 30.0), (9.0, 9.0, 3.2), roof_cols[0])
    B.box((0.0, -44.0, 34.0), (4.6, 4.6, 5.0), roof_cols[0])
    # Glowing gold clock face facing +y
    B.box((0.0, -40.1, 23.0), (4.4, 0.3, 4.4), clock_gold)
    B.box((0.0, -39.9, 23.0), (0.25, 0.25, 1.8), iron)
    B.box((0.7, -39.9, 23.0), (1.4, 0.25, 0.25), iron)
    # Lit town hall windows
    for wx in (-4.2, 0.0, 4.2):
        B.box((wx, -38.9, 8.2), (2.2, 0.2, 3.0), win_glow)

    # Colorful pastel town houses flanking the Clock Tower on the far bank
    houses = [
        (-46, -40, 12, 10, 0), (-30, -38, 11, 11, 1), (-16, -41, 11, 9.5, 2),
        (16, -41, 11, 9.5, 3), (30, -38, 12, 11, 4), (46, -40, 12, 10, 0),
    ]
    for idx, (hx, hy, hw, hh, ci) in enumerate(houses):
        B.box((hx, hy, hh * 0.5 + 0.5), (hw, 9.0, hh), house_cols[ci])
        B.box((hx, hy, hh + 1.4), (hw + 1.4, 10.4, 2.2), roof_cols[idx % 3])
        # Crisp white-framed glowing windows
        for wx in (-hw * 0.26, hw * 0.26):
            B.box((hx + wx, hy + 4.55, hh * 0.55 + 0.5), (2.4, 0.18, 2.8), white_trim)
            B.box((hx + wx, hy + 4.66, hh * 0.55 + 0.5), (1.9, 0.12, 2.3), win_glow)

    # Stylized trees (green & cherry-blossom pink) along the far bank
    for idx, tx in enumerate((-54, -38, -22, -9, 9, 22, 38, 54)):
        B.box((tx, -34.0, 3.5), (1.2, 1.2, 5.5), trunk)
        canopy = leaf_pink if idx % 3 == 1 else leaf_green
        B.box((tx, -34.0, 7.6), (5.2, 5.2, 4.6), canopy)
        B.box((tx, -34.0, 10.2), (3.4, 3.4, 2.6), canopy)

    # Tiny glowing white stars high in the sky when in night look
    if lk.get("night"):
        star_mat = emit_mat("rb_star", "#ffffff", 6.0)
        for i in range(45):
            sx = rng.uniform(-160, 160)
            sy = rng.uniform(-150, -60)
            sz = rng.uniform(35, 110)
            B.box((sx, sy, sz), (0.65, 0.65, 0.65), star_mat)
    B.build()

    # Warm amber point lights at each lantern
    for lx in (-24, -12, 0, 12, 24):
        lt = bpy.data.lights.new(f"rb_lamp_{lx}", "POINT")
        lt.energy = 2600.0
        lt.color = (1.0, 0.72, 0.34)
        lt.shadow_soft_size = 1.8
        ob = bpy.data.objects.new(f"rb_lamp_{lx}", lt)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (lx, -5.5, 9.2)

    # Clean front-fill light so full-body characters & faces always pop brightly
    key = bpy.data.lights.new("rb_front_fill", "AREA")
    key.energy = 2200.0
    key.color = (0.85, 0.90, 1.0) if lk.get("night") else (1.0, 0.92, 0.82)
    key.size = 20.0
    kob = bpy.data.objects.new("rb_front_fill", key)
    bpy.context.scene.collection.objects.link(kob)
    kob.location = (0.0, 16.0, 11.5)
    kob.rotation_euler = (math.radians(56), 0.0, 0.0)
