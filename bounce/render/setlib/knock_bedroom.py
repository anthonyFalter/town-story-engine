"""knock_bedroom: grounded, zero-clipping suburban teen bedroom built with detailed multi-part
Roblox-style furniture (flush on floor, tucked strictly along walls with wide open center stage)
and bundled Roblox Bookshelf. Supports warm daytime ('room') and moody low-key horror ('horror_night'/'dark_fog').
"""
import math
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway, point


def build(rng, lk):
    X, Y, H = 12.0, 9.5, 10.5
    night = bool(lk.get("night")) or lk.get("name") in ("night", "dark_fog", "horror_night", "hall_night", "mono_fog")

    planks = _noise_mat("kb_planks", "#6b4428" if night else "#8f5f3b", "#57351e" if night else "#7a4e2f",
                        scale=6.0, rough=0.52, bump=0.14, detail=2)
    plane("kb_floor", -X - 24, -Y - 24, X + 24, Y + 24, 0.0, planks)

    wallm = mat("kb_wall", "#3c4b66" if night else "#cbd5e1", 0.85)
    wain = mat("kb_wain", "#2c374d" if night else "#e2e8f0", 0.72)
    trim = mat("kb_trim", "#cbd5e1" if night else "#f8fafc", 0.55)
    wood_d = mat("kb_wood_d", "#52331d", 0.52)
    wood_m = mat("kb_wood_m", "#6e472a", 0.55)
    metal = mat("kb_metal", "#cbd5e1", 0.25)
    brass = mat("kb_brass", "#eab308", 0.25)
    dark_gap = mat("kb_gap", "#020306", 0.98)

    def wall_group(name, cx, cy, sx, sy, p, n, extra=None):
        B = Batch(name)
        B.box((cx, cy, 1.5), (sx, sy, 3.0), wain)
        B.box((cx, cy, 3.0 + (H - 3.0) / 2), (sx, sy, H - 3.0), wallm)
        B.box((cx, cy, 3.05), (sx + 0.06, sy + 0.06, 0.20), trim)
        B.box((cx, cy, 0.22), (sx + 0.08, sy + 0.08, 0.44), trim)
        objs = B.build()
        if extra:
            objs += extra()
        cutaway(objs, p, n)

    def back():
        # Closed bedroom door at x = -0.8, y = -Y with pitch-black gap underneath
        B = Batch("kb_back_detail")
        dx = -0.8
        B.box((dx, -Y + 0.16, 4.0), (4.6, 0.30, 8.0), trim)
        B.box((dx, -Y + 0.26, 0.16), (4.0, 0.22, 0.32), dark_gap)
        B.box((dx, -Y + 0.22, 4.10), (4.0, 0.24, 7.55), wood_d)
        B.box((dx, -Y + 0.35, 5.75), (2.7, 0.06, 2.55), mat("kb_dpan", "#2d1b0f", 0.6))
        B.box((dx, -Y + 0.35, 2.25), (2.7, 0.06, 2.45), mat("kb_dpan2", "#2d1b0f", 0.6))
        B.box((dx + 1.45, -Y + 0.45, 3.65), (0.26, 0.26, 0.26), brass)
        B.box((dx + 1.45, -Y + 0.40, 4.25), (0.20, 0.18, 0.20), brass)

        # Window on right side of back wall (x = 6.2)
        win_col = "#162945" if night else "#bae6fd"
        win_em = 1.2 if night else 1.8
        B.box((6.2, -Y + 0.18, 5.8), (4.8, 0.24, 4.4), trim)
        B.box((6.2, -Y + 0.28, 5.8), (4.2, 0.10, 3.8), emit_mat("kb_win_sky", win_col, win_em))
        B.box((6.2, -Y + 0.34, 5.8), (4.3, 0.14, 0.18), trim)
        B.box((6.2, -Y + 0.34, 5.8), (0.18, 0.14, 3.9), trim)
        curt = mat("kb_curt", "#111827" if night else "#334155", 0.85)
        B.box((3.6, -Y + 0.45, 5.6), (0.85, 0.35, 5.6), curt)
        B.box((8.8, -Y + 0.45, 5.6), (0.85, 0.35, 5.6), curt)

        # Framed dark poster on left back wall
        B.box((-6.8, -Y + 0.16, 6.2), (2.8, 0.14, 3.4), mat("kb_fr", "#0f172a", 0.5))
        B.box((-6.8, -Y + 0.24, 6.2), (2.3, 0.08, 2.9), mat("kb_art", "#1d4ed8" if not night else "#1e293b", 0.65))
        return B.build()

    def left():
        # Grounded detailed bed tucked strictly in x in [-11.9, -7.6], y in [-6.0, +1.8]
        B = Batch("kb_left_furn")
        # Bed frame & headboard (flush on z=0)
        B.box((-9.7, -2.0, 0.65), (4.2, 7.6, 1.3), wood_d)
        B.box((-11.65, -2.0, 2.2), (0.45, 7.8, 4.4), wood_d)
        # Mattress, quilt & two pillows
        B.box((-9.7, -2.0, 1.65), (3.9, 7.2, 0.72), mat("kb_matt", "#e2e8f0", 0.8))
        B.box((-9.7, -0.9, 2.08), (4.05, 5.1, 0.32), mat("kb_quilt", "#1e3a5f", 0.85))
        B.box((-9.7, -4.7, 2.22), (2.8, 1.3, 0.48), mat("kb_pil", "#cbd5e1", 0.85))
        # Nightstand tucked at (-10.6, -7.4, z=0..2.2)
        B.box((-10.6, -7.4, 1.1), (2.4, 2.0, 2.2), wood_m)
        B.box((-9.35, -7.4, 1.55), (0.12, 1.5, 0.65), wood_d)
        B.box((-9.35, -7.4, 0.65), (0.12, 1.5, 0.65), wood_d)
        B.box((-9.26, -7.4, 1.55), (0.12, 0.35, 0.10), brass)
        B.box((-9.26, -7.4, 0.65), (0.12, 0.35, 0.10), brass)
        # Bedside table lamp sitting flush ON TOP of nightstand at z=2.2
        B.cone((-10.6, -7.4, 2.2), 0.45, 0.25, 0.65, metal, sides=16)
        lamp_em = 3.2 if night else 1.2
        B.cone((-10.6, -7.4, 2.85), 0.72, 0.48, 0.90, emit_mat("kb_shade", "#ffcf86", lamp_em), sides=16)
        # Framed wall art above bed
        B.box((-X + 0.14, -2.0, 6.5), (0.12, 3.6, 2.4), mat("kb_fr2", "#0f172a", 0.5))
        B.box((-X + 0.21, -2.0, 6.5), (0.06, 3.1, 1.9), mat("kb_art2", "#334155", 0.7))
        return B.build()

    def right():
        # Grounded homework desk tucked strictly in x in [+8.0, +11.9], y in [-5.6, +0.6]
        B = Batch("kb_right_furn")
        B.box((10.0, -2.5, 2.9), (3.4, 6.2, 0.24), wood_m)
        B.box((10.0, -5.2, 1.4), (3.2, 0.6, 2.8), wood_d)
        B.box((10.0, 0.2, 1.4), (3.2, 0.6, 2.8), wood_d)
        # Glowing PC monitor & keyboard flush on desktop (z = 3.02)
        B.box((10.8, -2.5, 3.25), (0.5, 0.7, 0.45), mat("kb_pc_s", "#1e293b", 0.35))
        B.box((10.7, -2.5, 4.15), (0.22, 2.4, 1.55), mat("kb_pc", "#0f172a", 0.3))
        B.box((10.56, -2.5, 4.15), (0.05, 2.15, 1.30), emit_mat("kb_scr", "#1e3a5f" if night else "#60a5fa", 1.2 if night else 1.8))
        B.box((9.5, -2.5, 3.06), (0.75, 1.65, 0.08), mat("kb_kbd", "#1e293b", 0.4))
        # Tucked desk chair cleanly at x = 8.0 (never clips actors!)
        B.box((7.9, -2.5, 1.6), (1.5, 1.6, 0.22), mat("kb_ch", "#1e293b", 0.6))
        B.box((7.25, -2.5, 2.75), (0.22, 1.55, 2.1), mat("kb_ch2", "#1e293b", 0.6))
        B.cone((7.9, -2.5, 0.0), 0.7, 0.15, 1.5, metal, sides=12)
        objs = B.build()
        # Bundled Roblox Studio Bookshelf flush in far right corner
        objs.append(S._models().place("15077805709", (X - 1.3, 6.2, 0.0), yaw=-90, scale=0.85))
        return objs

    wall_group("kb_back", 0, -Y - 0.25, 2 * X, 0.5, (0, -Y, 0), (0, 1, 0), back)
    wall_group("kb_front", 0, Y + 0.25, 2 * X, 0.5, (0, Y, 0), (0, -1, 0))
    wall_group("kb_left", -X - 0.25, 0, 0.5, 2 * Y, (-X, 0, 0), (1, 0, 0), left)
    wall_group("kb_right", X + 0.25, 0, 0.5, 2 * Y, (X, 0, 0), (-1, 0, 0), right)

    # Grounded woven floor rug flush at z = 0.03
    R = Batch("kb_rug")
    R.box((0.0, 0.0, 0.03), (8.2, 6.4, 0.06), mat("kb_rug_m", "#1e293b" if night else "#334155", 0.92))
    R.box((0.0, 0.0, 0.04), (7.2, 5.4, 0.06), mat("kb_rug_in", "#334155" if night else "#475569", 0.92))
    R.build(shadows=False)

    # Ceiling
    C = Batch("kb_ceil")
    C.box((0, 0, H + 0.2), (2 * X + 40, 2 * Y + 40, 0.4), mat("kb_ceil_m", "#0f172a" if night else "#f1f5f9", 0.88))
    if not night:
        C.cone((0.0, 0.0, H - 0.22), 1.3, 1.0, 0.22, emit_mat("kb_ceil_l", "#fff6e5", 1.8), sides=16)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    if night:
        # Moody moonlit horror lighting: warm bedside lamp + clear blue moonlight + readable background fill
        point((-9.6, -6.8, 3.9), "#ffbe6b", 380.0, 0.6)
        K.area_light((6.2, -Y + 1.2, 5.8), (4.6, 4.0), 520.0, "#8ab4f8", shadow=True, rot=(math.radians(90), 0, 0))
        K.area_light((0.0, 2.5, H - 0.5), (8.0, 8.0), 340.0, "#94a3b8", shadow=False, square=True)
    else:
        K.area_light((0.0, 0.0, H - 0.4), (6.0, 6.0), 400.0, "#fff4e4", shadow=True, square=True)
        K.area_light((6.2, -Y + 1.2, 5.8), (4.6, 4.0), 220.0, "#e0f2fe", shadow=False, rot=(math.radians(90), 0, 0))
