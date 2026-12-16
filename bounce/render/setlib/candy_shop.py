"""candy_shop: inside the magical neon Candy Shop (saved set; metadata in candy_shop.json).

Glossy pastel checkerboard floor, striped walls with neon trim, shelves packed with glowing colorful candy jars
and giant lollipops, a waist-high candy counter (y = -6.0, top z = 2.6), a glowing neon rule board
'RULE #1: NEVER PICK BLUE', and an ornate dark pedestal behind the counter (x = 4.0, y = -9.8, top z = 3.2)
for the glowing purple mystery jar. All walls, counter, and ceiling use cutaway().
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -14.0, 12.0, 11.5
    plane("cshop_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0,
          K.checker_mat("cshop_floor", "#ddd6fe", "#c4b5fd", 3.0, rough=0.35))

    wall_a = mat("cs_wall_a", "#f5d0fe", 0.75)
    wall_b = mat("cs_wall_b", "#d8b4fe", 0.75)
    wain = mat("cs_wain", "#4c1d95", 0.55)
    shelf_m = mat("cs_shelf", "#5b21b6", 0.55)
    trim = mat("cs_trim", "#ffffff", 0.45)
    neon_pink = emit_mat("cs_in_pink", "#f472b6", 3.2)
    neon_cyan = emit_mat("cs_in_cyan", "#22d3ee", 3.0)
    neon_purp = emit_mat("cs_in_purp", "#c084fc", 3.6)
    neon_yel = emit_mat("cs_in_yel", "#fde047", 2.8)
    jar_mats = [emit_mat("cs_jmat_%d" % i, c, 2.2) for i, c in enumerate(
        ("#ef4444", "#facc15", "#22c55e", "#38bdf8", "#fb923c", "#f472b6"))]
    lid_m = mat("cs_lid", "#f8fafc", 0.3)

    def wall_group(name, cx, cy, sx, sy, p, n, extra=None):
        B = Batch(name)
        B.box((cx, cy, 1.8), (sx, sy, 3.6), wain)
        B.box((cx, cy, 3.6 + (H - 3.6) / 2), (sx, sy, H - 3.6), wall_a)
        # Neon cove stripe near ceiling
        B.box((cx, cy, H - 0.55), (sx + 0.05, sy + 0.05, 0.28), neon_pink)
        B.box((cx, cy, 3.65), (sx + 0.05, sy + 0.05, 0.22), neon_cyan)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def back():
        B = Batch("cshop_back_shelves")
        # Candy stripes on upper back wall
        for k in range(-7, 8, 2):
            B.box((k * 2.1, Y0 + 0.12, 7.4), (1.05, 0.08, 7.2), wall_b)
        # Candy shelves on left and right of the center pedestal
        for sx0, sx1 in ((-14.5, -4.0), (6.5, 14.5)):
            for sz in (3.2, 5.4, 7.6):
                B.box(((sx0 + sx1) / 2, Y0 + 0.9, sz), (sx1 - sx0, 1.5, 0.22), shelf_m)
                x = sx0 + 0.9
                j = int(sz * 3)
                while x < sx1 - 0.5:
                    B.cone((x, Y0 + 0.95, sz + 0.12), 0.44, 0.44, 1.3, jar_mats[j % len(jar_mats)], sides=12)
                    B.cone((x, Y0 + 0.95, sz + 1.42), 0.36, 0.36, 0.18, lid_m, sides=12)
                    x += 1.55
                    j += 1
        # Neon rule board at top center
        B.box((0.0, Y0 + 0.25, 9.4), (15.5, 0.26, 2.2), mat("cs_board", "#1e1b4b", 0.5))
        B.box((0.0, Y0 + 0.38, 10.45), (15.7, 0.14, 0.14), neon_cyan)
        B.box((0.0, Y0 + 0.38, 8.35), (15.7, 0.14, 0.14), neon_cyan)
        # Giant decorative lollipops flanking the rule board
        for sx, c in ((-1, neon_pink), (1, neon_yel)):
            B.box((sx * 11.5, Y0 + 0.4, 5.0), (0.24, 0.24, 6.2), trim)
            B.cone((sx * 11.5, Y0 + 0.4, 8.6), 1.35, 1.35, 0.3, c, sides=16)
        objs = B.build()
        objs.append(K.text("RULE #1: NEVER PICK BLUE", (0.0, Y0 + 0.46, 9.4), 0.88, "#38bdf8", emit=3.2))
        return objs

    def side_shelves(x, f):
        def fn():
            B = Batch("cshop_side_%d" % int(x))
            for sz in (3.2, 5.6, 8.0):
                B.box((x + f * 0.9, -2.0, sz), (1.5, 18.0, 0.22), shelf_m)
                for k in range(10):
                    yy = -9.8 + k * 1.75
                    B.cone((x + f * 0.9, yy, sz + 0.12), 0.42, 0.42, 1.25, jar_mats[(k + int(sz)) % len(jar_mats)], sides=10)
                    B.cone((x + f * 0.9, yy, sz + 1.38), 0.35, 0.35, 0.18, lid_m, sides=10)
            return B.build()
        return fn

    def front():
        B = Batch("cshop_front_win")
        B.box((0.0, Y1 - 0.35, 4.8), (16.0, 0.16, 6.2), emit_mat("cs_night_out", "#1e1b4b", 0.8))
        B.box((0.0, Y1 - 0.42, 4.8), (16.5, 0.18, 0.25), neon_pink)
        return B.build()

    wall_group("cs_back", 0, Y0 - 0.25, X1 - X0, 0.5, (0, Y0, 0), (0, 1, 0), back)
    wall_group("cs_front", 0, Y1 + 0.25, X1 - X0, 0.5, (0, Y1, 0), (0, -1, 0), front)
    wall_group("cs_left", X0 - 0.25, (Y0 + Y1) / 2, 0.5, Y1 - Y0, (X0, 0, 0), (1, 0, 0), side_shelves(X0, 1))
    wall_group("cs_right", X1 + 0.25, (Y0 + Y1) / 2, 0.5, Y1 - Y0, (X1, 0, 0), (-1, 0, 0), side_shelves(X1, -1))

    # Waist-high candy counter (y = -6.0, top z = 2.6) + ornate purple pedestal behind it (x = 4.0, y = -9.8, top z = 3.2)
    C = Batch("cshop_counter")
    C.box((0.0, -6.0, 1.2), (18.4, 2.2, 2.4), mat("cs_cbody", "#db2777", 0.45))
    for k in range(-8, 9, 2):
        C.box((k * 1.0, -4.88, 1.2), (0.5, 0.06, 2.3), trim)
    C.box((0.0, -6.0, 2.5), (19.0, 2.6, 0.22), trim)
    C.box((0.0, -4.68, 2.48), (19.0, 0.12, 0.14), neon_cyan)
    # Ornate dark pedestal behind the counter for the Mystery Jar
    C.box((4.0, -9.8, 1.55), (2.6, 2.2, 3.1), mat("cs_ped", "#1e1b4b", 0.4))
    C.box((4.0, -9.8, 3.15), (3.0, 2.5, 0.16), neon_purp)
    C.box((4.0, -9.8, 0.15), (3.0, 2.5, 0.3), neon_purp)
    # Built-in decorative jars at far ends of the counter so counter always looks rich
    for jx, ci in ((-7.5, 0), (-5.8, 1), (7.5, 2), (5.8, 3)):
        C.cone((jx, -6.0, 2.62), 0.46, 0.46, 1.35, jar_mats[ci], sides=12)
        C.cone((jx, -6.0, 3.98), 0.38, 0.38, 0.18, lid_m, sides=12)
    cutaway(C.build(), (0, -7.2, 0), (0, 1, 0))

    # Ceiling with glowing pastel light panels
    CL = Batch("cshop_ceiling")
    CL.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cs_ceil", "#f5f3ff", 0.8))
    panel = emit_mat("cs_cpanel", "#fff5fa", 3.2)
    for gx in (-8.0, 0.0, 8.0):
        for gy in (-7.0, 2.0):
            CL.box((gx, gy, H - 0.06), (5.0, 2.2, 0.12), panel)
    cutaway(CL.build(shadows=False), (0, 0, H), (0, 0, -1))

    # Balanced interior lights + violet glow on the mystery jar pedestal (no blown-out floor)
    K.area_light((0.0, 0.0, H - 0.35), (12.0, 10.0), 480.0, "#fff2fa", shadow=True)
    K.area_light((0.0, -8.0, H - 0.35), (12.0, 6.0), 350.0, "#e9d5ff", shadow=False)
    S.point((4.0, -9.2, 5.2), "#c026d3", 450.0, 0.8)
