"""quiet_hospital_room: readable, atmospheric, emotionally warm-vs-cool hospital room at night.

Upgraded for crisp readability (zero muddy darkness):
- Soft pastel blue-slate walls, clean light hospital tile floor, framed wall art & shelves
- Hospital bed with crisp white frame, pale-blue blanket & plump pillow centered at (0, -3.2)
- Glowing green ECG heart-rate monitor + IV stand with hanging bag
- Wooden nightstand with warm glowing amber lamp AND a small vase of pink/yellow flowers
- Tall window on the back-left showing starry indigo night sky + distant glowing town lights
- Cutaway +y and +-x walls so wide/medium-wide cameras never clip
"""
import math
import bpy
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    wall_col = mat("qh_wall", "#5c738f", 0.72)
    wall_low = mat("qh_wall_low", "#3f536b", 0.70)
    floor_col = mat("qh_floor", "#4f6278", 0.35)
    ceil_col = mat("qh_ceil", "#47596e", 0.85)
    trim_col = mat("qh_trim", "#cbd5e1", 0.45)
    metal = mat("qh_metal", "#e2e8f0", 0.25)
    wood = mat("qh_wood", "#855838", 0.50)
    sheet_white = mat("qh_white", "#f8fafc", 0.75)
    blanket_blue = mat("qh_blanket", "#60a5fa", 0.82)
    monitor_body = mat("qh_mon_body", "#1e293b", 0.42)
    monitor_bg = emit_mat("qh_mon_bg", "#063b33", 1.2)
    ecg_green = emit_mat("qh_ecg", "#34d399", 6.5)
    lamp_shade = emit_mat("qh_lamp", "#ffd166", 7.0)
    win_night = emit_mat("qh_win_night", "#234078", 2.8)
    star_w = emit_mat("qh_star", "#ffffff", 5.5)
    city_glow = emit_mat("qh_city", "#ffd07a", 4.0)
    iv_bag = emit_mat("qh_iv", "#bae6fd", 1.6)
    vase_col = mat("qh_vase", "#38bdf8", 0.30)
    fl_pink = mat("qh_flp", "#f472b6", 0.5)
    fl_yel = mat("qh_fly", "#facc15", 0.5)

    plane("qh_floor_ext", -40, -40, 40, 40, 0.0, floor_col)

    B = Batch("qh_back")
    # Back wall (-y = -7.8)
    B.box((0.0, -7.8, 6.0), (24.0, 0.6, 12.0), wall_col)
    B.box((0.0, -7.45, 1.8), (24.0, 0.15, 3.6), wall_low)
    B.box((0.0, -7.42, 3.65), (24.0, 0.22, 0.25), trim_col)

    # Tall starry night window on back-left (x = -5.4, y = -7.45)
    B.box((-5.4, -7.42, 6.6), (5.6, 0.28, 5.8), trim_col)
    B.box((-5.4, -7.36, 6.6), (5.0, 0.12, 5.2), win_night)
    # Stars & distant glowing town windows visible through glass
    for sx, sz in [(-7.0, 8.2), (-6.1, 7.6), (-4.4, 8.4), (-3.6, 7.3), (-5.0, 8.0), (-6.8, 6.6)]:
        B.box((sx, -7.29, sz), (0.12, 0.06, 0.12), star_w)
    for cx in (-7.0, -6.1, -4.6, -3.7):
        B.box((cx, -7.29, 4.6), (0.45, 0.06, 0.55), city_glow)
    B.box((-5.4, -7.25, 6.6), (0.20, 0.18, 5.3), trim_col)
    B.box((-5.4, -7.25, 6.6), (5.1, 0.18, 0.20), trim_col)

    # Framed wall picture above bed (warm homely detail)
    B.box((1.2, -7.42, 7.2), (3.4, 0.16, 2.4), wood)
    B.box((1.2, -7.33, 7.2), (2.9, 0.08, 1.9), mat("qh_art", "#93c5fd", 0.7))

    # Hospital Bed at (0.0, -3.2, 0.0)
    B.box((0.0, -3.2, 1.35), (6.6, 3.2, 0.35), metal)
    for lx in (-3.0, 3.0):
        for ly in (-4.5, -1.9):
            B.box((lx, ly, 0.65), (0.28, 0.28, 1.3), metal)
    B.box((3.25, -3.2, 2.35), (0.28, 3.3, 2.4), metal)
    B.box((-3.25, -3.2, 1.95), (0.25, 3.3, 1.6), metal)
    B.box((0.0, -3.2, 1.85), (6.2, 2.95, 0.72), sheet_white)
    B.box((2.2, -3.2, 2.38), (1.35, 2.2, 0.45), sheet_white)
    B.box((-0.7, -3.2, 2.15), (4.5, 3.05, 0.42), blanket_blue)

    # Nightstand + warm amber lamp + flower vase at (4.9, -4.4)
    B.box((4.9, -4.4, 1.2), (2.2, 2.0, 2.4), wood)
    B.box((5.2, -4.6, 2.75), (0.25, 0.25, 0.7), metal)
    B.box((5.2, -4.6, 3.55), (1.15, 1.15, 1.1), lamp_shade)
    # Flower vase on nightstand
    B.box((4.25, -3.9, 2.75), (0.48, 0.48, 0.70), vase_col)
    B.box((4.15, -3.9, 3.25), (0.32, 0.32, 0.32), fl_pink)
    B.box((4.40, -3.85, 3.32), (0.28, 0.28, 0.28), fl_yel)

    # ECG Heart-rate monitor cart at (5.0, -1.4)
    B.box((5.0, -1.4, 1.8), (1.5, 1.3, 3.6), metal)
    B.box((5.0, -1.4, 4.35), (1.85, 1.1, 1.45), monitor_body)
    B.box((5.0, -0.83, 4.35), (1.55, 0.08, 1.15), monitor_bg)
    B.box((4.55, -0.78, 4.35), (0.55, 0.06, 0.08), ecg_green)
    B.box((4.98, -0.78, 4.58), (0.10, 0.06, 0.55), ecg_green)
    B.box((5.35, -0.78, 4.35), (0.55, 0.06, 0.08), ecg_green)

    # IV stand pole + glowing fluid bag at (-4.3, -4.4)
    B.box((-4.3, -4.4, 0.15), (1.5, 1.5, 0.22), metal)
    B.box((-4.3, -4.4, 3.2), (0.14, 0.14, 6.2), metal)
    B.box((-4.3, -4.4, 6.2), (1.2, 0.12, 0.12), metal)
    B.box((-3.85, -4.4, 5.45), (0.45, 0.22, 0.85), iv_bag)
    B.build()

    # Cutaway side/front/ceiling walls
    left = S.box("qh_wall_l", (-11.8, 0.0, 6.0), (0.5, 16.0, 12.0), wall_col, bevel=0)
    right = S.box("qh_wall_r", (11.8, 0.0, 6.0), (0.5, 16.0, 12.0), wall_col, bevel=0)
    front = S.box("qh_wall_f", (0.0, 8.2, 6.0), (24.0, 0.5, 12.0), wall_col, bevel=0)
    ceil = S.box("qh_ceil_o", (0.0, 0.0, 12.0), (24.0, 16.5, 0.5), ceil_col, bevel=0)
    S.cutaway([left], (-11.5, 0.0, 0.0), (1, 0, 0))
    S.cutaway([right], (11.5, 0.0, 0.0), (-1, 0, 0))
    S.cutaway([front], (0.0, 7.9, 0.0), (0, -1, 0))
    S.cutaway([ceil], (0.0, 0.0, 11.7), (0, 0, -1))

    # Warm amber bedside lamp light
    lamp_lt = bpy.data.lights.new("qh_lamp_pt", "POINT")
    lamp_lt.energy = 2600.0
    lamp_lt.color = (1.0, 0.78, 0.45)
    lamp_lt.shadow_soft_size = 1.4
    lob = bpy.data.objects.new("qh_lamp_pt", lamp_lt)
    bpy.context.scene.collection.objects.link(lob)
    lob.location = (4.6, -3.5, 4.6)

    # Soft cool blue moonlight from window
    win_lt = bpy.data.lights.new("qh_win_area", "AREA")
    win_lt.energy = 2000.0
    win_lt.color = (0.55, 0.76, 1.0)
    win_lt.size = 5.5
    wob = bpy.data.objects.new("qh_win_area", win_lt)
    bpy.context.scene.collection.objects.link(wob)
    wob.location = (-5.4, -6.2, 6.8)
    wob.rotation_euler = (math.radians(72), 0.0, math.radians(-18))

    # Bright even overhead + front fill so characters & hospital room read crisply (never dark/muddy)
    fill = bpy.data.lights.new("qh_face_fill", "AREA")
    fill.energy = 2400.0
    fill.color = (0.86, 0.90, 1.0)
    fill.size = 14.0
    fob = bpy.data.objects.new("qh_face_fill", fill)
    bpy.context.scene.collection.objects.link(fob)
    fob.location = (0.0, 7.5, 8.5)
    fob.rotation_euler = (math.radians(52), 0.0, 0.0)
