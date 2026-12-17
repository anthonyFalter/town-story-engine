"""Create the `noah_rune` avatar variant with Image-2-style engraved glowing Nordic forearm rune tattoos
directly on `body.png` + `body_emit.png` (zero floating 3D geometry)."""
import os
import shutil
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "avatars_classic", "noah")
DSTS = [
    os.path.join(ROOT, "assets", "avatars_classic", "noah_rune"),
    os.path.join(ROOT, "avatars_classic", "noah_rune"),
]

# Elder Futhark / Nordic rune stroke primitives in normalized local coords (u in [-1, 1], v in [-1, 1])
# Note: in Noah's R6 body.png UV atlas, each arm strip runs HORIZONTALLY:
#   left (smaller x) = wrist/hand, right (larger x) = elbow/sleeve.
#   vertical (y) = wrapping around the 4 faces of the forearm.
RUNES = [
    # Fehu
    [((-0.5, -0.8), (-0.5, 0.8)), ((-0.5, -0.4), (0.5, -0.9)), ((-0.5, 0.1), (0.5, -0.35))],
    # Ansuz
    [((-0.4, -0.85), (-0.4, 0.85)), ((-0.4, -0.7), (0.5, -0.15)), ((-0.4, -0.1), (0.5, 0.45))],
    # Raido
    [((-0.45, -0.85), (-0.45, 0.85)), ((-0.45, -0.8), (0.45, -0.25)), ((0.45, -0.25), (-0.45, 0.15)), ((-0.1, 0.0), (0.5, 0.85))],
    # Algiz
    [((0.0, -0.85), (0.0, 0.85)), ((0.0, -0.15), (-0.55, -0.8)), ((0.0, -0.15), (0.55, -0.8))],
    # Tiwaz
    [((0.0, -0.85), (0.0, 0.85)), ((0.0, -0.85), (-0.55, -0.25)), ((0.0, -0.85), (0.55, -0.25))],
    # Othala
    [((0.0, -0.85), (-0.5, -0.2)), ((-0.5, -0.2), (0.0, 0.35)), ((0.0, 0.35), (0.5, -0.2)), ((0.5, -0.2), (0.0, -0.85)),
     ((-0.25, 0.1), (0.5, 0.85)), ((0.25, 0.1), (-0.5, 0.85))],
    # Sowilo
    [((-0.45, -0.85), (0.45, -0.2)), ((0.45, -0.2), (-0.45, 0.25)), ((-0.45, 0.25), (0.45, 0.85))],
    # Dagaz
    [((-0.5, -0.8), (-0.5, 0.8)), ((0.5, -0.8), (0.5, 0.8)), ((-0.5, -0.8), (0.5, 0.8)), ((-0.5, 0.8), (0.5, -0.8))],
    # Berkano
    [((-0.45, -0.85), (-0.45, 0.85)), ((-0.45, -0.85), (0.45, -0.4)), ((0.45, -0.4), (-0.45, 0.0)),
     ((-0.45, 0.0), (0.45, 0.4)), ((0.45, 0.4), (-0.45, 0.85))],
    # Gebo
    [((-0.5, -0.8), (0.5, 0.8)), ((-0.5, 0.8), (0.5, -0.8))],
]


def draw_rune_rotated(draw, cx, cy, size, rune_idx, color, width, along_arm=True):
    """Draw a Nordic rune. When along_arm=True, rune top points toward elbow (+x in UV) so it reads upright down the arm."""
    strokes = RUNES[rune_idx % len(RUNES)]
    for (u0, v0), (u1, v1) in strokes:
        if along_arm:
            # Map rune vertical (v: -1 top -> +1 bottom) to (+x elbow -> -x wrist), horizontal (u) to y
            x0, y0 = cx - v0 * size * 0.5, cy + u0 * size * 0.5
            x1, y1 = cx - v1 * size * 0.5, cy + u1 * size * 0.5
        else:
            # Armband orientation: upright around circumference
            x0, y0 = cx - v0 * size * 0.5, cy + u0 * size * 0.5
            x1, y1 = cx - v1 * size * 0.5, cy + u1 * size * 0.5
        draw.line([(x0, y0), (x1, y1)], fill=color, width=width)


