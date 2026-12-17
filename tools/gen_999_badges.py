"""Generate crisp glowing floating badge PNGs in assets/generated/rank_badges/
for In This Town: My Number Was 999.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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


def draw_badge(filename, text, subtext=None, size=(900, 340),
               bg=(16, 18, 28, 225), border=(255, 255, 255, 255),
               fg=(255, 255, 255, 255), sub_fg=None, glow_col=None, cracks=False):
    W, H = size
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pad = 28

    if glow_col:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        gd.rounded_rectangle([pad, pad, W - pad, H - pad], radius=44, fill=glow_col)
        gl = gl.filter(ImageFilter.GaussianBlur(radius=22))
        im.alpha_composite(gl)

    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, W - pad, H - pad], radius=40, fill=bg, outline=border, width=10)

    if cracks:
        # Jagged obsidian/crimson cracks across corners
        for pts in [
            [(pad + 22, pad + 12), (pad + 110, pad + 78), (pad + 76, pad + 130), (pad + 160, pad + 185)],
            [(W - pad - 24, H - pad - 18), (W - pad - 120, H - pad - 80), (W - pad - 92, H - pad - 140)],
        ]:
            d.line(pts, fill=(255, 70, 70, 210), width=6)

    if subtext:
        f_main = get_font(128)
        f_sub = get_font(62)
        bb1 = d.textbbox((0, 0), text, font=f_main)
        w1, h1 = bb1[2] - bb1[0], bb1[3] - bb1[1]
        bb2 = d.textbbox((0, 0), subtext, font=f_sub)
        w2, h2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
        total_h = h1 + h2 + 24
        y1 = (H - total_h) // 2 - bb1[1] - 6
        y2 = y1 + h1 + 24 + bb1[1] - bb2[1]
        d.text(((W - w1) // 2 - bb1[0], y1), text, font=f_main, fill=fg, stroke_width=8, stroke_fill=(10, 8, 14, 255))
        d.text(((W - w2) // 2 - bb2[0], y2), subtext, font=f_sub, fill=sub_fg or fg, stroke_width=5, stroke_fill=(10, 8, 14, 255))
    else:
        f_main = get_font(172 if len(text) <= 4 else 112)
        bb = d.textbbox((0, 0), text, font=f_main)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((W - tw) // 2 - bb[0], (H - th) // 2 - bb[1] - 4), text, font=f_main,
               fill=fg, stroke_width=10, stroke_fill=(10, 8, 14, 255))

    path = os.path.join(OUT, filename)
    im.save(path)
    print("wrote", path)


# 1. Soft white "0" for normal classmates
draw_badge("num_zero.png", "0", size=(420, 300),
           bg=(24, 30, 44, 210), border=(226, 232, 240, 240),
           fg=(248, 250, 252, 255), glow_col=(200, 225, 255, 95))

# 2. Cracked blood-red "999" for Noah
draw_badge("num_999.png", "999", size=(760, 340),
           bg=(26, 6, 10, 242), border=(239, 68, 68, 255),
           fg=(255, 62, 62, 255), glow_col=(239, 45, 45, 170), cracks=True)

# 3. Blinding radiant gold "1,000"
draw_badge("num_1000_gold.png", "1,000", size=(860, 340),
           bg=(36, 22, 4, 242), border=(253, 224, 71, 255),
           fg=(254, 240, 138, 255), glow_col=(250, 204, 21, 195))

# 4. Revealed gold "1,000 / PAIN ABSORBED"
draw_badge("tag_pain_absorbed.png", "1,000", subtext="PAIN ABSORBED", size=(960, 380),
           bg=(36, 22, 4, 245), border=(253, 224, 71, 255),
           fg=(254, 249, 195, 255), sub_fg=(250, 204, 21, 255), glow_col=(250, 204, 21, 205))

# 5. Cliffhanger holographic crimson-violet sky UI
draw_badge("ui_limit_reached.png", "LIMIT REACHED", subtext="1,000 / 1,000 CURSES", size=(1080, 400),
           bg=(28, 6, 40, 235), border=(192, 132, 252, 255),
           fg=(255, 82, 110, 255), sub_fg=(233, 213, 255, 255), glow_col=(168, 85, 247, 195), cracks=True)
