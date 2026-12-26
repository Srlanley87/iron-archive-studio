#!/usr/bin/env python3
"""DocStudio Overlay Engine v2 — Pixel-exact 1920x1080 RGBA motion graphics replicating
100% of AWM Sandbox's documentary visual archetypes + smart frame caching for 12-20 min films.

Supported overlay types:
  - punch_title       : Bold uppercase callout + optional crimson rule + subtitle
  - lower_third       : Typewriter person/entity title + thin crimson bar + role subtitle
  - quote_card        : Dark scrim + crimson “ mark + Playfair Display typewriter quote + gold citation
  - stat_counter      : Dark scrim + animated giant count-up stat + crimson pill label
  - bar_chart         : Dark scrim + animated comparison horizontal bars (grey vs crimson)
  - chapter_card      : Thin cream rules + CHAPTER XX + Playfair Bold title + Permanent Marker crimson brush + date
  - logo_bumper       : 3.8s channel intro card (diagonal stripes + badge + PRESENTS)
  - road_to_1k        : Early-video animated subscriber progress bar (ROAD TO 1,000)
  - rubber_stamp      : Tilted crimson archival rubber stamp slam (e.g., "DECLARED A SUCCESS")
  - sub_cta_card      : Diagonal crimson-stripe bg + drifting stars + badge + cursor clicking SUBSCRIBE + bell + LIKE
  - comment_cta_card  : Dark scrim + crimson-glow debate prompt + dark YouTube comment box live-typing + crimson pill
  - like_cta_banner   : Sleek soft value-earned Like prompt banner (3/4 mark)
  - end_screen        : Branded diagonal-stripe two-slot YouTube end screen (WATCH NEXT / MORE FROM ...)
  - provenance_tag    : Persistent bottom-left crimson-underlined archival stamp
  - caption_pill      : Bottom-center archival caption with crimson underline
"""
import math
import os
from typing import Dict, Any, List, Tuple
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FONTS_DIR = "/home/antigravity/doc-studio/assets/fonts"

CREAM = (242, 237, 224)
WHITE = (248, 245, 238)
CRIMSON = (178, 28, 42)
CRIMSON_DARK = (128, 18, 28)
GOLD = (198, 168, 96)
MUTED_GREY = (158, 158, 158)
DARK_CARD = (26, 27, 30)
BRASS_PILL = (112, 92, 54)

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    key = (filename, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(os.path.join(FONTS_DIR, filename), size)
    return _FONT_CACHE[key]


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def fade_envelope(lt: float, dur: float, fade_in: float = 0.25, fade_out: float = 0.25) -> float:
    if lt < 0 or lt > dur:
        return 0.0
    a_in = clamp(lt / fade_in) if fade_in > 0 else 1.0
    a_out = clamp((dur - lt) / fade_out) if fade_out > 0 else 1.0
    return ease_out_cubic(min(a_in, a_out))


def measure_tracked(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: float = 0.0) -> Tuple[float, float]:
    if not text:
        return 0.0, 0.0
    total_w = 0.0
    max_h = 0.0
    for i, ch in enumerate(text):
        bb = draw.textbbox((0, 0), ch, font=font)
        cw = draw.textlength(ch, font=font)
        total_w += cw + (tracking if i < len(text) - 1 else 0.0)
        max_h = max(max_h, bb[3] - bb[1])
    return total_w, max_h


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    pos: Tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    tracking: float = 0.0,
    anchor: str = "lt",
    shadow: bool = True,
    shadow_offset: Tuple[int, int] = (0, 4),
    shadow_alpha: int = 185,
):
    if not text:
        return
    tw, th = measure_tracked(draw, text, font, tracking)
    x, y = pos
    if anchor[0] == "m":
        x -= tw / 2.0
    elif anchor[0] == "r":
        x -= tw
    if len(anchor) > 1 and anchor[1] == "m":
        y -= th / 2.0
    elif len(anchor) > 1 and anchor[1] == "b":
        y -= th

    if shadow and fill[3] > 5:
        sa = int(shadow_alpha * (fill[3] / 255.0))
        cx = x
        for ch in text:
            draw.text((cx + shadow_offset[0], y + shadow_offset[1]), ch, font=font, fill=(0, 0, 0, sa))
            cx += draw.textlength(ch, font=font) + tracking

    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=font, fill=fill)
        cx += draw.textlength(ch, font=font) + tracking


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: float) -> List[str]:
    words = text.split()
    lines, cur = [], []
    for w in words:
        trial = " ".join(cur + [w])
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill)


_STRIPE_BG_CACHE = None


