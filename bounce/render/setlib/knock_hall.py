"""knock_hall: grounded, zero-clipping psychological horror hallway with real openable center doorway
(pitch-black bedroom alcove behind), dark exterior night window showing empty driveway, grounded
wooden console table with dim table lamp, crimson runner rug, and stark low-key horror lighting.
"""
import math
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway, point


def build(rng, lk):
    X0, X1, Y0, Y1, H = -20.0, 20.0, -7.5, 7.5, 10.5
    night = bool(lk.get("night")) or lk.get("name") in ("night", "dark_fog", "horror_night", "hall_night", "mono_fog")

    planks = _noise_mat("kh_planks", "#593821" if night else "#8c5c38", "#472c19" if night else "#754a2b",
                        scale=6.0, rough=0.48, bump=0.14, detail=2)
    plane("kh_floor", X0 - 25, Y0 - 25, X1 + 25, Y1 + 25, 0.0, planks)

    R = Batch("kh_rug")
    R.box((0.0, 0.0, 0.03), (34.0, 4.4, 0.06), mat("kh_rug_m", "#541313" if night else "#991b1b", 0.88))
    R.box((0.0, 0.0, 0.04), (33.0, 3.4, 0.06), mat("kh_rug_in", "#786952" if night else "#d6c7a1", 0.88))
    R.box((0.0, 0.0, 0.05), (31.8, 2.4, 0.06), mat("kh_rug_c", "#3d0d0d" if night else "#7f1d1d", 0.88))
    R.build(shadows=False)

    wall = mat("kh_wall", "#45403c" if night else "#ebe3d5", 0.85)
    wain = mat("kh_wain", "#302d2a" if night else "#f8fafc", 0.72)
    trim = mat("kh_trim", "#b8b2ac" if night else "#ffffff", 0.55)
    door_w = mat("kh_door", "#4d2f1a", 0.55)
    knob = mat("kh_knob", "#eab308", 0.25)
    frame = mat("kh_frame", "#0f0e0d", 0.5)
    pcols = [mat("kh_p%d" % i, c, 0.65) for i, c in enumerate(("#334155", "#475569", "#3f3f46", "#27272a"))]

    def wall_group(name, cx, cy, sx, sy, p, n, extra=None):
        B = Batch(name)
        B.box((cx, cy, 1.8), (sx, sy, 3.6), wain)
        B.box((cx, cy, 3.6 + (H - 3.6) / 2), (sx, sy, H - 3.6), wall)
        B.box((cx, cy, 3.65), (sx + 0.06, sy + 0.06, 0.20), trim)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def back():
        B = Batch("kh_back_split")
        lw = 18.0
        # Left & right back wall split cleanly around center open doorway x in [-2.0, +2.0]
        for cx in (-11.0, 11.0):
            B.box((cx, Y0 - 0.25, 1.8), (lw, 0.5, 3.6), wain)
            B.box((cx, Y0 - 0.25, 3.6 + (H - 3.6) / 2), (lw, 0.5, H - 3.6), wall)
            B.box((cx, Y0 - 0.25, 3.65), (lw + 0.04, 0.56, 0.20), trim)
        B.box((0.0, Y0 - 0.25, 7.6 + (H - 7.6) / 2), (4.0, 0.5, H - 7.6), wall)
        B.box((-2.15, Y0 + 0.05, 3.85), (0.3, 0.65, 7.7), trim)
        B.box((2.15, Y0 + 0.05, 3.85), (0.3, 0.65, 7.7), trim)
        B.box((0.0, Y0 + 0.05, 7.75), (4.6, 0.65, 0.3), trim)

        # Pitch-black bedroom void alcove behind center doorway
        dark = mat("kh_alcove", "#020305", 0.98)
        B.box((0.0, Y0 - 6.8, H / 2), (9.0, 0.4, H), dark)
        B.box((-4.5, Y0 - 3.4, H / 2), (0.4, 6.8, H), dark)
        B.box((4.5, Y0 - 3.4, H / 2), (0.4, 6.8, H), dark)
        B.box((0.0, Y0 - 3.4, H - 0.2), (9.0, 6.8, 0.4), dark)

        # Side doors
        for dx in (-14.5, 14.5):
            B.box((dx, Y0 + 0.14, 3.8), (4.2, 0.22, 7.6), trim)
            B.box((dx, Y0 + 0.22, 3.7), (3.6, 0.18, 7.2), door_w)
            B.box((dx + 1.3, Y0 + 0.34, 3.5), (0.24, 0.22, 0.24), knob)

        # Exterior dark night window at x = -7.5 (empty driveway clue!)
        B.box((-7.5, Y0 + 0.14, 5.8), (4.4, 0.22, 4.2), trim)
        B.box((-7.5, Y0 + 0.22, 5.8), (3.8, 0.10, 3.6), emit_mat("kh_night_win", "#070d1a" if night else "#cfeaff", 0.35 if night else 1.5))
        B.box((-7.5, Y0 + 0.28, 5.8), (3.9, 0.14, 0.16), trim)
        B.box((-7.5, Y0 + 0.28, 5.8), (0.16, 0.14, 3.7), trim)

        # Grounded wooden console table + dim hallway lamp tucked against back wall at x = 8.4
        B.box((8.4, Y0 + 1.0, 2.7), (3.8, 1.6, 0.22), door_w)
        for lx in (6.8, 10.0):
            B.box((lx, Y0 + 1.0, 1.3), (0.24, 1.3, 2.6), door_w)
        B.cone((8.4, Y0 + 1.0, 2.81), 0.38, 0.20, 0.55, mat("kh_lb", "#94a3b8", 0.3), sides=14)
        B.cone((8.4, Y0 + 1.0, 3.36), 0.65, 0.42, 0.80, emit_mat("kh_ls", "#f59e0b", 2.2 if night else 1.0), sides=14)

        # Framed family photos along back wall
        for idx, px in enumerate((8.4, -17.5)):
            B.box((px, Y0 + 0.14, 6.2), (2.2, 0.16, 2.6), frame)
            B.box((px, Y0 + 0.22, 6.2), (1.8, 0.08, 2.2), pcols[idx % len(pcols)])
        cutaway(B.build(), (0, Y0, 0), (0, 1, 0))

    back()

    def front():
        B = Batch("kh_front_art")
        for idx, px in enumerate((-10.0, 0.0, 10.0)):
            B.box((px, Y1 - 0.16, 6.0), (2.4, 0.16, 2.6), frame)
            B.box((px, Y1 - 0.24, 6.0), (2.0, 0.08, 2.2), pcols[(idx + 1) % len(pcols)])
        return B.build()

    def end_front_door():
        B = Batch("kh_exit_door")
        B.box((X1 - 0.14, 0.0, 3.9), (0.22, 4.6, 7.8), trim)
        B.box((X1 - 0.22, 0.0, 3.8), (0.18, 4.0, 7.4), mat("kh_fdoor", "#541313", 0.5))
        B.box((X1 - 0.34, 1.4, 3.6), (0.24, 0.24, 0.24), knob)
        return B.build()

    wall_group("kh_front", 0, Y1 + 0.25, X1 - X0, 0.5, (0, Y1, 0), (0, -1, 0), front)
    wall_group("kh_left", X0 - 0.25, 0, 0.5, Y1 - Y0, (X0, 0, 0), (1, 0, 0))
    wall_group("kh_right", X1 + 0.25, 0, 0.5, Y1 - Y0, (X1, 0, 0), (-1, 0, 0), end_front_door)

    C = Batch("kh_ceil")
    C.box((0, 0, H + 0.2), (X1 - X0 + 50, Y1 - Y0 + 50, 0.4), mat("kh_ceil_m", "#0c0a09" if night else "#f8fafc", 0.88))
    glow = emit_mat("kh_lamp", "#fde68a" if not night else "#475569", 2.2 if not night else 0.7)
    for gx in (-10.0, 0.0, 10.0):
        C.cone((gx, 0.0, H - 0.55), 0.85, 0.32, 0.42, glow, sides=12)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    if night:
        # Eerie horror hallway: readable background doors/wainscoting + dramatic warm console lamp shadows
        K.area_light((0.0, 1.8, H - 0.4), (9.0, 5.0), 480.0, "#cbd5e1", shadow=True, square=False)
        K.area_light((-8.0, 1.5, H - 0.4), (6.0, 4.0), 220.0, "#94a3b8", shadow=False, square=False)
        point((8.4, Y0 + 1.4, 4.2), "#fbbf24", 240.0, 0.6)
    else:
        for gx in (-10.0, 0.0, 10.0):
            K.area_light((gx, 0.0, H - 0.35), (6.0, 4.0), 420.0, "#fff5e0", shadow=(gx == 0.0))
