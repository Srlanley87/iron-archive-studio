#!/usr/bin/env python3
"""Generate an original circular vintage military-archive channel patch badge (RGBA PNG).
Matches AWM Sandbox's patch aesthetic (dark charcoal/crimson/parchment shield, stripes, stars,
bold stencil banner) while being 100% original and parameterized by channel name.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

FONTS_DIR = "/home/antigravity/doc-studio/assets/fonts"


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def make_channel_badge(
    out_path: str,
    line1: str = "IRON",
    line2: str = "ARCHIVE",
    size: int = 512,
):
    # Supersample 2x for razor-sharp anti-aliasing
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = S // 2
    R = int(S * 0.46)

    # Outer dark border + crimson ring + parchment pinstripe
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(18, 16, 15, 255))
    r1 = int(R * 0.94)
    d.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), fill=(142, 24, 34, 255))
    r2 = int(R * 0.89)
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(24, 21, 18, 255))

    # Inner clipped stripes (right half) & star field (left half) in upper dome
    inner_mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(inner_mask)
    r_in = int(R * 0.85)
    md.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=255)

    field = Image.new("RGBA", (S, S), (22, 20, 18, 255))
    fd = ImageDraw.Draw(field)

    # Upper-right muted crimson & parchment horizontal bars
    stripe_h = int(S * 0.042)
    for i in range(9):
        y0 = cy - r_in + i * stripe_h
        col = (152, 30, 38, 255) if i % 2 == 0 else (218, 206, 182, 255)
        fd.rectangle((cx - int(S * 0.04), y0, cx + r_in, y0 + stripe_h), fill=col)

    # Upper-left dark navy/charcoal canton with stars
    fd.rectangle((cx - r_in, cy - r_in, cx - int(S * 0.02), cy + int(S * 0.04)), fill=(22, 24, 28, 255))
    for row in range(4):
        for col_i in range(3):
            sx = cx - r_in + int(S * (0.11 + col_i * 0.115 + (0.055 if row % 2 else 0)))
            sy = cy - r_in + int(S * (0.11 + row * 0.088))
            draw_star(fd, sx, sy, S * 0.022, S * 0.0095, (226, 216, 194, 245))

    # Lower half solid dark charcoal
    fd.rectangle((cx - r_in, cy + int(S * 0.04), cx + r_in, cy + r_in), fill=(20, 18, 16, 255))

    # Stylized military radar/chevron crest centered above banner
    crest_cx, crest_cy = cx, cy - int(S * 0.10)
    # Dark backing shield
    shield_pts = [
        (crest_cx, crest_cy - int(S * 0.21)),
        (crest_cx + int(S * 0.17), crest_cy - int(S * 0.13)),
        (crest_cx + int(S * 0.15), crest_cy + int(S * 0.08)),
        (crest_cx, crest_cy + int(S * 0.17)),
        (crest_cx - int(S * 0.15), crest_cy + int(S * 0.08)),
        (crest_cx - int(S * 0.17), crest_cy - int(S * 0.13)),
    ]
    fd.polygon(shield_pts, fill=(24, 22, 20, 255), outline=(228, 218, 196, 255))
    # Inner triple military chevrons
    for k in range(3):
        dy = k * int(S * 0.052) - int(S * 0.06)
        w = int(S * 0.105)
        h = int(S * 0.032)
        thick = int(S * 0.024)
        chev = [
            (crest_cx - w, crest_cy + dy + h),
            (crest_cx, crest_cy + dy - h),
            (crest_cx + w, crest_cy + dy + h),
            (crest_cx + w, crest_cy + dy + h + thick),
            (crest_cx, crest_cy + dy - h + thick),
            (crest_cx - w, crest_cy + dy + h + thick),
        ]
        fd.polygon(chev, fill=(228, 218, 196, 255) if k != 1 else (178, 30, 42, 255))

    # Composite inner circle
    img.paste(field, (0, 0), inner_mask)

    # Re-draw crisp inner border ring
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), outline=(226, 215, 192, 235), width=max(4, S // 180))

    # Central horizontal banner ribbons for channel name
    b1_top = cy + int(S * 0.02)
    b1_bot = cy + int(S * 0.155)
    b2_top = b1_bot + int(S * 0.008)
    b2_bot = cy + int(S * 0.275)

    # Ribbon 1 (dark charcoal with cream border)
    d.rounded_rectangle(
        (cx - int(R * 0.88), b1_top, cx + int(R * 0.88), b1_bot),
        radius=int(S * 0.015),
        fill=(18, 16, 15, 255),
        outline=(226, 216, 192, 255),
        width=max(4, S // 180),
    )
    # Ribbon 2 (crimson with cream border)
    d.rounded_rectangle(
        (cx - int(R * 0.78), b2_top, cx + int(R * 0.78), b2_bot),
        radius=int(S * 0.015),
        fill=(148, 24, 34, 255),
        outline=(226, 216, 192, 255),
        width=max(4, S // 180),
    )

    f1 = ImageFont.truetype(os.path.join(FONTS_DIR, "Montserrat-ExtraBold.ttf"), int(S * 0.108))
    f2 = ImageFont.truetype(os.path.join(FONTS_DIR, "Montserrat-ExtraBold.ttf"), int(S * 0.082))

    # Center text in ribbons
    bb1 = d.textbbox((0, 0), line1, font=f1)
    w1, h1 = bb1[2] - bb1[0], bb1[3] - bb1[1]
    d.text((cx - w1 / 2 - bb1[0], (b1_top + b1_bot) / 2 - h1 / 2 - bb1[1]), line1, font=f1, fill=(242, 236, 222, 255))

    bb2 = d.textbbox((0, 0), line2, font=f2)
    w2, h2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
    d.text((cx - w2 / 2 - bb2[0], (b2_top + b2_bot) / 2 - h2 / 2 - bb2[1]), line2, font=f2, fill=(246, 240, 228, 255))

    # Bottom star accent
    draw_star(d, cx, cy + int(S * 0.345), S * 0.036, S * 0.015, (236, 226, 204, 255))

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out.save(out_path)
    return out_path


if __name__ == "__main__":
    p = make_channel_badge("/home/antigravity/doc-studio/assets/iron_archive_badge.png")
    print("Created badge:", p)