def build():
    for dst in DSTS:
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(SRC, dst)

    body_path = os.path.join(DSTS[0], "body.png")
    im = Image.open(body_path).convert("RGBA")
    W, H = im.size
    print(f"body.png size: {W}x{H}")

    # Create emission layer (pure black background) and rune overlay
    rune_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rune_layer)

    # Gold-amber glowing tattoo color (crisp, vivid against pitch-black forearm skin)
    GOLD = (255, 215, 70, 255)
    GOLD_BRIGHT = (255, 242, 160, 255)

    # In Noah's 1024x512 (or 2048x1024) R6 body.png atlas:
    # Arm 1 black forearm strip: x in [0.188*W, 0.285*W], y in [0.0, 0.625*H]
    # Arm 2 black forearm strip: x in [0.382*W, 0.478*W], y in [0.0, 0.625*H]
    # Each arm strip has 4 faces stacked vertically in y: [0..0.156, 0.156..0.312, 0.312..0.468, 0.468..0.625]
    arm_xs = [
        (int(0.188 * W), int(0.285 * W)),  # Right arm forearm (wrist at left, elbow at right)
        (int(0.382 * W), int(0.478 * W)),  # Left arm forearm
    ]
    face_y_bounds = [
        (int(0.005 * H), int(0.155 * H)),
        (int(0.160 * H), int(0.310 * H)),
        (int(0.315 * H), int(0.465 * H)),
        (int(0.470 * H), int(0.620 * H)),
    ]

    lw = max(2, int(W / 340))
    lw_thin = max(2, int(W / 460))

    for ax0, ax1 in arm_xs:
        aw = ax1 - ax0
        # 1) Horizontal armband wrapping 360° around upper forearm (near elbow = right side of black region)
        band_x0 = ax0 + int(aw * 0.72)
        band_x1 = ax0 + int(aw * 0.88)
        band_cx = (band_x0 + band_x1) // 2
        y_top = int(0.004 * H)
        y_bot = int(0.622 * H)
        d.line([(band_x0, y_top), (band_x0, y_bot)], fill=GOLD, width=lw)
        d.line([(band_x1, y_top), (band_x1, y_bot)], fill=GOLD, width=lw)

        # Tiny Nordic runes running all around the armband
        n_band = 24
        step_y = (y_bot - y_top) / n_band
        r_size_band = int(aw * 0.11)
        for i in range(n_band):
            ry = int(y_top + (i + 0.5) * step_y)
            draw_rune_rotated(d, band_cx, ry, r_size_band, i * 3 + 1, GOLD_BRIGHT, lw_thin)

        # 2) On each of the 4 forearm faces:
        #    - Iconic circle-and-crescent elbow sigil right above the armband (like Image 2!)
        #    - Crisp vertical column of Nordic runes running straight down the center of the forearm toward the hand!
        for fi, (fy0, fy1) in enumerate(face_y_bounds):
            cy = (fy0 + fy1) // 2
            fh = fy1 - fy0

            # Elbow sigil (above armband = slightly right of band_x1)
            sig_x = ax0 + int(aw * 0.94)
            sig_r = max(4, int(fh * 0.11))
            d.ellipse([sig_x - sig_r, cy - sig_r, sig_x + sig_r, cy + sig_r], outline=GOLD_BRIGHT, width=lw_thin)
            # Stem connecting elbow sigil into the armband
            d.line([(band_x1, cy), (sig_x - sig_r, cy)], fill=GOLD, width=lw_thin)

            # Vertical framing hairline running down the forearm beside the rune column (like Image 2!)
            d.line([(ax0 + int(aw * 0.06), cy - int(fh * 0.16)), (band_x0 - 2, cy - int(fh * 0.16))],
                   fill=(245, 175, 45, 190), width=max(1, lw_thin - 1))
            d.line([(ax0 + int(aw * 0.06), cy + int(fh * 0.16)), (band_x0 - 2, cy + int(fh * 0.16))],
                   fill=(245, 175, 45, 190), width=max(1, lw_thin - 1))

            # 5 crisp Nordic runes running lengthwise down the center of the forearm
            n_col = 5
            r_size_col = int(fh * 0.22)
            for ri in range(n_col):
                # Space from just below armband (0.64) down to wrist/hand (0.12)
                frac = 0.63 - ri * 0.125
                rx = ax0 + int(aw * frac)
                draw_rune_rotated(d, rx, cy, r_size_col, fi * 2 + ri, GOLD_BRIGHT, lw)

    # 3) Palm / hand cap square (bottom-right black square: x in [0.735*W, 0.880*W], y in [0.625*H, 0.775*H])
    hx0, hx1 = int(0.735 * W), int(0.880 * W)
    hy0, hy1 = int(0.625 * H), int(0.775 * H)
    # Two halves (left hand cap & right hand cap)
    for cx in (hx0 + (hx1 - hx0) // 4, hx0 + 3 * (hx1 - hx0) // 4):
        cy = (hy0 + hy1) // 2
        r_h = int((hy1 - hy0) * 0.34)
        d.line([(cx, cy - r_h), (cx, cy + r_h)], fill=GOLD, width=lw_thin)
        draw_rune_rotated(d, cx, cy, int(r_h * 1.15), 5, GOLD_BRIGHT, lw)

    # Soft golden bloom halo on the emission texture so the engraved runes genuinely glow on the skin
    glow = rune_layer.filter(ImageFilter.GaussianBlur(radius=max(2, W // 260)))

    # Composite onto body.png
    out_body = im.copy()
    out_body.alpha_composite(glow)
    out_body.alpha_composite(rune_layer)

    # Build pure-black-background body_emit.png (ONLY the engraved runes glow!)
    emit_im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    emit_im.alpha_composite(glow)
    emit_im.alpha_composite(rune_layer)
    emit_rgb = emit_im.convert("RGB")

    for dst in DSTS:
        out_body.save(os.path.join(dst, "body.png"))
        emit_rgb.save(os.path.join(dst, "body_emit.png"))
        print("Saved:", os.path.join(dst, "body.png"), "and body_emit.png")


if __name__ == "__main__":
    build()
