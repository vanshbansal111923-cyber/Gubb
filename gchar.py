import math
import numpy as np
from PIL import Image, ImageDraw
def clamp(v, a, b):
    return max(a, min(b, v))


INK = (20, 18, 16, 255)
HEAD_FILL = (247, 245, 240, 255)
HEAD_SHADOW = (214, 218, 228, 255)


def quad_bezier(p0, p1, p2, steps=14):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def draw_thick_curve(draw, pts, width, col=INK):
    """Draws a silky-smooth rubber-hose limb with rounded joint caps."""
    r = width * 0.5
    if len(pts) >= 2:
        draw.line(pts, fill=col, width=int(round(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
    # Round intermediate joints slightly so thick curves never show facets
    for i in range(1, len(pts) - 1, 2):
        x, y = pts[i]
        draw.ellipse([x - r * 0.92, y - r * 0.92, x + r * 0.92, y + r * 0.92], fill=col)


def draw_sweat_drop(draw, x, y, s):
    pts = [
        (x, y - s * 1.1),
        (x + s * 0.62, y + s * 0.25),
        (x, y + s * 0.85),
        (x - s * 0.62, y + s * 0.25),
    ]
    draw.polygon(pts, fill=(102, 206, 255, 255), outline=INK)
    draw.ellipse([x - s * 0.56, y - s * 0.1, x + s * 0.56, y + s * 0.9],
                 fill=(102, 206, 255, 255), outline=INK, width=max(2, int(s * 0.18)))
    # Little white specular highlight
    draw.ellipse([x - s * 0.28, y + s * 0.08, x - s * 0.04, y + s * 0.42], fill=(240, 252, 255, 255))


def draw_face(draw, cx, cy, hr, expr="deadpan", facing=1, mustache=False, sweat=False,
              mouth_open=0.0, outline_w=6):
    """Stepped minimalist reference-style facial expressions (no noses!)."""
    f = 1.0 if facing >= 0 else -1.0
    ex_off = hr * 0.26
    eye_shift_x = f * hr * 0.14
    ey = cy - hr * 0.04
    el_x = cx + eye_shift_x - ex_off
    er_x = cx + eye_shift_x + ex_off
    bw = max(3, int(outline_w * 0.85))

    if expr in ("shock", "panic"):
        # Huge bright white circular eyes with tiny pinprick pupils!
        er = hr * 0.23
        for ex in (el_x, er_x):
            draw.ellipse([ex - er, ey - er, ex + er, ey + er],
                         fill=(255, 255, 255, 255), outline=INK, width=max(3, int(outline_w * 0.72)))
            pr = max(3.5, hr * 0.055)
            px = ex + f * hr * 0.04
            draw.ellipse([px - pr, ey - pr, px + pr, ey + pr], fill=INK)
        # High arched worried eyebrows
        for ex, side in ((el_x, -1), (er_x, 1)):
            draw.line([
                (ex - hr * 0.16, ey - er - hr * 0.10 - side * hr * 0.04),
                (ex + hr * 0.16, ey - er - hr * 0.10 + side * hr * 0.04),
            ], fill=INK, width=bw)
        # Screaming/O mouth
        my = cy + hr * 0.36
        mw = hr * (0.24 if expr == "panic" else 0.17)
        mh = hr * (0.26 if expr == "panic" else 0.20)
        draw.ellipse([cx + eye_shift_x - mw, my - mh * 0.65, cx + eye_shift_x + mw, my + mh * 0.75],
                     fill=(36, 18, 22, 255), outline=INK, width=max(3, int(outline_w * 0.65)))
        # Little red tongue inside screaming mouth
        draw.ellipse([cx + eye_shift_x - mw * 0.55, my + mh * 0.12, cx + eye_shift_x + mw * 0.55, my + mh * 0.66],
                     fill=(216, 74, 78, 255))

    elif expr == "laugh":
        # Joyful curved ^ ^ eyes
        for ex in (el_x, er_x):
            pts = quad_bezier((ex - hr * 0.17, ey + hr * 0.05),
                              (ex, ey - hr * 0.20),
                              (ex + hr * 0.17, ey + hr * 0.05), 10)
            draw_thick_curve(draw, pts, bw * 1.15, INK)
            # High jovial eyebrows
            draw.line([(ex - hr * 0.16, ey - hr * 0.24), (ex + hr * 0.16, ey - hr * 0.28)], fill=INK, width=bw)
        # Big open D-shaped belly laugh mouth
        my = cy + hr * 0.24
        mw = hr * 0.34
        mh = hr * (0.30 + 0.08 * mouth_open)
        draw.chord([cx + eye_shift_x - mw, my - mh * 0.5, cx + eye_shift_x + mw, my + mh],
                   start=0, end=180, fill=(44, 18, 22, 255), outline=INK, width=max(3, int(outline_w * 0.65)))
        draw.line([(cx + eye_shift_x - mw, my + mh * 0.25), (cx + eye_shift_x + mw, my + mh * 0.25)],
                  fill=INK, width=max(3, int(outline_w * 0.6)))
        draw.ellipse([cx + eye_shift_x - mw * 0.45, my + mh * 0.52, cx + eye_shift_x + mw * 0.45, my + mh * 0.92],
                     fill=(218, 76, 82, 255))

    elif expr == "deadpan":
        # Signature half-lidded eyes + flat dry mouth
        erx, ery = hr * 0.095, hr * 0.135
        for ex in (el_x, er_x):
            draw.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=INK)
            # Half-closed upper eyelid in off-white head tone
            draw.rectangle([ex - erx * 1.5, ey - ery * 1.5, ex + erx * 1.5, ey - ery * 0.08], fill=HEAD_FILL)
            draw.line([(ex - erx * 1.6, ey - ery * 0.08), (ex + erx * 1.6, ey - ery * 0.08)], fill=INK, width=bw)
        # Flat horizontal mouth
        my = cy + hr * 0.34
        draw.line([(cx + eye_shift_x - hr * 0.20, my), (cx + eye_shift_x + hr * 0.20, my)],
                  fill=INK, width=bw)

    elif expr == "smug":
        erx, ery = hr * 0.10, hr * 0.13
        for ex in (el_x, er_x):
            draw.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=INK)
            draw.rectangle([ex - erx * 1.4, ey - ery * 1.4, ex + erx * 1.4, ey - ery * 0.25], fill=HEAD_FILL)
            draw.line([(ex - erx * 1.5, ey - ery * 0.25), (ex + erx * 1.5, ey - ery * 0.25)], fill=INK, width=bw)
        # Asymmetric cocky eyebrows
        draw.line([(el_x - hr * 0.16, ey - hr * 0.24), (el_x + hr * 0.16, ey - hr * 0.18)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.16, ey - hr * 0.16), (er_x + hr * 0.16, ey - hr * 0.28)], fill=INK, width=bw)
        # Smug smirk
        my = cy + hr * 0.32
        pts = quad_bezier((cx + eye_shift_x - hr * 0.22, my + hr * 0.04),
                          (cx + eye_shift_x + hr * 0.06, my + hr * 0.06),
                          (cx + eye_shift_x + hr * 0.25, my - hr * 0.10), 10)
        draw_thick_curve(draw, pts, bw, INK)

    elif expr == "clumsy":
        # Googly mismatched eyes + wavy silly mouth
        for idx, ex in enumerate((el_x, er_x)):
            er = hr * (0.19 if idx == 0 else 0.13)
            draw.ellipse([ex - er, ey - er, ex + er, ey + er],
                         fill=(255, 255, 255, 255), outline=INK, width=max(3, int(outline_w * 0.65)))
            pr = hr * 0.06
            ox = (-hr * 0.04) if idx == 0 else (hr * 0.04)
            oy = (hr * 0.04) if idx == 0 else (-hr * 0.03)
            draw.ellipse([ex + ox - pr, ey + oy - pr, ex + ox + pr, ey + oy + pr], fill=INK)
        my = cy + hr * 0.34
        pts = quad_bezier((cx + eye_shift_x - hr * 0.20, my),
                          (cx + eye_shift_x, my - hr * 0.12),
                          (cx + eye_shift_x + hr * 0.20, my + hr * 0.06), 10)
        draw_thick_curve(draw, pts, bw, INK)

    elif expr == "happy":
        erx, ery = hr * 0.095, hr * 0.145
        for ex in (el_x, er_x):
            draw.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=INK)
            draw.ellipse([ex - erx * 0.35, ey - ery * 0.45, ex + erx * 0.15, ey - ery * 0.05], fill=(255, 255, 255, 255))
        my = cy + hr * 0.25
        pts = quad_bezier((cx + eye_shift_x - hr * 0.24, my),
                          (cx + eye_shift_x, my + hr * 0.26),
                          (cx + eye_shift_x + hr * 0.24, my), 10)
        draw_thick_curve(draw, pts, bw, INK)

    else:  # 'determined' (marching soldiers)
        erx, ery = hr * 0.095, hr * 0.14
        for ex in (el_x, er_x):
            draw.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=INK)
        # Angled focused brows
        draw.line([(el_x - hr * 0.15, ey - hr * 0.24), (el_x + hr * 0.15, ey - hr * 0.15)], fill=INK, width=bw)
        draw.line([(er_x - hr * 0.15, ey - hr * 0.15), (er_x + hr * 0.15, ey - hr * 0.24)], fill=INK, width=bw)
        my = cy + hr * 0.34
        draw.line([(cx + eye_shift_x - hr * 0.15, my), (cx + eye_shift_x + hr * 0.15, my)], fill=INK, width=bw)

    if mustache:
        # Bushy brown Victorian handlebar mustache for the Captain!
        mx = cx + eye_shift_x
        my = cy + hr * 0.21
        m_col = (94, 58, 30, 255)
        for side in (-1, 1):
            pts = [
                (mx, my - hr * 0.04),
                (mx + side * hr * 0.24, my - hr * 0.10),
                (mx + side * hr * 0.48, my + hr * 0.05),
                (mx + side * hr * 0.38, my + hr * 0.15),
                (mx + side * hr * 0.14, my + hr * 0.08),
                (mx, my + hr * 0.04),
            ]
            draw.polygon(pts, fill=m_col, outline=INK)
            draw.line(pts + [pts[0]], fill=INK, width=max(2, int(outline_w * 0.45)), joint="curve")

    if sweat:
        draw_sweat_drop(draw, cx - f * hr * 0.78, cy - hr * 0.36, hr * 0.26)


