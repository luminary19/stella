"""
coilover.py — STELLA "Blueprint Bright" coilover assembly
Headless Blender 5.1 script. Idempotent. Seed 0.
Y-up, meters, centered at origin. Two NLA clips: Run + Explode.
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix

random.seed(0)

# ── Output path from CLI args (after --)
argv = sys.argv
try:
    sep = argv.index("--")
    OUT_GLB = argv[sep + 1]
except (ValueError, IndexError):
    OUT_GLB = "/tmp/coilover_raw.glb"

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def hex_to_linear(h):
    """sRGB hex string -> linear float tuple (r,g,b,1)."""
    h = h.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    def srgb(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (srgb(r), srgb(g), srgb(b), 1.0)

def make_mat(name, hex_col, metallic, roughness):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hex_to_linear(hex_col)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

def assign_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)

def link_obj(obj):
    bpy.context.collection.objects.link(obj)

def apply_transforms(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)

def center_at_origin(objects):
    """Shift all objects so their combined bbox is centered at world origin."""
    all_verts = []
    for obj in objects:
        mat = obj.matrix_world
        for v in obj.data.vertices:
            all_verts.append(mat @ v.co)
    mn = Vector((min(v.x for v in all_verts), min(v.y for v in all_verts), min(v.z for v in all_verts)))
    mx = Vector((max(v.x for v in all_verts), max(v.y for v in all_verts), max(v.z for v in all_verts)))
    center = (mn + mx) / 2.0
    for obj in objects:
        obj.location -= center

# ─────────────────────────────────────────────────────────────────────────────
# SCENE RESET
# ─────────────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
for d in list(bpy.data.meshes): bpy.data.meshes.remove(d)
for d in list(bpy.data.curves): bpy.data.curves.remove(d)
for d in list(bpy.data.materials): bpy.data.materials.remove(d)
for d in list(bpy.data.actions): bpy.data.actions.remove(d)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 120

# ─────────────────────────────────────────────────────────────────────────────
# MATERIALS
# ─────────────────────────────────────────────────────────────────────────────
mat_steel    = make_mat("steel",    "#C7CCD1", 1.0,  0.34)
mat_graphite = make_mat("graphite", "#3A3E44", 0.85, 0.5)
mat_blue     = make_mat("blue",     "#2F6BDB", 0.6,  0.28)
mat_steel2   = mat_steel  # alias

# ─────────────────────────────────────────────────────────────────────────────
# DIMENSIONS (all in meters)
# ─────────────────────────────────────────────────────────────────────────────
BODY_R       = 0.025        # damper body radius
BODY_H       = 0.18         # damper body height
ROD_R        = 0.009        # damper rod radius
ROD_H        = 0.10         # rod length above body top
TOPMOUNT_R   = 0.045        # top mount radius
TOPMOUNT_H   = 0.012        # top mount thickness
COIL_R       = 0.050        # spring coil radius (center of wire)
WIRE_R       = 0.006        # spring wire radius
COIL_N       = 7            # active coils
SPRING_H     = 0.20         # spring free height
PERCH_R      = 0.038        # perch radius (slightly outside body)
PERCH_H      = 0.016        # perch thickness

# Vertical layout (Y-up, build from bottom):
# Y=0: body bottom
BODY_BOT     = 0.0
BODY_TOP     = BODY_BOT + BODY_H          # 0.18
ROD_BOT      = BODY_TOP
ROD_TOP      = ROD_BOT + ROD_H            # 0.28
TOPMOUNT_BOT = ROD_TOP
TOPMOUNT_TOP = TOPMOUNT_BOT + TOPMOUNT_H  # 0.292

# spring seats
PERCH_LOW_Y  = BODY_BOT + 0.02            # lower perch (blue) near bottom of body
PERCH_UPP_Y  = PERCH_LOW_Y + SPRING_H    # upper perch just below where spring ends

# fork below body
FORK_H       = 0.06
FORK_BOT     = BODY_BOT - FORK_H

# total height ~ 0.292 + TOPMOUNT_H ≈ 0.30 (within spec of ~0.36 when including fork offset)
# We'll center vertically after construction.

# ─────────────────────────────────────────────────────────────────────────────
# GEOMETRY BUILDERS
# ─────────────────────────────────────────────────────────────────────────────

def make_cylinder(name, radius, height, location, segs=32):
    mesh = bpy.data.meshes.new(name)
    obj  = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False,
                          segments=segs, radius1=radius, radius2=radius, depth=height)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = (location[0], location[1], location[2] + height / 2.0)
    apply_transforms(obj)
    return obj

def make_disk(name, radius, height, location, segs=32):
    return make_cylinder(name, radius, height, location, segs)

def build_damper_body():
    obj = make_cylinder("damper_body", BODY_R, BODY_H, (0, 0, BODY_BOT))
    assign_mat(obj, mat_graphite)
    return obj

def build_lower_fork():
    """Two prongs + crossbar below the body."""
    mesh = bpy.data.meshes.new("lower_fork")
    obj  = bpy.data.objects.new("lower_fork", mesh)
    link_obj(obj)
    bm = bmesh.new()

    prong_w = 0.008
    prong_d = 0.012
    prong_sep = 0.022   # half-separation between prongs (center to center)
    prong_h = FORK_H
    cross_h = 0.012

    # Left prong
    bmesh.ops.create_cube(bm, size=1)
    # We'll build it manually with boxes
    bm.free()

    bm = bmesh.new()
    # Helper: add a box
    def add_box(cx, cy, cz, sx, sy, sz):
        verts = []
        for dx in [-sx/2, sx/2]:
            for dy in [-sy/2, sy/2]:
                for dz in [-sz/2, sz/2]:
                    verts.append(bm.verts.new((cx+dx, cy+dy, cz+dz)))
        # 8 verts -> 6 faces
        faces = [
            [verts[0],verts[1],verts[3],verts[2]],  # -x
            [verts[4],verts[6],verts[7],verts[5]],  # +x
            [verts[0],verts[4],verts[5],verts[1]],  # -y
            [verts[2],verts[3],verts[7],verts[6]],  # +y
            [verts[0],verts[2],verts[6],verts[4]],  # -z
            [verts[1],verts[5],verts[7],verts[3]],  # +z
        ]
        for f in faces:
            bm.faces.new(f)

    # Two prongs
    for sx in [-prong_sep, prong_sep]:
        add_box(sx, 0, FORK_BOT + prong_h/2, prong_w, prong_d, prong_h)

    # Crossbar at the very bottom connecting the two prongs
    add_box(0, 0, FORK_BOT + cross_h/2, prong_sep*2 + prong_w, prong_d, cross_h)

    # Bolt hole: we won't subtract (headless bmesh boolean is complex); represent bolt as a thin cylinder
    # Simple cylindrical bolt peg in crossbar center
    bolt_verts = []
    bolt_r = 0.005
    bolt_segs = 8
    bolt_z_bot = FORK_BOT
    bolt_z_top = FORK_BOT + cross_h
    for i in range(bolt_segs):
        a = 2*math.pi * i / bolt_segs
        bolt_verts.append(bm.verts.new((bolt_r*math.cos(a), bolt_r*math.sin(a), bolt_z_bot)))
    for i in range(bolt_segs):
        a = 2*math.pi * i / bolt_segs
        bolt_verts.append(bm.verts.new((bolt_r*math.cos(a), bolt_r*math.sin(a), bolt_z_top)))
    # side faces
    for i in range(bolt_segs):
        n = (i+1) % bolt_segs
        bm.faces.new([bolt_verts[i], bolt_verts[n], bolt_verts[n+bolt_segs], bolt_verts[i+bolt_segs]])
    # cap top
    bm.faces.new(bolt_verts[bolt_segs:])

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    assign_mat(obj, mat_graphite)
    return obj

def build_damper_rod():
    obj = make_cylinder("damper_rod", ROD_R, ROD_H, (0, 0, ROD_BOT))
    assign_mat(obj, mat_steel)
    return obj

def build_top_mount():
    obj = make_disk("top_mount", TOPMOUNT_R, TOPMOUNT_H, (0, 0, TOPMOUNT_BOT))
    assign_mat(obj, mat_steel)
    return obj

def build_perch(name, y_bot, mat):
    obj = make_disk(name, PERCH_R, PERCH_H, (0, 0, y_bot))
    assign_mat(obj, mat)
    return obj

def build_spring():
    """Swept helix spring around the damper body."""
    # Use a BezierCurve path (helix) + bevel object approach via curve
    # Build via bmesh by sampling helix and bridging rings
    mesh = bpy.data.meshes.new("spring")
    obj  = bpy.data.objects.new("spring", mesh)
    link_obj(obj)

    bm = bmesh.new()
    wire_segs  = 12   # cross-section sides
    path_segs  = COIL_N * 48   # samples along helix path (48 per coil)

    # Generate helix spine
    spine = []
    for i in range(path_segs + 1):
        t = i / path_segs
        angle = t * COIL_N * 2 * math.pi
        x = COIL_R * math.cos(angle)
        y = COIL_R * math.sin(angle)
        z = PERCH_LOW_Y + PERCH_H + t * (SPRING_H - PERCH_H)
        spine.append(Vector((x, y, z)))

    # For each spine point, build a wire cross-section ring
    rings = []
    for i, pt in enumerate(spine):
        # tangent
        if i < len(spine) - 1:
            tan = (spine[i+1] - pt).normalized()
        else:
            tan = (pt - spine[i-1]).normalized()
        # radial (outward from axis)
        radial = Vector((pt.x, pt.y, 0)).normalized()
        if radial.length < 0.001:
            radial = Vector((1, 0, 0))
        # binormal
        binorm = tan.cross(radial).normalized()
        radial2 = binorm.cross(tan).normalized()

        ring = []
        for j in range(wire_segs):
            a = 2 * math.pi * j / wire_segs
            offset = WIRE_R * (math.cos(a) * radial2 + math.sin(a) * binorm)
            v = bm.verts.new(pt + offset)
            ring.append(v)
        rings.append(ring)

    # Bridge consecutive rings
    for i in range(len(rings) - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for j in range(wire_segs):
            nj = (j + 1) % wire_segs
            bm.faces.new([r0[j], r0[nj], r1[nj], r1[j]])

    # Cap ends
    bmesh.ops.contextual_create(bm, geom=rings[0])
    bmesh.ops.contextual_create(bm, geom=rings[-1])

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    assign_mat(obj, mat_steel)
    return obj

# ─────────────────────────────────────────────────────────────────────────────
# BUILD ALL PARTS
# ─────────────────────────────────────────────────────────────────────────────
damper_body  = build_damper_body()
lower_fork   = build_lower_fork()
damper_rod   = build_damper_rod()
top_mount    = build_top_mount()
spring       = build_spring()
perch_lower  = build_perch("perch_lower", PERCH_LOW_Y, mat_blue)
perch_upper  = build_perch("perch_upper", PERCH_UPP_Y, mat_steel)

ALL_PARTS = [damper_body, lower_fork, damper_rod, top_mount, spring, perch_lower, perch_upper]

# Center the entire assembly at origin
center_at_origin(ALL_PARTS)

# ─────────────────────────────────────────────────────────────────────────────
# COMPUTE REST POSITIONS (after centering) for animation reference
# ─────────────────────────────────────────────────────────────────────────────
rest_pos = {obj.name: obj.location.copy() for obj in ALL_PARTS}

# ─────────────────────────────────────────────────────────────────────────────
# ANIMATION SETUP
# ─────────────────────────────────────────────────────────────────────────────
STROKE = 0.035      # compression stroke in meters
SPRING_SCALE_MIN = 0.84   # spring scale at full compression

def insert_loc_key(obj, frame):
    obj.keyframe_insert(data_path="location", frame=frame)

def insert_scale_key(obj, frame):
    obj.keyframe_insert(data_path="scale", frame=frame)

def sine01(t):
    """0->1->0 over t in [0,1] via sin: 0 at t=0, peak at t=0.5, 0 at t=1."""
    return math.sin(math.pi * t)

# ── RUN clip: frames 1-120 seamless sine stroke
RUN_START = 1
RUN_END   = 120
MOVING    = [top_mount, damper_rod, perch_upper]
SPRING_SCALE_AXIS = "Z"   # Blender Z is up in edit mode but Y-up is glTF convention
                            # The spring is built along world Z; Blender Y-up export rotates it

# Keyframe count: enough to capture the sine smoothly — key every 6 frames
for frame in range(RUN_START, RUN_END + 1, 6):
    t = (frame - RUN_START) / (RUN_END - RUN_START)  # 0..1
    compression = STROKE * sine01(t)   # 0 at start, peak at mid, 0 at end

    # Moving parts shift DOWN by compression amount (in world Z during build)
    for obj in MOVING:
        obj.location = rest_pos[obj.name] + Vector((0, 0, -compression))
        insert_loc_key(obj, frame)

    # Spring scales in Z and shifts down half the height loss so bottom stays seated
    scale_z = 1.0 - (1.0 - SPRING_SCALE_MIN) * sine01(t)
    height_loss = SPRING_H * (1.0 - scale_z)
    spring.scale.z = scale_z
    # Shift spring down by half height-loss to keep bottom seated
    spring.location = rest_pos[spring.name] + Vector((0, 0, -height_loss / 2.0))
    insert_loc_key(spring, frame)
    insert_scale_key(spring, frame)

# Ensure frame 1 == frame 120 (seamless)
for obj in MOVING:
    obj.location = rest_pos[obj.name].copy()
spring.location = rest_pos[spring.name].copy()
spring.scale = (1.0, 1.0, 1.0)

# ── Also key the fixed parts at frame 1 so they export in glTF
FIXED = [damper_body, lower_fork, perch_lower]
for obj in FIXED:
    obj.location = rest_pos[obj.name].copy()
    insert_loc_key(obj, RUN_START)
    insert_loc_key(obj, RUN_END)

# ─────────────────────────────────────────────────────────────────────────────
# BAKE RUN ACTIONS INTO NLA
# ─────────────────────────────────────────────────────────────────────────────
def push_action_to_nla(obj, clip_name, frame_start, frame_end):
    action = obj.animation_data.action if obj.animation_data else None
    if action is None:
        return
    action.name = f"{obj.name}_{clip_name}_action"
    # Trim action to only the relevant keyframes (we'll strip the range)
    if obj.animation_data is None:
        obj.animation_data_create()
    nla = obj.animation_data.nla_tracks.new()
    nla.name = clip_name
    strip = nla.strips.new(clip_name, int(frame_start), action)
    strip.action_frame_start = frame_start
    strip.action_frame_end   = frame_end
    strip.frame_start        = frame_start
    strip.frame_end          = frame_end
    # Remove action from slot so exporter uses NLA
    obj.animation_data.action = None

# Collect Run actions (currently keyed)
for obj in ALL_PARTS:
    push_action_to_nla(obj, "Run", RUN_START, RUN_END)

# ─────────────────────────────────────────────────────────────────────────────
# EXPLODE CLIP — build fresh keyframes then push to NLA
# ─────────────────────────────────────────────────────────────────────────────
EXP_START = 1
EXP_END   = 48
EXP_UP    = 0.14   # upward travel for top components
EXP_OUT   = 0.06   # radial outward travel for spring
EXP_DN    = 0.08   # downward travel for bottom components

EXPLODE_MOVES = {
    # obj: (delta_location at t=1, delta_scale at t=1)
    "top_mount":   (Vector((0, 0, EXP_UP * 1.2)), None),
    "damper_rod":  (Vector((0, 0, EXP_UP * 0.8)), None),
    "perch_upper": (Vector((0, 0, EXP_UP * 0.5)), None),
    "spring":      (Vector((EXP_OUT, 0, EXP_UP * 0.3)), None),   # radially out in X + slight up
    "damper_body": (Vector((0, 0, 0)), None),                      # stays at center
    "lower_fork":  (Vector((0, 0, -EXP_DN)), None),
    "perch_lower": (Vector((0, 0, -EXP_DN * 0.5)), None),
}

obj_map = {obj.name: obj for obj in ALL_PARTS}

# Build explode keyframes
for frame in range(EXP_START, EXP_END + 1, 4):
    t = (frame - EXP_START) / (EXP_END - EXP_START)   # 0..1 monotonic

    for name, (delta, _) in EXPLODE_MOVES.items():
        obj = obj_map[name]
        # Ensure animation data exists
        if obj.animation_data is None:
            obj.animation_data_create()
        obj.location = rest_pos[name] + delta * t
        insert_loc_key(obj, frame)

    # Spring also scales radially outward (scale XY)
    spring_obj = obj_map["spring"]
    spring_obj.scale = (1.0 + t * 0.3, 1.0 + t * 0.3, 1.0)
    insert_scale_key(spring_obj, frame)

# Reset objects to rest (we'll clear animation data below after pushing to NLA)
for obj in ALL_PARTS:
    obj.location = rest_pos[obj.name].copy()
spring.scale = (1.0, 1.0, 1.0)

# Push explode actions to NLA
for obj in ALL_PARTS:
    push_action_to_nla(obj, "Explode", EXP_START, EXP_END)

# ─────────────────────────────────────────────────────────────────────────────
# EXPORT GLB
# ─────────────────────────────────────────────────────────────────────────────
scene.frame_set(1)
for obj in ALL_PARTS:
    obj.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    use_selection=True,
    export_format="GLB",
    export_yup=True,
    export_apply=True,
    export_animations=True,
    export_animation_mode="NLA_TRACKS",
    export_nla_strips_merged_animation_name="",
    export_bake_animation=False,
    export_optimize_animation_size=False,
)

print(f"[coilover] Exported: {OUT_GLB}")
