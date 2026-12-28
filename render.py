"""The Marching Bridge (Hybrid: Claude 3D World & Camera + Gemini 2.5D Characters & Sunlit Lighting).
Deterministic per frame so all 20 parallel GitHub Actions chunks stitch seamlessly."""
import bpy, bmesh, math, random, sys, os, argparse, json, time
from mathutils import Vector, Euler, Matrix
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gchar import render_character_rgba
from gfx import (
    apply_cinematic_post,
    draw_reference_caption,
    make_stylized_cloud_rgba,
    make_bicorn_hat_rgba,
    make_signboard_rgba,
)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "fonts", "Lato-Black.ttf")
FPS = 30
TOTAL = 601
PI = math.pi

ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="0-600")
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--out", default="frames")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
random.seed(7)

# ---------------- materials (calibrated linear albedos for sunlit Standard daytime look) ----------------
MATS = {}
HAZE = (0.56, 0.82, 1.0)


def mat(name, col, col2=None, scale=4.0, rough=0.72, bump=0.22, emit=0.0,
        haze=True, stretch=(1, 1, 1), metal=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = nt.nodes.new
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Base Color"].default_value = (*col, 1)
    colsock = None
    if col2 or bump:
        tc = N("ShaderNodeTexCoord")
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        L(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 5
        nz.inputs["Roughness"].default_value = 0.65
        L(mp.outputs["Vector"], nz.inputs["Vector"])
        if col2:
            r = N("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position = 0.36
            r.color_ramp.elements[0].color = (*col2, 1)
            r.color_ramp.elements[1].position = 0.66
            r.color_ramp.elements[1].color = (*col, 1)
            L(nz.outputs["Fac"], r.inputs["Fac"])
            L(r.outputs["Color"], b.inputs["Base Color"])
            colsock = r.outputs["Color"]
        if bump:
            bu = N("ShaderNodeBump")
            bu.inputs["Strength"].default_value = bump
            bu.inputs["Distance"].default_value = 0.07
            L(nz.outputs["Fac"], bu.inputs["Height"])
            L(bu.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Strength"].default_value = emit
        b.inputs["Emission Color"].default_value = (*col, 1)
        if colsock:
            L(colsock, b.inputs["Emission Color"])
    if haze:
        cd = N("ShaderNodeCameraData")
        mr = N("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 28.0
        mr.inputs["From Max"].default_value = 145.0
        mr.inputs["To Max"].default_value = 0.78
        L(cd.outputs["View Distance"], mr.inputs["Value"])
        em = N("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*HAZE, 1)
        em.inputs["Strength"].default_value = 0.92
        mx = N("ShaderNodeMixShader")
        L(mr.outputs["Result"], mx.inputs["Fac"])
        L(b.outputs["BSDF"], mx.inputs[1])
        L(em.outputs["Emission"], mx.inputs[2])
        L(mx.outputs["Shader"], out.inputs["Surface"])
    MATS[name] = m
    return m


# ---------------- mesh helpers ----------------
def link(o, parent=None):
    SC.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, parent=None):
    return link(bpy.data.objects.new(name, None), parent)


def mesh_from_bm(bm, name, material, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = smooth
    return me


CACHE = {}


def box_mesh(sx, sy, sz, material, bev=0.03):
    key = ("box", round(sx, 3), round(sy, 3), round(sz, 3), material.name, bev)
    if key not in CACHE:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
        if bev:
            bmesh.ops.bevel(
                bm, geom=bm.edges[:], offset=min(bev, min(sx, sy, sz) * 0.3),
                segments=2, affect="EDGES", profile=0.5,
            )
        CACHE[key] = mesh_from_bm(bm, "box", material, smooth=False)
    return CACHE[key]


def sphere_mesh(r, material, seg=28, squash=(1, 1, 1)):
    key = ("sph", r, material.name, seg, squash)
    if key not in CACHE:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
        bmesh.ops.scale(bm, vec=squash, verts=bm.verts)
        CACHE[key] = mesh_from_bm(bm, "sph", material)
    return CACHE[key]


def cone_mesh(r1, r2, h, material, seg=24, bev=0.0):
    key = ("cone", r1, r2, h, material.name, seg, bev)
    if key not in CACHE:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
        if bev:
            edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.8]
            bmesh.ops.bevel(bm, geom=edges, offset=bev, segments=4, affect="EDGES", profile=0.5)
        CACHE[key] = mesh_from_bm(bm, "cone", material)
    return CACHE[key]


def torus_mesh(R, r, material, seg_u=36, seg_v=10):
    bm = bmesh.new()
    verts = []
    for i in range(seg_u):
        a = 2 * PI * i / seg_u
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(seg_v):
            b = 2 * PI * j / seg_v
            cb, sb = math.cos(b), math.sin(b)
            ring.append(bm.verts.new(((R + r * cb) * ca, r * sb, (R + r * cb) * sa)))
        verts.append(ring)
    for i in range(seg_u):
        for j in range(seg_v):
            bm.faces.new((
                verts[i][j], verts[(i + 1) % seg_u][j],
                verts[(i + 1) % seg_u][(j + 1) % seg_v], verts[i][(j + 1) % seg_v],
            ))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bm(bm, "torus", material)


def obj(me, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), name="o"):
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    return link(o, parent)


def tube(points, radius, material, parent=None):
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.resolution_u = 10
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.materials.append(material)
    return link(bpy.data.objects.new("tube", cu), parent)


def set_tube(o, points):
    for bp, p in zip(o.data.splines[0].bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"


# ---------------- characters: Gemini 2x-supersampled 2D art on upright 3D billboards ----------------
CAM_POS = [Vector((0, -10, 2))]
IMAGES = {}
IMG_ORDER = []
IMG_COUNTER = [0]


def picture_material(key, rgba, cast_shadow=True):
    """Unlit sRGB-exact material that renders crisp 2D artwork and optionally casts a true cutout shadow."""
    h, w = rgba.shape[:2]
    img = bpy.data.images.new(key, w, h, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set((rgba[::-1].astype(np.float32) / 255.0).ravel())
    img.pack()
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    N = nt.nodes.new
    L = nt.links.new
    tx = N("ShaderNodeTexImage")
    tx.image = img
    tx.extension = "CLIP"
    lp = N("ShaderNodeLightPath")
    em = N("ShaderNodeEmission")
    L(tx.outputs["Color"], em.inputs["Color"])
    if cast_shadow:
        L(lp.outputs["Is Camera Ray"], em.inputs["Strength"])
    else:
        em.inputs["Strength"].default_value = 1.0
    tr = N("ShaderNodeBsdfTransparent")
    mx = N("ShaderNodeMixShader")
    L(tx.outputs["Alpha"], mx.inputs["Fac"])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, img


def quad(name, w, h, ax, ay):
    """Flat quad in local XY with origin at fraction (ax, ay) from lower-left corner."""
    me = bpy.data.meshes.new(name)
    x0, y0 = -ax * w, -ay * h
    me.from_pydata([(x0, y0, 0), (x0 + w, y0, 0), (x0 + w, y0 + h, 0), (x0, y0 + h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(None)
    return me


def upright_billboard_rot(world_pos, cam_pos, roll_rad=0.0):
    """Cylindrical upright rotation: local +Y = world +Z (straight UP), local +Z points to camera XY."""
    dx = cam_pos.x - world_pos.x
    dy = cam_pos.y - world_pos.y
    yaw = math.atan2(dx, -dy)
    if abs(roll_rad) < 1e-5:
        return Euler((PI * 0.5, 0.0, yaw), "XYZ")
    R = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(PI * 0.5, 3, "X") @ Matrix.Rotation(roll_rad, 3, "Z")
    return R.to_euler("XYZ")


GUY_H = 1.98


class Guy:
    def __init__(self, role, key, scale=1.0):
        self.role = role
        self.H = GUY_H * scale
        self.root = empty(key)
        self.card = obj(quad(key, self.H * 1.45, self.H * 1.55, 0.5, 0.14), parent=self.root)
        self.card.material_slots[0].link = "OBJECT"
        self.px = 420
        self.expr = "deadpan"
        self.spec = dict(
            pose="idle", phase=0.0, facing=1, hat_pop=0.0,
            sweat=False, hold_blueprint=False, body_tilt_deg=0.0, mouth_open=0.0,
        )

    def place(self, pos, facing=None):
        self.root.location = pos
        if facing is not None:
            self.spec["facing"] = facing

    def pose(self, kind="idle", phase=0.0, **kw):
        self.spec.update(
            pose=kind, phase=phase, hat_pop=0.0, sweat=False,
            hold_blueprint=False, body_tilt_deg=0.0, mouth_open=0.0,
        )
        self.spec.update(kw)

    def show(self, expr):
        self.expr = expr

    def march(self, phase, facing=1, hat_pop=0.0, sweat=False):
        self.pose("march", (phase % 2.0) * PI, facing=facing, hat_pop=hat_pop, sweat=sweat)

    def refresh(self):
        sp = dict(self.spec)
        sp["phase"] = round(sp["phase"] % (4 * PI), 1)
        sp["hat_pop"] = round(sp["hat_pop"], 2)
        sp["mouth_open"] = round(sp["mouth_open"], 1)
        sp["body_tilt_deg"] = round(sp["body_tilt_deg"] / 2.0) * 2
        key = (self.role, self.expr, self.px) + tuple(sorted(sp.items()))
        if key not in IMAGES:
            rgba = render_character_rgba(self.role, self.px, expr=self.expr, **sp)[0]
            IMG_COUNTER[0] += 1
            IMAGES[key] = picture_material("g%d" % IMG_COUNTER[0], rgba, cast_shadow=True)
            IMG_ORDER.append(key)
        self.card.material_slots[0].material = IMAGES[key][0]


def prune_texture_cache(max_keep=85):
    """Keeps RAM bounded across frame loops by evicting oldest unused character materials."""
    if len(IMG_ORDER) <= max_keep:
        return
    in_use = {g.card.material_slots[0].material for g in EVERYONE if not g.card.hide_render}
    kept = []
    for k in IMG_ORDER:
        m, im = IMAGES[k]
        if len(IMG_ORDER) - len(kept) > 12 and m not in in_use and len(IMAGES) > max_keep:
            del IMAGES[k]
            bpy.data.materials.remove(m, do_unlink=True)
            bpy.data.images.remove(im, do_unlink=True)
        else:
            kept.append(k)
    IMG_ORDER[:] = kept


# ---------------- environment (Claude's 3D world with Gemini sunlit daytime palette) ----------------
WOOD = [
    mat("wood%d" % i, c, (c[0] * 0.48, c[1] * 0.44, c[2] * 0.38), 3.5, 0.68, 0.45, stretch=(1, 9, 9))
    for i, c in enumerate(((0.46, 0.22, 0.06), (0.37, 0.16, 0.045), (0.54, 0.28, 0.085)))
]
TIMBER = mat("timber", (0.20, 0.10, 0.042), (0.10, 0.05, 0.02), 4, 0.76, 0.45, stretch=(6, 6, 1))
STONE = [
    mat("stone%d" % i, c, (c[0] * 0.60, c[1] * 0.60, c[2] * 0.60), 5, 0.88, 0.72)
    for i, c in enumerate(((0.50, 0.45, 0.36), (0.42, 0.38, 0.31), (0.58, 0.52, 0.42)))
]
IRON = mat("iron", (0.12, 0.13, 0.16), (0.18, 0.11, 0.06), 11, 0.38, 0.28, metal=0.82)
IRON_HOT = mat("iron_hot", (0.95, 0.26, 0.04), (1.0, 0.65, 0.15), 8, 0.35, 0.2, emit=3.8, haze=False)
ROPE = mat("rope", (0.44, 0.30, 0.14), (0.24, 0.16, 0.07), 30, 0.88, 0.55)
GRASS = mat("grassground", (0.12, 0.40, 0.06), (0.06, 0.24, 0.035), 1.3, 0.94, 0.75)
BLADE = [
    mat("blade0", (0.14, 0.34, 0.04), rough=0.82, bump=0),
    mat("blade1", (0.24, 0.50, 0.06), rough=0.82, bump=0),
]
LEAF = [
    mat("leaf%d" % i, c, (c[0] * 0.45, c[1] * 0.55, c[2] * 0.45), 7, 0.74, 0.28)
    for i, c in enumerate(((0.05, 0.32, 0.04), (0.13, 0.42, 0.05), (0.04, 0.24, 0.06)))
]
ROCK = mat("rock", (0.28, 0.21, 0.15), (0.13, 0.10, 0.07), 0.8, 0.94, 0.95, stretch=(1, 1, 3))
PATH = mat("path", (0.38, 0.26, 0.14), (0.26, 0.18, 0.10), 2.5, 0.94, 0.65)
PULSE_GOLD = mat("pulse_gold", (1.0, 0.82, 0.18), rough=0.3, bump=0, emit=3.2, haze=False)
ARC_WHITE = mat("arc_white", (0.98, 0.99, 1.0), rough=0.4, bump=0, emit=1.6, haze=False)


def block(sx, sy, sz, m, loc, rot=(0, 0, 0), parent=None, bev=0.035):
    return obj(box_mesh(sx, sy, sz, m, bev), loc, parent, rot)


# Bridge deck: separate beveled planks so the standing wave travels smoothly through them
DECK_HALF = 12.0
planks = []
for i in range(60):
    y = -DECK_HALF + 0.2 + i * 0.4
    root = empty("pl")
    root.location = (0, y, -0.09)
    block(4.3 + random.uniform(-0.08, 0.08), 0.37, 0.16, WOOD[random.randrange(3)],
          (random.uniform(-0.03, 0.03), 0, 0), parent=root)
    for s in (-1, 1):
        obj(sphere_mesh(0.035, IRON, 8), (s * 1.85, 0, 0.085), root)
        if i % 4 == 0:
            block(0.13, 0.13, 1.0, TIMBER, (s * 2.12, 0, 0.55), parent=root)
            block(0.18, 0.18, 0.08, IRON, (s * 2.12, 0, 1.08), parent=root, bev=0.02)
    planks.append((root, y))
rails = [tube([(s * 2.12, -12 + i * 1.6, 0.9) for i in range(16)], 0.045, ROPE) for s in (-1, 1)]

# Limestone towers built from individual beveled stones
for ty in (-12.4, 12.4):
    for sx in (-2.75, 2.75):
        for r in range(17):
            z = -6.6 + r * 0.8
            w_st = 1.25 if r < 8 else 1.05
            for dx in ((-w_st / 4, w_st / 4) if r % 2 else (0,)):
                block((w_st / 2 if r % 2 else w_st) - 0.045, w_st - 0.03, 0.76,
                      STONE[random.randrange(3)], (sx + dx, ty, z), bev=0.09)
        block(1.4, 1.4, 0.25, STONE[1], (sx, ty, 7.05), bev=0.08)
        obj(cone_mesh(0.9, 0.05, 0.9, STONE[1], 4), (sx, ty, 7.6), rot=(0, 0, PI / 4))
    block(4.3, 0.5, 0.55, TIMBER, (0, ty, 5.4), bev=0.07)


# Interlocking 3D forged iron chain links along catenary curve
def link_mesh(material):
    bm = bmesh.new()
    R, r = 0.13, 0.038
    nu, nv = 20, 8
    verts = []
    for i in range(nu):
        a = 2 * PI * i / nu
        cx, cz = R * 0.72 * math.cos(a), R * math.sin(a) + (0.06 if math.sin(a) > 0 else -0.06)
        d = Vector((math.cos(a), 0, math.sin(a)))
        verts.append([
            bm.verts.new(
                Vector((cx, 0, cz))
                + d * (r * math.cos(2 * PI * j / nv))
                + Vector((0, r * math.sin(2 * PI * j / nv), 0))
            )
            for j in range(nv)
        ])
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((
                verts[i][j], verts[(i + 1) % nu][j],
                verts[(i + 1) % nu][(j + 1) % nv], verts[i][(j + 1) % nv],
            ))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bm(bm, "link", material)


LINK = link_mesh(IRON)


def chain_z(y):
    return 1.35 + 5.0 * (y / 12.4) ** 2


BY = 8.0
chains = {}
hot_links = []
for s in (-1, 1):
    lst = []
    y = -12.4
    n = 0
    while y < 12.4:
        o = obj(LINK)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = IRON
        lst.append((o, y, n))
        if s == 1 and abs(y - BY) < 0.35:
            hot_links.append(o)
        slope = 2 * 5.0 * y / (12.4 ** 2)
        y += 0.27 / math.sqrt(1 + slope * slope)
        n += 1
    chains[s] = lst

hangers = [
    (s, y, tube([(s * 2.35, y, 0), (s * 2.35, y, 1), (s * 2.35, y, 2)], 0.032, IRON))
    for s in (-1, 1) for y in [-10 + 2.0 * i for i in range(11)]
]
for s in (-1, 1):
    for ty, d in ((-12.4, -1), (12.4, 1)):
        tube([(s * 2.6, ty, 6.6), (s * 2.6, ty + d * 3, 2.9), (s * 2.6, ty + d * 6, 0.0)], 0.07, IRON)

# River banks, rocky cliffs, dirt approach path, grass tufts, stones, leafy trees, far hills
for d in (-1, 1):
    block(90, 50, 0.6, GRASS, (0, d * (12.6 + 25), -0.42), bev=0)
    block(4.2, 16, 0.08, PATH, (0, d * 20.4, -0.1), bev=0.02)
    for i in range(46):
        x = -34 + i * 1.5 + random.uniform(-0.3, 0.3)
        for k in range(4):
            if abs(x) < 3.6 and k < 1:
                continue
            o = obj(
                cone_mesh(1.25, 0.95, 2.1, ROCK, 7, 0.18),
                (x, d * (13.6 + random.uniform(-0.3, 0.5) - k * 0.14), -1.45 - k * 1.55),
                rot=(random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), random.uniform(0, 6)),
            )
            for p in o.data.polygons:
                p.use_smooth = False

blades = []
for k in (0, 1):
    bm = bmesh.new()
    for j in range(7):
        a = j * 0.9
        ox, oy = math.cos(a) * 0.05 * j / 3, math.sin(a) * 0.05 * j / 3
        h_bl = 0.22 + 0.04 * (j % 3)
        v = [
            bm.verts.new((ox - 0.018, oy, 0)),
            bm.verts.new((ox + 0.018, oy, 0)),
            bm.verts.new((ox + math.cos(a) * 0.09, oy + math.sin(a) * 0.09, h_bl)),
        ]
        bm.faces.new(v)
    blades.append(mesh_from_bm(bm, "tuft", BLADE[k], smooth=False))

for i in range(4200):
    d = -1 if i % 4 else 1
    x = random.uniform(-24, 24)
    if abs(x) < 2.4:
        continue
    y = d * (12.9 + abs(random.gauss(0, 8)))
    o = obj(blades[0 if random.random() < 0.7 else 1], (x, y, -0.13), rot=(0, 0, random.uniform(0, 6)))
    s_bl = random.uniform(0.7, 1.5)
    o.scale = (s_bl, s_bl, s_bl)

for i in range(160):
    d = random.choice((-1, 1))
    x = random.choice((-1, 1)) * random.uniform(2.7, 20)
    y = d * random.uniform(13, 34)
    s_rk = random.uniform(0.06, 0.25)
    o = obj(cone_mesh(1.0, 0.55, 0.9, ROCK, 6, 0.25), (x, y, -0.1), rot=(0, 0, random.uniform(0, 6)))
    o.scale = (s_rk, s_rk * 1.2, s_rk)


def leaf_cluster(m):
    bm = bmesh.new()
    rng_l = random.Random(m.name)
    for _ in range(230):
        p = Vector((rng_l.gauss(0, 1), rng_l.gauss(0, 1), rng_l.gauss(0, 1))).normalized() * rng_l.uniform(0.45, 1.0)
        a = Vector((rng_l.gauss(0, 1), rng_l.gauss(0, 1), rng_l.gauss(0, 1))).normalized() * 0.17
        b = a.orthogonal().normalized() * 0.08
        bm.faces.new([bm.verts.new(p + v) for v in (a, b, -a, -b)])
    return mesh_from_bm(bm, "leaves", m, smooth=False)


CLUSTERS = [leaf_cluster(m) for m in LEAF]
trees = [(-20, -17), (10.5, -24), (3.5, -33), (13, -15.5), (-16, -27)]
trees += [
    (-9, 17), (8, 19), (-15, 24), (14, 27), (-6, 33), (7, 36),
    (-24, 19), (22, 18), (-3.8, 44), (4.5, 46), (17, 40), (-18, 40),
]
for _ in range(26):
    trees.append((random.uniform(-70, 70), random.uniform(46, 62)))
for x, y in trees:
    h_tr = random.uniform(2.4, 3.6)
    obj(cone_mesh(0.26, 0.15, h_tr, TIMBER, 10), (x, y, h_tr / 2 - 0.2))
    cm = random.randrange(3)
    for _ in range(7):
        o = obj(
            CLUSTERS[cm],
            (x + random.uniform(-1, 1), y + random.uniform(-1, 1), h_tr + random.uniform(-0.3, 1.5)),
            rot=(random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)),
        )
        s_tr = random.uniform(0.9, 1.5)
        o.scale = (s_tr, s_tr, s_tr * 0.85)

for i in range(22):
    x = -130 + i * 12 + random.uniform(-4, 4)
    o = obj(sphere_mesh(1.0, GRASS, 24), (x, 95 + random.uniform(-12, 12), -6))
    o.scale = (random.uniform(12, 22), 10, random.uniform(10, 22))
    o = obj(sphere_mesh(1.0, GRASS, 24), (x, -100 + random.uniform(-12, 12), -6))
    o.scale = (random.uniform(12, 22), 10, random.uniform(8, 18))

for d in (-1, 1):
    for i in range(12):
        o = obj(cone_mesh(1.0, 0.4, 1.0, ROCK, 8, 0.1), (d * (34 + random.uniform(0, 8)), -55 + i * 10, -3))
        o.scale = (6, 7, random.uniform(5, 11))

# Wooden cargo crates at bridge approach
for x, y, s_cr in ((3.4, -14.2, 0.8), (4.2, -14.6, 0.65), (3.6, -15.2, 0.55), (-4.4, -16, 0.75)):
    block(s_cr, s_cr, s_cr, WOOD[0], (x, y, s_cr / 2 - 0.12), (0, 0, random.uniform(-0.4, 0.4)), bev=0.05)
    for z_b in (0.14, s_cr - 0.14):
        block(s_cr + 0.03, s_cr + 0.03, 0.06, IRON, (x, y, z_b - 0.12), bev=0.01)

# Park A-frame swing set + resonance pulse rings & dashed white motion arc dots
SW = Vector((-11.5, -20.0, 0.0))
for s in (-1, 1):
    for d in (-1, 1):
        tube([
            SW + Vector((s * 2.7, d * 0.9, -0.1)),
            SW + Vector((s * 2.55, d * 0.42, 1.8)),
            SW + Vector((s * 2.4, 0, 3.6)),
        ], 0.1, TIMBER)
tube([SW + Vector((-2.65, 0, 3.6)), SW + Vector((0, 0, 3.6)), SW + Vector((2.65, 0, 3.6))], 0.11, TIMBER)
ropes = [tube([(0, 0, 0), (0, 0, 1), (0, 0, 2)], 0.028, ROPE) for _ in range(2)]
seat = empty("seat")
block(0.95, 0.42, 0.09, WOOD[2], (0, 0, 0), parent=seat)

pulse_ring = obj(torus_mesh(0.55, 0.035, PULSE_GOLD), (0, -60, -40), name="pulse_ring")
pulse_ring.visible_shadow = False
arc_beads = []
for i in range(15):
    b_o = obj(sphere_mesh(0.042, ARC_WHITE, 10), (0, -60, -40), name="arc%d" % i)
    b_o.visible_shadow = False
    arc_beads.append(b_o)

# River rocks & bright foam collars
COLLAR_MAT = mat("collar", (0.76, 0.92, 0.96), rough=0.5, bump=0, emit=0.22)
for x, y, s_rk in (
    (-3.5, -7, 1.3), (2.6, -8.4, 0.9), (6.8, -5.5, 1.5), (-7, 1, 1.1),
    (9.5, 6, 1.4), (-2.5, 6.5, 0.8), (1.2, -3.2, 0.7), (12, -1, 1.0),
):
    o = obj(cone_mesh(1.25, 0.95, 2.1, ROCK, 7, 0.18), (x, y, -6.0),
            rot=(random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6)))
    o.scale = (s_rk * 0.8, s_rk * 0.8, s_rk * 0.75)
    for p_ in o.data.polygons:
        p_.use_smooth = False
    for k in range(48):
        a = k / 48 * 2 * PI
        d_c = obj(sphere_mesh(0.085, COLLAR_MAT, 8), (x + math.cos(a) * s_rk * 1.05, y + math.sin(a) * s_rk * 1.05, -5.97))
        d_c.scale = (random.uniform(0.6, 1.6), random.uniform(0.6, 1.6), 0.12)


# Vibrant sunlit turquoise-azure river water
def build_water():
    nx, ny = 110, 80
    bm = bmesh.new()
    xs = np.linspace(-40, 40, nx)
    ys = np.linspace(-16, 16, ny)
    vs = [[bm.verts.new((x, y, 0)) for x in xs] for y in ys]
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    m = mat("water", (0.024, 0.34, 0.72), (0.010, 0.20, 0.52),
            rough=0.42, bump=0.28, scale=0.5, stretch=(1, 2.2, 1), emit=0.24)
    me = mesh_from_bm(bm, "water", m)
    obj(me, (0, 0, -6.0))
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    return me, co.reshape(-1, 3).copy()


WATER, WCO = build_water()
DASH = mat("dash", (0.62, 0.92, 1.0), rough=0.5, bump=0, emit=0.82)
drng = random.Random(9)
dashes = []
for _ in range(260):
    o = obj(box_mesh(1.0, 0.08, 0.02, DASH, 0.0))
    o.visible_shadow = False
    dashes.append((o, drng.uniform(-30, 30), drng.uniform(-12, 12), drng.uniform(0.4, 1.6), drng.uniform(0.35, 1.15)))

FOAM = mat("foam", (0.90, 0.96, 0.99), rough=0.45, bump=0, emit=0.40)
drops = []
rng = random.Random(3)
for _ in range(420):
    o = obj(sphere_mesh(1.0, FOAM, 10), (0, 0, -50))
    o.scale = (0, 0, 0)
    a = rng.uniform(0, 2 * PI)
    sp = rng.uniform(0.45, 3.8)
    drops.append((o, a, sp, rng.uniform(2.2, 11.0), rng.uniform(0.025, 0.09)))

SPARK = mat("spark", (1.0, 0.62, 0.14), rough=0.4, bump=0, emit=4.8, haze=False)
sparks = []
for _ in range(56):
    o = obj(sphere_mesh(1.0, SPARK, 8), (0, 0, -50))
    o.scale = (0, 0, 0)
    o.visible_shadow = False
    d = Vector((rng.uniform(-0.35, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(-0.6, 1.0))).normalized() * rng.uniform(1.6, 5.8)
    sparks.append((o, d))

DUST = mat("dust", (0.68, 0.54, 0.36), rough=1.0, bump=0, haze=False)
dust = []
for _ in range(36):
    o = obj(sphere_mesh(1.0, DUST, 12), (0, 0, -50))
    o.scale = (0, 0, 0)
    dust.append((o, rng.uniform(-2.0, 2.0), rng.uniform(-1.2, 1.2), rng.uniform(0, 1)))

# ---------------- cast ----------------
engineer = Guy("engineer", "eng", 1.0)
captain = Guy("captain", "cap", 1.08)
soldiers = [Guy("soldier", "s%02d" % i, 0.99) for i in range(30)]
pusher = Guy("kid_push", "push", 0.88)
kid = Guy("kid_swing", "swing", 0.84)
EVERYONE = [engineer, captain, pusher, kid] + soldiers


# ---------------- Gemini comedy signboards & bobbing Captain hat ----------------
def signboard(name, lines, w_board, bg_col=(244, 214, 140), text_col=(176, 28, 24),
              border_col=(88, 56, 28), pole_h=2.0):
    root = empty(name)
    h_board = w_board * 350.0 / 640.0
    card = obj(quad(name, w_board, h_board, 0.5, 0.5), parent=root)
    card.material_slots[0].link = "OBJECT"
    rgba = make_signboard_rgba(lines, bg_col=bg_col, text_col=text_col, border_col=border_col, font_path=FONT_PATH)
    card.material_slots[0].material = picture_material(name, rgba, cast_shadow=True)[0]
    obj(cone_mesh(0.055, 0.055, pole_h, TIMBER, 10), (0, 0.0, -h_board * 0.45 - pole_h * 0.5), root)
    return root, card


walk_sign = signboard("walk", ["WALK", "BADLY!"], 1.15,
                      bg_col=(244, 214, 140), text_col=(176, 28, 24), border_col=(88, 56, 28), pole_h=2.2)
cap_sign = signboard("capacity", ["CAPACITY:", "1,000 MEN"], 1.22,
                     bg_col=(242, 202, 86), text_col=(38, 24, 14), border_col=(118, 86, 24), pole_h=2.2)

hat_root = empty("cap_hat")
hat_card = obj(quad("cap_hat", 0.92, 0.92, 0.5, 0.32), parent=hat_root)
hat_card.material_slots[0].link = "OBJECT"
hat_card.material_slots[0].material = picture_material("cap_hat_mat", make_bicorn_hat_rgba(260), cast_shadow=False)[0]
hat_card.visible_shadow = False
hat_root.location = (0, -60, -40)

# ---------------- bright sunlit daytime sky & zero-halo cel clouds ----------------
w = bpy.data.worlds.new("w")
SC.world = w
w.use_nodes = True
nt = w.node_tree
N = nt.nodes.new
L = nt.links.new
tc = N("ShaderNodeTexCoord")
sep = N("ShaderNodeSeparateXYZ")
L(tc.outputs["Generated"], sep.inputs[0])
ramp = N("ShaderNodeValToRGB")
e = ramp.color_ramp.elements
e[0].position = 0.0
e[0].color = (*HAZE, 1)
e[1].position = 0.20
e[1].color = (0.095, 0.45, 0.94, 1.0)
el = ramp.color_ramp.elements.new(0.62)
el.color = (0.015, 0.20, 0.82, 1.0)
L(sep.outputs["Z"], ramp.inputs["Fac"])
bg = nt.nodes["Background"]
L(ramp.outputs[0], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.12

CLOUD_MAT, _ = picture_material("cloud", make_stylized_cloud_rgba(560, 320), cast_shadow=False)
crng = random.Random(21)
for i in range(44):
    a = i / 44.0 * 2 * PI + crng.uniform(-0.06, 0.06)
    d_c = crng.uniform(225, 268)
    z_c = crng.uniform(22, 118)
    s_c = crng.uniform(25, 48)
    c_ = obj(quad("cl%d" % i, s_c, s_c * 320.0 / 560.0, 0.5, 0.5), (math.cos(a) * d_c, math.sin(a) * d_c, z_c))
    c_.material_slots[0].link = "OBJECT"
    c_.material_slots[0].material = CLOUD_MAT
    c_.rotation_euler = upright_billboard_rot(c_.location, Vector((0, 0, 0)))
    c_.visible_shadow = False


def lamp(kind, energy, color, size=1.0):
    l = bpy.data.lights.new("l", kind)
    l.energy = energy
    l.color = color
    if kind == "AREA":
        l.size = size
    if kind == "SUN":
        l.angle = math.radians(1.8)
    return link(bpy.data.objects.new("l", l))


def aim(o, pos, target):
    o.location = pos
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


sun = lamp("SUN", 3.1, (1.0, 0.96, 0.86))
fill = lamp("SUN", 0.95, (0.64, 0.84, 1.0))
aim(fill, (-10, -6, 9), (0, 0, 0))
key = lamp("AREA", 18, (1.0, 0.96, 0.88), 1.8)
rim = lamp("AREA", 24, (1.0, 0.94, 0.78), 1.2)

cam = bpy.data.cameras.new("c")
cam.sensor_fit = "VERTICAL"
cam.sensor_height = 36
cam_o = link(bpy.data.objects.new("c", cam))
SC.camera = cam_o

# ---------------- timeline (exact word-synced cuts from words.json) ----------------
CUTS = [0.0, 2.56, 4.24, 6.08, 7.68, 10.24, 12.0, 14.64, 17.44, 18.64, 20.04]
STEP = 0.48


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def ramp01(t, a, b):
    return smooth((t - a) / (b - a))


def deck_offset(y, t):
    edge = max(0.0, 1 - (y / DECK_HALF) ** 2)
    if t < 10.9 or (14.64 <= t < 17.44):
        return 0.0
    amp = 0.08 + 0.76 * ramp01(t, 12.0, 14.6)
    if t >= 17.44:
        amp = 0.64 * math.exp(-max(t - 17.9, 0) * 1.6)
    z = amp * edge * math.sin(2 * PI * (t - 11.12) / (2 * STEP) - y * 0.22)
    if t > 17.9:
        z -= 3.4 * ramp01(t, 17.9, 19.4) * edge
    return z


def deck_roll(y, t):
    if t <= 17.9:
        return 0.0
    return 0.75 * ramp01(t, 17.9, 19.0) * max(0.0, 1 - (y / DECK_HALF) ** 2)


def deck_point(x, y, t):
    roll = deck_roll(y, t)
    return Vector((x * math.cos(roll), y, deck_offset(y, t) - x * math.sin(roll)))


def break_reach(y):
    return max(0.0, 1 - (BY - y) / 14) if y < BY else max(0.0, (12.4 - y) / (12.4 - BY))


def update_bridge(t):
    for root, y in planks:
        root.location = (0, y, -0.09 + deck_offset(y, t))
        slope = (deck_offset(y + 0.2, t) - deck_offset(y - 0.2, t)) / 0.4
        root.rotation_euler = (math.atan(slope), deck_roll(y, t), 0)
    for s, rail in zip((-1, 1), rails):
        set_tube(rail, [deck_point(s * 2.12, -12 + i * 1.6, t) + Vector((0, 0, 0.9)) for i in range(16)])

    broken = t >= 17.84
    split = 1 - (1 - min(max((t - 17.84) / 0.8, 0), 1)) ** 2
    fall2 = ramp01(t, 18.25, 19.1)

    is_hot = 17.52 <= t <= 18.08
    for o in hot_links:
        o.material_slots[0].material = IRON_HOT if is_hot else IRON

    for s, lst in chains.items():
        for o, y, n in lst:
            z = chain_z(y) + 0.55 * deck_offset(y, t) * (1 - (y / 12.4) ** 2)
            slope = 2 * 5.0 * y / (12.4 ** 2)
            p = Vector((s * 2.35, y, z))
            ang = -math.atan(slope)
            if s == 1 and broken:
                side = -1 if y < BY else 1
                reach = break_reach(y)
                p.z -= fall2 * (3.6 * reach ** 1.5) + split * 0.15 * reach
                p.y += side * split * 1.3 * reach
                p.x += split * 0.35 * reach
                ang += side * split * 0.8 * reach
            elif s == 1 and 17.44 <= t < 17.84 and abs(y - BY) < 1.2:
                vib = 0.03 * ramp01(t, 17.44, 17.84)
                p.x += math.sin(t * 95.0 + n) * vib
                p.z += math.cos(t * 105.0 + n) * vib
            o.location = p
            o.rotation_mode = "ZXY"
            o.rotation_euler = (math.atan(slope) - PI / 2 + (ang + math.atan(slope)), 0, (n % 2) * PI / 2)

    for s, y, h_rod in hangers:
        top = chain_z(y) + 0.55 * deck_offset(y, t) * (1 - (y / 12.4) ** 2)
        if s == 1 and broken:
            top -= fall2 * 3.6 * break_reach(y) ** 1.5
        a = deck_point(s * 2.15, y, t)
        a.z -= 0.1
        b = Vector((s * 2.35, y, max(top, a.z + 0.15)))
        set_tube(h_rod, [a, (a + b) / 2, b])


SPLASH = Vector((5.6, 1.0, -6.0))


def update_water(t):
    for o, x0, y0, ln, sp in dashes:
        x = (x0 + t * sp + 30) % 60 - 30
        o.location = (x, y0, -5.78)
        o.scale = (ln, 1, 1)
    co = WCO.copy()
    x, y = co[:, 0], co[:, 1]
    co[:, 2] = (
        0.09 * np.sin(x * 0.9 + t * 1.7)
        + 0.07 * np.sin(y * 1.6 - t * 2.3 + x * 0.3)
        + 0.04 * np.sin((x + y) * 2.7 + t * 3.1)
    )
    if t > 19.5:
        d = np.hypot(x - SPLASH.x, y - SPLASH.y)
        r = (t - 19.5) * 5.0
        co[:, 2] += 0.58 * np.exp(-((d - r) / 0.6) ** 2) * math.exp(-(t - 19.5) * 1.5)
    WATER.vertices.foreach_set("co", co.ravel())
    WATER.update()


def approach_slot(i):
    col = i % 6
    row = i // 6
    x = (-2.8, -1.95, -1.1, 1.1, 1.95, 2.8)[col]
    return Vector((x, -14.0 - row * 1.25, -0.08))


def bridge_slot(i):
    col = i % 3
    row = i // 3
    return Vector(((col - 1) * 1.15, 4.0 - row * 1.3, 0))


def fall_point(u):
    start = Vector((4.6, 3.0, -0.9))
    p = start.lerp(SPLASH, u)
    p.z = start.z + (SPLASH.z - start.z) * (u * u) + 1.05 * math.sin(PI * u) * (1 - u)
    return p


def cast(t, shot):
    for g in EVERYONE:
        g.place(Vector((0, -60, -40)), facing=1)
        g.pose()
        g.show("deadpan")
    for root, _ in (walk_sign, cap_sign):
        root.location = (0, -60, -40)
    hat_root.location = (0, -60, -40)
    pulse_ring.location = (0, -60, -40)
    for b_o in arc_beads:
        b_o.location = (0, -60, -40)

    for g in soldiers:
        g.px = 420
    captain.px = engineer.px = 720

    if shot == 0:
        for i, g in enumerate(soldiers[:24]):
            x = (-1.15, 0.35, 1.35)[i % 3] + (0.20 if (i // 3) % 2 else 0)
            y = -10.1 + (i // 3) * 1.25
            g.place(Vector((x, y, 0)), facing=-1 if i % 2 else 1)
            if i < 3:
                g.pose("clumsy", t * 6.5 + i * 2.1,
                       hat_pop=abs(math.sin(t * 5.0 + i)) * 0.28, sweat=True)
                g.show("clumsy")
            else:
                g.pose("idle")
                g.show("determined")
        push = ramp01(t, 0.15, 0.65)
        engineer.place(Vector((-0.82, -11.4, 0)), facing=1)
        engineer.pose("point" if push > 0.45 else "idle", hold_blueprint=True, sweat=(t > 1.35))
        engineer.show("deadpan")
        walk_sign[0].location = (0.85, -11.2, 1.92)

    elif shot == 1:
        engineer.place(Vector((-0.65, -11.2, 0)), facing=1)
        engineer.pose("flail", t * 3.5, sweat=True)
        engineer.show("shock")
        captain.place(Vector((1.55, -12.1, 0)), facing=-1)
        captain.pose("idle")
        captain.show("smug")

    elif shot == 2:
        base = -13.0 + (t - 4.24) * 0.75
        ph = (t - 4.24) / STEP
        for i, g in enumerate(soldiers):
            p = approach_slot(i)
            p.y += (t - 4.24) * 0.75
            g.place(p, facing=1)
            g.march(ph, facing=1)
            g.show("determined")
        captain.place(Vector((0, base, -0.08)), facing=1)
        captain.march(ph, facing=1)
        captain.show("determined")

    elif shot == 3:
        ph = (t - 6.08) / STEP
        for i, g in enumerate(soldiers[:18]):
            p = bridge_slot(i)
            g.place(Vector((p.x, p.y - 3.0 + (t - 6.08) * 0.7, 0)), facing=1)
            g.march(ph, facing=1)
            g.show("determined")

    elif shot == 4:
        for i, g in enumerate(soldiers):
            p = approach_slot(i)
            p.y -= 2.5
            g.place(p, facing=1)
            g.pose()
            g.show("laugh" if t > 8.8 and i % 3 == 0 else "determined")
        laughing = t < 8.64 or t > 9.75
        captain.place(Vector((0.0, -12.6, 0)), facing=1)
        captain.px = 1040
        if laughing:
            mouth = 0.5 + 0.5 * math.sin(t * 14.0)
            captain.pose("laugh", t * 7.5, mouth_open=mouth, facing=1)
            captain.show("laugh")
        else:
            captain.pose("point", facing=-1)
            captain.show("smug")
        engineer.place(Vector((-1.05, -13.2, 0)), facing=-1)
        engineer.pose("idle", hold_blueprint=True, sweat=True, facing=-1)
        engineer.show("deadpan")
        cap_sign[0].location = (1.02, -13.1, 1.82)

    elif shot in (5, 6, 8, 9):
        phase = (t - 11.12) / STEP
        adv = (min(t, 17.84) - 10.24) * 0.55
        bounce_u = ramp01(t, 12.0, 14.6)

        def on_deck(g, x, y, i, is_cap=False):
            p = deck_point(x, y, t)
            if t > 18.0:
                slide = ramp01(t, 18.0 + (i % 5) * 0.08, 19.6)
                p.x += slide * 1.9
                p.z -= slide * slide * 0.2
            g.place(p, facing=1)
            if t < 17.84:
                wave_peak = max(0.0, math.sin(2 * PI * (t - 11.12) / (2 * STEP) - y * 0.22 - 0.35))
                hp = bounce_u * wave_peak * 0.72 if shot == 6 else 0.0
                sw = (t > 12.7)
                if shot == 6 and t > 13.7:
                    g.pose("flail", t * 7.5 + i * 0.8, hat_pop=hp, sweat=True, facing=1)
                    g.show("panic")
                else:
                    g.march(phase, facing=1, hat_pop=hp, sweat=sw)
                    if is_cap and shot == 5 and t < 11.5:
                        g.show("smug")
                    else:
                        g.show("determined" if t < 12.5 else ("shock" if (i % 2 == 0 or t > 13.2) else "determined"))
            else:
                g.pose("flail", round((t * 9 + i % 3) % 6, 1), hat_pop=0.65, sweat=True, facing=1)
                g.show("panic")

        for i, g in enumerate(soldiers[:27]):
            p = bridge_slot(i)
            on_deck(g, p.x, p.y + adv - 1.5, i)
        if shot != 9:
            on_deck(captain, 0.0, 5.3 + adv - 1.5, 1, is_cap=True)
        else:
            u = (t - 18.64) / (19.55 - 18.64)
            captain.px = 760
            if u < 1.0:
                captain.place(fall_point(u), facing=1)
                captain.pose("flail", t * 9.5, body_tilt_deg=-u * 145.0,
                             hat_pop=min(1.0, u * 1.1), sweat=True, facing=1)
                captain.show("panic")
            elif t > 19.70:
                rise = ramp01(t, 19.70, 19.96)
                captain.place(SPLASH + Vector((0, 0, -1.65 + 0.72 * rise + 0.05 * math.sin(t * 9))), facing=1)
                captain.pose("flail", t * 4.5, sweat=True, facing=1)
                captain.show("shock")
            if t > 19.62:
                hp_rise = ramp01(t, 19.62, 19.86)
                hat_root.location = SPLASH + Vector((-1.15, 0.35, -0.04 + 0.14 * hp_rise + 0.05 * math.sin(t * 6.0)))

    elif shot == 7:
        amp = 0.20 + 0.42 * ramp01(t, 14.9, 17.3)
        ang = amp * math.sin(2 * PI * (t - 16.08) / 1.12 - PI / 2)
        piv = SW + Vector((0, 0, 3.6))
        st = piv + Vector((math.sin(ang) * 2.55, 0, -math.cos(ang) * 2.55))
        seat.location = st
        seat.rotation_euler = (0, -ang, 0)
        for k, rp in enumerate(ropes):
            top = piv + Vector(((k * 2 - 1) * 0.42, 0, 0))
            bot = st + Vector(((k * 2 - 1) * 0.42 * math.cos(ang), 0, (k * 2 - 1) * 0.42 * math.sin(ang)))
            set_tube(rp, [top, (top + bot) / 2, bot])

        kid.px = pusher.px = 640
        kid.place(st + Vector((0, -0.22, -0.26 * kid.H)), facing=1)
        kid.pose("sit", body_tilt_deg=math.degrees(ang) * 0.85, facing=1)
        kid.show("happy")

        push = max(0.0, -math.sin(2 * PI * (t - 16.08) / 1.12 - PI / 2)) ** 3
        pusher.place(SW + Vector((-2.08 + 0.22 * push, -0.35, -0.08)), facing=1)
        pusher.pose("push", push * PI * 0.65, facing=1)
        pusher.show("happy")

        for i, b_o in enumerate(arc_beads):
            a_i = -amp + (2.0 * amp) * (i / float(len(arc_beads) - 1))
            b_o.location = piv + Vector((math.sin(a_i) * 2.55, 0.35, -math.cos(a_i) * 2.55))

        if push > 0.12:
            pulse_ring.location = st + Vector((-0.25, -0.28, 0.55))
            sc_p = 0.45 + 1.35 * push
            pulse_ring.scale = (sc_p, sc_p, sc_p)


def camera(t, shot):
    a, b = CUTS[shot], CUTS[shot + 1]
    u = (t - a) / (b - a)
    e = 0.65 * u + 0.35 * smooth(u)
    roll = 0.0
    dof = 0.0

    if shot == 0:
        p = lerp((0.9, -20.5, 5.4), (0.3, -16.8, 3.6), e)
        tg = lerp((0, -11.0, 1.4), (0, -11.0, 1.45), e)
        lens = 46
    elif shot == 1:
        p = lerp((6.6, -9.2, 4.6), (10.5, -6.0, 2.2), e)
        tg = lerp((0.2, -11.2, 1.3), (1.0, -4.0, -5.2), smooth(u * 1.15))
        lens = 34
        roll = 0.06 * math.sin(u * PI)
    elif shot == 2:
        base = -13.0 + (t - 4.24) * 0.75
        p = lerp((1.5, base + 5.4, 0.55), (0.6, base + 4.4, 0.90), e)
        tg = Vector((0, base - 0.7, 1.2))
        lens = 35
        roll = -0.05 + 0.03 * u
    elif shot == 3:
        p = lerp((7.0, -7.5, -0.6), (5.6, -1.5, 2.3), e)
        tg = lerp((2.2, -1.5, 1.3), (2.35, 4.0, 1.9), e)
        lens = 36
        dof = 1.6
        roll = -0.04 * (1 - u)
    elif shot == 4:
        punch = 0.10 * ramp01(t, 8.64, 8.95)
        p = lerp((0.55, -5.0, 2.15), (-0.15, -6.4, 2.15), e)
        tg = lerp((0, -12.6, 1.45), (0, -12.6, 1.50), e)
        lens = (42 + 4 * e) * (1 + punch * 0.35)
        dof = 0.65
    elif shot == 5:
        adv = (t - 10.24) * 0.55 + 3.8
        p = lerp((1.8, adv + 6.6, 0.95), (0.4, adv + 7.4, 2.75), e)
        tg = Vector((0, adv - 1.2, 1.25 - 0.18 * u))
        lens = 38
        roll = 0.025 * math.sin(t * PI / STEP)
    elif shot == 6:
        p = lerp((10.5, 9.5, 1.0), (13.5, 4.5, 2.4), e)
        tg = lerp((0, 1.0, 0.9), (0, -1.0, 0.5), e)
        lens = 40
        roll = 0.028 * math.sin(2 * PI * (t - 11.12) / (2 * STEP))
    elif shot == 7:
        p = SW + lerp((1.2, -13.2, 2.0), (-0.8, -12.0, 2.3), e)
        tg = SW + lerp((-0.55, 0, 1.55), (-0.45, 0, 1.65), e)
        lens = 48
    elif shot == 8:
        cz = chain_z(BY) + 0.55 * deck_offset(BY, t) * (1 - (BY / 12.4) ** 2)
        p = lerp((10.2, 4.7, cz - 0.05), (7.8, 5.9, cz - 0.35), e)
        tg = Vector((2.35, BY, cz - 0.55 * ramp01(t, 18.3, 18.64)))
        lens = 44
        dof = 0.7
        k = max(0.0, t - 17.84) if t >= 17.84 else 0.0
        if k:
            p += Vector((0, math.sin(k * 70), math.cos(k * 53))) * 0.15 * math.exp(-k * 6)
    else:
        c_at = fall_point(min(max((t - 18.64) / 0.91, 0), 1))
        tg = c_at + Vector((0, 0, 1.15))
        tg = tg.lerp(SPLASH + Vector((0, 0, 0.9)), ramp01(t, 19.5, 19.75))
        p = tg + lerp((7.4, -3.6, 1.0), (6.2, -3.0, 1.6), e)
        lens = 50
        dof = 0.45

    drift = Vector((math.sin(t * 1.9) * 0.022, math.cos(t * 1.4) * 0.018, math.sin(t * 2.3 + 1) * 0.016))
    cam_pos = p + drift
    aim(cam_o, cam_pos, tg)
    cam_o.rotation_euler.rotate_axis("Z", roll)
    cam.lens = lens
    CAM_POS[0] = cam_pos.copy()

    cam.dof.use_dof = dof > 0
    if dof:
        cam.dof.focus_distance = (p - tg).length
        cam.dof.aperture_fstop = dof

    d = (p - tg).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    aim(key, tg + d * 3.0 + side * 2.2 + Vector((0, 0, 2.2)), tg)
    aim(rim, tg - d * 2.4 - side * 1.6 + Vector((0, 0, 2.4)), tg + Vector((0, 0, 0.3)))
    sv = (d + side * 0.85)
    sv.z = 0
    sv = sv.normalized() + Vector((0, 0, 0.62))
    if shot in (2, 5):
        sv = Vector((0.75, 0.55, 0.68))
    aim(sun, sv * 10, (0, 0, 0))
    return tg


def effects(t):
    for o, a, sp, vz, r in drops:
        k = t - 19.54
        if k <= 0:
            o.scale = (0, 0, 0)
            continue
        p = SPLASH + Vector((math.cos(a) * sp * k, math.sin(a) * sp * k, vz * k - 11 * k * k))
        o.location = p
        s = r * max(0.0, 1 - k * 1.05) if p.z > -6.2 else 0.0
        o.scale = (s, s, s * 1.65)

    origin = Vector((2.4, BY, chain_z(BY) + 0.55 * deck_offset(BY, 17.84) * (1 - (BY / 12.4) ** 2)))
    for o, v in sparks:
        k = t - 17.84
        if k <= 0 or k > 0.72:
            o.scale = (0, 0, 0)
            continue
        o.location = origin + v * k + Vector((0, 0, -6.5 * k * k))
        s = 0.028 * (1 - k / 0.72)
        o.scale = (s, s, s * 2.1)

    for o, dx, dy, ph in dust:
        o.scale = (0, 0, 0)
        if 4.24 <= t < 6.08:
            k = ((t - 4.24) / STEP) % 1.0
            y = -13.0 + (t - 4.24) * 0.75
            o.location = (dx * 0.9, y - ph * 5 + dy * 0.2, -0.05 + k * 0.24 * ph)
            s = 0.08 * ph * math.sin(PI * min(k * 1.4, 1))
            o.scale = (s, s, s * 0.6)


def set_frame(f):
    t = f / FPS
    shot = max(i for i in range(10) if t >= CUTS[i] - 1e-6)
    update_bridge(t)
    update_water(t)
    if shot != 7:
        seat.location = SW + Vector((0, 0, 1.05))
        seat.rotation_euler = (0, 0, 0)
        for k, r in enumerate(ropes):
            x = (k * 2 - 1) * 0.42
            set_tube(r, [SW + Vector((x, 0, 3.6)), SW + Vector((x, 0, 2.3)), SW + Vector((x, 0, 1.05))])
    cast(t, shot)
    camera(t, shot)
    effects(t)

    cam_p = CAM_POS[0]
    for g in EVERYONE:
        if g.root.location.z > -30:
            g.card.rotation_euler = upright_billboard_rot(g.root.location, cam_p)
            g.card.hide_render = False
            g.refresh()
        else:
            g.card.hide_render = True

    for root, card in (walk_sign, cap_sign):
        if root.location.z > -30:
            card.rotation_euler = upright_billboard_rot(root.location, cam_p)
            card.hide_render = False
        else:
            card.hide_render = True

    if hat_root.location.z > -30:
        hat_card.rotation_euler = upright_billboard_rot(
            hat_root.location, cam_p, roll_rad=math.radians(math.sin(t * 5.0) * 11.0)
        )
        hat_card.hide_render = False
    else:
        hat_card.hide_render = True

    prune_texture_cache(max_keep=85)


# ---------------- word-locked captions & cinematic sunlit grade ----------------
WORDS = json.load(open(os.path.join(HERE, "words.json")))
captions = []
group = []
for n, (start, word) in enumerate(WORDS):
    group.append((start, word))
    end_of_phrase = word[-1] in ".,?!:"
    length = len(" ".join(w for _, w in group))
    nxt = len(WORDS[n + 1][1]) if n + 1 < len(WORDS) else 0
    if end_of_phrase or len(group) == 3 or length + nxt > 13 or n + 1 == len(WORDS):
        captions.append((group[0][0], " ".join(w for _, w in group)))
        group = []


def post(path, t):
    a = np.array(Image.open(path).convert("RGB"))
    snap_flash = max(0.0, 1.0 - (t - 17.84) / 0.14) * 0.58 if 17.84 <= t < 17.98 else 0.0
    bloom = 0.24 if (17.55 <= t <= 18.45) else 0.12
    apply_cinematic_post(
        a, sun_rays=0.18, bloom_strength=bloom, vignette=0.14,
        warm_shift=0.025, impact_flash=snap_flash,
    )
    active = [(s, c) for s, c in captions if s <= t + 0.02]
    if active:
        c_start, c_text = active[-1]
        pop_t = min(1.0, max(0.0, (t - c_start) / 0.14))
        draw_reference_caption(a, c_text, FONT_PATH, pop_t=pop_t)
    Image.fromarray(a).save(path)


# ---------------- Cycles render config ----------------
W = args.width
H = W * 16 // 9
r = SC.render
r.engine = "CYCLES"
r.resolution_x = W
r.resolution_y = H
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
r.use_persistent_data = False
r.fps = FPS

c = SC.cycles
c.device = "CPU"
c.samples = args.samples
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.03
c.use_denoising = True
c.denoiser = "OPENIMAGEDENOISE"
c.seed = 11
c.max_bounces = 5
c.diffuse_bounces = 2
c.glossy_bounces = 3
c.transparent_max_bounces = 48
c.sample_clamp_indirect = 4.0
c.caustics_reflective = False
c.caustics_refractive = False
SC.view_settings.view_transform = "Standard"
SC.view_settings.exposure = 0.0


def parse(spec):
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            step = 1
            if ":" in b:
                b, step = b.split(":")
            out += range(int(a), int(b) + 1, int(step))
        else:
            out.append(int(part))
    return out


os.makedirs(args.out, exist_ok=True)
for f in parse(args.frames):
    t0 = time.time()
    set_frame(f)
    path = os.path.abspath(os.path.join(args.out, "f%04d.png" % f))
    r.filepath = path
    bpy.ops.render.render(write_still=True)
    post(path, f / FPS)
    print("DONE frame %d in %.1fs" % (f, time.time() - t0), flush=True)
