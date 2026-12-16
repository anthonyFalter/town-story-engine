"""candy_street: Maple Street at night with the glowing neon Candy Shop (saved set; metadata in candy_street.json).

Normal slightly foggy suburban street at night, with a vibrant glowing neon Candy Shop right behind the actors
at y = -18..-8, sidewalk along y = -7.5..+5.5, asphalt road at y = +5.5..+22, houses across the street and
flanking both sides, trees, streetlamps, and a MAPLE ST sign.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, grass_mat, concrete_mat, asphalt_mat


def build_maple_neighborhood(rng, lk, include_shop=True):
    """Shared Maple Street suburban environment used by candy_street (with shop) and candy_wall (brick wall)."""
    plane("cs_grass", -600, -600, 600, 600, 0.0, grass_mat("cs_grass"))
    G = Batch("cs_ground")
    G.box((0, -3.0, 0.04), (360.0, 17.0, 0.08), concrete_mat("cs_sidewalk", "#b8bcc4"))        # main sidewalk (-11.5..+5.5)
    G.box((0, 14.0, 0.02), (360.0, 17.0, 0.04), asphalt_mat("cs_road"))                        # street road
    G.box((0, 26.0, 0.04), (360.0, 7.0, 0.08), concrete_mat("cs_sidewalk2", "#b8bcc4"))        # far sidewalk
    yellow = mat("cs_stripe", "#f5c542", 0.7)
    G.box((0, 13.6, 0.05), (360.0, 0.3, 0.02), yellow)
    G.box((0, 14.4, 0.05), (360.0, 0.3, 0.02), yellow)
    G.box((0, 5.5, 0.14), (360.0, 0.45, 0.28), mat("cs_curb", "#9ca3af", 0.75))                # curb
    G.box((0, 22.5, 0.14), (360.0, 0.45, 0.28), mat("cs_curb2", "#9ca3af", 0.75))
    G.build()

    # Suburban houses flanking the shop/wall (-y side) and across the street (+y side)
    H = Batch("cs_houses")
    hcols = [mat("cs_h%d" % i, c, 0.8) for i, c in enumerate(("#cbd5e1", "#e2d5c3", "#b8c7d9", "#d6c3b8", "#c2d1c4"))]
    roof = mat("cs_roof", "#334155", 0.85)
    trim = mat("cs_trim", "#f8fafc", 0.6)
    win_warm = emit_mat("cs_win_warm", "#ffd27a", 1.8)
    win_dark = mat("cs_win_dark", "#1e293b", 0.2)
    door_c = mat("cs_hdoor", "#7c4a24", 0.7)

    def add_house(x, y, facing, idx):
        w, d, h = 18.0, 14.0, 11.0
        H.box((x, y, h / 2), (w, d, h), hcols[idx % len(hcols)])
        H.box((x, y, h + 1.2), (w + 1.4, d + 1.4, 2.4), roof)
        H.box((x, y, h + 2.8), (w - 3.5, d - 3.0, 1.4), roof)
        fy = y + facing * (d / 2 + 0.08)
        H.box((x, fy, 3.0), (2.8, 0.2, 6.0), door_c)
        for wx in (-5.5, 5.5):
            for wz in (4.2, 8.2):
                wm = win_warm if ((idx + int(wx) + int(wz)) % 3 != 0) else win_dark
                H.box((x + wx, fy, wz), (3.2, 0.16, 2.6), trim)
                H.box((x + wx, fy + facing * 0.06, wz), (2.7, 0.1, 2.1), wm)

    for i, hx in enumerate((-34.0, -58.0, -84.0, 34.0, 58.0, 84.0)):
        add_house(hx, -22.5, 1, i)
    for i, hx in enumerate((-48.0, -20.0, 12.0, 42.0, 72.0)):
        add_house(hx, 40.0, -1, i + 2)

    # White picket fences between houses
    fence_m = mat("cs_fence", "#e2e8f0", 0.7)
    for x0, x1 in ((-46, -15), (15, 46)):
        H.box(((x0 + x1) / 2, -11.7, 1.8), (x1 - x0, 0.18, 0.22), fence_m)
        H.box(((x0 + x1) / 2, -11.7, 0.8), (x1 - x0, 0.18, 0.22), fence_m)
        x = x0
        while x <= x1:
            H.box((x, -11.7, 1.4), (0.24, 0.24, 2.8), fence_m)
            x += 1.3

    # Streetlamps along the sidewalk (kept outside the main stage x=-14..14)
    pole = mat("cs_pole", "#374151", 0.4)
    bulb = emit_mat("cs_bulb", "#ffe8a3", 4.5)
    for lx in (-18.0, 18.0, -44.0, 44.0):
        H.box((lx, 4.7, 5.5), (0.4, 0.4, 11.0), pole)
        H.box((lx, 5.5, 10.9), (0.35, 2.0, 0.35), pole)
        H.box((lx, 6.2, 10.55), (0.7, 0.9, 0.4), bulb)

    # MAPLE ST street sign on screen-left
    H.box((-15.0, -9.5, 4.2), (0.26, 0.26, 8.4), pole)
    H.box((-15.0, -9.5, 8.2), (6.2, 0.16, 1.25), mat("cs_sign_g", "#15803d", 0.5))
    H.build()
    K.text("MAPLE ST", (-15.0, -9.38, 8.2), 0.78, "#ffffff", emit=0.9)

    # Trees framing the suburban street
    T = Batch("cs_trees")
    leaf = mat("cs_leaf", "#1e4d2b", 0.85)
    trunk = mat("cs_trunk", "#4a3220", 0.85)
    for (tx, ty, s) in ((-22, -14, 1.15), (22, -14, 1.2), (-46, -15, 1.3), (46, -15, 1.25),
                        (-32, 32, 1.2), (28, 32, 1.1), (-68, 28, 1.4), (66, 30, 1.3)):
        T.box((tx, ty, 2.2 * s), (0.9 * s, 0.9 * s, 4.4 * s), trunk)
        T.cone((tx, ty, 3.6 * s), 3.4 * s, 0.4 * s, 4.5 * s, leaf, sides=8)
        T.cone((tx, ty, 6.4 * s), 2.5 * s, 0.0, 3.6 * s, leaf, sides=8)
    T.build()

    # Streetlamp pools of warm light + soft fill so faces read crisply at night
    for lx in (-18.0, 18.0):
        S.point((lx, 5.8, 9.8), "#ffe5a0", 1100.0, 1.2)
    S.point((0.0, 4.0, 8.5), "#d8d0ff", 800.0, 2.5)


def build(rng, lk):
    build_maple_neighborhood(rng, lk, include_shop=True)

    # Vibrant glowing neon Candy Shop at x = -11..+11, y = -22.5..-11.5
    B = Batch("candy_shop_ext")
    wall = mat("cs_swall", "#2e1065", 0.55)
    dark = mat("cs_sdark", "#1e1b4b", 0.6)
    neon_pink = emit_mat("cs_npink", "#f472b6", 3.2)
    neon_cyan = emit_mat("cs_ncyan", "#22d3ee", 3.0)
    neon_purp = emit_mat("cs_npurp", "#c084fc", 3.4)
    neon_yel = emit_mat("cs_nyel", "#fde047", 2.8)
    white = mat("cs_white", "#f8fafc", 0.45)
    pink = mat("cs_pink", "#ec4899", 0.45)
    win_glow = emit_mat("cs_wglow", "#3b0764", 0.85)
    door_glass = emit_mat("cs_dglass", "#67e8f9", 1.1)

    Y0, W, H = -11.5, 22.0, 13.0
    B.box((0, Y0 - 5.5, H / 2), (W, 11.0, H), wall)                                            # main shop body
    B.box((0, Y0 - 5.5, H + 0.5), (W + 1.2, 12.0, 1.0), dark)                                  # cornice roof
    # Neon trim outlines across the facade
    B.box((0, Y0 + 0.12, H + 0.1), (W + 0.6, 0.22, 0.3), neon_cyan)
    B.box((0, Y0 + 0.12, 0.35), (W + 0.4, 0.22, 0.3), neon_pink)
    for sx in (-1, 1):
        B.box((sx * (W / 2 - 0.15), Y0 + 0.12, H / 2), (0.3, 0.22, H), neon_purp)
    # Candy-striped awning
    for k in range(14):
        ax = -10.4 + k * 1.6
        B.box((ax, Y0 + 1.3, 8.2), (1.6, 2.8, 0.32), pink if k % 2 == 0 else white)
    B.box((0, Y0 + 2.7, 8.05), (22.4, 0.18, 0.22), neon_yel)
    # Big glowing shopfront display windows + colorful candy jars inside
    jar_cols = [emit_mat("cs_jc%d" % i, c, 2.8) for i, c in enumerate(
        ("#ef4444", "#facc15", "#22c55e", "#38bdf8", "#a855f7", "#f472b6"))]
    for sx in (-1, 1):
        wx = sx * 6.5
        B.box((wx, Y0 + 0.08, 4.4), (6.4, 0.2, 5.2), neon_cyan)
        B.box((wx, Y0 + 0.18, 4.4), (5.8, 0.12, 4.6), win_glow)
        for j in range(4):
            jx = wx - 2.1 + j * 1.4
            B.cone((jx, Y0 + 0.34, 2.5), 0.42, 0.42, 1.35, jar_cols[(j + (0 if sx < 0 else 3)) % 6], sides=10)
            B.cone((jx, Y0 + 0.34, 4.4), 0.38, 0.38, 1.15, jar_cols[(j + 2) % 6], sides=10)
    # Double glowing entrance door
    B.box((0, Y0 + 0.08, 3.8), (4.8, 0.2, 7.2), neon_pink)
    B.box((-1.05, Y0 + 0.18, 3.6), (1.9, 0.14, 6.6), door_glass)
    B.box((1.05, Y0 + 0.18, 3.6), (1.9, 0.14, 6.6), door_glass)
    B.box((-0.25, Y0 + 0.3, 3.5), (0.14, 0.18, 0.9), neon_yel)
    B.box((0.25, Y0 + 0.3, 3.5), (0.14, 0.18, 0.9), neon_yel)
    # Giant glowing lollipops flanking the entrance
    for sx, col in ((-1, neon_pink), (1, neon_cyan)):
        lx = sx * 9.8
        B.box((lx, Y0 + 0.8, 2.8), (0.28, 0.28, 5.6), white)
        B.cone((lx, Y0 + 0.8, 5.5), 1.35, 1.35, 0.35, col, sides=16)
        B.cone((lx, Y0 + 0.8, 5.88), 0.75, 0.75, 0.2, neon_yel, sides=12)
    # Rooftop neon marquee box
    B.box((0, Y0 + 0.2, H + 2.6), (18.4, 0.7, 3.4), dark)
    B.box((0, Y0 + 0.56, H + 4.25), (18.8, 0.2, 0.24), neon_purp)
    B.box((0, Y0 + 0.56, H + 0.95), (18.8, 0.2, 0.24), neon_purp)
    B.build()

    K.text("CANDY SHOP", (0.0, Y0 + 0.7, H + 2.6), 2.15, "#f472b6", emit=3.8)
    # Colorful neon spill lights onto the sidewalk & actors
    S.point((0.0, -5.0, 7.5), "#f472b6", 1400.0, 2.0)
    S.point((-6.0, -5.0, 5.0), "#38bdf8", 700.0, 1.5)
    S.point((6.0, -5.0, 5.0), "#c084fc", 900.0, 1.5)
