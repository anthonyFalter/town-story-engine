"""Generate expressive, non-dead anime-Roblox face PNGs in assets/generated/faces/
and a labeled preview sheet at out/face_sheet_preview.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES_DIR = os.path.join(ROOT, "assets", "generated", "faces")
OUT_DIR = os.path.join(ROOT, "out")
os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# 4x supersampling: draw at 1024x1024, downsample to 256x256 (matching existing faces)
S = 1024
OUT_S = 256
INK = (20, 20, 26, 255)
WHITE = (255, 255, 255, 255)
TEAR = (90, 185, 255, 235)
TEAR_HI = (205, 240, 255, 255)
BLUSH = (255, 130, 145, 110)
MOUTH_RED = (135, 32, 42, 255)
VIOLET = (175, 75, 255, 255)
VIOLET_CORE = (242, 215, 255, 255)


def new_canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def thick_line(draw, p0, p1, width, fill=INK):
    draw.line([p0, p1], fill=fill, width=width)
    r = width // 2
    for x, y in (p0, p1):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def arc_points(cx, cy, rx, ry, a0_deg, a1_deg, steps=28):
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def thick_curve(draw, pts, width, fill=INK):
    if len(pts) < 2:
        return
    draw.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def draw_oval_eye(draw, cx, cy, rx=42, ry=64, highlight=True, half_lid=0.0):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=INK)
    if highlight:
        hx, hy = cx - rx * 0.28, cy - ry * 0.30
        hr = max(10, int(rx * 0.30))
        draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=WHITE)
    if half_lid > 0:
        lid_y = cy - ry + int(2 * ry * half_lid)
        draw.rectangle([cx - rx - 8, cy - ry - 8, cx + rx + 8, lid_y], fill=(0, 0, 0, 0))
        thick_line(draw, (cx - rx - 10, lid_y), (cx + rx + 10, lid_y), 18, INK)


def draw_tear_drop(draw, cx, cy, rx=22, ry=34):
    pts = [(cx, cy - ry), (cx + rx, cy + ry * 0.25), (cx, cy + ry), (cx - rx, cy + ry * 0.25)]
    draw.polygon(pts, fill=TEAR)
    draw.ellipse([cx - rx, cy - ry * 0.15, cx + rx, cy + ry], fill=TEAR)
    draw.ellipse([cx - rx * 0.42, cy + ry * 0.05, cx - rx * 0.05, cy + ry * 0.50], fill=TEAR_HI)


def make_idle_calm():
    """Clean, alive, natural Roblox-anime idle face (NO giant wide-eyed circles)."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    draw_oval_eye(d, 365, 470, rx=38, ry=62, highlight=True)
    draw_oval_eye(d, 659, 470, rx=38, ry=62, highlight=True)
    # Soft relaxed brows
    thick_curve(d, arc_points(365, 385, 68, 22, 200, 340), 18)
    thick_curve(d, arc_points(659, 385, 68, 22, 200, 340), 18)
    # Subtle calm slight smile/neutral mouth
    thick_curve(d, arc_points(512, 625, 65, 22, 20, 160), 20)
    return im


def make_sad_soft():
    """Truly sad face: upward-tilted inner brows (/ \\), downcast oval eyes, soft frown."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    draw_oval_eye(d, 365, 495, rx=38, ry=56, highlight=True, half_lid=0.18)
    draw_oval_eye(d, 659, 495, rx=38, ry=56, highlight=True, half_lid=0.18)
    # Sad brows: inner corners UP (/ \)
    thick_line(d, (275, 410), (430, 355), 24)
    thick_line(d, (749, 410), (594, 355), 24)
    # Soft downward frown
    thick_curve(d, arc_points(512, 695, 72, 34, 205, 335), 22)
    return im


def make_teary_eyes():
    """Holding back tears: glossy watery eyes, bright tear glint, trembling frown, sad brows."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        draw_oval_eye(d, cx, 490, rx=44, ry=62, highlight=True)
        # Watery lower tear pool
        d.ellipse([cx - 46, 520, cx + 46, 560], fill=TEAR)
        d.ellipse([cx - 24, 526, cx + 10, 546], fill=TEAR_HI)
    # Sad upturned inner brows
    thick_line(d, (268, 400), (432, 338), 26)
    thick_line(d, (756, 400), (592, 338), 26)
    # Small trembling frown
    thick_curve(d, arc_points(512, 695, 64, 30, 205, 335), 22)
    return im


