import sys
sys.stdout.reconfigure(encoding="utf-8")
import math, random, os, argparse

random.seed(0)

import bpy, bmesh
from mathutils import Vector, Matrix, Euler

# ── arg parse ────────────────────────────────────────────────────────────────
ap = argparse.ArgumentParser()
ap.add_argument("--output", required=True)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
OUTPUT = args.output.replace("\\", "/")

# ── scene reset ──────────────────────────────────────────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.render.use_sequencer = False
try:
    bpy.context.preferences.addons["cycles"].preferences.compute_device_type = "NONE"
except Exception:
    pass
scene.cycles.device = "CPU"
scene.cycles.use_animated_seed = False
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120

# ── helpers ──────────────────────────────────────────────────────────────────
def new_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c

def link(obj, col):
    col.objects.link(obj)
    bpy.context.scene.collection.objects.unlink(obj) if obj.name in bpy.context.scene.collection.objects else None
    return obj

def apply_all(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)

def smooth_shade(obj):
    for p in obj.data.polygons:
        p.use_smooth = True

def bevel_obj(obj, width=0.002, segs=2):
    bpy.context.view_layer.objects.active = obj
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(30)

def shade_smooth_normals(obj):
    smooth_shade(obj)

# ── materials ─────────────────────────────────────────────────────────────────
def hex_to_lin(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    def s2l(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (s2l(r), s2l(g), s2l(b), 1.0)

def make_mat(name, hex_color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hex_to_lin(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

mat_steel    = make_mat("steel",    "#C7CCD1", 1.0,  0.34)
mat_graphite = make_mat("graphite", "#3A3E44", 0.85, 0.5)
mat_hub      = make_mat("hub",      "#14161A", 0.7,  0.42)
mat_blue     = make_mat("blue",     "#2F6BDB", 0.6,  0.28)
mat_pad      = make_mat("pad",      "#9AA0A6", 0.0,  0.8)

col = new_col("BrakeCaliper")

# ═══════════════════════════════════════════════════════════════════════════════
# ROTOR
# ═══════════════════════════════════════════════════════════════════════════════
ROTOR_OR = 0.180   # outer radius
ROTOR_T  = 0.032   # total thickness
VANE_H   = 0.010   # vane gap height each side → faces are T/2 - gap
FACE_T   = 0.008   # friction face thickness
VANE_T   = ROTOR_T - 2 * FACE_T  # vane section thickness
HAT_OR   = 0.080   # hat outer radius (hub join)
DRILL_R1  = 0.118  # inner drill ring radius
DRILL_R2  = 0.150  # outer drill ring radius
DRILL_RAD = 0.005  # drill hole radius (~10 mm diameter)
N_DRILL1  = 11     # holes in inner ring
N_DRILL2  = 11     # holes in outer ring
N_VANES  = 36      # radial vanes

def rotor_mesh():
    bm = bmesh.new()
    # segments for arcs
    seg = 96  # rotor circle segments

    def ring(r, z, segs=seg):
        return [bm.verts.new((r * math.cos(2*math.pi*i/segs),
                               z,
                               r * math.sin(2*math.pi*i/segs))) for i in range(segs)]

    # ── friction faces ────────────────────────────────────────────────────────
    # Top face (z = ROTOR_T/2 top)
    zt = ROTOR_T / 2
    zb = -ROTOR_T / 2
    # outer & inner rings of each face
    # top face
    ro_t_out = ring(ROTOR_OR, zt)
    ro_t_in  = ring(HAT_OR, zt)
    # bottom face
    ro_b_out = ring(ROTOR_OR, zb)
    ro_b_in  = ring(HAT_OR, zb)
    # middle rings for vane section
    zt_inner = zt - FACE_T
    zb_inner = zb + FACE_T
    ro_tm_out = ring(ROTOR_OR, zt_inner)
    ro_tm_in  = ring(HAT_OR,   zt_inner)
    ro_bm_out = ring(ROTOR_OR, zb_inner)
    ro_bm_in  = ring(HAT_OR,   zb_inner)

    # ── build faces ──────────────────────────────────────────────────────────
    def quad_ring(outer, inner, flip=False):
        n = len(outer)
        for i in range(n):
            ni = (i + 1) % n
            verts = [outer[i], outer[ni], inner[ni], inner[i]]
            if flip:
                verts = verts[::-1]
            bm.faces.new(verts)

    def cap_ring(verts, flip=False):
        n = len(verts)
        for i in range(1, n - 1):
            v = [verts[0], verts[i], verts[i+1]]
            if flip: v = v[::-1]
            bm.faces.new(v)

    # top face annulus
    quad_ring(ro_t_out, ro_t_in, flip=True)
    # top face outer wall
    quad_ring(ro_t_out, ro_tm_out, flip=False)
    # bottom face annulus
    quad_ring(ro_b_out, ro_b_in, flip=False)
    # bottom face outer wall (downward)
    quad_ring(ro_bm_out, ro_b_out, flip=False)

    # ── radial vanes between faces ────────────────────────────────────────────
    # vanes from hat_or to rotor_or - small gap
    vane_ir = HAT_OR + 0.005
    vane_or = ROTOR_OR - 0.004
    ang_half = math.pi / N_VANES * 0.3
    for i in range(N_VANES):
        a0 = 2 * math.pi * i / N_VANES - ang_half
        a1 = 2 * math.pi * i / N_VANES + ang_half
        # 4 verts per vane face (inner bottom, inner top, outer top, outer bottom)
        for r0, r1 in [(vane_ir, vane_or)]:
            p = [
                bm.verts.new((r0 * math.cos(a0), zt_inner, r0 * math.sin(a0))),
                bm.verts.new((r0 * math.cos(a1), zt_inner, r0 * math.sin(a1))),
                bm.verts.new((r1 * math.cos(a1), zt_inner, r1 * math.sin(a1))),
                bm.verts.new((r1 * math.cos(a0), zt_inner, r1 * math.sin(a0))),
                bm.verts.new((r0 * math.cos(a0), zb_inner, r0 * math.sin(a0))),
                bm.verts.new((r0 * math.cos(a1), zb_inner, r0 * math.sin(a1))),
                bm.verts.new((r1 * math.cos(a1), zb_inner, r1 * math.sin(a1))),
                bm.verts.new((r1 * math.cos(a0), zb_inner, r1 * math.sin(a0))),
            ]
            faces = [
                [p[0],p[1],p[2],p[3]],  # top
                [p[7],p[6],p[5],p[4]],  # bottom
                [p[0],p[4],p[5],p[1]],  # inner
                [p[3],p[2],p[6],p[7]],  # outer
                [p[0],p[3],p[7],p[4]],  # side a
                [p[1],p[5],p[6],p[2]],  # side b
            ]
            for f in faces:
                bm.faces.new(f)

    # outer rim wall — intentionally omitted to expose vented gap between friction faces

    bm.normal_update()
    mesh = bpy.data.meshes.new("rotor_mesh")
    bm.to_mesh(mesh)
    bm.free()
    return mesh

rotor_obj = bpy.data.objects.new("rotor", rotor_mesh())
col.objects.link(rotor_obj)
rotor_obj.data.materials.append(mat_steel)
shade_smooth_normals(rotor_obj)
apply_all(rotor_obj)

# ── boolean cross-drill holes — 2 concentric rings ──────────────────────────
_drill_idx = 0
for ring_r, ring_n in [(DRILL_R1, N_DRILL1), (DRILL_R2, N_DRILL2)]:
    for i in range(ring_n):
        angle = 2 * math.pi * i / ring_n
        x = ring_r * math.cos(angle)
        z = ring_r * math.sin(angle)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=10, radius=DRILL_RAD, depth=ROTOR_T + 0.006,
            location=(x, 0, z)
        )
        cyl = bpy.context.active_object
        cyl.rotation_euler = (math.pi/2, 0, 0)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        mod = rotor_obj.modifiers.new(f"drill_{_drill_idx}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cyl
        mod.solver = "FLOAT"
        bpy.context.view_layer.objects.active = rotor_obj
        bpy.ops.object.modifier_apply(modifier=f"drill_{_drill_idx}")
        bpy.data.objects.remove(cyl, do_unlink=True)
        _drill_idx += 1

# outer chamfer
bpy.context.view_layer.objects.active = rotor_obj
rotor_obj.select_set(True)
bevel_obj(rotor_obj, width=0.003, segs=2)
bpy.ops.object.modifier_apply(modifier="Bevel")
rotor_obj.select_set(False)

# ═══════════════════════════════════════════════════════════════════════════════
# HAT
# ═══════════════════════════════════════════════════════════════════════════════
HAT_IR = 0.038   # inner bore radius
HAT_H  = 0.038   # total height (axle depth)

def hat_mesh():
    bm = bmesh.new()
    seg = 64
    # stepped bell: outer flange at rotor face, narrowing inward
    # step 1: flange ring at rotor mid-plane
    r_flange = HAT_OR
    r_neck   = 0.055
    r_bore   = HAT_IR

    z_top   =  HAT_H / 2      # axle end
    z_step  =  0.010           # step down
    z_bot   = -ROTOR_T / 2    # rotor inner face level

    def ring(r, z): return [bm.verts.new((r*math.cos(2*math.pi*i/seg), z, r*math.sin(2*math.pi*i/seg))) for i in range(seg)]

    fl_out = ring(r_flange, z_bot)
    fl_in  = ring(r_neck,   z_bot)
    step_out = ring(r_neck,  z_bot + 0.012)
    step_in  = ring(r_bore + 0.008, z_bot + 0.012)
    top_out = ring(r_bore + 0.008, z_top)
    top_in  = ring(r_bore, z_top)

    def quad(a, b, flip=False):
        n = len(a)
        for i in range(n):
            ni = (i+1)%n
            v = [a[i],a[ni],b[ni],b[i]]
            if flip: v = v[::-1]
            bm.faces.new(v)

    # flange annulus (bottom face)
    quad(fl_out, fl_in, flip=False)
    # flange inner wall going up
    quad(fl_in, step_out, flip=True)
    # step annulus
    quad(step_out, step_in, flip=False)
    # neck wall going up
    quad(step_in, top_out, flip=True)
    # top annulus
    quad(top_out, top_in, flip=False)
    # top bore cap (disk)
    for i in range(1, seg-1):
        bm.faces.new([top_in[0], top_in[i], top_in[i+1]])
    # outer wall
    quad(fl_out, ring(r_flange, z_top + 0.004))

    bm.normal_update()
    mesh = bpy.data.meshes.new("hat_mesh")
    bm.to_mesh(mesh)
    bm.free()
    return mesh

hat_obj = bpy.data.objects.new("hat", hat_mesh())
col.objects.link(hat_obj)
hat_obj.data.materials.append(mat_hub)
shade_smooth_normals(hat_obj)
apply_all(hat_obj)

# ── hat bolts (rotor-hat joint, ~10 small bolts) ─────────────────────────────
bolt_objs = []
N_BOLTS_JOINT = 10
BOLT_R_CIRCLE = (HAT_OR + HAT_IR * 2) / 3 + 0.012
for i in range(N_BOLTS_JOINT):
    a = 2 * math.pi * i / N_BOLTS_JOINT
    x = BOLT_R_CIRCLE * math.cos(a)
    z = BOLT_R_CIRCLE * math.sin(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.004, depth=0.012,
                                         location=(x, -ROTOR_T/2 - 0.006, z))
    b = bpy.context.active_object
    b.name = f"bolt_joint_{i}"
    b.rotation_euler = (math.pi/2, 0, 0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    b.data.materials.append(mat_hub)
    shade_smooth_normals(b)
    col.objects.link(b)
    if b.name in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.unlink(b)
    bolt_objs.append(b)

# ── 6-bolt face pattern ───────────────────────────────────────────────────────
N_FACE_BOLTS = 6
FACE_BOLT_R  = HAT_IR + 0.010
face_bolt_objs = []
for i in range(N_FACE_BOLTS):
    a = 2 * math.pi * i / N_FACE_BOLTS
    x = FACE_BOLT_R * math.cos(a)
    z = FACE_BOLT_R * math.sin(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.003, depth=0.010,
                                         location=(x, HAT_H/2 + 0.002, z))
    b = bpy.context.active_object
    b.name = f"bolt_face_{i}"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    b.data.materials.append(mat_hub)
    shade_smooth_normals(b)
    col.objects.link(b)
    if b.name in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.unlink(b)
    face_bolt_objs.append(b)

# ═══════════════════════════════════════════════════════════════════════════════
# CALIPER
# positioned at ~2 o'clock = angle ~60° from +X
# ═══════════════════════════════════════════════════════════════════════════════
CAL_ANGLE   = math.radians(60)   # 2 o'clock position
CAL_DIST    = ROTOR_OR - 0.018   # radial center of caliper body
CAL_W       = 0.050   # half-width in Y (straddles rotor)
CAL_ARC     = math.radians(55)   # angular span of caliper body
CAL_H       = 0.060   # radial height of caliper block
BORE_R      = 0.018   # piston bore radius
PISTON_D    = 0.026   # piston depth (retracted)
N_PISTON    = 3       # pistons per side

def make_caliper_half(name, y_sign):
    """Build one caliper half as a simple box arc approximation."""
    bm = bmesh.new()
    seg = 16  # arc segments
    r_in  = CAL_DIST - CAL_H / 2
    r_out = CAL_DIST + CAL_H / 2
    a0 = CAL_ANGLE - CAL_ARC / 2
    a1 = CAL_ANGLE + CAL_ARC / 2
    y0 = y_sign * 0.004
    y1 = y_sign * CAL_W

    def arc_ring(r, y):
        return [bm.verts.new((r * math.cos(a0 + (a1-a0)*t/seg), y, r * math.sin(a0 + (a1-a0)*t/seg)))
                for t in range(seg+1)]

    in_bot  = arc_ring(r_in,  y0)
    out_bot = arc_ring(r_out, y0)
    in_top  = arc_ring(r_in,  y1)
    out_top = arc_ring(r_out, y1)

    for i in range(seg):
        bm.faces.new([in_bot[i],  in_bot[i+1],  in_top[i+1],  in_top[i]])   # inner wall
        bm.faces.new([out_bot[i+1], out_bot[i], out_top[i],   out_top[i+1]])  # outer wall
        bm.faces.new([in_bot[i+1],  out_bot[i+1], out_bot[i], in_bot[i]])     # rotor face
        bm.faces.new([in_top[i],    out_top[i], out_top[i+1], in_top[i+1]])   # outer face

    # end caps (only at the two arc endpoints)
    bm.faces.new([in_bot[0], out_bot[0], out_top[0], in_top[0]])
    bm.faces.new([in_top[seg], out_top[seg], out_bot[seg], in_bot[seg]])

    # blue accent bridge band (a raised strip around mid-arc at rotor gap face)
    # add slim band verts
    band_y = y_sign * 0.005
    band_y2 = y_sign * 0.007
    band_h = 0.004
    mid_a = (a0 + a1) / 2
    r_mid = (r_in + r_out) / 2
    for da in [-0.06, 0.06]:
        for r in [r_mid - band_h, r_mid + band_h]:
            for y in [band_y, band_y2]:
                bm.verts.new((r * math.cos(mid_a + da), y, r * math.sin(mid_a + da)))

    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat_graphite)
    shade_smooth_normals(obj)
    bevel_obj(obj, width=0.002, segs=2)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="Bevel")
    apply_all(obj)
    return obj

cal_inner = make_caliper_half("caliper_half_inner", +1)
cal_outer = make_caliper_half("caliper_half_outer", -1)

# ── blue accent band — bold anodized bridge on OUTER TOP of caliper ──────────
# Spans the full Y width of both caliper halves, sits proud of the outer radial
# face so it reads clearly from a front-right-elevated 3/4 camera.
bm = bmesh.new()
_r_cal_out   = CAL_DIST + CAL_H / 2          # outer radial face of caliper body
_band_r_in   = _r_cal_out - 0.003            # slightly sunk into outer face
_band_r_out  = _r_cal_out + 0.014            # 14 mm proud — bold ridge
_band_a0 = CAL_ANGLE - math.radians(20)
_band_a1 = CAL_ANGLE + math.radians(20)
_seg_b = 12
_band_y0 = -CAL_W                            # full Y span: -50 mm
_band_y1 =  CAL_W                            # full Y span: +50 mm

def _band_arc(r, y):
    return [bm.verts.new((r * math.cos(_band_a0 + (_band_a1 - _band_a0) * t / _seg_b),
                          y,
                          r * math.sin(_band_a0 + (_band_a1 - _band_a0) * t / _seg_b)))
            for t in range(_seg_b + 1)]

_bi0 = _band_arc(_band_r_in,  _band_y0)
_bo0 = _band_arc(_band_r_out, _band_y0)
_bi1 = _band_arc(_band_r_in,  _band_y1)
_bo1 = _band_arc(_band_r_out, _band_y1)
for i in range(_seg_b):
    bm.faces.new([_bi0[i],   _bo0[i],   _bo0[i+1], _bi0[i+1]])   # -Y face
    bm.faces.new([_bi1[i+1], _bo1[i+1], _bo1[i],   _bi1[i]])     # +Y face
    bm.faces.new([_bi0[i],   _bi0[i+1], _bi1[i+1], _bi1[i]])     # inner arc
    bm.faces.new([_bo0[i+1], _bo0[i],   _bo1[i],   _bo1[i+1]])   # outer arc (faces camera)
bm.faces.new([_bi0[0],       _bi1[0],       _bo1[0],       _bo0[0]])        # end cap a
bm.faces.new([_bo0[_seg_b],  _bo1[_seg_b],  _bi1[_seg_b],  _bi0[_seg_b]])  # end cap b
bm.normal_update()
band_mesh = bpy.data.meshes.new("blue_band_mesh")
bm.to_mesh(band_mesh)
bm.free()
blue_band = bpy.data.objects.new("caliper_blue_band", band_mesh)
col.objects.link(blue_band)
blue_band.data.materials.append(mat_blue)
shade_smooth_normals(blue_band)
apply_all(blue_band)

# ═══════════════════════════════════════════════════════════════════════════════
# PISTONS (3 inner + 3 outer)
# ═══════════════════════════════════════════════════════════════════════════════
piston_objs = []
for side_i, y_sign in enumerate([1, -1]):
    for j in range(N_PISTON):
        idx = side_i * N_PISTON + j + 1
        da  = (j - 1) * (CAL_ARC / (N_PISTON + 1))
        a   = CAL_ANGLE + da
        x   = CAL_DIST * math.cos(a)
        z   = CAL_DIST * math.sin(a)
        y   = y_sign * (ROTOR_T / 2 + 0.002)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=BORE_R, depth=PISTON_D,
            location=(x, y, z))
        p = bpy.context.active_object
        p.name = f"piston_{idx}"
        # orient along Y axis
        p.rotation_euler = (math.pi/2, 0, 0)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        p.data.materials.append(mat_steel)
        shade_smooth_normals(p)
        col.objects.link(p)
        if p.name in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.unlink(p)
        piston_objs.append(p)

# ═══════════════════════════════════════════════════════════════════════════════
# PADS
# ═══════════════════════════════════════════════════════════════════════════════
PAD_T = 0.010  # total pad thickness (backing + friction)
PAD_ARC = math.radians(50)
PAD_R_IN  = ROTOR_OR * 0.55
PAD_R_OUT = ROTOR_OR - 0.008

def make_pad(name, y_pos):
    bm = bmesh.new()
    seg = 20
    a0 = CAL_ANGLE - PAD_ARC/2
    a1 = CAL_ANGLE + PAD_ARC/2
    y0 = y_pos
    y1 = y_pos + math.copysign(PAD_T, y_pos)
    def arc(r, y):
        return [bm.verts.new((r*math.cos(a0+(a1-a0)*t/seg), y, r*math.sin(a0+(a1-a0)*t/seg))) for t in range(seg+1)]
    ri0 = arc(PAD_R_IN, y0)
    ro0 = arc(PAD_R_OUT, y0)
    ri1 = arc(PAD_R_IN, y1)
    ro1 = arc(PAD_R_OUT, y1)
    for i in range(seg):
        bm.faces.new([ri0[i], ro0[i], ro0[i+1], ri0[i+1]])
        bm.faces.new([ri1[i+1], ro1[i+1], ro1[i], ri1[i]])
        bm.faces.new([ri0[i], ri0[i+1], ri1[i+1], ri1[i]])
        bm.faces.new([ro0[i+1], ro0[i], ro1[i], ro1[i+1]])
    bm.faces.new([ri0[0], ri1[0], ro1[0], ro0[0]])
    bm.faces.new([ro0[seg], ro1[seg], ri1[seg], ri0[seg]])
    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat_pad)
    shade_smooth_normals(obj)
    apply_all(obj)
    return obj

pad_inner = make_pad("pad_inner", ROTOR_T/2 + 0.001)
pad_outer = make_pad("pad_outer", -(ROTOR_T/2 + 0.001))

# ═══════════════════════════════════════════════════════════════════════════════
# ANIMATIONS
# ═══════════════════════════════════════════════════════════════════════════════
scene.frame_end = 120

def insert_rot_y(obj, frame, angle_deg):
    obj.rotation_euler = Euler((0, math.radians(angle_deg), 0), 'XYZ')
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)