def get_stripe_backdrop() -> Image.Image:
    global _STRIPE_BG_CACHE
    if _STRIPE_BG_CACHE is not None:
        return _STRIPE_BG_CACHE

    gw, gh = 240, 135
    grad = Image.new("RGBA", (gw, gh))
    px = grad.load()
    for y in range(gh):
        dy = (y - gh * 0.5) / (gh * 0.55)
        for x in range(gw):
            dx = (x - gw * 0.5) / (gw * 0.58)
            dist = math.sqrt(dx * dx + dy * dy)
            k = clamp(1.0 - dist * 0.85)
            px[x, y] = (int(10 + 38 * k), int(8 + 26 * k), int(6 + 14 * k), 255)
    bg = grad.resize((W, H), Image.Resampling.BILINEAR)

    stripes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for offset in range(-H, W + H, 175):
        pts = [
            (offset, H),
            (offset + 34, H),
            (offset + 34 + int(H * 0.62), 0),
            (offset + int(H * 0.62), 0),
        ]
        sd.polygon(pts, fill=(92, 14, 22, 118))
    bg = Image.alpha_composite(bg, stripes)
    _STRIPE_BG_CACHE = bg
    return bg


_STARS = [
    ((i * 197 + 83) % W, (i * 131 + 47) % H, 8 + (i % 4) * 4, 15 + (i % 5) * 8, 0.35 + (i % 5) * 0.14)
    for i in range(44)
]


def composite_drifting_stars(img: Image.Image, t: float, alpha_scale: float = 1.0):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for sx, sy, rad, speed, base_a in _STARS:
        yy = (sy - t * speed) % (H + 40) - 20
        xx = (sx + math.sin(t * 0.7 + sx * 0.01) * 8) % W
        a = int(215 * base_a * alpha_scale)
        draw_star(d, xx, yy, rad, rad * 0.44, (218, 212, 198, a))
    return Image.alpha_composite(img, layer)


def draw_mouse_cursor(draw: ImageDraw.ImageDraw, x: float, y: float, scale: float = 1.0, alpha: int = 255):
    pts = [(0, 0), (0, 48), (13, 36), (23, 56), (31, 52), (21, 32), (37, 32)]
    spts = [(x + px * scale, y + py * scale) for px, py in pts]
    draw.polygon(spts, fill=(248, 248, 248, alpha), outline=(18, 18, 18, alpha))


