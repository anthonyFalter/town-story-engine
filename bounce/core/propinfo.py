"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # candy shop (2026-12-11)
    "candy_red":         dict(size=(0.55, 0.25, 1.5), hand=True, grip=(0.0, 0.15, -1.55)),
    "candy_yellow":      dict(size=(0.75, 0.55, 1.15), hand=True),
    "jawbreaker_purple": dict(size=(0.95, 0.95, 0.95), hand=True),
    "silver_coin":       dict(size=(0.7, 0.7, 0.12), hand=True),
    "candy_jar":         dict(size=(1.45, 1.45, 2.55)),
    "mystery_jar":       dict(size=(1.8, 1.8, 2.6)),
    # zero card story (2026-12-11)
    "card_flame":        dict(size=(1.45, 0.2, 2.0)),
    "card_speed":        dict(size=(1.45, 0.2, 2.0)),
    "card_lightning":    dict(size=(1.45, 0.2, 2.0)),
    "card_zero_gray":    dict(size=(1.45, 0.2, 2.0)),
    "card_zero_gold":    dict(size=(1.45, 0.2, 2.0)),
    "card_zero_giant":   dict(size=(4.0, 0.5, 5.6)),
    "card_zero_red":     dict(size=(4.0, 0.5, 5.6)),
    "boulder":           dict(size=(5.2, 5.2, 4.8)),
    "town_gate_leaf":    dict(size=(7.5, 1.2, 8.5)),
    "frozen_dust":       dict(size=(18.0, 12.0, 7.5)),
    "giant_grab_hand":   dict(size=(0.6, 0.6, 0.6)),
    "flame_burst":       dict(size=(1.0, 1.0, 1.2), hand=True),
    "vfx_fire_pillar":   dict(size=(0.6, 0.6, 0.6)),
    "vfx_speed_trail":   dict(size=(0.6, 0.6, 0.6)),
    "vfx_lightning_strike": dict(size=(0.6, 0.6, 0.6)),
    "vfx_teleport_smoke": dict(size=(0.6, 0.6, 0.6)),
    "vfx_impact_dust":   dict(size=(0.6, 0.6, 0.6)),
    "fog_bank":          dict(size=(14.0, 6.0, 4.0)),
    # dark fantasy 1 HP kit (2026-12-15)
    "hp_9999_red":       dict(size=(5.6, 0.2, 1.86)),
    "hp_9999_gold":      dict(size=(4.6, 0.2, 1.52)),
    "hp_1_gray":         dict(size=(2.4, 0.2, 0.80)),
    "hp_1_red":          dict(size=(3.0, 0.2, 1.00)),
    "hp_400_blue":       dict(size=(3.1, 0.2, 1.03)),
    "hp_1200_purple":    dict(size=(3.4, 0.2, 1.13)),
    "flaming_greatsword": dict(size=(1.6, 1.0, 7.6)),
    "vfx_sword_sparks":  dict(size=(0.6, 0.6, 0.6)),
    "vfx_energy_blast":  dict(size=(0.6, 0.6, 0.6)),
    "vfx_rain":          dict(size=(0.6, 0.6, 0.6)),
    "vfx_swap_lightning": dict(size=(0.6, 0.6, 0.6)),
    "vfx_gold_aura":     dict(size=(0.6, 0.6, 0.6)),
    "vfx_sword_shatter": dict(size=(0.6, 0.6, 0.6)),
    # F-Rank Stick / Battlegrounds kit (2026-12-15)
    "badge_f_rank":       dict(size=(2.8, 0.2, 0.93)),
    "num_zero":           dict(size=(1.6, 0.2, 1.14)),
    "num_999":            dict(size=(3.4, 0.2, 1.52)),
    "num_1000_gold":      dict(size=(4.0, 0.2, 1.58)),
    "tag_pain_absorbed":  dict(size=(4.8, 0.2, 1.90)),
    "ui_limit_reached":   dict(size=(5.6, 0.2, 2.08)),
    "backpack":           dict(size=(1.4, 0.8, 1.6)),
    "clock_80_white":     dict(size=(3.2, 0.2, 1.35)),
    "clock_76_white":     dict(size=(3.2, 0.2, 1.35)),
    "clock_84_white":     dict(size=(3.2, 0.2, 1.35)),
    "clock_80_red":       dict(size=(3.2, 0.2, 1.35)),
    "clock_01_red":       dict(size=(3.4, 0.2, 1.42)),
    "clock_80_gold":      dict(size=(3.8, 0.2, 1.58)),
    "clock_00_red":       dict(size=(3.6, 0.2, 1.50)),
    "clock_02_up":        dict(size=(3.6, 0.2, 1.50)),
    "clock_05_up":        dict(size=(3.6, 0.2, 1.50)),
    "clock_countup":      dict(size=(3.6, 0.2, 1.50)),
    "life_orb_gold":      dict(size=(1.4, 1.4, 1.4)),
    "mom_gold_glow":      dict(size=(4.5, 4.5, 2.8)),
    "hand_rune":          dict(size=(1.05, 1.05, 0.95), hand=True, grip=(0.0, 0.0, -1.42), hold_rot=(0.0, 0.0, 0.0)),
    "vfx_black_hands":    dict(size=(3.4, 1.2, 1.6)),
    "badge_f_absorb":     dict(size=(3.6, 0.2, 1.20)),
    "badge_s_rank":       dict(size=(3.0, 0.2, 1.00)),
    "badge_legendary":    dict(size=(3.6, 0.2, 1.20)),
    "badge_mythic":       dict(size=(3.8, 0.2, 1.26)),
    "badge_unknown":      dict(size=(4.2, 0.2, 1.40)),
    "wooden_stick":       dict(size=(0.35, 0.35, 2.5), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "wooden_stick_cracked": dict(size=(0.40, 0.40, 2.6), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "lightning_katana":   dict(size=(0.55, 0.35, 3.6), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "dragon_axe":         dict(size=(1.35, 0.40, 3.7), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "mythic_greatsword":  dict(size=(1.10, 0.45, 4.4), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "world_eater_blade":  dict(size=(1.25, 0.50, 4.8), hand=True, grip=(0.0, 0.0, -1.65), hold_rot=(-68.0, 0.0, 0.0)),
    "awakening_crystal":  dict(size=(4.6, 4.6, 11.5)),
    "vfx_mythic_charge":  dict(size=(0.6, 0.6, 0.6)),
    "vfx_absorb_vortex":  dict(size=(0.6, 0.6, 0.6)),
    "sky_raid_portal":    dict(size=(20.0, 4.0, 20.0)),
    "vfx_city_explosion": dict(size=(48.0, 48.0, 55.0)),
    "vfx_charge_orb":     dict(size=(0.6, 0.6, 0.6)),
    "vfx_sky_beam":       dict(size=(0.6, 0.6, 0.6)),
    "vfx_nuke_explosion": dict(size=(95.0, 95.0, 115.0)),
    "vfx_slash_cyan":     dict(size=(0.6, 0.6, 0.6)),
    "vfx_slash_crimson":  dict(size=(0.6, 0.6, 0.6)),
    "vfx_slash_gold":     dict(size=(0.6, 0.6, 0.6)),
    "vfx_ground_debris":  dict(size=(0.6, 0.6, 0.6)),
    "vfx_sky_rift":       dict(size=(18.0, 2.0, 24.0)),
    # Second Knock psychological horror kit (2026-12-16)
    "cookie_plate":       dict(size=(1.8, 1.8, 0.55), hand=True, grip=(0.0, 0.10, -1.85), hold_rot=(-90.0, 0.0, 0.0)),
    "broken_blue_mug":    dict(size=(2.8, 2.4, 0.9)),
    "grocery_bag":        dict(size=(1.1, 1.5, 1.9), hand=True, grip=(0.0, -0.35, -1.65), hold_rot=(-90.0, 0.0, 0.0)),
    "bedroom_door_leaf":  dict(size=(4.0, 0.35, 7.6)),
    "vfx_knock_ripple":   dict(size=(0.6, 0.6, 0.6)),
    "vfx_dust_motes":     dict(size=(0.6, 0.6, 0.6)),
    "vfx_shadow_tendrils": dict(size=(0.6, 0.6, 0.6)),
    "vfx_knock_dust":     dict(size=(0.6, 0.6, 0.6)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "knock_bedroom": {"desk": (8.5, -5.2, 11.4, 0.2, 3.02), "bed": (-11.6, -5.8, -7.8, 1.8, 2.05), "nightstand": (-11.6, -8.3, -9.5, -6.5, 2.2)},
    "knock_kitchen": {"dining_table": (-7.5, -6.0, 2.5, -1.0, 2.85), "counter": (-11.5, -10.5, 11.5, -7.5, 3.45)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "candy_shop": {"counter": (-9.0, -7.2, 9.0, -4.8, 2.6), "pedestal": (2.5, -10.8, 5.5, -8.8, 3.2)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "knock_bedroom": {"bed": (-4.0, -2.0, -90.0, 2.15), "desk_chair": (5.2, -3.0, 90.0, 1.75)},
    "knock_kitchen": {"chair1": (-5.0, -6.8, 0.0, 1.55), "chair2": (0.0, -6.8, 0.0, 1.55)},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