def make_cry_real():
    """Actively crying: squinted/glossy eyes, real falling teardrops, sad brows, open sobbing frown."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        draw_oval_eye(d, cx, 485, rx=44, ry=56, highlight=True)
        d.ellipse([cx - 48, 515, cx + 48, 558], fill=TEAR)
        draw_tear_drop(d, cx - 10, 615, rx=22, ry=38)
        draw_tear_drop(d, cx + 22, 695, rx=16, ry=26)
    thick_line(d, (265, 392), (435, 326), 26)
    thick_line(d, (759, 392), (589, 326), 26)
    # Open crying frown
    d.pieslice([432, 645, 592, 765], 195, 345, fill=MOUTH_RED, outline=INK, width=18)
    return im


def make_sob_real():
    """Devastated sobbing: squeezed-shut > < curved eyes, heavy tear streams, wide sobbing mouth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    # Squeezed crying eyes
    thick_line(d, (295, 455), (425, 495), 28)
    thick_line(d, (295, 535), (425, 495), 28)
    thick_line(d, (729, 455), (599, 495), 28)
    thick_line(d, (729, 535), (599, 495), 28)
    # Tear streams + drops
    for cx in (350, 674):
        d.rounded_rectangle([cx - 24, 520, cx + 24, 710], radius=24, fill=TEAR)
        d.rounded_rectangle([cx - 10, 535, cx + 4, 670], radius=8, fill=TEAR_HI)
    thick_line(d, (265, 385), (430, 325), 26)
    thick_line(d, (759, 385), (594, 325), 26)
    # Wide open devastated mouth
    d.rounded_rectangle([422, 640, 602, 755], radius=48, fill=MOUTH_RED, outline=INK, width=20)
    return im


def make_worried_real():
    """Genuinely worried/uneasy: upturned inner brows, slightly wider oval eyes looking aside, wavy mouth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    draw_oval_eye(d, 372, 480, rx=40, ry=60, highlight=True)
    draw_oval_eye(d, 666, 480, rx=40, ry=60, highlight=True)
    thick_line(d, (272, 405), (432, 350), 24)
    thick_line(d, (752, 405), (592, 350), 24)
    # Wavy uneasy mouth
    pts = [(435, 665), (472, 648), (512, 668), (552, 648), (589, 665)]
    thick_curve(d, pts, 22)
    return im


def make_scared_real():
    """Genuinely terrified: anime white sclera, tiny panicked pupils, HIGH upturned brows (/ \\), sweat drop, open gasping mouth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        d.ellipse([cx - 96, 405, cx + 96, 585], fill=WHITE, outline=INK, width=22)
        d.ellipse([cx - 20, 478, cx + 20, 518], fill=INK)
        d.ellipse([cx - 10, 485, cx - 2, 493], fill=WHITE)
    # High panicked upturned inner brows
    thick_line(d, (255, 372), (432, 308), 26)
    thick_line(d, (769, 372), (592, 308), 26)
    # Sweat drop
    draw_tear_drop(d, 830, 340, rx=28, ry=46)
    # Open trembling scared mouth
    d.rounded_rectangle([430, 645, 594, 752], radius=42, fill=MOUTH_RED, outline=INK, width=20)
    d.rectangle([456, 655, 568, 678], fill=WHITE)
    return im


def make_scream_real():
    """Full terror scream: wide trembling eyes, huge open screaming mouth with teeth, upturned panic brows."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        d.ellipse([cx - 102, 385, cx + 102, 575], fill=WHITE, outline=INK, width=24)
        d.ellipse([cx - 16, 466, cx + 16, 498], fill=INK)
    thick_line(d, (250, 352), (430, 290), 28)
    thick_line(d, (774, 352), (594, 290), 28)
    # Huge scream mouth
    d.rounded_rectangle([388, 615, 636, 815], radius=64, fill=MOUTH_RED, outline=INK, width=24)
    d.rounded_rectangle([418, 626, 606, 668], radius=14, fill=WHITE)
    d.rounded_rectangle([428, 768, 596, 804], radius=14, fill=WHITE)
    return im


def make_shock_real():
    """Sudden gasp/shock: wide anime eyes, raised curved brows, open O mouth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        d.ellipse([cx - 86, 405, cx + 86, 575], fill=WHITE, outline=INK, width=22)
        d.ellipse([cx - 24, 468, cx + 24, 516], fill=INK)
        d.ellipse([cx - 14, 476, cx - 2, 488], fill=WHITE)
    thick_curve(d, arc_points(365, 350, 78, 34, 200, 340), 24)
    thick_curve(d, arc_points(659, 350, 78, 34, 200, 340), 24)
    d.ellipse([454, 638, 570, 760], fill=MOUTH_RED, outline=INK, width=22)
    return im


