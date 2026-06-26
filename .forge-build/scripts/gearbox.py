"""
gearbox.py  --  STELLA Blueprint Bright, headless Blender 5.1
Two NLA animations: Run (1-120 @24fps, seamless integer-turn loop) and Explode (1-48 @24fps).

UPGRADE 2026-06-26 (v2 — premium compact cluster):
  * FIX Run orbit bug: every rotating part now gets its OBJECT ORIGIN snapped to its own
    spin axis (set_spin_origin) BEFORE keyframing, so gears/shafts spin IN PLACE instead of
    orbiting the world X axis. Meshing rates/directions unchanged (16:32:20:40 -> 4,-2,-2,+1).
  * TIGHTEN: gear stages pulled to X=+-0.016 (was +-0.025); end plates to X=+-0.028 (was +-0.045).
  * CAP shafts: depth 0.062 (was 0.100); blue bearing collars (the ONE blue accent) sit flush on
    the output face; graphite caps close the input face -> no loose protruding stubs.
  * PARTIAL CASING: solid bottom foot + back wall tie the two plates into a real housing
    (open top + front so the gear train stays visible).
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")

import bpy, bmesh, math, os, random
from mathutils import Vector, Euler

random.seed(0)

OUT_GLB   = r"C:/Users/hoang/Lumicity/Projects/Personal/Frotend-tests/stella/.forge-build/out/gearbox_raw.glb"
OUT_BLEND = r"C:/Users/hoang/Lumicity/Projects/Personal/Frotend-tests/stella/.forge-build/out/gearbox_raw.blend"
TWO_PI = math.pi * 2

# ── scene reset ───────────────────────────────────────────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps  = 24
scene.frame_start = 1
scene.frame_end   = 120

col = bpy.data.collections.new("Gearbox")
bpy.context.scene.collection.children.link(col)

# ── materials ─────────────────────────────────────────────────────────────────
def hex_lin(h):
    r, g, b = int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255
    def s(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (s(r), s(g), s(b), 1.0)

def make_mat(name, hex_, metallic, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hex_lin(hex_)
    p.inputs["Metallic"].default_value   = metallic
    p.inputs["Roughness"].default_value  = roughness
    return m

MAT_STEEL = make_mat("steel",    "#C7CCD1", 1.0,  0.34)
MAT_GRAPH = make_mat("graphite", "#3A3E44", 0.85, 0.5 )
MAT_DARK  = make_mat("dark",     "#14161A", 0.7,  0.42)
MAT_BLUE  = make_mat("blue",     "#2F6BDB", 0.6,  0.28)

# ── helpers ───────────────────────────────────────────────────────────────────
def assign(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)

def set_spin_origin(ob, cy, cz):
    """Snap object origin onto the part's spin axis (a line through (0,cy,cz) parallel to X),
    keeping world geometry fixed. After this, rotation_euler about X spins the part IN PLACE."""
    for v in ob.data.vertices:
        v.co.y -= cy
        v.co.z -= cz
    ob.location = (0.0, cy, cz)

def get_fcurves(action):
    """Blender 5.1 layered action or older flat action."""
    try:
        return list(action.fcurves)
    except AttributeError:
        pass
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

def set_linear_all(action):
    for fc in get_fcurves(action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

def ensure_ad(ob):
    if ob.animation_data is None:
        ob.animation_data_create()

def push_to_nla(ob, track_name, frame_start=1):
    if not ob.animation_data: return
    act = ob.animation_data.action
    if not act: return
    ob.animation_data.action = None
    track = ob.animation_data.nla_tracks.new()
    track.name = track_name
    strip = track.strips.new(track_name, frame_start, act)
    strip.action_frame_start = act.frame_range[0]
    strip.action_frame_end   = act.frame_range[1]

# ── primitive builders ──────────────────────────────────────────────────────────
def add_cylinder(name, radius, depth, segs, mat, loc, rot=(0, 0, 0)):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs, radius=radius, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name; ob.data.name = name
    bpy.context.scene.collection.objects.unlink(ob)
    col.objects.link(ob)
    assign(ob, mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob

ROT_ALONG_X = (0, math.pi / 2, 0)

def add_box(name, x0, x1, y0, y1, z0, z1, mat):
    bm = bmesh.new()
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    bv = [bm.verts.new(p) for p in v]
    for f in [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
              (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([bv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); assign(ob, mat)
    return ob

# Shaft depth=0.062 -> ends sit ~3 mm past plates at +-0.028 (short, capped stubs)
def add_shaft(name, y, mat):
    return add_cylinder(name, 0.008, 0.062, 24, mat, (0, y, 0), ROT_ALONG_X)

# Bearing collar / cap, flush against a plate outer face at x=cx
def add_collar(name, cx, y, mat):
    return add_cylinder(name, 0.013, 0.010, 24, mat, (cx, y, 0), ROT_ALONG_X)

# ── gear builder (involute-ish 4-segment teeth) ─────────────────────────────────
def add_gear(name, teeth, face_w, mat, loc_xyz):
    m_mod   = 0.0025
    r_pitch = teeth * m_mod / 2.0
    r_ded   = r_pitch - 1.2 * m_mod
    r_add   = r_pitch + 1.0 * m_mod
    hw      = face_w / 2.0
    segs = teeth * 4
    bm = bmesh.new()
    bot = []; top = []
    for i in range(segs):
        tooth = i // 4; pos = i % 4
        base_a = TWO_PI * tooth / teeth
        tp     = TWO_PI / teeth
        if pos == 0:   ang, r = base_a,          r_ded
        elif pos == 1: ang, r = base_a + tp * 0.2, r_add
        elif pos == 2: ang, r = base_a + tp * 0.5, r_add
        else:          ang, r = base_a + tp * 0.7, r_ded
        x = r * math.cos(ang); y = r * math.sin(ang)
        bot.append(bm.verts.new((x, y, -hw)))
        top.append(bm.verts.new((x, y,  hw)))
    bm.verts.ensure_lookup_table()
    n = segs
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    cb = bm.verts.new((0, 0, -hw)); ct = bm.verts.new((0, 0, hw))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([cb, bot[j], bot[i]])
        bm.faces.new([ct, top[i], top[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.rotation_euler = (0, math.pi / 2, 0)   # gear axis -> X
    ob.location = Vector(loc_xyz)
    assign(ob, mat)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.select_set(False)
    return ob

# ── end plate (X-thin) with bearing bosses at the 3 shaft rows ──────────────────
PLATE_Y0, PLATE_Y1 = -0.140, 0.088       # backing-plate body behind the gear train
PLATE_Z0, PLATE_Z1 = -0.064, 0.064
def add_endplate(name, x_pos):
    PT = 0.006; hw = PT / 2
    ob = add_box(name, x_pos - hw, x_pos + hw, PLATE_Y0, PLATE_Y1, PLATE_Z0, PLATE_Z1, MAT_GRAPH)
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    BS = 16; BR = 0.013; BD = 0.012
    for (by, bz) in [(0.060, 0), (0.000, 0), (-0.075, 0)]:
        rb = []; rt = []
        for k in range(BS):
            a = TWO_PI * k / BS
            cy = by + BR * math.cos(a); cz = bz + BR * math.sin(a)
            rb.append(bm.verts.new((x_pos - BD / 2, cy, cz)))
            rt.append(bm.verts.new((x_pos + BD / 2, cy, cz)))
        for k in range(BS):
            l = (k + 1) % BS
            bm.faces.new([rb[k], rb[l], rt[l], rt[k]])
        cb2 = bm.verts.new((x_pos - BD / 2, by, bz)); ct2 = bm.verts.new((x_pos + BD / 2, by, bz))
        for k in range(BS):
            l = (k + 1) % BS
            bm.faces.new([cb2, rb[l], rb[k]]); bm.faces.new([ct2, rt[k], rt[l]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return ob

# ── create objects ──────────────────────────────────────────────────────────────
# Shaft Y rows are FIXED (they set the gear mesh centre distances) — do NOT move.
shaft_1 = add_shaft("shaft_1",  0.060, MAT_STEEL)
shaft_2 = add_shaft("shaft_2",  0.000, MAT_STEEL)
shaft_3 = add_shaft("shaft_3", -0.075, MAT_STEEL)

FW = 0.012
# Stage 1 plane x=-0.016 : gear_1a(16T) <-> gear_2a(32T).  Stage 2 plane x=+0.016 : gear_2b(20T) <-> gear_3a(40T).
gear_1a = add_gear("gear_1a", 16, FW, MAT_STEEL, (-0.016,  0.060, 0))
gear_2a = add_gear("gear_2a", 32, FW, MAT_GRAPH, (-0.016,  0.000, 0))
gear_2b = add_gear("gear_2b", 20, FW, MAT_GRAPH, ( 0.016,  0.000, 0))
gear_3a = add_gear("gear_3a", 40, FW, MAT_STEEL, ( 0.016, -0.075, 0))

# Snap spin origins onto each part's own axis (THE orbit fix).
SHAFT_ROWS = {shaft_1: 0.060, shaft_2: 0.000, shaft_3: -0.075}
GEAR_ROWS  = {gear_1a: 0.060, gear_2a: 0.000, gear_2b: 0.000, gear_3a: -0.075}
for ob, cy in {**SHAFT_ROWS, **GEAR_ROWS}.items():
    set_spin_origin(ob, cy, 0.0)

# Phase-align meshing gears by half a tooth pitch (now about their OWN axis -> no orbit).
for ob, half_tp in [(gear_2a, math.pi / 16), (gear_3a, math.pi / 20)]:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    ob.rotation_euler[0] = half_tp
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    ob.select_set(False)

# Blue bearing collars = THE single blue accent, capping the visible (camera-side) shaft tips.
blue_collar_1 = add_collar("blue_collar_1", 0.034,  0.060, MAT_BLUE)
blue_collar_2 = add_collar("blue_collar_2", 0.034,  0.000, MAT_BLUE)
blue_collar_3 = add_collar("blue_collar_3", 0.034, -0.075, MAT_BLUE)
for ob, cy in [(blue_collar_1, 0.060), (blue_collar_2, 0.0), (blue_collar_3, -0.075)]:
    set_spin_origin(ob, cy, 0.0)

# ONE full backing plate behind the gear train (the gearbox body) + a solid base slab the
# cluster is mounted on. The meshing gears stay fully visible in FRONT of the backing plate.
backing_plate = add_endplate("backing_plate", -0.030)
base_panel    = add_box("base_panel", -0.034, 0.040, -0.140, 0.090, -0.088, -0.066, MAT_GRAPH)

ROTATORS = {
    shaft_1: 4.0, gear_1a: 4.0, blue_collar_1: 4.0,
    shaft_2: -2.0, gear_2a: -2.0, gear_2b: -2.0, blue_collar_2: -2.0,
    shaft_3: 1.0, gear_3a: 1.0, blue_collar_3: 1.0,
}
STATICS = [backing_plate, base_panel]

# ── Run animation (frames 1-120) — rotators spin in place, statics hold ─────────
def key_run_rot(ob, turns):
    ensure_ad(ob); ob.rotation_mode = 'XYZ'
    base = ob.location.copy()
    ob.rotation_euler = Euler((0, 0, 0));            ob.keyframe_insert("rotation_euler", frame=1)
    ob.location = base;                              ob.keyframe_insert("location", frame=1)
    ob.rotation_euler = Euler((turns * TWO_PI, 0, 0)); ob.keyframe_insert("rotation_euler", frame=120)
    ob.location = base;                              ob.keyframe_insert("location", frame=120)
    set_linear_all(ob.animation_data.action); push_to_nla(ob, "Run", 1)

def key_run_hold(ob):
    ensure_ad(ob); ob.rotation_mode = 'XYZ'
    base = ob.location.copy()
    ob.rotation_euler = Euler((0, 0, 0))
    ob.keyframe_insert("rotation_euler", frame=1); ob.keyframe_insert("rotation_euler", frame=120)
    ob.location = base
    ob.keyframe_insert("location", frame=1); ob.keyframe_insert("location", frame=120)
    set_linear_all(ob.animation_data.action); push_to_nla(ob, "Run", 1)

for ob, turns in ROTATORS.items():
    key_run_rot(ob, turns)
for ob in STATICS:
    key_run_hold(ob)

# ── Explode animation (frames 1-48) — monotonic 0->1, assembled at frame 1 ──────
def key_explode(ob, delta):
    ensure_ad(ob); ob.rotation_mode = 'XYZ'
    base = ob.location.copy()
    ob.location = base; ob.rotation_euler = Euler((0, 0, 0))
    ob.keyframe_insert("location", frame=1); ob.keyframe_insert("rotation_euler", frame=1)
    ob.location = base + Vector(delta)
    ob.keyframe_insert("location", frame=48)
    ob.rotation_euler = Euler((0, 0, 0)); ob.keyframe_insert("rotation_euler", frame=48)
    set_linear_all(ob.animation_data.action); push_to_nla(ob, "Explode", 1)

# Everything slides FORWARD (+X) off the backing plate; collars lead, gears spread, plate + base peel away.
EXPLODE = {
    blue_collar_1: (0.36, 0, 0), blue_collar_2: (0.36, 0, 0), blue_collar_3: (0.36, 0, 0),
    gear_1a: (0.16, 0, 0), gear_2a: (0.20, 0, 0), gear_2b: (0.24, 0, 0), gear_3a: (0.28, 0, 0),
    shaft_1: (0.09, 0, 0), shaft_2: (0.06, 0, 0), shaft_3: (0.12, 0, 0),
    backing_plate: (-0.16, 0, 0),
    base_panel: (0, 0, -0.16),
}
for ob, delta in EXPLODE.items():
    key_explode(ob, delta)

# ── save blend + export GLB ───────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

bpy.ops.object.select_all(action='DESELECT')
for ob in col.objects:
    ob.select_set(True)
bpy.context.view_layer.objects.active = list(col.objects)[0]

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    use_selection=True,
    export_format='GLB',
    export_apply=True,
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_optimize_animation_size=False,   # keep BOTH Run(hold-loc) + Explode(move-loc) channels intact
    export_nla_strips_merged_animation_name='',
    export_draco_mesh_compression_enable=False,
    export_yup=True,
    export_materials='EXPORT',
    export_normals=True,
    export_texcoords=True,
)

total_tris = 0
for ob in col.objects:
    if ob.type == 'MESH':
        for poly in ob.data.polygons:
            total_tris += max(1, len(poly.vertices) - 2)
print(f"TRIS:{total_tris}")
print(f"GEARBOX_EXPORT_OK: {OUT_GLB}")
