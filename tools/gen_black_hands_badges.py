"""Generate clean, minimal, non-glowing, borderless floating life-clock text PNGs
(no cracked boxes, no neon bloom) in assets/generated/rank_badges/.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated", "rank_badges")
FONT_PATH = os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf")
os.makedirs(OUT, exist_ok=True)


def get_font(size):
    for p in (FONT_PATH, r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                try:
                    f.set_variation_by_axes([700, 100])
                except Exception:
                    pass
                return f
            except Exception:
                pass
    return ImageFont.load_default()


def draw_clean_label(filename, text, fg=(255, 255, 255, 255), size=(720, 260)):
    """Pure, crisp, flat floating text with a clean dark outline — ZERO box, ZERO cracks, ZERO glow."""
    W, H = size
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = get_font(156)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) // 2 - bb[0], (H - th) // 2 - bb[1] - 4), text, font=f,
           fill=fg, stroke_width=14, stroke_fill=(15, 18, 26, 255))
    path = os.path.join(OUT, filename)
    im.save(path)
    print("wrote", path)


draw_clean_label("clock_80_white.png", "80 YRS", fg=(248, 250, 252, 255))
draw_clean_label("clock_76_white.png", "76 YRS", fg=(248, 250, 252, 255))
draw_clean_label("clock_84_white.png", "84 YRS", fg=(248, 250, 252, 255))
draw_clean_label("clock_80_red.png", "80 YRS", fg=(239, 68, 68, 255))
draw_clean_label("clock_01_red.png", "00:01", fg=(248, 113, 113, 255))
draw_clean_label("clock_80_gold.png", "80 YRS", fg=(253, 224, 71, 255))
draw_clean_label("clock_00_red.png", "00:00", fg=(239, 68, 68, 255))
draw_clean_label("clock_02_up.png", "00:02", fg=(253, 224, 71, 255))
draw_clean_label("clock_03_up.png", "00:03", fg=(253, 224, 71, 255))
draw_clean_label("clock_04_up.png", "00:04", fg=(253, 224, 71, 255))
draw_clean_label("clock_05_up.png", "00:05", fg=(253, 224, 71, 255))