class OverlayRenderer:
    def __init__(self, badge_path: str, channel_name: str = "IRON ARCHIVE"):
        self.channel_name = channel_name
        raw_badge = Image.open(badge_path).convert("RGBA")
        self.watermark = raw_badge.resize((124, 124), Image.Resampling.LANCZOS)
        r, g, b, a = self.watermark.split()
        a = a.point(lambda p: int(p * 0.42))
        self.watermark = Image.merge("RGBA", (r, g, b, a))

        self.badge_cta = raw_badge.resize((275, 275), Image.Resampling.LANCZOS)
        self.badge_bumper = raw_badge.resize((290, 290), Image.Resampling.LANCZOS)
        self.badge_end = raw_badge.resize((172, 172), Image.Resampling.LANCZOS)
        self.badge_avatar = raw_badge.resize((88, 88), Image.Resampling.LANCZOS)

        # Pre-baked watermark-only frame bytes for instant zero-cost empty frames
        wm_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wm_canvas.alpha_composite(self.watermark, (W - 160, 32))
        self.watermark_only_bytes = wm_canvas.tobytes()

        # Frame-state cache for static hold windows (massive 5x speedup on 12-20 min films!)
        self._last_key = None
        self._last_bytes = None

    def _overlay_state_key(self, idx: int, ov: Dict[str, Any], lt: float, dur: float, t: float) -> Tuple:
        """Return a hashable state key; identical keys produce byte-identical frames."""
        otype = ov["type"]
        # Continuously animated drifting/cursor/typing cards always depend on exact frame time
        if otype in ("sub_cta_card", "end_screen", "logo_bumper", "comment_cta_card"):
            return (idx, round(t, 4))
        # Fades at start/end animate; static middle hold is byte-identical!
        if otype == "provenance_tag":
            if lt > 0.22 and (dur - lt) > 0.22:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "caption_pill":
            if lt > 0.24 and (dur - lt) > 0.24:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype in ("punch_title", "like_cta_banner"):
            if lt > 0.38 and (dur - lt) > 0.26:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "lower_third":
            if lt > 0.60 and (dur - lt) > 0.28:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "rubber_stamp":
            if lt > 0.32 and (dur - lt) > 0.26:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "stat_counter":
            cd = ov.get("count_dur", 0.55)
            if lt > max(0.30, cd + 0.05) and (dur - lt) > 0.28:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "chapter_card":
            if lt > 0.65 and (dur - lt) > 0.34:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "bar_chart":
            if lt > 1.20 and (dur - lt) > 0.32:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "road_to_1k":
            if lt > 1.35 and (dur - lt) > 0.30:
                return (idx, "hold")
            return (idx, round(lt, 3))
        if otype == "quote_card":
            td = min(dur * 0.58, max(1.4, len(ov["quote"]) * 0.028))
            if lt > td + 0.50 and (dur - lt) > 0.32:
                return (idx, "hold")
            return (idx, round(lt, 3))
        return (idx, round(lt, 3))

    def render_frame_bytes(self, t: float, overlays: List[Dict[str, Any]], show_watermark: bool = True) -> bytes:
        active = []
        keys = []
        for idx, ov in enumerate(overlays):
            t0, t1 = ov["start"], ov["end"]
            if t0 <= t <= t1:
                lt = t - t0
                dur = max(0.05, t1 - t0)
                active.append((ov, lt, dur))
                keys.append(self._overlay_state_key(idx, ov, lt, dur, t))

        if not active and show_watermark:
            return self.watermark_only_bytes

        state_key = (tuple(keys), show_watermark)
        if state_key == self._last_key and self._last_bytes is not None:
            return self._last_bytes

        img = self._compose_active(t, active, show_watermark)
        raw = img.tobytes()
        self._last_key = state_key
        self._last_bytes = raw
        return raw

    def _compose_active(self, t: float, active: List[Tuple[Dict[str, Any], float, float]], show_watermark: bool) -> Image.Image:
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hide_wm = False

        for ov, lt, dur in active:
            otype = ov["type"]
            if otype in ("sub_cta_card", "end_screen", "logo_bumper"):
                hide_wm = True

            if otype == "punch_title":
                canvas = self._draw_punch_title(canvas, ov, lt, dur)
            elif otype == "lower_third":
                canvas = self._draw_lower_third(canvas, ov, lt, dur)
            elif otype == "quote_card":
                canvas = self._draw_quote_card(canvas, ov, lt, dur)
            elif otype == "stat_counter":
                canvas = self._draw_stat_counter(canvas, ov, lt, dur)
            elif otype == "bar_chart":
                canvas = self._draw_bar_chart(canvas, ov, lt, dur)
            elif otype == "chapter_card":
                canvas = self._draw_chapter_card(canvas, ov, lt, dur)
            elif otype == "logo_bumper":
                canvas = self._draw_logo_bumper(canvas, ov, lt, dur, t)
            elif otype == "road_to_1k":
                canvas = self._draw_road_to_1k(canvas, ov, lt, dur)
            elif otype == "rubber_stamp":
                canvas = self._draw_rubber_stamp(canvas, ov, lt, dur)
            elif otype == "like_cta_banner":
                canvas = self._draw_like_cta_banner(canvas, ov, lt, dur)
            elif otype == "sub_cta_card":
                canvas = self._draw_sub_cta_card(canvas, ov, lt, dur, t)
            elif otype == "comment_cta_card":
                canvas = self._draw_comment_cta_card(canvas, ov, lt, dur)
            elif otype == "end_screen":
                canvas = self._draw_end_screen(canvas, ov, lt, dur, t)
            elif otype == "provenance_tag":
                canvas = self._draw_provenance_tag(canvas, ov, lt, dur)
            elif otype == "caption_pill":
                canvas = self._draw_caption_pill(canvas, ov, lt, dur)

        if show_watermark and not hide_wm:
            canvas.alpha_composite(self.watermark, (W - 160, 32))
        return canvas

    def _draw_provenance_tag(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.20, 0.20)
        a = int(235 * env)
        if a <= 2:
            return canvas
        d = ImageDraw.Draw(canvas)
        text = ov["text"].upper()
        font = get_font("IBMPlexMono-Medium.ttf", 22)
        tw, th = measure_tracked(d, text, font, tracking=2.2)
        x, y = 52, H - 62
        d.rectangle((x - 10, y - 6, x + tw + 12, y + th + 12), fill=(10, 8, 7, int(140 * env)))
        d.rectangle((x - 10, y + th + 9, x + tw + 12, y + th + 13), fill=(*CRIMSON, a))
        draw_tracked_text(d, (x, y), text, font, (*GOLD, a), tracking=2.2, shadow=True, shadow_offset=(0, 2))
        return canvas

    def _draw_caption_pill(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.22, 0.22)
        a = int(245 * env)
        if a <= 2:
            return canvas
        d = ImageDraw.Draw(canvas)
        text = ov["text"].upper()
        font = get_font("Montserrat-Bold.ttf", 24)
        tw, th = measure_tracked(d, text, font, tracking=3.0)
        cx, cy = W // 2, H - 78
        pad_x, pad_y = 22, 10
        d.rectangle((cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y),
                    fill=(12, 10, 9, int(195 * env)))
        d.rectangle((cx - tw / 2 - pad_x, cy + th / 2 + pad_y - 3, cx + tw / 2 + pad_x, cy + th / 2 + pad_y + 1),
                    fill=(*CRIMSON, a))
        draw_tracked_text(d, (cx, cy), text, font, (*CREAM, a), tracking=3.0, anchor="mm", shadow=False)
        return canvas

    def _draw_punch_title(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.22, 0.22)
        a = int(255 * env)
        if a <= 2:
            return canvas
        title = ov["title"].upper()
        subtitle = ov.get("subtitle", "").upper()
        y_pos = int(ov.get("y_ratio", 0.72) * H)
        rise = int((1.0 - ease_out_cubic(lt / 0.30)) * 22)

        if ov.get("scrim", True):
            scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(scrim)
            sd.rectangle((0, y_pos - 110, W, y_pos + 165), fill=(8, 6, 5, int(150 * env)))
            canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)

        f_main = get_font("Montserrat-ExtraBold.ttf", int(ov.get("size", 66)))
        lines = title.split("\n")
        cur_y = y_pos + rise
        for ln in lines:
            draw_tracked_text(d, (W // 2, cur_y), ln, f_main, (*WHITE, a), tracking=3.5, anchor="mm",
                              shadow=True, shadow_offset=(0, 5), shadow_alpha=220)
            cur_y += int(ov.get("size", 66) * 1.18)

        if subtitle:
            rule_w = int(280 * ease_out_cubic(lt / 0.35))
            ry = cur_y - 14
            d.rectangle((W // 2 - rule_w, ry, W // 2 + rule_w, ry + 4), fill=(*CRIMSON, a))
            f_sub = get_font("Montserrat-Bold.ttf", 25)
            draw_tracked_text(d, (W // 2, ry + 32), subtitle, f_sub, (*GOLD, a), tracking=4.5, anchor="mm", shadow=True)
        return canvas

    def _draw_lower_third(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.20, 0.24)
        a = int(255 * env)
        if a <= 2:
            return canvas
        name = ov["name"].upper()
        role = ov.get("role", "").upper()
        chars = max(1, int(len(name) * clamp(lt / 0.55)))
        shown_name = name[:chars]

        scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrim)
        sd.rectangle((0, H - 300, W, H - 70), fill=(8, 6, 5, int(145 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)

        f_name = get_font("Montserrat-ExtraBold.ttf", 62)
        f_role = get_font("Montserrat-Bold.ttf", 24)
        cy = H - 208
        draw_tracked_text(d, (W // 2, cy), shown_name, f_name, (*WHITE, a), tracking=4.0, anchor="mm", shadow=True)
        bar_w = int(310 * ease_out_cubic((lt - 0.12) / 0.38))
        if bar_w > 0:
            d.rectangle((W // 2 - bar_w, cy + 44, W // 2 + bar_w, cy + 48), fill=(*CRIMSON, a))
        if role and lt > 0.22:
            ra = int(a * clamp((lt - 0.22) / 0.30))
            draw_tracked_text(d, (W // 2, cy + 78), role, f_role, (*CREAM, ra), tracking=4.5, anchor="mm", shadow=True)
        return canvas

    def _draw_quote_card(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.28, 0.30)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(196 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        f_qmark = get_font("PlayfairDisplay-Bold.ttf", 148)
        d.text((W // 2 - 44, 240), "“", font=f_qmark, fill=(*CRIMSON, a))

        full_quote = ov["quote"]
        type_dur = min(dur * 0.58, max(1.4, len(full_quote) * 0.028))
        n_chars = int(len(full_quote) * clamp(lt / type_dur))
        shown = full_quote[:max(1, n_chars)]

        f_quote = get_font("PlayfairDisplay-Regular.ttf", 56)
        lines = wrap_text(d, full_quote, f_quote, 1380)
        rem = len(shown)
        start_y = 430 if len(lines) <= 2 else 385
        for idx, ln in enumerate(lines):
            if rem <= 0:
                break
            part = ln[:rem]
            rem -= len(ln) + 1
            full_w = d.textlength(ln, font=f_quote)
            lx = W / 2.0 - full_w / 2.0
            ly = start_y + idx * 76
            d.text((lx, ly + 3), part, font=f_quote, fill=(0, 0, 0, int(185 * env)))
            d.text((lx, ly), part, font=f_quote, fill=(*CREAM, a))

        attr = ov.get("attribution", "").upper()
        if attr and lt > type_dur * 0.55:
            aa = int(255 * env * clamp((lt - type_dur * 0.55) / 0.45))
            f_attr = get_font("Montserrat-Bold.ttf", 24)
            draw_tracked_text(d, (W // 2, start_y + len(lines) * 76 + 56), f"— {attr}", f_attr,
                              (*GOLD, aa), tracking=4.2, anchor="mm", shadow=True)
        return canvas

    def _draw_stat_counter(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.18, 0.25)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(186 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        target = ov["target_number"]
        start_num = ov.get("start_number", 0)
        suffix = ov.get("suffix", "")
        prefix = ov.get("prefix", "")
        count_dur = ov.get("count_dur", 0.55)
        prog = ease_out_cubic(lt / count_dur)
        val = int(round(start_num + (target - start_num) * prog))
        num_str = f"{prefix}{val:,}{suffix}" if ov.get("commas", True) else f"{prefix}{val}{suffix}"

        f_num = get_font("Montserrat-ExtraBold.ttf", 168)
        draw_tracked_text(d, (W // 2, 465), num_str, f_num, (*WHITE, a), tracking=4.0, anchor="mm",
                          shadow=True, shadow_offset=(0, 8), shadow_alpha=230)

        label = ov["label"].upper()
        f_lbl = get_font("Montserrat-ExtraBold.ttf", 27)
        tw, th = measure_tracked(d, label, f_lbl, tracking=3.5)
        px, py = 32, 14
        pill_y = 605
        d.rounded_rectangle((W // 2 - tw / 2 - px, pill_y - th / 2 - py, W // 2 + tw / 2 + px, pill_y + th / 2 + py),
                            radius=6, fill=(*CRIMSON, a))
        draw_tracked_text(d, (W // 2, pill_y), label, f_lbl, (*WHITE, a), tracking=3.5, anchor="mm", shadow=False)

        if ov.get("source"):
            f_src = get_font("IBMPlexMono-Medium.ttf", 21)
            draw_tracked_text(d, (W // 2, pill_y + 62), ov["source"].upper(), f_src, (*GOLD, int(a * 0.9)),
                              tracking=3.0, anchor="mm", shadow=True)
        return canvas

    def _draw_bar_chart(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.25, 0.28)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(198 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        cx, cy = W // 2, H // 2 + 20
        d.line((cx - 120, cy, cx - 26, cy), fill=(255, 255, 255, int(28 * env)), width=2)
        d.line((cx + 26, cy, cx + 120, cy), fill=(255, 255, 255, int(28 * env)), width=2)
        d.line((cx, cy - 90, cx, cy - 26), fill=(255, 255, 255, int(28 * env)), width=2)
        d.line((cx, cy + 26, cx, cy + 90), fill=(255, 255, 255, int(28 * env)), width=2)

        f_hdr = get_font("Montserrat-Bold.ttf", 36)
        draw_tracked_text(d, (W // 2, 235), ov["heading"].upper(), f_hdr, (*GOLD, a), tracking=7.0, anchor="mm", shadow=True)

        bars = ov["bars"]
        max_val = max(b["value"] for b in bars)
        x0, max_bar_w, bar_h = 285, 1220, 84
        f_lbl = get_font("Montserrat-Bold.ttf", 28)
        f_val = get_font("Montserrat-ExtraBold.ttf", 52)

        for idx, b in enumerate(bars):
            by = 395 + idx * 225
            draw_tracked_text(d, (x0, by - 46), b["label"].upper(), f_lbl, (*CREAM, a), tracking=4.0, anchor="lt", shadow=True)
            prog = ease_out_cubic((lt - idx * 0.28) / 0.72)
            bw = max(6, int(max_bar_w * (b["value"] / max_val) * prog))
            col = CRIMSON if b.get("color") == "crimson" else (142, 142, 142)
            d.rectangle((x0, by, x0 + bw, by + bar_h), fill=(*col, a))

            if prog > 0.15:
                va = int(a * clamp((prog - 0.15) / 0.45))
                if b.get("value_inside", False) and bw > 340:
                    draw_tracked_text(d, (x0 + bw - 26, by + bar_h // 2), b["display"].upper(), f_val,
                                      (*WHITE, va), tracking=2.0, anchor="rm", shadow=True)
                else:
                    draw_tracked_text(d, (x0 + bw + 28, by + bar_h // 2), b["display"].upper(), f_val,
                                      (*WHITE, va), tracking=2.0, anchor="lm", shadow=True)

        if ov.get("source"):
            f_src = get_font("IBMPlexMono-Medium.ttf", 22)
            draw_tracked_text(d, (W // 2, 865), ov["source"].upper(), f_src, (*GOLD, int(a * 0.85)),
                              tracking=3.0, anchor="mm", shadow=True)
        return canvas

    def _draw_chapter_card(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.25, 0.30)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(202 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        eyebrow = ov.get("eyebrow", "CHAPTER 01").upper()
        f_eye = get_font("Montserrat-Bold.ttf", 26)
        tw, _ = measure_tracked(d, eyebrow, f_eye, tracking=7.5)
        draw_tracked_text(d, (W // 2, 345), eyebrow, f_eye, (*CREAM, a), tracking=7.5, anchor="mm", shadow=False)
        line_len = int(260 * ease_out_cubic(lt / 0.38))
        gap = int(tw / 2 + 24)
        d.line((W // 2 - gap - line_len, 345, W // 2 - gap, 345), fill=(*CREAM, int(a * 0.72)), width=2)
        d.line((W // 2 + gap, 345, W // 2 + gap + line_len, 345), fill=(*CREAM, int(a * 0.72)), width=2)

        f_title = get_font("PlayfairDisplay-Bold.ttf", 84)
        draw_tracked_text(d, (W // 2, 455), ov["title"].upper(), f_title, (*CREAM, a), tracking=4.5, anchor="mm", shadow=True)

        accent = ov.get("brush_accent", "").upper()
        if accent:
            wipe = ease_out_cubic((lt - 0.14) / 0.45)
            brush_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(brush_layer)
            f_brush = get_font("PermanentMarker-Regular.ttf", 100)
            draw_tracked_text(bd, (W // 2, 578), accent, f_brush, (*CRIMSON, a), tracking=5.0, anchor="mm",
                              shadow=True, shadow_offset=(0, 6), shadow_alpha=180)
            clip_x = int(W * 0.10 + W * 0.80 * wipe)
            if clip_x < W:
                bd.rectangle((clip_x, 475, W, 685), fill=(0, 0, 0, 0))
            canvas = Image.alpha_composite(canvas, brush_layer)
            d = ImageDraw.Draw(canvas)

        date_str = ov.get("date", "").upper()
        if date_str:
            f_date = get_font("Montserrat-Bold.ttf", 24)
            draw_tracked_text(d, (W // 2, 695), date_str, f_date, (*CREAM, int(a * 0.85)), tracking=6.5, anchor="mm", shadow=False)
        return canvas

    def _draw_logo_bumper(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.35, 0.40)
        if env <= 0.01:
            return canvas
        bg = get_stripe_backdrop().copy()
        bg = composite_drifting_stars(bg, t, alpha_scale=env)
        d = ImageDraw.Draw(bg)
        pop = ease_out_cubic(lt / 0.50)
        bg.alpha_composite(self.badge_bumper, (W // 2 - 145, int(250 + (1.0 - pop) * 28)))
        f_ch = get_font("Montserrat-ExtraBold.ttf", 68)
        f_pr = get_font("Montserrat-Bold.ttf", 26)
        draw_tracked_text(d, (W // 2, 615), self.channel_name.upper(), f_ch, (*WHITE, 255), tracking=8.0, anchor="mm", shadow=True)
        bar_w = int(220 * ease_out_cubic((lt - 0.25) / 0.45))
        if bar_w > 0:
            d.rectangle((W // 2 - bar_w, 668, W // 2 + bar_w, 672), fill=(*CRIMSON, 255))
        draw_tracked_text(d, (W // 2, 712), ov.get("subtitle", "DECLASSIFIED ARCHIVE SERIES").upper(),
                          f_pr, (*GOLD, 235), tracking=7.5, anchor="mm", shadow=True)
        if env < 0.999:
            r, g, b, a = bg.split()
            bg = Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * env))))
        return Image.alpha_composite(canvas, bg)

    def _draw_road_to_1k(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.22, 0.26)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(190 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        f_hdr = get_font("Montserrat-ExtraBold.ttf", 52)
        draw_tracked_text(d, (W // 2, 360), "ROAD TO 1,000 SUBSCRIBERS", f_hdr, (*WHITE, a), tracking=5.0, anchor="mm", shadow=True)

        # Progress bar sweeping from near 0 -> 1,000
        bx0, by0, bx1, by1 = 420, 470, 1500, 534
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=32, fill=(38, 34, 32, a), outline=(*GOLD, int(a * 0.8)), width=2)
        prog = ease_out_cubic(lt / 1.25)
        fill_w = max(64, int((bx1 - bx0) * (0.08 + 0.92 * prog)))
        d.rounded_rectangle((bx0, by0, bx0 + fill_w, by1), radius=32, fill=(*CRIMSON, a))

        cur_val = int(round(12 + 988 * prog))
        f_num = get_font("Montserrat-ExtraBold.ttf", 46)
        draw_tracked_text(d, (W // 2, 608), f"{cur_val:,}  /  1,000", f_num, (*GOLD, a), tracking=4.0, anchor="mm", shadow=True)
        f_sub = get_font("Montserrat-Bold.ttf", 24)
        draw_tracked_text(d, (W // 2, 678), ov.get("sub", "FIRST FILE ON THIS CHANNEL").upper(), f_sub, (*CREAM, int(a * 0.9)), tracking=5.0, anchor="mm")
        return canvas

    def _draw_rubber_stamp(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.12, 0.22)
        if env <= 0.01:
            return canvas
        text = ov["text"].upper()
        # Stamp slam scale-in (1.45 -> 1.00 in 0.18s)
        slam = 1.0 + 0.45 * (1.0 - ease_out_cubic(lt / 0.18))
        stamp = Image.new("RGBA", (1100, 260), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        a = int(235 * env)
        sd.rounded_rectangle((20, 20, 1080, 240), radius=14, outline=(*CRIMSON, a), width=12)
        sd.rounded_rectangle((38, 38, 1062, 222), radius=8, outline=(*CRIMSON, int(a * 0.8)), width=4)
        f_st = get_font("Montserrat-ExtraBold.ttf", int(ov.get("size", 62)))
        draw_tracked_text(sd, (550, 130), text, f_st, (*CRIMSON, a), tracking=6.0, anchor="mm", shadow=False)
        sw = int(1100 * slam)
        sh = int(260 * slam)
        stamp = stamp.resize((sw, sh), Image.Resampling.BILINEAR).rotate(float(ov.get("angle", -9.0)), expand=True, resample=Image.Resampling.BICUBIC)
        canvas.alpha_composite(stamp, (W // 2 - stamp.width // 2, int(H * 0.46) - stamp.height // 2))
        return canvas

    def _draw_like_cta_banner(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.22, 0.25)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(175 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)
        f_top = get_font("Montserrat-ExtraBold.ttf", 58)
        draw_tracked_text(d, (W // 2, 460), ov.get("title", "LEARNED ONE NEW NAME TODAY?").upper(), f_top, (*WHITE, a), tracking=4.0, anchor="mm", shadow=True)
        sub = ov.get("pill", "THAT IS WHAT THE LIKE BUTTON IS FOR").upper()
        f_p = get_font("Montserrat-ExtraBold.ttf", 28)
        pw, ph = measure_tracked(d, sub, f_p, tracking=4.0)
        d.rounded_rectangle((W // 2 - pw / 2 - 32, 565 - ph / 2 - 14, W // 2 + pw / 2 + 32, 565 + ph / 2 + 14), radius=6, fill=(*CRIMSON, a))
        draw_tracked_text(d, (W // 2, 565), sub, f_p, (*WHITE, a), tracking=4.0, anchor="mm", shadow=False)
        return canvas

    def _draw_sub_cta_card(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.25, 0.28)
        if env <= 0.01:
            return canvas
        bg = get_stripe_backdrop().copy()
        bg = composite_drifting_stars(bg, t, alpha_scale=env)
        d = ImageDraw.Draw(bg)

        pop = ease_out_cubic(lt / 0.35)
        bg.alpha_composite(self.badge_cta, (225, int(H // 2 - 138 + (1.0 - pop) * 24)))

        rcx = 1140
        f_join = get_font("Montserrat-Bold.ttf", 40)
        f_ch = get_font("Montserrat-ExtraBold.ttf", 62)
        draw_tracked_text(d, (rcx, 310), "JOIN THE", f_join, (*CREAM, 215), tracking=8.0, anchor="mm", shadow=True)
        draw_tracked_text(d, (rcx, 388), self.channel_name.upper(), f_ch, (*WHITE, 255), tracking=5.0, anchor="mm", shadow=True)

        click_t = ov.get("click_time", 1.35)
        clicked = lt >= click_t
        sub_x0, sub_y0, sub_x1, sub_y1 = 760, 505, 1185, 608
        sub_col = (128, 126, 124, 255) if clicked else (*CRIMSON, 255)
        squish = math.sin((lt - click_t) / 0.16 * math.pi) * 6.0 if (click_t <= lt < click_t + 0.16) else 0.0
        d.rounded_rectangle((sub_x0 + squish, sub_y0 + squish, sub_x1 - squish, sub_y1 - squish), radius=52, fill=sub_col)
        f_btn = get_font("Montserrat-ExtraBold.ttf", 38)
        draw_tracked_text(d, ((sub_x0 + sub_x1) / 2, (sub_y0 + sub_y1) / 2), "SUBSCRIBED" if clicked else "SUBSCRIBE",
                          f_btn, (*WHITE, 255), tracking=3.5, anchor="mm", shadow=False)

        bell_cx, bell_cy = 1265, 556
        shake = math.sin((lt - click_t) * 38.0) * 6.0 * math.exp(-(lt - click_t) * 4.0) if clicked else 0.0
        bx_c = bell_cx + shake
        d.pieslice((bx_c - 28, bell_cy - 32, bx_c + 28, bell_cy + 24), 180, 360, fill=(*WHITE, 255))
        d.rectangle((bx_c - 28, bell_cy - 4, bx_c + 28, bell_cy + 16), fill=(*WHITE, 255))
        d.rounded_rectangle((bx_c - 34, bell_cy + 12, bx_c + 34, bell_cy + 24), radius=6, fill=(*WHITE, 255))
        d.ellipse((bx_c - 9, bell_cy + 24, bx_c + 9, bell_cy + 38), fill=(*WHITE, 255))

        lk_x0, lk_y0, lk_x1, lk_y1 = 1355, 514, 1560, 598
        d.rounded_rectangle((lk_x0, lk_y0, lk_x1, lk_y1), radius=42, fill=(158, 128, 66, 255) if clicked else (*BRASS_PILL, 255))
        draw_tracked_text(d, ((lk_x0 + lk_x1) / 2, (lk_y0 + lk_y1) / 2), "LIKE",
                          get_font("Montserrat-ExtraBold.ttf", 33), (*CREAM, 255), tracking=4.0, anchor="mm", shadow=False)

        footer = ov.get("footer", "NEW FILES EVERY WEEK").upper()
        f_ft = get_font("Montserrat-Bold.ttf", 25)
        fw, fh = measure_tracked(d, footer, f_ft, tracking=4.5)
        d.rectangle((rcx - fw / 2 - 26, 695 - fh / 2 - 12, rcx + fw / 2 + 26, 695 + fh / 2 + 12), fill=(*CRIMSON_DARK, 240))
        draw_tracked_text(d, (rcx, 695), footer, f_ft, (*WHITE, 255), tracking=4.5, anchor="mm", shadow=False)

        cur_p = ease_in_out_cubic((lt - 0.35) / max(0.2, click_t - 0.35))
        draw_mouse_cursor(d, 1480 + (1035 - 1480) * cur_p, 840 + (570 - 840) * cur_p,
                          scale=0.88 if (click_t <= lt < click_t + 0.14) else 1.0, alpha=255)

        if env < 0.999:
            r, g, b, a = bg.split()
            bg = Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * env))))
        return Image.alpha_composite(canvas, bg)

    def _draw_comment_cta_card(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.22, 0.25)
        if env <= 0.01:
            return canvas
        scrim = Image.new("RGBA", (W, H), (8, 6, 5, int(196 * env)))
        canvas = Image.alpha_composite(canvas, scrim)
        d = ImageDraw.Draw(canvas)
        a = int(255 * env)

        prompt = ov["prompt"].upper()
        f_pr = get_font("Montserrat-ExtraBold.ttf", 58)
        py = 290
        for ln in prompt.split("\n"):
            draw_tracked_text(d, (W // 2, py), ln, f_pr, (*CRIMSON, int(a * 0.42)), tracking=3.5, anchor="mm", shadow=False)
            draw_tracked_text(d, (W // 2, py), ln, f_pr, (*WHITE, a), tracking=3.5, anchor="mm", shadow=True, shadow_offset=(0, 5), shadow_alpha=220)
            py += 76

        bx0, by0, bx1, by1 = 415, 515, 1505, 700
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=(*DARK_CARD, int(244 * env)),
                            outline=(88, 90, 96, int(220 * env)), width=2)
        av = self.badge_avatar.copy()
        if env < 0.999:
            r, g, b, av_a = av.split()
            av = Image.merge("RGBA", (r, g, b, av_a.point(lambda p: int(p * env))))
        canvas.alpha_composite(av, (bx0 + 28, by0 + 48))
        d = ImageDraw.Draw(canvas)

        d.text((bx0 + 142, by0 + 44), "Add a comment...", font=get_font("Montserrat-Medium.ttf", 28), fill=(*MUTED_GREY, a))
        sample = ov["sample_comment"]
        n = int(len(sample) * clamp((lt - 0.45) / max(1.8, dur - 1.2)))
        cursor = "|" if int(lt * 3.2) % 2 == 0 else ""
        d.text((bx0 + 142, by0 + 98), sample[:n] + cursor, font=get_font("Montserrat-Medium.ttf", 33), fill=(*WHITE, a))

        pill_txt = ov.get("pill", "TELL ME IN THE COMMENTS").upper()
        f_pill = get_font("Montserrat-ExtraBold.ttf", 26)
        pw, ph = measure_tracked(d, pill_txt, f_pill, tracking=4.0)
        d.rounded_rectangle((W // 2 - pw / 2 - 28, 785 - ph / 2 - 14, W // 2 + pw / 2 + 28, 785 + ph / 2 + 14), radius=6, fill=(*CRIMSON, a))
        draw_tracked_text(d, (W // 2, 785), pill_txt, f_pill, (*WHITE, a), tracking=4.0, anchor="mm", shadow=False)
        return canvas

    def _draw_end_screen(self, canvas: Image.Image, ov: Dict[str, Any], lt: float, dur: float, t: float) -> Image.Image:
        env = fade_envelope(lt, dur, 0.35, 0.40)
        if env <= 0.01:
            return canvas
        bg = get_stripe_backdrop().copy()
        bg = composite_drifting_stars(bg, t, alpha_scale=env)
        d = ImageDraw.Draw(bg)

        draw_tracked_text(d, (W // 2, 108), ov["headline"].upper(), get_font("Montserrat-ExtraBold.ttf", 48),
                          (*CREAM, 238), tracking=4.0, anchor="mm", shadow=True)
        sub = "COMMENT  ·  LIKE  ·  SUBSCRIBE"
        f_sub = get_font("Montserrat-Bold.ttf", 24)
        sw, sh = measure_tracked(d, sub, f_sub, tracking=4.5)
        d.rounded_rectangle((W // 2 - sw / 2 - 24, 178 - sh / 2 - 10, W // 2 + sw / 2 + 24, 178 + sh / 2 + 10), radius=4, fill=(*CRIMSON_DARK, 235))
        draw_tracked_text(d, (W // 2, 178), sub, f_sub, (*WHITE, 255), tracking=4.5, anchor="mm", shadow=False)

        slots = [
            (150, 290, 910, 718, "WATCH NEXT"),
            (1010, 290, 1770, 718, f"MORE FROM {self.channel_name.upper()}"),
        ]
        f_lbl = get_font("Montserrat-Bold.ttf", 23)
        for x0, y0, x1, y1, lbl in slots:
            d.rectangle((x0, y0, x1, y1), fill=(12, 10, 9, 200), outline=(*CRIMSON, 210), width=3)
            lw, lh = measure_tracked(d, lbl, f_lbl, tracking=4.0)
            cx, ly = (x0 + x1) // 2, y1 + 42
            d.rectangle((cx - lw / 2 - 22, ly - lh / 2 - 9, cx + lw / 2 + 22, ly + lh / 2 + 9), fill=(*CRIMSON_DARK, 230))
            draw_tracked_text(d, (cx, ly), lbl, f_lbl, (*WHITE, 255), tracking=4.0, anchor="mm", shadow=False)

        bg.alpha_composite(self.badge_end, (W // 2 - 86, H - 220))
        if env < 0.999:
            r, g, b, a = bg.split()
            bg = Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * env))))
        return Image.alpha_composite(canvas, bg)