def render_character_rgba(role, px_height, expr="deadpan", facing=1,
                          pose="idle", phase=0.0, hat_pop=0.0,
                          sweat=False, hold_blueprint=False,
                          body_tilt_deg=0.0, mouth_open=0.0):
    """
    Renders a crisp 2x-supersampled 2.5D stick-bean character onto an RGBA numpy array.
    Returns (rgba_array, anchor_x_px, anchor_y_px) where anchor is the foot-center point!
    """
    px_h = max(36, int(round(px_height)))
    ss = 2  # 2x supersampling for silky-clean vector lines
    H = px_h * ss
    # Generous canvas width & height so hats, wide limbs, and flailing arms never clip
    cw = int(H * 1.45)
    ch = int(H * 1.55)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Canonical anchor (feet center on ground)
    cx = cw * 0.5
    foot_y = ch * 0.86
    f = 1.0 if facing >= 0 else -1.0

    # Proportions: 2.7 heads tall (head ~35%, torso ~30%, legs ~35%)
    hr = H * 0.185
    torso_h = H * 0.30
    torso_w = H * (0.31 if role == "captain" else 0.21)
    leg_len = H * 0.31
    outline_w = max(3, int(round(H * 0.022)))
    limb_w = max(4, int(round(H * 0.036)))

    # Dynamic bounce / lean by pose
    bob_y = 0.0
    lean_x = 0.0
    if pose == "march":
        bob_y = -abs(math.sin(phase)) * H * 0.045
        lean_x = f * H * 0.025
    elif pose == "clumsy":
        bob_y = -abs(math.sin(phase * 1.3)) * H * 0.06
        lean_x = math.sin(phase * 1.7) * H * 0.09
    elif pose == "laugh":
        bob_y = math.sin(phase * 2.0) * H * 0.025
        lean_x = -f * H * 0.055  # Leaning back belly laughing!
    elif pose == "flail":
        bob_y = math.sin(phase * 2.5) * H * 0.04
        lean_x = math.sin(phase * 3.0) * H * 0.06
    elif pose == "push":
        lean_x = f * H * 0.08 * math.sin(clamp(phase, 0.0, math.pi))

    hip_y = foot_y - leg_len + bob_y
    torso_cy = hip_y - torso_h * 0.45
    shoulder_y = hip_y - torso_h * 0.78
    head_cx = cx + lean_x * 1.15
    head_cy = hip_y - torso_h - hr * 0.86

    # --- 1. RUBBER-HOSE LEGS ---
    hip_l = (cx + lean_x * 0.35 - torso_w * 0.24, hip_y)
    hip_r = (cx + lean_x * 0.35 + torso_w * 0.24, hip_y)

    if pose == "march":
        s = math.sin(phase)
        l_step = s * H * 0.16 * f
        r_step = -s * H * 0.16 * f
        l_lift = max(0.0, s) * H * 0.11
        r_lift = max(0.0, -s) * H * 0.11
        fl = (hip_l[0] + l_step, foot_y - l_lift)
        fr = (hip_r[0] + r_step, foot_y - r_lift)
        kl = ((hip_l[0] + fl[0]) * 0.5 + f * H * 0.05, (hip_l[1] + fl[1]) * 0.5 - l_lift * 0.35)
        kr = ((hip_r[0] + fr[0]) * 0.5 + f * H * 0.05, (hip_r[1] + fr[1]) * 0.5 - r_lift * 0.35)
    elif pose == "clumsy":
        s = math.sin(phase * 1.4)
        fl = (hip_l[0] - H * 0.14 + s * H * 0.16, foot_y - max(0.0, s) * H * 0.16)
        fr = (hip_r[0] + H * 0.14 - s * H * 0.16, foot_y - max(0.0, -s) * H * 0.16)
        kl = ((hip_l[0] + fl[0]) * 0.5 - H * 0.09, (hip_l[1] + fl[1]) * 0.5 - H * 0.04)
        kr = ((hip_r[0] + fr[0]) * 0.5 + H * 0.09, (hip_r[1] + fr[1]) * 0.5 - H * 0.04)
    elif pose == "flail":
        s = math.sin(phase * 4.5)
        fl = (hip_l[0] - H * 0.16 + s * H * 0.12, foot_y - H * 0.10 - s * H * 0.08)
        fr = (hip_r[0] + H * 0.16 - s * H * 0.12, foot_y - H * 0.10 + s * H * 0.08)
        kl = ((hip_l[0] + fl[0]) * 0.5 - H * 0.07, (hip_l[1] + fl[1]) * 0.5)
        kr = ((hip_r[0] + fr[0]) * 0.5 + H * 0.07, (hip_r[1] + fr[1]) * 0.5)
    elif pose == "sit":
        fl = (hip_l[0] + f * H * 0.18, foot_y - H * 0.08)
        fr = (hip_r[0] + f * H * 0.24, foot_y - H * 0.05)
        kl = (hip_l[0] + f * H * 0.16, hip_l[1] + H * 0.08)
        kr = (hip_r[0] + f * H * 0.20, hip_r[1] + H * 0.08)
    else:
        fl = (hip_l[0] - H * 0.03, foot_y)
        fr = (hip_r[0] + H * 0.03, foot_y)
        kl = ((hip_l[0] + fl[0]) * 0.5 + f * H * 0.02, (hip_l[1] + fl[1]) * 0.5)
        kr = ((hip_r[0] + fr[0]) * 0.5 + f * H * 0.02, (hip_r[1] + fr[1]) * 0.5)

    draw_thick_curve(draw, quad_bezier(hip_l, kl, fl), limb_w, INK)
    draw_thick_curve(draw, quad_bezier(hip_r, kr, fr), limb_w, INK)
    # Crisp little black boots/feet
    boot_rx = H * 0.055
    boot_ry = H * 0.026
    for fx, fy in (fl, fr):
        draw.ellipse([fx - boot_rx * 0.45 + f * boot_rx * 0.35, fy - boot_ry,
                      fx + boot_rx * 1.15 + f * boot_rx * 0.35, fy + boot_ry], fill=INK)

    # --- 2. BACK ARM ---
    sh_back = (cx + lean_x * 0.7 - f * torso_w * 0.34, shoulder_y)
    sh_front = (cx + lean_x * 0.7 + f * torso_w * 0.34, shoulder_y)

    if pose == "march":
        s = math.sin(phase)
        hb = (sh_back[0] - f * s * H * 0.18, sh_back[1] + H * 0.19 - abs(s) * H * 0.05)
        eb = ((sh_back[0] + hb[0]) * 0.5 - f * H * 0.04, (sh_back[1] + hb[1]) * 0.5 + H * 0.04)
    elif pose == "point":
        hb = (sh_back[0] - f * H * 0.08, sh_back[1] + H * 0.20)
        eb = (sh_back[0] - f * H * 0.10, sh_back[1] + H * 0.11)
    elif pose == "laugh":
        hb = (sh_back[0] - f * H * 0.12, hip_y - H * 0.04)
        eb = (sh_back[0] - f * H * 0.22, shoulder_y + H * 0.10)
    elif pose in ("flail", "clumsy"):
        s = math.sin(phase * 3.8)
        hb = (sh_back[0] - f * H * 0.26, shoulder_y - H * 0.16 + s * H * 0.10)
        eb = ((sh_back[0] + hb[0]) * 0.5, shoulder_y - H * 0.02)
    elif pose == "push":
        ext = math.sin(clamp(phase, 0.0, math.pi))
        hb = (sh_back[0] + f * (H * 0.16 + ext * H * 0.18), shoulder_y + H * 0.03)
        eb = ((sh_back[0] + hb[0]) * 0.5, shoulder_y + H * 0.07)
    elif pose == "sit":
        hb = (sh_back[0] + f * H * 0.10, shoulder_y - H * 0.14)
        eb = (sh_back[0] + f * H * 0.05, shoulder_y - H * 0.03)
    else:
        hb = (sh_back[0] - f * H * 0.07, sh_back[1] + H * 0.22)
        eb = (sh_back[0] - f * H * 0.10, sh_back[1] + H * 0.11)

    draw_thick_curve(draw, quad_bezier(sh_back, eb, hb), limb_w, INK)

    # --- 3. CAPSULE TORSO & COSTUME ---
    tx0 = cx + lean_x * 0.65 - torso_w * 0.5
    tx1 = cx + lean_x * 0.65 + torso_w * 0.5
    ty0 = hip_y - torso_h * 0.96
    ty1 = hip_y + torso_h * 0.06
    rad = int(torso_w * 0.46)

    if role == "engineer":
        body_col = (40, 62, 94, 255)
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, fill=body_col, outline=INK, width=outline_w)
        # Subtle right-side cel shadow strip
        draw.rounded_rectangle([cx + lean_x * 0.65 + torso_w * 0.15, ty0 + outline_w,
                                tx1 - outline_w, ty1 - outline_w], radius=rad // 2, fill=(28, 44, 70, 255))
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, outline=INK, width=outline_w)
        # Crisp white collar V & burgundy tie
        mx = cx + lean_x * 0.65 + f * torso_w * 0.06
        draw.polygon([(mx - torso_w * 0.22, ty0 + 2), (mx + torso_w * 0.22, ty0 + 2), (mx, ty0 + torso_h * 0.28)],
                     fill=(248, 246, 240, 255), outline=INK)
        draw.polygon([(mx - torso_w * 0.07, ty0 + torso_h * 0.08), (mx + torso_w * 0.07, ty0 + torso_h * 0.08),
                      (mx, ty0 + torso_h * 0.42)], fill=(172, 42, 48, 255), outline=INK)
        # Brass coat buttons & belt
        by = ty1 - torso_h * 0.24
        draw.rectangle([tx0 + outline_w * 0.5, by, tx1 - outline_w * 0.5, by + torso_h * 0.11],
                       fill=(86, 56, 30, 255), outline=INK, width=max(2, outline_w // 2))
        for b_i in range(2):
            br = max(3, int(H * 0.015))
            bby = ty0 + torso_h * (0.48 + b_i * 0.16)
            draw.ellipse([mx - br, bby - br, mx + br, bby + br], fill=(232, 192, 74, 255), outline=INK)

    elif role == "captain":
        body_col = (34, 52, 86, 255)
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, fill=body_col, outline=INK, width=outline_w)
        # Crimson diagonal officer sash
        draw.polygon([
            (tx0 + torso_w * 0.14, ty0 + torso_h * 0.06),
            (tx0 + torso_w * 0.34, ty0 + torso_h * 0.04),
            (tx1 - torso_w * 0.08, ty1 - torso_h * 0.16),
            (tx1 - torso_w * 0.26, ty1 - torso_h * 0.06),
        ], fill=(204, 42, 46, 255), outline=INK)
        # Ornate gold epaulets on both shoulders
        ep_w = torso_w * 0.28
        ep_h = torso_h * 0.14
        for ex in (tx0 + ep_w * 0.35, tx1 - ep_w * 0.35):
            draw.rounded_rectangle([ex - ep_w * 0.5, ty0 - ep_h * 0.2, ex + ep_w * 0.5, ty0 + ep_h * 0.85],
                                   radius=int(ep_h * 0.45), fill=(242, 198, 62, 255), outline=INK, width=max(2, outline_w // 2))
        # Double row of brass buttons + gold belt buckle
        mx = cx + lean_x * 0.65 + f * torso_w * 0.04
        for row in range(3):
            bby = ty0 + torso_h * (0.24 + row * 0.17)
            br = max(3, int(H * 0.016))
            for bx in (mx - torso_w * 0.14, mx + torso_w * 0.14):
                draw.ellipse([bx - br, bby - br, bx + br, bby + br], fill=(246, 204, 72, 255), outline=INK)
        by = ty1 - torso_h * 0.23
        draw.rectangle([tx0 + outline_w * 0.4, by, tx1 - outline_w * 0.4, by + torso_h * 0.12],
                       fill=(242, 240, 232, 255), outline=INK, width=max(2, outline_w // 2))
        draw.rectangle([mx - torso_w * 0.11, by - 2, mx + torso_w * 0.11, by + torso_h * 0.12 + 2],
                       fill=(242, 198, 62, 255), outline=INK, width=max(2, outline_w // 2))
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, outline=INK, width=outline_w)

    elif role == "soldier":
        # Crisp British Redcoat tunic with white X cross-straps!
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, fill=(208, 42, 42, 255), outline=INK, width=outline_w)
        # Dark navy trouser hem at bottom of pill
        draw.rectangle([tx0 + outline_w * 0.4, ty1 - torso_h * 0.24, tx1 - outline_w * 0.4, ty1 - outline_w * 0.3],
                       fill=(34, 46, 70, 255))
        # White X cross-straps
        sw = max(4, int(torso_w * 0.15))
        draw.line([(tx0 + torso_w * 0.16, ty0 + torso_h * 0.08), (tx1 - torso_w * 0.16, ty1 - torso_h * 0.22)],
                  fill=(248, 248, 245, 255), width=sw)
        draw.line([(tx1 - torso_w * 0.16, ty0 + torso_h * 0.08), (tx0 + torso_w * 0.16, ty1 - torso_h * 0.22)],
                  fill=(248, 248, 245, 255), width=sw)
        # White waist belt + brass buckle
        by = ty1 - torso_h * 0.27
        draw.rectangle([tx0 + outline_w * 0.4, by, tx1 - outline_w * 0.4, by + torso_h * 0.11],
                       fill=(248, 248, 244, 255), outline=INK, width=max(2, outline_w // 2))
        mx = cx + lean_x * 0.65
        draw.rectangle([mx - torso_w * 0.13, by - 1, mx + torso_w * 0.13, by + torso_h * 0.11 + 1],
                       fill=(242, 200, 64, 255), outline=INK, width=max(2, outline_w // 2))
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, outline=INK, width=outline_w)

    elif role == "kid_swing":
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, fill=(244, 190, 44, 255), outline=INK, width=outline_w)
        # Hoodie pocket line
        draw.rounded_rectangle([tx0 + torso_w * 0.18, ty1 - torso_h * 0.32, tx1 - torso_w * 0.18, ty1 - torso_h * 0.10],
                               radius=8, fill=(224, 166, 30, 255), outline=INK, width=max(2, outline_w // 2))
    else:  # kid_push
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, fill=(40, 162, 178, 255), outline=INK, width=outline_w)
        # Bright stripe across shirt
        draw.rectangle([tx0 + outline_w * 0.5, torso_cy - torso_h * 0.08, tx1 - outline_w * 0.5, torso_cy + torso_h * 0.08],
                       fill=(248, 246, 238, 255))
        draw.rounded_rectangle([tx0, ty0, tx1, ty1], radius=rad, outline=INK, width=outline_w)

    # --- 4. HEAD (CEL-SHADED CRISP OFF-WHITE CIRCLE + SHADOW CRESCENT) ---
    hx0, hy0, hx1, hy1 = head_cx - hr, head_cy - hr * 0.96, head_cx + hr, head_cy + hr * 0.96
    # Draw head shadow clipped cleanly to head circle
    head_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head_layer)
    hd.ellipse([hx0, hy0, hx1, hy1], fill=HEAD_SHADOW)
    # Lit upper-left crescent (matches upper-left sun!)
    hd.ellipse([hx0 - hr * 0.16, hy0 - hr * 0.14, hx1 - hr * 0.14, hy1 - hr * 0.12], fill=HEAD_FILL)
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).ellipse([hx0, hy0, hx1, hy1], fill=255)
    img.paste(head_layer, (0, 0), mask)
    draw.ellipse([hx0, hy0, hx1, hy1], outline=INK, width=outline_w)

    # Facial expressions
    draw_face(draw, head_cx, head_cy, hr, expr=expr, facing=facing,
              mustache=(role == "captain"), sweat=sweat, mouth_open=mouth_open, outline_w=outline_w)

    # --- 5. HATS & HAIR (WITH DYNAMIC POP-OFF SUPPORT!) ---
    pop_dy = -hat_pop * H * 0.28
    pop_dx = hat_pop * f * H * 0.06
    hcx = head_cx + pop_dx
    htop = hy0 + pop_dy

    if role == "engineer":
        # Neat warm-brown side-swept hair swoop
        hair_col = (104, 68, 40, 255)
        pts = [
            (head_cx - hr * 0.92, head_cy - hr * 0.15),
            (head_cx - hr * 0.72, head_cy - hr * 0.88),
            (head_cx + hr * 0.18, head_cy - hr * 1.10),
            (head_cx + hr * 0.96, head_cy - hr * 0.58),
            (head_cx + hr * 0.56, head_cy - hr * 0.45),
            (head_cx - hr * 0.12, head_cy - hr * 0.62),
            (head_cx - hr * 0.72, head_cy - hr * 0.40),
        ]
        draw.polygon(pts, fill=hair_col, outline=INK)
        draw.line(pts + [pts[0]], fill=INK, width=max(3, int(outline_w * 0.75)), joint="curve")

    elif role == "captain":
        # Iconic Napoleonic/Victorian Officer Bicorn Hat + Gold Trim + White/Red Feather Plume!
        hat_y = htop + hr * 0.24
        # Plume feather sticking out the top
        plume_pts = [
            (hcx + f * hr * 0.08, hat_y - hr * 0.72),
            (hcx + f * hr * 0.48, hat_y - hr * 1.28),
            (hcx + f * hr * 0.16, hat_y - hr * 1.38),
            (hcx - f * hr * 0.14, hat_y - hr * 0.78),
        ]
        draw.polygon(plume_pts, fill=(246, 244, 238, 255), outline=INK)
        draw.line(plume_pts + [plume_pts[0]], fill=INK, width=max(2, int(outline_w * 0.6)))
        # Main bicorn crescent silhouette
        bicorn = [
            (hcx - hr * 1.48, hat_y + hr * 0.08),
            (hcx - hr * 0.92, hat_y - hr * 0.62),
            (hcx, hat_y - hr * 0.92),
            (hcx + hr * 0.92, hat_y - hr * 0.62),
            (hcx + hr * 1.48, hat_y + hr * 0.08),
            (hcx + hr * 0.85, hat_y + hr * 0.16),
            (hcx - hr * 0.85, hat_y + hr * 0.16),
        ]
        draw.polygon(bicorn, fill=(28, 36, 56, 255), outline=INK)
        # Gold trim rim along top edge
        draw.line(bicorn[:5], fill=(244, 200, 62, 255), width=max(4, int(outline_w * 1.15)), joint="curve")
        draw.line(bicorn + [bicorn[0]], fill=INK, width=max(3, int(outline_w * 0.72)), joint="curve")
        # Gold cockade badge in center
        cr = hr * 0.20
        draw.ellipse([hcx - cr, hat_y - hr * 0.45 - cr, hcx + cr, hat_y - hr * 0.45 + cr],
                     fill=(244, 200, 62, 255), outline=INK, width=max(2, outline_w // 2))

    elif role == "soldier":
        # Tall black cylindrical Shako hat with gold front plate + white pom-pom!
        hat_y = htop + hr * 0.16
        shako_w = hr * 0.86
        shako_h = hr * 0.94
        # Visor bill
        draw.chord([hcx - shako_w * 1.10, hat_y - hr * 0.12, hcx + shako_w * 1.10, hat_y + hr * 0.24],
                   start=0, end=180, fill=(28, 30, 36, 255), outline=INK, width=max(2, int(outline_w * 0.65)))
        # Tall slightly flared black cylinder
        poly = [
            (hcx - shako_w * 0.88, hat_y),
            (hcx - shako_w * 0.98, hat_y - shako_h),
            (hcx + shako_w * 0.98, hat_y - shako_h),
            (hcx + shako_w * 0.88, hat_y),
        ]
        draw.polygon(poly, fill=(32, 34, 42, 255), outline=INK)
        draw.line(poly + [poly[0]], fill=INK, width=max(3, int(outline_w * 0.72)))
        # Gold chevron band & diamond plate
        draw.line([(hcx - shako_w * 0.94, hat_y - shako_h * 0.82), (hcx + shako_w * 0.94, hat_y - shako_h * 0.82)],
                  fill=(240, 196, 62, 255), width=max(3, int(outline_w * 0.85)))
        gx = hcx + f * shako_w * 0.12
        gy = hat_y - shako_h * 0.42
        badge = [(gx, gy - hr * 0.22), (gx + hr * 0.18, gy), (gx, gy + hr * 0.22), (gx - hr * 0.18, gy)]
        draw.polygon(badge, fill=(242, 202, 68, 255), outline=INK)
        # White pom-pom on top
        pr = hr * 0.20
        draw.ellipse([hcx - pr, hat_y - shako_h - pr * 1.6, hcx + pr, hat_y - shako_h + pr * 0.3],
                     fill=(250, 250, 248, 255), outline=INK, width=max(2, outline_w // 2))

    else:
        # Messy cute hair tufts for park kids
        hair_col = (56, 42, 34, 255) if role == "kid_swing" else (112, 68, 36, 255)
        pts = [
            (head_cx - hr * 0.85, head_cy - hr * 0.35),
            (head_cx - hr * 0.55, head_cy - hr * 1.05),
            (head_cx - hr * 0.15, head_cy - hr * 0.85),
            (head_cx + hr * 0.18, head_cy - hr * 1.12),
            (head_cx + hr * 0.52, head_cy - hr * 0.85),
            (head_cx + hr * 0.88, head_cy - hr * 0.42),
            (head_cx, head_cy - hr * 0.65),
        ]
        draw.polygon(pts, fill=hair_col, outline=INK)
        draw.line(pts + [pts[0]], fill=INK, width=max(2, int(outline_w * 0.65)), joint="curve")

    # --- 6. FRONT ARM + OPTIONAL PROPS ---
    if pose == "march":
        s = math.sin(phase)
        hf = (sh_front[0] + f * s * H * 0.18, sh_front[1] + H * 0.19 - abs(s) * H * 0.05)
        ef = ((sh_front[0] + hf[0]) * 0.5 + f * H * 0.04, (sh_front[1] + hf[1]) * 0.5 + H * 0.04)
    elif pose == "point":
        hf = (sh_front[0] + f * H * 0.30, shoulder_y - H * 0.04)
        ef = ((sh_front[0] + hf[0]) * 0.5, shoulder_y + H * 0.04)
    elif pose == "laugh":
        hf = (sh_front[0] + f * H * 0.12, hip_y - H * 0.04)
        ef = (sh_front[0] + f * H * 0.24, shoulder_y + H * 0.10)
    elif pose in ("flail", "clumsy"):
        s = math.sin(phase * 3.8 + 1.4)
        hf = (sh_front[0] + f * H * 0.26, shoulder_y - H * 0.18 + s * H * 0.10)
        ef = ((sh_front[0] + hf[0]) * 0.5, shoulder_y - H * 0.02)
    elif pose == "push":
        ext = math.sin(clamp(phase, 0.0, math.pi))
        hf = (sh_front[0] + f * (H * 0.18 + ext * H * 0.20), shoulder_y + H * 0.01)
        ef = ((sh_front[0] + hf[0]) * 0.5, shoulder_y + H * 0.05)
    elif pose == "sit":
        hf = (sh_front[0] + f * H * 0.14, shoulder_y - H * 0.12)
        ef = (sh_front[0] + f * H * 0.08, shoulder_y - H * 0.01)
    else:
        hf = (sh_front[0] + f * H * 0.08, sh_front[1] + H * 0.22)
        ef = (sh_front[0] + f * H * 0.11, sh_front[1] + H * 0.11)

    draw_thick_curve(draw, quad_bezier(sh_front, ef, hf), limb_w, INK)

    if hold_blueprint:
        # Rolled paper bridge blueprint scroll held in front hand!
        bx, by = hf[0], hf[1]
        scroll = [
            (bx - f * H * 0.04, by - H * 0.15),
            (bx + f * H * 0.12, by - H * 0.18),
            (bx + f * H * 0.06, by + H * 0.10),
            (bx - f * H * 0.10, by + H * 0.13),
        ]
        draw.polygon(scroll, fill=(236, 246, 255, 255), outline=INK)
        draw.line(scroll + [scroll[0]], fill=INK, width=max(2, outline_w // 2))
        # Blue drafting stripe
        draw.line([(bx - f * H * 0.03, by - H * 0.04), (bx + f * H * 0.06, by - H * 0.06)],
                  fill=(44, 122, 224, 255), width=max(3, outline_w // 2))

    # Optional whole-body rotation (e.g. Captain tumbling headfirst / kid swinging!)
    if abs(body_tilt_deg) > 0.5:
        img = img.rotate(body_tilt_deg, resample=Image.Resampling.BICUBIC, center=(cx, torso_cy))

    # Crisp 2x Lanczos downscale to target pixel resolution
    out_w = max(16, cw // ss)
    out_h = max(16, ch // ss)
    final_pil = img.resize((out_w, out_h), Image.Resampling.LANCZOS)
    return np.array(final_pil), (cx / ss), (foot_y / ss)