def make_smug_anime():
    """Cocky bully smug: half-lidded eyes, one raised brow, asymmetrical smirk."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    draw_oval_eye(d, 365, 485, rx=42, ry=58, highlight=True, half_lid=0.42)
    draw_oval_eye(d, 659, 485, rx=42, ry=58, highlight=True, half_lid=0.42)
    thick_line(d, (280, 412), (435, 428), 24)
    thick_curve(d, arc_points(659, 408, 72, 28, 200, 340), 24)
    # Cocky asymmetrical smirk
    pts = [(430, 668), (500, 678), (570, 656), (620, 622)]
    thick_curve(d, pts, 24)
    return im


def make_evil_anime():
    """Mean bully grin: sharp downward brows (\\ /), narrowed eyes, wide toothy evil grin."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    draw_oval_eye(d, 365, 485, rx=42, ry=56, highlight=True, half_lid=0.38)
    draw_oval_eye(d, 659, 485, rx=42, ry=56, highlight=True, half_lid=0.38)
    thick_line(d, (275, 370), (442, 430), 28)
    thick_line(d, (749, 370), (582, 430), 28)
    # Wide toothy grin
    d.pieslice([392, 575, 632, 745], 12, 168, fill=WHITE, outline=INK, width=22)
    thick_line(d, (405, 662), (619, 662), 18)
    return im


def make_pain_real():
    """Physical impact/wince: tightly squeezed > < eyes, furrowed brows, clenched gritting teeth."""
    im = new_canvas()
    d = ImageDraw.Draw(im)
    thick_line(d, (280, 435), (435, 495), 30)
    thick_line(d, (280, 555), (435, 495), 30)
    thick_line(d, (744, 435), (589, 495), 30)
    thick_line(d, (744, 555), (589, 495), 30)
    thick_line(d, (275, 385), (430, 345), 26)
    thick_line(d, (749, 385), (594, 345), 26)
    # Gritting teeth rectangle
    d.rounded_rectangle([404, 638, 620, 728], radius=26, fill=WHITE, outline=INK, width=22)
    thick_line(d, (414, 683), (610, 683), 14)
    for vx in (465, 512, 559):
        thick_line(d, (vx, 646), (vx, 720), 12)
    return im


def make_violet_glow():
    """Awakened cliffhanger eyes: intense glowing neon violet anime eyes + dark fierce brows."""
    im = new_canvas()
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx in (365, 659):
        gd.ellipse([cx - 115, 410, cx + 115, 565], fill=(165, 55, 255, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=42))
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    for cx in (365, 659):
        d.ellipse([cx - 72, 436, cx + 72, 540], fill=VIOLET, outline=INK, width=18)
        d.ellipse([cx - 40, 456, cx + 40, 520], fill=VIOLET_CORE)
        d.ellipse([cx - 12, 476, cx + 12, 500], fill=WHITE)
    # Fierce determined brows
    thick_line(d, (265, 388), (442, 428), 26)
    thick_line(d, (759, 388), (582, 428), 26)
    # Calm cold line mouth
    thick_line(d, (458, 668), (566, 668), 20)
    return im


BUILDERS = {
    "idle_calm": make_idle_calm,
    "sad_soft": make_sad_soft,
    "teary_eyes": make_teary_eyes,
    "cry_real": make_cry_real,
    "sob_real": make_sob_real,
    "worried_real": make_worried_real,
    "scared_real": make_scared_real,
    "scream_real": make_scream_real,
    "shock_real": make_shock_real,
    "smug_anime": make_smug_anime,
    "evil_anime": make_evil_anime,
    "pain_real": make_pain_real,
    "violet_glow": make_violet_glow,
}

# Generate all PNGs
thumbs = []
for name, fn in BUILDERS.items():
    hi = fn()
    lo = hi.resize((OUT_S, OUT_S), Image.Resampling.LANCZOS)
    path = os.path.join(FACES_DIR, f"{name}.png")
    lo.save(path)
    thumbs.append((name, lo))
    print(f"wrote {path}")

# Build labeled contact sheet on skin-tone cards so emotions read clearly
cols = 5
rows = math.ceil(len(thumbs) / cols)
cell = 220
pad = 16
sheet = Image.new("RGB", (cols * cell + pad, rows * (cell + 34) + pad), (32, 34, 42))
sd = ImageDraw.Draw(sheet)
for idx, (name, im) in enumerate(thumbs):
    r, c = divmod(idx, cols)
    x0 = pad + c * cell
    y0 = pad + r * (cell + 34)
    # Fair Roblox skin swatch behind face
    sd.rounded_rectangle([x0, y0, x0 + cell - pad, y0 + cell - pad], radius=22, fill=(242, 206, 174))
    resized = im.resize((cell - pad - 12, cell - pad - 12), Image.Resampling.LANCZOS)
    sheet.paste(resized, (x0 + 6, y0 + 6), resized)
    sd.text((x0 + 10, y0 + cell - pad + 6), name, fill=(235, 240, 250))

sheet_path = os.path.join(OUT_DIR, "face_sheet_preview.png")
sheet.save(sheet_path)
print(f"wrote {sheet_path}")
