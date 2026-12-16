"""home_hall: cozy suburban house hallway outside Leo's bedroom (saved set; metadata in home_hall.json).

Warm wood floor, red runner rug, cream walls with white wainscoting, wooden doors along the back wall,
framed family photos, and warm overhead lighting. All walls and ceiling use cutaway().
"""
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -22.0, 22.0, -7.5, 7.5, 10.5
    planks = _noise_mat("hh_planks", "#b87a46", "#a46938", scale=6.0, rough=0.45, bump=0.1, detail=2)
    plane("hh_floor", X0 - 25, Y0 - 25, X1 + 25, Y1 + 25, 0.0, planks)

    # Hallway runner rug
    R = Batch("hh_rug")
    R.box((0.0, 0.0, 0.04), (36.0, 4.6, 0.08), mat("hh_rug_m", "#b91c1c", 0.85))
    R.box((0.0, 0.0, 0.05), (35.0, 3.6, 0.08), mat("hh_rug_in", "#fef3c7", 0.85))
    R.box((0.0, 0.0, 0.06), (33.8, 2.6, 0.08), mat("hh_rug_c", "#991b1b", 0.85))
    R.build(shadows=False)

    wall = mat("hh_wall", "#f7f1e3", 0.8)
    wain = mat("hh_wain", "#ffffff", 0.65)
    trim = mat("hh_trim", "#ffffff", 0.5)
    door_w = mat("hh_door", "#8a5a33", 0.55)
    knob = mat("hh_knob", "#facc15", 0.25)
    frame = mat("hh_frame", "#4a3220", 0.5)
    pcols = [mat("hh_p%d" % i, c, 0.6) for i, c in enumerate(("#93c5fd", "#fde68a", "#fca5a5", "#a7f3d0"))]

    def wall_group(name, cx, cy, sx, sy, p, n, extra=None):
        B = Batch(name)
        B.box((cx, cy, 1.8), (sx, sy, 3.6), wain)
        B.box((cx, cy, 3.6 + (H - 3.6) / 2), (sx, sy, H - 3.6), wall)
        B.box((cx, cy, 3.65), (sx + 0.06, sy + 0.06, 0.24), trim)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        # Bedroom doors along y = Y0
        for dx in (-12.0, 0.0, 12.0):
            B.box((dx, Y0 + 0.14, 3.7), (4.2, 0.22, 7.4), trim)
            B.box((dx, Y0 + 0.2, 3.6), (3.6, 0.18, 7.0), door_w)
            B.box((dx + 1.3, Y0 + 0.32, 3.4), (0.24, 0.22, 0.24), knob)
        # Framed family photos between doors
        for idx, px in enumerate((-6.0, 6.0, -17.5, 17.5)):
            B.box((px, Y0 + 0.16, 6.0), (2.4, 0.16, 2.8), frame)
            B.box((px, Y0 + 0.24, 6.0), (2.0, 0.08, 2.4), pcols[idx % len(pcols)])
        # Small hallway console table on far right
        B.box((17.5, Y0 + 1.1, 2.6), (3.4, 1.6, 0.24), door_w)
        for lx in (16.1, 18.9):
            B.box((lx, Y0 + 1.1, 1.3), (0.24, 1.3, 2.6), door_w)

    def front(B):
        for idx, px in enumerate((-10.0, 0.0, 10.0)):
            B.box((px, Y1 - 0.16, 6.0), (2.6, 0.16, 2.8), frame)
            B.box((px, Y1 - 0.24, 6.0), (2.2, 0.08, 2.4), pcols[(idx + 1) % len(pcols)])

    def end_win(x, f):
        def fn(B):
            B.box((x + f * 0.2, 0.0, 5.5), (0.16, 4.6, 4.8), trim)
            B.box((x + f * 0.26, 0.0, 5.5), (0.1, 4.0, 4.2), emit_mat("hh_win_%d" % int(x), "#cfeaff", 1.8))
        return fn

    wall_group("hh_back", 0, Y0 - 0.25, X1 - X0, 0.5, (0, Y0, 0), (0, 1, 0), back)
    wall_group("hh_front", 0, Y1 + 0.25, X1 - X0, 0.5, (0, Y1, 0), (0, -1, 0), front)
    wall_group("hh_left", X0 - 0.25, 0, 0.5, Y1 - Y0, (X0, 0, 0), (1, 0, 0), end_win(X0, 1))
    wall_group("hh_right", X1 + 0.25, 0, 0.5, Y1 - Y0, (X1, 0, 0), (-1, 0, 0), end_win(X1, -1))

    # Ceiling with warm pendant lights
    C = Batch("hh_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 50, Y1 - Y0 + 50, 0.4), mat("hh_ceil", "#fbf8f1", 0.85))
    glow = emit_mat("hh_lamp", "#ffefc4", 3.5)
    for gx in (-12.0, 0.0, 12.0):
        C.cone((gx, 0.0, H - 0.6), 1.0, 0.4, 0.5, glow, sides=12)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    for gx in (-10.0, 0.0, 10.0):
        K.area_light((gx, 0.0, H - 0.35), (6.0, 4.0), 800.0, "#fff5e0", shadow=(gx == 0.0))