def get_fcurves(action):
    """Return fcurves regardless of Blender 4.x legacy or 5.x layered API."""
    try:
        return list(action.fcurves)  # legacy API (Blender <= 4.3)
    except AttributeError:
        pass
    # Blender 5.x layered API
    fcs = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                try:
                    for bag in strip.channelbags:
                        fcs.extend(bag.fcurves)
                except AttributeError:
                    pass
    except AttributeError:
        pass
    return fcs

def set_linear(obj, data_path="rotation_euler"):
    if obj.animation_data and obj.animation_data.action:
        for fc in get_fcurves(obj.animation_data.action):
            if data_path in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

# ── RUN animation (frames 1–120) ──────────────────────────────────────────────
# Rotor + hat + joint bolts: spin 360° in Y (axle axis)
spin_objs = [rotor_obj, hat_obj] + bolt_objs + face_bolt_objs
for obj in spin_objs:
    insert_rot_y(obj, 1,   0)
    insert_rot_y(obj, 120, 360)
    set_linear(obj)

# Pistons clamp ~2 mm toward rotor and back (sine over loop)
CLAMP_D = 0.002
for i, p in enumerate(piston_objs):
    side = 1 if i < N_PISTON else -1
    for fr in range(1, 121):
        t = (fr - 1) / 119.0
        delta = CLAMP_D * math.sin(2 * math.pi * t) * side
        p.location.y = delta
        p.keyframe_insert(data_path="location", index=1, frame=fr)
    if p.animation_data and p.animation_data.action:
        for fc in get_fcurves(p.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

# Ensure frame 1 == frame 120 for pistons (already sin-based, sin(0)==sin(2pi)==0)
# Pads: mirror piston clamp
for pad, y_sign in [(pad_inner, 1), (pad_outer, -1)]:
    for fr in range(1, 121):
        t = (fr - 1) / 119.0
        delta = CLAMP_D * math.sin(2 * math.pi * t) * y_sign
        pad.location.y = delta
        pad.keyframe_insert(data_path="location", index=1, frame=fr)
    if pad.animation_data and pad.animation_data.action:
        for fc in get_fcurves(pad.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

# ── NLA: bake Run action from frame 1..120 ────────────────────────────────────
def push_to_nla(obj, track_name, frame_start=1):
    if not obj.animation_data:
        return
    action = obj.animation_data.action
    if not action:
        return
    obj.animation_data.action = None
    track = obj.animation_data.nla_tracks.new()
    track.name = track_name
    strip = track.strips.new(track_name, frame_start, action)
    strip.action_frame_start = action.frame_range[0]
    strip.action_frame_end   = action.frame_range[1]

all_run_objs = spin_objs + piston_objs + [pad_inner, pad_outer]
for obj in all_run_objs:
    push_to_nla(obj, "Run", frame_start=1)

# ── EXPLODE animation (frames 1–48) ──────────────────────────────────────────
# assembled at frame1, exploded at frame48
EXPLODE_FRAMES = (1, 48)
f0, f1 = EXPLODE_FRAMES

def explode_kf(obj, loc_end, rot_end=(0,0,0), fr_start=1, fr_end=48):
    # assembled pose at fr_start
    obj.location = (0, 0, 0)
    obj.rotation_euler = Euler((0,0,0))
    obj.keyframe_insert("location", frame=fr_start)
    obj.keyframe_insert("rotation_euler", frame=fr_start)
    # exploded pose at fr_end
    obj.location = Vector(loc_end)
    obj.rotation_euler = Euler(rot_end)
    obj.keyframe_insert("location", frame=fr_end)
    obj.keyframe_insert("rotation_euler", frame=fr_end)
    # restore
    obj.location = (0,0,0)
    obj.rotation_euler = Euler((0,0,0))

# Rotor: slide along +Y (axle axis) 0.12 m
explode_kf(rotor_obj, (0, 0.12, 0))
# Hat: slide along -Y (opposite)
explode_kf(hat_obj,   (0, -0.10, 0))
for b in bolt_objs + face_bolt_objs:
    explode_kf(b, (0, -0.12, 0))
# Caliper halves: separate in Y and tilt
explode_kf(cal_inner, (0, 0.08, 0.04))
explode_kf(cal_outer, (0, -0.08, -0.04))
explode_kf(blue_band, (0, 0.10, 0.02))
# Pads: slide off rotor faces
explode_kf(pad_inner, (0, 0.06, 0))
explode_kf(pad_outer, (0,-0.06, 0))
# Pistons: pull out of bores (in Y direction)
for i, p in enumerate(piston_objs):
    side = 1 if i < N_PISTON else -1
    explode_kf(p, (0, side * 0.07, 0))

# push all Explode actions to NLA
all_explode_objs = [rotor_obj, hat_obj, cal_inner, cal_outer, blue_band,
                     pad_inner, pad_outer] + bolt_objs + face_bolt_objs + piston_objs
for obj in all_explode_objs:
    if obj.animation_data and obj.animation_data.action:
        push_to_nla(obj, "Explode", frame_start=1)

# ═══════════════════════════════════════════════════════════════════════════════
# EXPORT GLB
# ═══════════════════════════════════════════════════════════════════════════════
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

# Select all objects in collection
bpy.ops.object.select_all(action='DESELECT')
for obj in col.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = col.objects[0]

bpy.ops.export_scene.gltf(
    filepath=OUTPUT,
    use_selection=True,
    export_format='GLB',
    export_apply=True,
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_yup=True,
    export_materials='EXPORT',
    export_normals=True,
    export_texcoords=True,
)
print(f"EXPORTED: {OUTPUT}")
