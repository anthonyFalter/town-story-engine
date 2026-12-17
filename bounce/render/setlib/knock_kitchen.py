"""knock_kitchen: grounded, zero-clipping modern suburban kitchen & dining room built with detailed
multi-part Roblox-style cabinetry, stainless fridge, sink, stove, dining table, and bundled Roblox Wall Clock.
"""
import math
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -14.0, 14.0, -11.0, 10.0, 10.5

    tile = _noise_mat("kk_tile", "#cfc5b6", "#bfb4a4", scale=10.0, rough=0.42, bump=0.08, detail=2)
    plane("kk_floor", X0 - 25, Y0 - 25, X1 + 25, Y1 + 25, 0.0, tile)

    wall = mat("kk_wall", "#e6dfd5", 0.82)
    wain = mat("kk_wain", "#cbd5e1", 0.68)
    trim = mat("kk_trim", "#f8fafc", 0.52)
    cab = mat("kk_cab", "#334155", 0.55)
    cab_d = mat("kk_cab_d", "#1e293b", 0.55)
    top = mat("kk_top", "#e2e8f0", 0.28)
    steel = mat("kk_steel", "#94a3b8", 0.25)
    black = mat("kk_blk", "#0f172a", 0.25)
    wood = mat("kk_wood", "#5c3a22", 0.52)
    sky = emit_mat("kk_win", "#cfeaff", 1.5)

    def wall_group(name, cx, cy, sx, sy, p, n, extra=None):
        B = Batch(name)
        B.box((cx, cy, 1.7), (sx, sy, 3.4), wain)
        B.box((cx, cy, 3.4 + (H - 3.4) / 2), (sx, sy, H - 3.4), wall)
        B.box((cx, cy, 3.45), (sx + 0.06, sy + 0.06, 0.20), trim)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def back():
        B = Batch("kk_counters")
        cy = Y0 + 1.55
        # Stainless steel refrigerator (x = -11.2, flush on floor z=0..7.4)
        B.box((-11.2, cy, 3.7), (3.8, 3.0, 7.4), steel)
        B.box((-11.2, cy + 1.52, 5.2), (3.6, 0.08, 3.8), mat("kk_fr_d", "#cbd5e1", 0.22))
        B.box((-11.2, cy + 1.52, 1.8), (3.6, 0.08, 2.8), mat("kk_fr_d2", "#cbd5e1", 0.22))
        B.box((-9.65, cy + 1.62, 4.6), (0.14, 0.16, 1.8), black)
        B.box((-9.65, cy + 1.62, 2.2), (0.14, 0.16, 1.2), black)

        # Continuous base cabinets x in [-8.8, +12.8], y = Y0 + 1.45, z in [0, 3.2]
        B.box((2.0, cy, 1.6), (21.6, 2.8, 3.2), cab)
        B.box((2.0, cy + 0.06, 3.32), (21.8, 3.0, 0.24), top)
        for dx in (-7.2, -4.4, -1.6, 1.2, 6.8, 9.6, 11.8):
            B.box((dx, cy + 1.42, 1.6), (2.3, 0.08, 2.6), cab_d)
            B.box((dx + 0.8, cy + 1.50, 2.2), (0.10, 0.14, 0.65), steel)

        # Recessed stainless sink + faucet at x = -2.2
        B.box((-2.2, cy, 3.45), (2.8, 1.9, 0.06), steel)
        B.box((-2.2, cy - 0.85, 4.05), (0.18, 0.18, 1.15), steel)
        B.box((-2.2, cy - 0.55, 4.58), (0.18, 0.70, 0.16), steel)

        # Black glass stove + oven + range hood at x = 4.0
        B.box((4.0, cy + 0.06, 1.6), (3.2, 2.9, 3.2), black)
        B.box((4.0, cy + 1.54, 1.5), (2.5, 0.08, 1.9), mat("kk_ov", "#1e293b", 0.15))
        B.box((4.0, cy + 1.60, 2.65), (2.2, 0.12, 0.12), steel)
        for bx, by in ((3.2, cy - 0.4), (4.8, cy - 0.4), (3.2, cy + 0.5), (4.8, cy + 0.5)):
            B.cone((bx, by, 3.45), 0.42, 0.42, 0.06, mat("kk_burn", "#334155", 0.3), sides=16)
        B.box((4.0, cy - 0.3, 7.6), (3.4, 2.0, 1.4), steel)

        # Upper cabinets flanking window
        for ux in (-7.2, 9.6):
            B.box((ux, Y0 + 0.9, 7.0), (4.4, 1.6, 3.0), cab)
            B.box((ux - 1.05, Y0 + 1.72, 7.0), (1.9, 0.08, 2.6), cab_d)
            B.box((ux + 1.05, Y0 + 1.72, 7.0), (1.9, 0.08, 2.6), cab_d)

        # Kitchen window over sink
        B.box((-2.2, Y0 + 0.16, 6.6), (5.2, 0.22, 3.6), trim)
        B.box((-2.2, Y0 + 0.26, 6.6), (4.6, 0.10, 3.0), sky)
        B.box((-2.2, Y0 + 0.32, 6.6), (0.16, 0.12, 3.1), trim)
        return B.build()

    def right():
        objs = []
        B = Batch("kk_right_door")
        B.box((X1 - 0.16, -2.0, 3.9), (0.28, 4.4, 7.8), trim)
        B.box((X1 - 0.24, -2.0, 3.85), (0.20, 3.8, 7.4), wood)
        objs += B.build()
        objs.append(S._models().place("116789605263815", (X1 - 0.2, 3.8, 6.8), yaw=180, scale=1.0))
        return objs

    wall_group("kk_back", 0, Y0 - 0.25, X1 - X0, 0.5, (0, Y0, 0), (0, 1, 0), back)
    wall_group("kk_front", 0, Y1 + 0.25, X1 - X0, 0.5, (0, Y1, 0), (0, -1, 0))
    wall_group("kk_left", X0 - 0.25, (Y0 + Y1) / 2, 0.5, Y1 - Y0, (X0, 0, 0), (1, 0, 0))
    wall_group("kk_right", X1 + 0.25, (Y0 + Y1) / 2, 0.5, Y1 - Y0, (X1, 0, 0), (-1, 0, 0), right)

    # Dining table tucked cleanly on left (x = -7.8, y = -2.2) so center-right floor is wide open
    T = Batch("kk_table")
    T.box((-7.8, -2.2, 2.85), (6.4, 3.8, 0.24), wood)
    for lx in (-10.6, -5.0):
        for ly in (-3.8, -0.6):
            T.box((lx, ly, 1.38), (0.32, 0.32, 2.76), wood)
    for cx in (-9.4, -6.2):
        T.box((cx, -4.6, 1.5), (1.5, 1.5, 0.22), wood)
        T.box((cx, -5.25, 2.55), (1.5, 0.22, 2.1), wood)
    T.build()

    C = Batch("kk_ceil")
    C.box((0, 0, H + 0.2), (X1 - X0 + 50, Y1 - Y0 + 50, 0.4), mat("kk_ceil_m", "#f1f5f9", 0.88))
    C.cone((0.0, -2.0, H - 0.25), 1.3, 0.8, 0.24, emit_mat("kk_lamp", "#fff6e0", 1.8), sides=16)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    K.area_light((0.0, -1.5, H - 0.4), (7.0, 7.0), 380.0, "#fff4e4", shadow=True, square=True)
    K.area_light((-2.2, Y0 + 1.0, 6.6), (6.0, 3.6), 200.0, "#dff4ff", shadow=False, rot=(math.radians(90), 0, 0))
