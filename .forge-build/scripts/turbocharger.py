import sys
sys.stdout.reconfigure(encoding="utf-8")
import random, math, bpy, bmesh
random.seed(0)

OUT = "C:/Users/hoang/Lumicity/Projects/Personal/Frotend-tests/stella/.forge-build/out/turbocharger_raw.glb"

# ── helpers ──────────────────────────────────────────────────────────────────

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)

def hex_linear(h):
    r = int(h[0:2],16)/255; g = int(h[2:4],16)/255; b = int(h[4:6],16)/255
    def s(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    return (s(r), s(g), s(b), 1.0)

def make_mat(name, hex_col, metallic, roughness):
    m = bpy.data.materials.new(name)
    if not m.use_nodes:
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF") or m.node_tree.nodes[0]
    bsdf.inputs["Base Color"].default_value = hex_linear(hex_col)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m

def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)

def apply_all(obj):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj

def set_smooth(obj, angle_deg=30):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    # Blender 4.1+ removed use_auto_smooth from Mesh; use shade_auto_smooth op if available
    if hasattr(bpy.ops.object, 'shade_auto_smooth'):
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(angle_deg))
        except Exception:
            pass
    elif hasattr(obj.data, 'use_auto_smooth'):
        obj.data.use_auto_smooth = True
        obj.data.auto_smooth_angle = math.radians(angle_deg)

# ── materials ─────────────────────────────────────────────────────────────────
clear_scene()
bpy.context.scene.render.fps = 24
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 120

MAT_STEEL    = make_mat("MAT_steel",    "C7CCD1", 1.0,  0.34)
MAT_GRAPHITE = make_mat("MAT_graphite", "3A3E44", 0.85, 0.5)
MAT_BLACK    = make_mat("MAT_black",    "14161A", 0.7,  0.42)
MAT_BLUE     = make_mat("MAT_blue",     "2F6BDB", 0.6,  0.28)

# ── geometry helpers ──────────────────────────────────────────────────────────

def new_mesh_obj(name, mesh):
    obj = bpy.data.objects.new(name, mesh)
    return link(obj)

def cylinder_mesh(name, r, h, segs=32, caps=True):
    me = bpy.data.meshes.new(name+"_me")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=segs, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me); bm.free()
    return me

def make_cylinder(name, r, h, segs=32, caps=True):
    obj = new_mesh_obj(name, cylinder_mesh(name, r, h, segs, caps))
    return obj

# ─────────────────────────────────────────────────────────────────────────────
# SHAFT  (X axis)
# ─────────────────────────────────────────────────────────────────────────────
shaft_r = 0.006
shaft_len = 0.14

me = bpy.data.meshes.new("shaft_me")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=shaft_r, radius2=shaft_r, depth=shaft_len)
bm.to_mesh(me); bm.free()
shaft = new_mesh_obj("shaft", me)
shaft.rotation_euler = (0, math.pi/2, 0)
apply_all(shaft)
set_smooth(shaft)
assign(shaft, MAT_STEEL)

# ─────────────────────────────────────────────────────────────────────────────
# CENTER HOUSING (CHRA)
# ─────────────────────────────────────────────────────────────────────────────
chra_r = 0.035; chra_len = 0.09
me = bpy.data.meshes.new("ch_me")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=chra_r, radius2=chra_r, depth=chra_len)
bm.to_mesh(me); bm.free()
center_housing = new_mesh_obj("center_housing", me)
center_housing.rotation_euler = (0, math.pi/2, 0)
apply_all(center_housing)
set_smooth(center_housing)
assign(center_housing, MAT_GRAPHITE)

# Oil boss 1 (top)
me2 = cylinder_mesh("boss1", 0.008, 0.018, 12)
b1 = new_mesh_obj("_boss1", me2)
b1.location = (0.01, 0, chra_r + 0.009)
b1.rotation_euler = (0, 0, 0)
apply_all(b1)
assign(b1, MAT_GRAPHITE)

# Oil boss 2
me3 = cylinder_mesh("boss2", 0.007, 0.014, 12)
b2 = new_mesh_obj("_boss2", me3)
b2.location = (-0.01, 0, chra_r + 0.007)
apply_all(b2)
assign(b2, MAT_GRAPHITE)

