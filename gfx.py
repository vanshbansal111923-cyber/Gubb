import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont


def clamp(v, a, b):
    return max(a, min(b, v))


INK_DARK = (20, 18, 16)
_FONT_CACHE = {}


def alpha_blit_rgba(dst_rgb, src_rgba, dst_x, dst_y):
    """Safely alpha-blends an RGBA uint8 numpy array onto dst_rgb at integer top-left (dst_x, dst_y)."""
    sh, sw = src_rgba.shape[:2]
    dh, dw = dst_rgb.shape[:2]
    x0 = max(0, int(dst_x))
    y0 = max(0, int(dst_y))
    x1 = min(dw, int(dst_x) + sw)
    y1 = min(dh, int(dst_y) + sh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0 = x0 - int(dst_x)
    sy0 = y0 - int(dst_y)
    patch = src_rgba[sy0:sy0 + (y1 - y0), sx0:sx0 + (x1 - x0)]
    a = patch[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
    dst = dst_rgb[y0:y1, x0:x1].astype(np.float32)
    out = dst * (1.0 - a) + patch[:, :, :3].astype(np.float32) * a
    dst_rgb[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def make_stylized_cloud_rgba(w=560, h=320):
    """2x-supersampled puffy cel-shaded cartoon cloud with clean true alpha (zero magenta halo)."""
    ss = 2
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = W * 0.50, H * 0.54
    r = H * 0.34
    puffs = [
        (-r * 0.88, r * 0.18, r * 0.54),
        (-r * 0.38, -r * 0.14, r * 0.70),
        (r * 0.34, -r * 0.08, r * 0.64),
        (r * 0.88, r * 0.20, r * 0.48),
        (0.0, r * 0.24, r * 0.62),
    ]
    # Cool sunlit lavender-slate shadow underside
    for dx, dy, pr in puffs:
        x0, y0 = cx + dx + r * 0.04, cy + dy + r * 0.14
        d.ellipse([x0 - pr, y0 - pr, x0 + pr, y0 + pr], fill=(162, 184, 224, 245))
    # Crisp bright sunlit cloud top
    for dx, dy, pr in puffs:
        x0, y0 = cx + dx, cy + dy
        pr2 = pr * 0.94
        d.ellipse([x0 - pr2, y0 - pr2, x0 + pr2, y0 + pr2], fill=(252, 253, 255, 255))
    return np.array(im.resize((w, h), Image.Resampling.LANCZOS))


def make_bicorn_hat_rgba(px=260):
    """2x-supersampled standalone plumed bicorn hat for Captain's river punchline."""
    ss = 2
    S = px * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = S * 0.5, S * 0.68
    hr = S * 0.24
    ow = max(4, int(S * 0.018))
    INK = (20, 18, 16, 255)
    plume = [
        (ox + hr * 0.10, oy - hr * 0.68),
        (ox + hr * 0.56, oy - hr * 1.32),
        (ox + hr * 0.18, oy - hr * 1.44),
        (ox - hr * 0.14, oy - hr * 0.76),
    ]
    d.polygon(plume, fill=(248, 246, 240, 255), outline=INK)
    d.line(plume + [plume[0]], fill=INK, width=ow)
    bicorn = [
        (ox - hr * 1.56, oy + hr * 0.08),
        (ox - hr * 0.94, oy - hr * 0.62),
        (ox, oy - hr * 0.94),
        (ox + hr * 0.94, oy - hr * 0.62),
        (ox + hr * 1.56, oy + hr * 0.08),
        (ox + hr * 0.86, oy + hr * 0.16),
        (ox - hr * 0.86, oy + hr * 0.16),
    ]
    d.polygon(bicorn, fill=(28, 36, 56, 255), outline=INK)
    d.line(bicorn[:5], fill=(244, 200, 62, 255), width=max(5, int(ow * 1.4)), joint="curve")
    d.line(bicorn + [bicorn[0]], fill=INK, width=ow, joint="curve")
    cr = hr * 0.21
    d.ellipse([ox - cr, oy - hr * 0.44 - cr, ox + cr, oy - hr * 0.44 + cr],
              fill=(244, 200, 62, 255), outline=INK, width=max(2, ow // 2))
    return np.array(im.resize((px, px), Image.Resampling.LANCZOS))


def make_signboard_rgba(lines, bg_col=(244, 214, 140), text_col=(176, 28, 24),
                        border_col=(88, 56, 28), font_path=None):
    """2x-supersampled crisp wooden/brass comedy signboard with corner rivets."""
    pw, ph = 640, 350
    ss = 2
    W, H = pw * ss, ph * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, W - 8, H - 8], radius=72,
                        fill=(*bg_col, 255), outline=(*border_col, 255), width=36)
    d.rounded_rectangle([8, 8, W - 8, H - 8], radius=72,
                        outline=(20, 18, 16, 255), width=18)
    for x, y in ((88, 88), (W - 88, 88), (88, H - 88), (W - 88, H - 88)):
        d.ellipse([x - 26, y - 26, x + 26, y + 26],
                  fill=(64, 68, 76, 255), outline=(20, 20, 22, 255), width=6)

    size = 240
    if font_path:
        while max(d.textlength(t, font=ImageFont.truetype(font_path, size)) for t in lines) > W * 0.80 and size > 40:
            size -= 4
        font = ImageFont.truetype(font_path, size)
    else:
        font = ImageFont.load_default()
    for i, t in enumerate(lines):
        cy = H / 2 + (i - (len(lines) - 1) / 2.0) * size * 1.12
        d.text((W / 2, cy), t, font=font, anchor="mm", fill=(*text_col, 255))
    return np.array(im.resize((pw, ph), Image.Resampling.LANCZOS))


def apply_cinematic_post(img, sun_rays=0.18, bloom_strength=0.12, vignette=0.14,
                         warm_shift=0.025, impact_flash=0.0):
    """Volumetric diagonal god rays, warm sunlit bloom, subtle vignette, and optional snap flash (RGB)."""
    h, w = img.shape[:2]
    out = img.astype(np.float32)

    if sun_rays > 0.01:
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        coord = xx * 1.45 - yy * 0.72
        beams = (
            np.exp(-((coord - 0.05) / 0.11) ** 2) * 0.90
            + np.exp(-((coord - 0.34) / 0.14) ** 2) * 0.75
            + np.exp(-((coord - 0.66) / 0.12) ** 2) * 0.55
        )
        falloff = np.clip(1.15 - yy * 0.95, 0.0, 1.0)
        ray_mask = beams * falloff * sun_rays
        out[:, :, 0] += ray_mask * 255.0
        out[:, :, 1] += ray_mask * 240.0
        out[:, :, 2] += ray_mask * 195.0

    if bloom_strength > 0.01:
        bright = np.clip(out - 210.0, 0.0, 45.0) * (255.0 / 45.0)
        small = cv2.resize(bright, (max(16, w // 6), max(16, h // 6)), interpolation=cv2.INTER_AREA)
        blur = cv2.GaussianBlur(small, (0, 0), sigmaX=7.0)
        bloom = cv2.resize(blur, (w, h), interpolation=cv2.INTER_LINEAR)
        out += bloom * bloom_strength

    if warm_shift > 0.001:
        out[:, :, 0] *= (1.0 + warm_shift * 0.75)
        out[:, :, 1] *= (1.0 + warm_shift * 0.25)
        out[:, :, 2] *= (1.0 - warm_shift * 0.22)

    if vignette > 0.01:
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        r2 = xx * xx * 0.75 + yy * yy * 0.65
        vig = np.clip(1.0 - vignette * np.maximum(0.0, r2 - 0.44), 0.76, 1.0)
        out *= vig[:, :, None]

    if impact_flash > 0.005:
        f = clamp(impact_flash, 0.0, 0.72)
        out = out * (1.0 - f) + np.array([255.0, 248.0, 224.0], dtype=np.float32) * f

    np.clip(out, 0, 255, out=out)
    img[:, :, :] = out.astype(np.uint8)


def draw_reference_caption(img, text, font_path, pop_t=1.0):
    """Draws 1-3 word reference-style caption: bold white Lato-Black, thick dark outline, 74.5% down."""
    if not text or not text.strip():
        return
    h, w = img.shape[:2]
    scale_boost = 1.0 + 0.085 * math.sin(clamp(pop_t, 0.0, 1.0) * math.pi) if pop_t < 1.0 else 1.0
    base_size = int(w * 0.078 * scale_boost)

    key = (font_path, base_size)
    fnt = _FONT_CACHE.get(key)
    if fnt is None:
        try:
            fnt = ImageFont.truetype(font_path, base_size)
        except Exception:
            fnt = ImageFont.load_default()
        _FONT_CACHE[key] = fnt

    pad_h = int(base_size * 2.4)
    overlay = Image.new("RGBA", (w, pad_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    stroke_w = max(4, int(base_size * 0.115))
    bbox = d.textbbox((0, 0), text, font=fnt, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    if tw > w * 0.86:
        adj_size = max(24, int(base_size * (w * 0.86 / max(1, tw))))
        fnt = ImageFont.truetype(font_path, adj_size)
        stroke_w = max(3, int(adj_size * 0.115))
        bbox = d.textbbox((0, 0), text, font=fnt, stroke_width=stroke_w)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]

    tx = (w - tw) // 2 - bbox[0]
    ty = (pad_h - th) // 2 - bbox[1]

    d.text((tx + 3, ty + 7), text, font=fnt, fill=(10, 12, 16, 175),
           stroke_width=stroke_w, stroke_fill=(10, 12, 16, 175))
    d.text((tx, ty), text, font=fnt, fill=(255, 255, 255, 255),
           stroke_width=stroke_w, stroke_fill=(16, 16, 18, 255))

    y_center = int(h * 0.745)
    alpha_blit_rgba(img, np.array(overlay), 0, y_center - pad_h // 2)
