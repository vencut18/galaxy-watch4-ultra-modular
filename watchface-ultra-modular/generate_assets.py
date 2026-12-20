#!/usr/bin/env python3
"""Generate 4x supersampled crisp assets for Ultra Modular v4.0.0 Ultra Clean Hero (450x450)."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE_DIR, "src", "res", "drawable-nodpi")
BUILD = os.path.join(BASE_DIR, "build")
os.makedirs(OUT, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

S = 4  # 4x supersampling
SIZE = 450
HS = SIZE * S
C = HS / 2.0

FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def load_font(path, px):
    return ImageFont.truetype(path, int(px))


def tint_image(img, rgb):
    r, g, b, a = img.split()
    return Image.merge("RGBA", (
        r.point(lambda _: rgb[0]),
        g.point(lambda _: rgb[1]),
        b.point(lambda _: rgb[2]),
        a,
    ))


def draw_arc(draw, cx, cy, r, start_deg, end_deg, color, width):
    pil_s = start_deg - 90
    pil_e = end_deg - 90
    steps = max(48, int(abs(pil_e - pil_s) * 2))
    pts = []
    for k in range(steps + 1):
        t = pil_s + (pil_e - pil_s) * k / steps
        rad = math.radians(t)
        pts.append((cx + math.cos(rad) * r, cy + math.sin(rad) * r))
    if len(pts) > 1:
        draw.line(pts, fill=color, width=int(width), joint="curve")
    cap_r = width / 2.0
    for px, py in (pts[0], pts[-1]):
        draw.ellipse([px - cap_r, py - cap_r, px + cap_r, py + cap_r], fill=color)


def make_bezel_ticks():
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    r_out_ring = 220 * S
    d.ellipse([C - r_out_ring, C - r_out_ring, C + r_out_ring, C + r_out_ring],
              outline=(255, 255, 255, 50), width=max(1, int(1.2 * S)))
    r_in_ring = 196 * S
    d.ellipse([C - r_in_ring, C - r_in_ring, C + r_in_ring, C + r_in_ring],
              outline=(255, 255, 255, 24), width=max(1, int(1.0 * S)))

    for i in range(60):
        ang = math.radians(i * 6 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        if i % 15 == 0:
            r_in, r_out, w, a = 199 * S, 215 * S, int(3.2 * S), 240
        elif i % 5 == 0:
            r_in, r_out, w, a = 202 * S, 215 * S, int(2.4 * S), 190
        else:
            r_in, r_out, w, a = 206 * S, 215 * S, int(1.5 * S), 88
        d.line([(C + ca * r_in, C + sa * r_in),
                (C + ca * r_out, C + sa * r_out)],
               fill=(255, 255, 255, a), width=w)

    img.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(os.path.join(OUT, "bezel_ticks.png"), optimize=True)


def make_comet_sweep():
    r_mid = 207.5 * S
    trail_deg = 78.0

    glow_layer = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    sharp_layer = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow_layer)
    ds = ImageDraw.Draw(sharp_layer)

    steps = 180
    for k in range(steps):
        t0 = k / steps
        t1 = (k + 1) / steps
        ang0 = math.radians(-trail_deg * (1.0 - t0) - 90.0)
        ang1 = math.radians(-trail_deg * (1.0 - t1) - 90.0)
        p0 = (C + math.cos(ang0) * r_mid, C + math.sin(ang0) * r_mid)
        p1 = (C + math.cos(ang1) * r_mid, C + math.sin(ang1) * r_mid)

        intensity = t1 ** 2.05
        dg.line([p0, p1], fill=(255, 255, 255, int(210 * intensity)),
                width=max(1, int((2.0 + 12.0 * intensity) * S)))
        ds.line([p0, p1], fill=(255, 255, 255, int(255 * (t1 ** 1.6))),
                width=max(1, int((1.4 + 4.0 * (t1 ** 1.35)) * S)))

    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=4.5 * S))
    Image.alpha_composite(glow_layer, sharp_layer).resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "comet_trail.png"), optimize=True
    )

    head = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    halo = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    dhd = ImageDraw.Draw(head)
    hx, hy = C, C - r_mid
    dh.ellipse([hx - 10 * S, hy - 10 * S, hx + 10 * S, hy + 10 * S], fill=(255, 255, 255, 225))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=3.5 * S))
    dhd.line([(C, C - 197 * S), (C, C - 217 * S)], fill=(255, 255, 255, 255), width=int(3.2 * S))
    dhd.ellipse([hx - 3.8 * S, hy - 3.8 * S, hx + 3.8 * S, hy + 3.8 * S], fill=(255, 255, 255, 255))
    Image.alpha_composite(halo, head).resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "comet_head.png"), optimize=True
    )


def make_minute_horizon_pip():
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    halo = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    d = ImageDraw.Draw(img)
    pts = [(C, C - 197.0 * S), (C - 4.8 * S, C - 188.5 * S), (C + 4.8 * S, C - 188.5 * S)]
    dh.polygon(pts, fill=(255, 255, 255, 210))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=2.5 * S))
    d.polygon(pts, fill=(255, 255, 255, 255))
    Image.alpha_composite(halo, img).resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "minute_pip.png"), optimize=True
    )


def make_charging_reactor_glow():
    """BOLD, unmistakable Arc-Reactor emerald halo + core energy ring (shown ONLY while charging!)."""
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Wide atmospheric inner emerald corona
    d.ellipse([C - 210 * S, C - 210 * S, C + 210 * S, C + 210 * S],
              outline=(52, 211, 153, 215), width=int(24.0 * S))
    # Subtle full-dial ambient wash
    d.ellipse([C - 196 * S, C - 196 * S, C + 196 * S, C + 196 * S],
              fill=(16, 185, 129, 34))
    img = img.filter(ImageFilter.GaussianBlur(radius=14.0 * S))

    # Crisp luminous dual core rings right inside the glow
    dc = ImageDraw.Draw(img)
    dc.ellipse([C - 220 * S, C - 220 * S, C + 220 * S, C + 220 * S],
               outline=(52, 211, 153, 235), width=int(3.2 * S))
    dc.ellipse([C - 196 * S, C - 196 * S, C + 196 * S, C + 196 * S],
               outline=(52, 211, 153, 185), width=int(2.2 * S))

    img.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "charging_reactor_ring.png"), optimize=True
    )


def make_aod_corner_ticks():
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for deg in (0, 90, 180, 270):
        ang = math.radians(deg - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        d.line([(C + ca * 204 * S, C + sa * 204 * S),
                (C + ca * 214 * S, C + sa * 214 * S)],
               fill=(255, 255, 255, 120), width=max(1, int(1.6 * S)))
    for start_d in (36, 126, 216, 306):
        draw_arc(d, C, C, 214 * S, start_d, start_d + 18, (255, 255, 255, 80), max(1, int(1.4 * S)))
    img.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "aod_ticks.png"), optimize=True
    )


def make_bolt_icon():
    s = 64 * S
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [
        (0.57 * s, 0.06 * s),
        (0.22 * s, 0.54 * s),
        (0.47 * s, 0.54 * s),
        (0.41 * s, 0.94 * s),
        (0.78 * s, 0.44 * s),
        (0.53 * s, 0.44 * s),
    ]
    d.polygon(pts, fill=(255, 255, 255, 255))
    img.resize((32, 32), Image.Resampling.LANCZOS).save(os.path.join(OUT, "ic_bolt.png"), optimize=True)


def make_card_glow():
    sz = 450
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([75, 86, 375, 260], fill=(255, 255, 255, 34))
    img = img.filter(ImageFilter.GaussianBlur(radius=42))
    img.save(os.path.join(OUT, "time_glow.png"), optimize=True)


def render_preview(out_name, charging=False, sec=35, minute=12):
    accent = (52, 211, 153) if charging else (255, 107, 26)
    track = (14, 36, 28, 255) if charging else (42, 26, 16, 255)
    card_bg = (16, 24, 21, 255) if charging else (20, 20, 23, 255)
    card_bd = (42, 130, 92, 255) if charging else (48, 48, 54, 255)
    white = (216, 255, 233, 255) if charging else (255, 255, 255, 255)
    dim = (148, 148, 156, 255)
    green = (52, 211, 153, 255)

    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 255))

    glow = Image.open(os.path.join(OUT, "time_glow.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, tint_image(glow, accent))

    if charging:
        rg = Image.open(os.path.join(OUT, "charging_reactor_ring.png")).resize((HS, HS), Image.Resampling.LANCZOS)
        img = Image.alpha_composite(img, rg)

    ticks = Image.open(os.path.join(OUT, "bezel_ticks.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, ticks)

    mpip = Image.open(os.path.join(OUT, "minute_pip.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, tint_image(mpip, accent).rotate(-(minute * 6), resample=Image.Resampling.BICUBIC))

    rot_s = -(sec * 12 if charging else sec * 6)
    trail = Image.open(os.path.join(OUT, "comet_trail.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, tint_image(trail, accent).rotate(rot_s, resample=Image.Resampling.BICUBIC))
    head = Image.open(os.path.join(OUT, "comet_head.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, head.rotate(rot_s, resample=Image.Resampling.BICUBIC))

    d = ImageDraw.Draw(img)

    # Side arcs
    draw_arc(d, C, C, 191 * S, 238, 302, track, 7.5 * S)
    draw_arc(d, C, C, 191 * S, 238, 282, accent + (255,), 7.5 * S)
    draw_arc(d, C, C, 191 * S, 58, 122, (27, 36, 32, 255), 7.5 * S)
    draw_arc(d, C, C, 191 * S, 68, 122, green if charging else (245, 158, 11, 255), 7.5 * S)

    # Top Date Pill
    d.rounded_rectangle([128 * S, 66 * S, 322 * S, 94 * S], radius=14 * S, fill=card_bg, outline=card_bd, width=int(1.2 * S))
    d.text((C, 80 * S), "SUN · 20 DEC", font=load_font(FONT_BOLD, 14 * S), fill=accent + (255,), anchor="mm")

    # MASSIVE Hero Time
    d.text((190 * S, 174 * S), f"4:{minute:02d}", font=load_font(FONT_BOLD, 116 * S), fill=white, anchor="mm")
    d.text((356 * S, 150 * S), "PM", font=load_font(FONT_BOLD, 16 * S), fill=dim, anchor="mm")
    d.text((356 * S, 188 * S), f"{sec:02d}", font=load_font(FONT_BOLD, 34 * S), fill=accent + (255,), anchor="mm")

    # Subtle horizon accent line
    d.rounded_rectangle([108 * S, 251 * S, 342 * S, 254 * S], radius=1.5 * S, fill=accent + (100,))

    # BIGGER Bottom-Left Steps card (82..220, 268..350)
    d.rounded_rectangle([82 * S, 268 * S, 220 * S, 350 * S], radius=22 * S, fill=card_bg, outline=card_bd, width=int(1.5 * S))
    d.text((151 * S, 299 * S), "1,554", font=load_font(FONT_BOLD, 30 * S), fill=white, anchor="mm")
    d.text((151 * S, 328 * S), "STEPS · 15%", font=load_font(FONT_BOLD, 12 * S), fill=accent + (255,), anchor="mm")
    # Thin bottom progress bar inside Steps card
    d.rounded_rectangle([102 * S, 340 * S, 200 * S, 344 * S], radius=2 * S, fill=(40, 42, 46, 255))
    d.rounded_rectangle([102 * S, 340 * S, 148 * S, 344 * S], radius=2 * S, fill=accent + (255,))

    # BIGGER Bottom-Right Heart Rate card (230..368, 268..350)
    d.rounded_rectangle([230 * S, 268 * S, 368 * S, 350 * S], radius=22 * S, fill=card_bg, outline=card_bd, width=int(1.5 * S))
    d.text((299 * S, 299 * S), "61", font=load_font(FONT_BOLD, 30 * S), fill=white, anchor="mm")
    d.text((299 * S, 328 * S), "BPM", font=load_font(FONT_BOLD, 12 * S), fill=(255, 92, 115, 255), anchor="mm")

    # BIGGER Bottom Battery / Charging Pill (146..304, 366..402)
    if charging:
        d.rounded_rectangle([146 * S, 366 * S, 304 * S, 402 * S], radius=18 * S,
                            fill=(14, 34, 25, 255), outline=(52, 211, 153, 255), width=int(1.6 * S))
        bolt = Image.open(os.path.join(OUT, "ic_bolt.png")).resize((20 * S, 20 * S), Image.Resampling.LANCZOS)
        img.alpha_composite(tint_image(bolt, (52, 211, 153)), (int(187 * S), int(374 * S)))
        d = ImageDraw.Draw(img)
        d.text((240 * S, 384 * S), "84%", font=load_font(FONT_BOLD, 19 * S), fill=green, anchor="mm")
    else:
        d.rounded_rectangle([146 * S, 366 * S, 304 * S, 402 * S], radius=18 * S,
                            fill=card_bg, outline=card_bd, width=int(1.4 * S))
        d.text((225 * S, 384 * S), "21%", font=load_font(FONT_BOLD, 19 * S), fill=(229, 231, 235, 255), anchor="mm")

    mask = Image.new("L", (HS, HS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, HS - 1, HS - 1], fill=255)
    img.putalpha(mask)

    target_dir = OUT if out_name == "preview.png" else BUILD
    img.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(os.path.join(target_dir, out_name), optimize=True)


def render_aod_preview():
    img = Image.new("RGBA", (HS, HS), (0, 0, 0, 255))
    ticks = Image.open(os.path.join(OUT, "aod_ticks.png")).resize((HS, HS), Image.Resampling.LANCZOS)
    img = Image.alpha_composite(img, tint_image(ticks, (255, 107, 26)))
    d = ImageDraw.Draw(img)
    d.text((C, 80 * S), "SUN · 20 DEC", font=load_font(FONT_BOLD, 14 * S), fill=(180, 78, 22, 255), anchor="mm")
    d.text((190 * S, 174 * S), "4:12", font=load_font(FONT_BOLD, 116 * S), fill=(195, 195, 202, 255), anchor="mm")
    mask = Image.new("L", (HS, HS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, HS - 1, HS - 1], fill=255)
    img.putalpha(mask)
    img.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(os.path.join(BUILD, "preview_aod.png"), optimize=True)


if __name__ == "__main__":
    make_bezel_ticks()
    make_comet_sweep()
    make_minute_horizon_pip()
    make_charging_reactor_glow()
    make_aod_corner_ticks()
    make_bolt_icon()
    make_card_glow()
    render_preview("preview.png", charging=False, sec=35, minute=12)
    render_preview("preview_charging.png", charging=True, sec=12, minute=12)
    render_aod_preview()
    print("Generated v4 assets:", sorted(os.listdir(OUT)))
