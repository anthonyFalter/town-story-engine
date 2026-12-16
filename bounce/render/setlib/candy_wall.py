"""candy_wall: Maple Street after the candy shop vanishes — just an empty brick wall with glowing purple chalk
'23 HOURS LEFT' (saved set; metadata in candy_wall.json).
"""
import os
import sys

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _brick_mat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candy_street


def build(rng, lk):
    candy_street.build_maple_neighborhood(rng, lk, include_shop=False)

    # Empty stark brick wall exactly where the neon Candy Shop used to stand (x = -11.5..+11.5, y = -13..-11.5)
    B = Batch("empty_brick_wall")
    brick = _brick_mat("cw_brick", "#8a3b2e", "#5e251c")
    cap = mat("cw_cap", "#6b7280", 0.8)
    dark_back = mat("cw_alley", "#111827", 0.95)
    Y0, W, H = -11.5, 23.0, 12.5
    B.box((0, Y0 - 0.8, H / 2), (W, 1.6, H), brick)
    B.box((0, Y0 - 0.8, H + 0.25), (W + 0.5, 2.0, 0.5), cap)
    # Dark side return walls so there's no floating sliver from side angles
    B.box((-W / 2 + 0.5, Y0 - 6.0, H / 2), (1.0, 11.0, H), brick)
    B.box((W / 2 - 0.5, Y0 - 6.0, H / 2), (1.0, 11.0, H), brick)
    B.box((0, Y0 - 11.0, H / 2), (W, 1.0, H), dark_back)
    # Glowing purple chalk underline beneath the text (raised above head height z=5.2)
    chalk_glow = emit_mat("cw_chalk", "#d946ef", 4.5)
    B.box((0.0, Y0 + 0.08, 6.2), (14.2, 0.08, 0.18), chalk_glow)
    B.build()

    # Glowing purple chalk words right on the brick wall (above Leo's head so always legible!)
    K.text("23 HOURS LEFT", (0.0, Y0 + 0.14, 7.8), 1.95, "#e879f9", emit=4.8)
    # Eerie purple glow casting onto the brick wall and Leo's face
    S.point((0.0, -7.5, 6.5), "#c026d3", 1200.0, 1.8)
    S.point((0.0, 1.0, 7.0), "#c4b5fd", 700.0, 2.0)
