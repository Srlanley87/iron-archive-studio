#!/usr/bin/env python3
"""Reusable Viral Documentary Thumbnail Typography Compositor (1280x720).
Replicates AWM Sandbox's proven 4-line stacked high-CTR browse/suggested layout:
  Lines 1-2: Cream White (#F5F2EA)
  Line 3:    Warm Sand-Gold (#E8C98A)
  Line 4:    Giant Bold White inside solid Crimson Red Box (#A81224)
"""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

FONTS_DIR = "/home/antigravity/doc-studio/assets/fonts"
CREAM = (245, 242, 234, 255)
SAND_GOLD = (232, 201, 138, 255)
CRIMSON_BOX = (168, 18, 36, 255)
WHITE = (255, 255, 255, 255)


def make_thumbnail(
    base_img_path: str,
    out_path: str,
    line1: str,
    line2: str,
    line3: str,
    line4_box: str,
    left_x: int = 38,
    top_y: int = 44,
    max_text_w: int = 515,
):
    im = Image.open(base_img_path).convert("RGBA").resize((1280, 720), Image.Resampling.LANCZOS)

    # Smooth 2D feathered left-edge scrim (zero horizontal seam above bottom-left visual anchor)
    grad = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    px = grad.load()
    for y in range(640):
        vy = 1.0 if y <= 410 else max(0.0, 1.0 - (y - 410) / 230.0)
        vy = vy * vy
        for x in range(560):
            vx = (1.0 - x / 560.0) ** 1.4
            a = int(155 * vx * vy)
            if a > 0:
                px[x, y] = (6, 6, 6, a)
    im = Image.alpha_composite(im, grad)

    d = ImageDraw.Draw(im)
    font_path = os.path.join(FONTS_DIR, "Montserrat-ExtraBold.ttf")

    def fit_font(txt: str, start_sz: int, target_w: int) -> ImageFont.FreeTypeFont:
        sz = start_sz
        while sz >= 42:
            f = ImageFont.truetype(font_path, sz)
            bb = d.textbbox((0, 0), txt, font=f)
            if (bb[2] - bb[0]) <= target_w:
                return f
            sz -= 2
        return ImageFont.truetype(font_path, 42)

    lines = [
        (line1.upper(), CREAM, 92),
        (line2.upper(), CREAM, 102),
        (line3.upper(), SAND_GOLD, 102),
    ]

    cur_y = top_y
    for txt, col, ideal_sz in lines:
        f = fit_font(txt, ideal_sz, max_text_w)
        bb = d.textbbox((0, 0), txt, font=f)
        h = bb[3] - bb[1]
        # Crisp dark shadow for pop
        d.text((left_x - bb[0] + 3, cur_y - bb[1] + 5), txt, font=f, fill=(0, 0, 0, 210))
        d.text((left_x - bb[0], cur_y - bb[1]), txt, font=f, fill=col)
        cur_y += h + 18

    # Line 4: Giant white impact word inside solid crimson red box
    txt4 = line4_box.upper()
    pad_x, pad_y = 22, 16
    f4 = fit_font(txt4, 118, max_text_w - pad_x * 2)
    bb4 = d.textbbox((0, 0), txt4, font=f4)
    w4, h4 = bb4[2] - bb4[0], bb4[3] - bb4[1]

    box_x0 = left_x
    box_y0 = cur_y + 4
    box_x1 = box_x0 + w4 + pad_x * 2
    box_y1 = box_y0 + h4 + pad_y * 2

    # Soft shadow under crimson box
    d.rectangle((box_x0 + 4, box_y0 + 6, box_x1 + 4, box_y1 + 6), fill=(0, 0, 0, 185))
    d.rectangle((box_x0, box_y0, box_x1, box_y1), fill=CRIMSON_BOX)
    d.text((box_x0 + pad_x - bb4[0], box_y0 + pad_y - bb4[1]), txt4, font=f4, fill=WHITE)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.convert("RGB").save(out_path, quality=95, optimize=True)
    print(f"Saved thumbnail -> {out_path} ({os.path.getsize(out_path)//1024} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--l1", required=True)
    ap.add_argument("--l2", required=True)
    ap.add_argument("--l3", required=True)
    ap.add_argument("--l4", required=True)
    args = ap.parse_args()
    make_thumbnail(args.base, args.out, args.l1, args.l2, args.l3, args.l4)


if __name__ == "__main__":
    main()