# Join bosses into center_housing
bpy.ops.object.select_all(action='DESELECT')
b1.select_set(True); b2.select_set(True); center_housing.select_set(True)
bpy.context.view_layer.objects.active = center_housing
bpy.ops.object.join()
center_housing = bpy.context.active_object
center_housing.name = "center_housing"
set_smooth(center_housing)

# ─────────────────────────────────────────────────────────────────────────────
# VOLUTE builder  (snail-scroll profile extruded as a torus sector)
# ─────────────────────────────────────────────────────────────────────────────

def make_volute(name, side_x, mat):
    """Build a simplified volute/snail housing as a torus-sector with varying tube radius."""
    bm = bmesh.new()
    profile_segs = 16   # tube circle segments
    scroll_segs  = 40   # scroll sweep steps
    r_start = 0.018     # tube radius at start (thin)
    r_end   = 0.042     # tube radius at end (fat)
    scroll_r = 0.058    # distance from axis to tube centre

    verts_rings = []
    for i in range(scroll_segs + 1):
        t = i / scroll_segs                     # 0 -> 1
        angle = t * 1.65 * math.pi              # ~297° sweep
        tube_r = r_start + (r_end - r_start) * t
        cx = scroll_r * math.cos(angle)
        cy = scroll_r * math.sin(angle)
        ring = []
        for j in range(profile_segs):
            pa = j / profile_segs * 2 * math.pi
            # normal pointing outward from tube centre
            nx = math.cos(angle) * math.cos(pa)
            ny = math.sin(angle) * math.cos(pa)
            nz = math.sin(pa)
            v = bm.verts.new((cx + tube_r*nx, cy + tube_r*ny, tube_r*nz))
            ring.append(v)
        verts_rings.append(ring)

    bm.verts.ensure_lookup_table()
    for i in range(scroll_segs):
        for j in range(profile_segs):
            j1 = (j+1) % profile_segs
            a = verts_rings[i][j]; b = verts_rings[i][j1]
            c = verts_rings[i+1][j1]; d = verts_rings[i+1][j]
            bm.faces.new([a,b,c,d])

    # cap the two open ends with a fan
    for ring in [verts_rings[0], verts_rings[-1]]:
        cx2 = sum(v.co.x for v in ring)/len(ring)
        cy2 = sum(v.co.y for v in ring)/len(ring)
        cz2 = sum(v.co.z for v in ring)/len(ring)
        cv = bm.verts.new((cx2, cy2, cz2))
        for j in range(profile_segs):
            j1 = (j+1) % profile_segs
            bm.faces.new([cv, ring[j], ring[j1]])

    # Exhaust outlet flange: cylinder coming off the bottom
    flange_segs = 20
    fl_r = 0.028; fl_len = 0.038
    fl_cx = scroll_r * math.cos(math.pi); fl_cy = scroll_r * math.sin(math.pi)
    # straight downward flange
    flange_rings = []
    for k in range(3):
        t2 = k / 2.0
        ring2 = []
        for j in range(flange_segs):
            pa = j / flange_segs * 2 * math.pi
            v = bm.verts.new((fl_cx + fl_r*math.cos(pa), fl_cy + fl_r*math.sin(pa), -(fl_len*t2 + 0.01)))
            ring2.append(v)
        flange_rings.append(ring2)
    for i in range(2):
        for j in range(flange_segs):
            j1 = (j+1) % flange_segs
            bm.faces.new([flange_rings[i][j], flange_rings[i][j1], flange_rings[i+1][j1], flange_rings[i+1][j]])
    # cap
    fc2x = sum(v.co.x for v in flange_rings[-1])/flange_segs
    fc2y = sum(v.co.y for v in flange_rings[-1])/flange_segs
    fc2z = sum(v.co.z for v in flange_rings[-1])/flange_segs
    fcv = bm.verts.new((fc2x, fc2y, fc2z))
    for j in range(flange_segs):
        bm.faces.new([fcv, flange_rings[-1][(j+1)%flange_segs], flange_rings[-1][j]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name+"_me")
    bm.to_mesh(me); bm.free()
    obj = new_mesh_obj(name, me)
    # Rotate so scroll is in YZ plane, then place on correct side
    obj.rotation_euler = (0, math.pi/2, 0)
    obj.location = (side_x, 0, 0)
    apply_all(obj)
    set_smooth(obj, 25)
    assign(obj, mat)
    return obj

turbine_housing   = make_volute("turbine_housing",  -0.09, MAT_STEEL)
compressor_housing = make_volute("compressor_housing", 0.09, MAT_STEEL)

# Mirror compressor housing scroll in X so outlet faces opposite direction
# (already mirrored via positive side_x; flip scroll direction by negating Y rotation)
compressor_housing.rotation_euler = (0, 0, math.pi)
apply_all(compressor_housing)

# ─────────────────────────────────────────────────────────────────────────────
# COMPRESSOR INLET BELL  (round open mouth facing +X)
# ─────────────────────────────────────────────────────────────────────────────
bm = bmesh.new()
bell_segs = 32
bell_rings_verts = []
for k in range(6):
    t = k / 5.0
    # bell flares from r=0.038 at base to r=0.055 at mouth
    r = 0.038 + 0.017 * (t**0.5)
    x_pos = 0.09 + 0.025 * t
    ring3 = []
    for j in range(bell_segs):
        pa = j / bell_segs * 2 * math.pi
        v = bm.verts.new((x_pos, r*math.cos(pa), r*math.sin(pa)))
        ring3.append(v)
    bell_rings_verts.append(ring3)
bm.verts.ensure_lookup_table()
for i in range(5):
    for j in range(bell_segs):
        j1 = (j+1) % bell_segs
        bm.faces.new([bell_rings_verts[i][j], bell_rings_verts[i][j1],
                      bell_rings_verts[i+1][j1], bell_rings_verts[i+1][j]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me_bell = bpy.data.meshes.new("inlet_bell_me")
bm.to_mesh(me_bell); bm.free()
inlet_bell = new_mesh_obj("_inlet_bell", me_bell)
set_smooth(inlet_bell, 25)
assign(inlet_bell, MAT_STEEL)

# Join bell into compressor housing
bpy.ops.object.select_all(action='DESELECT')
inlet_bell.select_set(True); compressor_housing.select_set(True)
bpy.context.view_layer.objects.active = compressor_housing
bpy.ops.object.join()
compressor_housing = bpy.context.active_object
compressor_housing.name = "compressor_housing"

# ─────────────────────────────────────────────────────────────────────────────
# WHEEL builder
# ─────────────────────────────────────────────────────────────────────────────

def make_wheel(name, n_blades, blade_sweep_sign, r_wheel, mat, x_pos):
    """Build a turbine/compressor wheel with curved radial blades."""
    bm = bmesh.new()
    hub_r = r_wheel * 0.32
    hub_h = r_wheel * 0.9
    tip_h = r_wheel * 0.5
    blade_t = 0.0018
    blade_segs = 8

    # Hub cylinder
    hub_verts = []
    for k in range(2):
        ring4 = []
        zz = -hub_h/2 + k * hub_h
        for j in range(20):
            pa = j/20*2*math.pi
            ring4.append(bm.verts.new((hub_r*math.cos(pa), hub_r*math.sin(pa), zz)))
        hub_verts.append(ring4)
    bm.verts.ensure_lookup_table()
    for j in range(20):
        j1 = (j+1)%20
        bm.faces.new([hub_verts[0][j], hub_verts[0][j1], hub_verts[1][j1], hub_verts[1][j]])
    for cap_ring, winding in [(hub_verts[0], True), (hub_verts[1], False)]:
        cxh = sum(v.co.x for v in cap_ring)/20
        cyh = sum(v.co.y for v in cap_ring)/20
        czh = sum(v.co.z for v in cap_ring)/20
        cv2 = bm.verts.new((cxh, cyh, czh))
        for j in range(20):
            j1 = (j+1)%20
            if winding:
                bm.faces.new([cv2, cap_ring[j1], cap_ring[j]])
            else:
                bm.faces.new([cv2, cap_ring[j], cap_ring[j1]])

    # Blades
    for b in range(n_blades):
        base_angle = b / n_blades * 2 * math.pi
        vlist = []
        for s in range(blade_segs):
            t = s / (blade_segs - 1)
            # radial distance grows with t
            r_cur = hub_r + (r_wheel - hub_r) * t
            # sweep angle (backswept)
            sweep = blade_sweep_sign * t * 0.55
            angle = base_angle + sweep
            z_cur = -hub_h/2 + hub_h * (1 - t) * 0.5
            # two verts (thickness)
            ox = math.cos(angle + 0.05) * blade_t
            oy = math.sin(angle + 0.05) * blade_t
            v0 = bm.verts.new((r_cur*math.cos(angle) - ox, r_cur*math.sin(angle) - oy, z_cur))
            v1 = bm.verts.new((r_cur*math.cos(angle) + ox, r_cur*math.sin(angle) + oy, z_cur + blade_t*2))
            vlist.append((v0, v1))
        # faces along blade
        for s in range(blade_segs - 1):
            a0,a1 = vlist[s]; b0,b1 = vlist[s+1]
            bm.faces.new([a0,b0,b1,a1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name+"_me")
    bm.to_mesh(me); bm.free()
    obj = new_mesh_obj(name, me)
    # Wheels spin around X axis → rotate so Z-axis becomes X
    obj.rotation_euler = (0, math.pi/2, 0)
    obj.location = (x_pos, 0, 0)
    apply_all(obj)
    set_smooth(obj, 20)
    assign(obj, mat)
    return obj

turbine_wheel   = make_wheel("turbine_wheel",   11, -1, 0.0275, MAT_GRAPHITE, -0.085)
compressor_wheel = make_wheel("compressor_wheel",  8,  1, 0.0275, MAT_STEEL,    0.085)

# ─────────────────────────────────────────────────────────────────────────────
# V-BAND CLAMP  (blue accent — visible from front-right-elevated 3/4)
# ─────────────────────────────────────────────────────────────────────────────
bm = bmesh.new()
clamp_segs = 48
clamp_major = 0.038   # radius of ring centre
clamp_tube_r = 0.005  # cross-section tube radius
clamp_x = 0.048       # at compressor-to-center joint

for j in range(clamp_segs):
    ang0 = j / clamp_segs * 2 * math.pi
    ang1 = (j+1) / clamp_segs * 2 * math.pi
    sub_segs = 10
    for k in range(sub_segs):
        pa0 = k / sub_segs * 2 * math.pi
        pa1 = (k+1) / sub_segs * 2 * math.pi
        # torus parametric
        for aa, ab in [(ang0, ang1)]:
            for pa_a, pa_b in [(pa0, pa1)]:
                v0 = bm.verts.new(((clamp_major + clamp_tube_r*math.cos(pa_a))*math.cos(aa),
                                    (clamp_major + clamp_tube_r*math.cos(pa_a))*math.sin(aa),
                                    clamp_tube_r*math.sin(pa_a)))
                v1 = bm.verts.new(((clamp_major + clamp_tube_r*math.cos(pa_b))*math.cos(aa),
                                    (clamp_major + clamp_tube_r*math.cos(pa_b))*math.sin(aa),
                                    clamp_tube_r*math.sin(pa_b)))
                v2 = bm.verts.new(((clamp_major + clamp_tube_r*math.cos(pa_b))*math.cos(ab),
                                    (clamp_major + clamp_tube_r*math.cos(pa_b))*math.sin(ab),
                                    clamp_tube_r*math.sin(pa_b)))
                v3 = bm.verts.new(((clamp_major + clamp_tube_r*math.cos(pa_a))*math.cos(ab),
                                    (clamp_major + clamp_tube_r*math.cos(pa_a))*math.sin(ab),
                                    clamp_tube_r*math.sin(pa_a)))
                bm.faces.new([v0,v1,v2,v3])

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me_clamp = bpy.data.meshes.new("vband_clamp_me")
bm.to_mesh(me_clamp); bm.free()
vband_clamp = new_mesh_obj("vband_clamp", me_clamp)
vband_clamp.rotation_euler = (0, math.pi/2, 0)
vband_clamp.location = (clamp_x, 0, 0)
apply_all(vband_clamp)
set_smooth(vband_clamp)
assign(vband_clamp, MAT_BLUE)

# ─────────────────────────────────────────────────────────────────────────────
# ANIMATION  (Blender 4.4+ slot-based action API)
# ─────────────────────────────────────────────────────────────────────────────
turns = 6
total_angle = turns * 2 * math.pi


def new_action(name):
    """Create action with slot/layer/strip/channelbag (Blender 4.4+)."""
    act = bpy.data.actions.new(name)
    slot = act.slots.new(id_type='OBJECT', name=name)
    layer = act.layers.new(name="Layer")
    kfstrip = layer.strips.new(type='KEYFRAME')
    cb = kfstrip.channelbags.new(slot)
    return act, slot, cb


def add_fc(cb, data_path, index, pairs):
    """Add linear fcurve to channelbag."""
    fc = cb.fcurves.new(data_path=data_path, index=index)
    fc.keyframe_points.add(len(pairs))
    for i, (f, v) in enumerate(pairs):
        kp = fc.keyframe_points[i]
        kp.co = (float(f), float(v))
        kp.interpolation = 'LINEAR'
    fc.update()


def push_nla(obj, act, slot, track_name, frame_start=1):
    """Push action to new NLA track; bind slot to strip."""
    if not obj.animation_data:
        obj.animation_data_create()
    ad = obj.animation_data
    ad.action = None
    track = ad.nla_tracks.new()
    track.name = track_name
    strip = track.strips.new(track_name, frame_start, act)
    strip.name = track_name
    if hasattr(strip, 'action_slot') and slot is not None:
        try:
            strip.action_slot = slot
        except Exception:
            pass
    return track


def clear_anim(obj):
    if obj.animation_data:
        obj.animation_data_clear()
    obj.animation_data_create()


# ── RUN: spinning objects ─────────────────────────────────────────────────────
for obj in [shaft, turbine_wheel, compressor_wheel]:
    clear_anim(obj)
    act, slot, cb = new_action(f"{obj.name}_Run")
    add_fc(cb, "rotation_euler", 0, [(1, 0.0), (120, total_angle)])
    push_nla(obj, act, slot, "Run", 1)

# ── RUN: still objects (dummy constant location curve) ────────────────────────
for obj in [turbine_housing, compressor_housing, center_housing, vband_clamp]:
    clear_anim(obj)
    act, slot, cb = new_action(f"{obj.name}_Run")
    loc_x = obj.location.x
    add_fc(cb, "location", 0, [(1, loc_x), (120, loc_x)])
    push_nla(obj, act, slot, "Run", 1)

# ── EXPLODE: all objects (location, frames 1-48) ──────────────────────────────
explode_moves = {
    "turbine_housing":    (-0.08, 0.0, 0.0),
    "compressor_housing": ( 0.08, 0.0, 0.0),
    "vband_clamp":        ( 0.06, 0.0, 0.0),
    "turbine_wheel":      (-0.05, 0.0, 0.0),
    "compressor_wheel":   ( 0.05, 0.0, 0.0),
}

for obj in [shaft, turbine_housing, compressor_housing, center_housing,
            vband_clamp, turbine_wheel, compressor_wheel]:
    delta = explode_moves.get(obj.name, (0.0, 0.0, 0.0))
    act, slot, cb = new_action(f"{obj.name}_Explode")
    base = obj.location.copy()
    for axis_i, d in enumerate(delta):
        add_fc(cb, "location", axis_i,
               [(1, base[axis_i]), (48, base[axis_i] + d)])
    push_nla(obj, act, slot, "Explode", 1)

# ─────────────────────────────────────────────────────────────────────────────
# EXPORT
# ─────────────────────────────────────────────────────────────────────────────
bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format='GLB',
    export_yup=True,
    export_apply=True,
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_force_sampling=True,
    export_materials='EXPORT',
)
print(f"EXPORTED:{OUT}")
