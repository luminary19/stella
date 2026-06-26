# Reusable neutral-studio render harness for STELLA Forge parts.
# Imports an (uncompressed) GLB, strips animation to the assembled base pose, frames a 3/4 hero
# camera, lights a neutral 3-point studio, and renders a QA frame (opaque gray bg) + a poster
# (transparent film + contact shadow). Cycles CPU, AgX. Blender 5.1. Y-up glTF -> Z-up in Blender.
import bpy, sys, math, argparse
from mathutils import Vector
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--glb", required=True)
ap.add_argument("--poster", required=True)
ap.add_argument("--qa", required=True)
ap.add_argument("--res", type=int, default=1600)
ap.add_argument("--samples", type=int, default=96)
ap.add_argument("--qa_res", type=int, default=360)
ap.add_argument("--qa_samples", type=int, default=16)
# camera direction in Blender Z-up: +X right, -Y front, +Z up  (front-right-elevated 3/4)
ap.add_argument("--cam", default="1.0,-1.15,0.62")
ap.add_argument("--key", type=float, default=180.0)
ap.add_argument("--exposure", type=float, default=0.0)
ap.add_argument("--world", type=float, default=0.06)
ap.add_argument("--skip_poster", action="store_true")
ap.add_argument("--frame", type=int, default=1)
ap.add_argument("--mute_track", default="",
                help="isolate one clip as the web viewer would: mute NLA tracks / active actions "
                     "whose name contains this string (case-insensitive), e.g. 'Run' to view Explode")
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args.glb)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"

# Optionally isolate a single clip (the viewer plays ONE clip; it never stacks NLA tracks).
if args.mute_track:
    key = args.mute_track.lower()
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad:
            continue
        if ad.action and key in ad.action.name.lower():
            ad.action = None
        for tr in ad.nla_tracks:
            if key in tr.name.lower():
                tr.mute = True

# Assembled pose = frame 1 of the imported clips (Run/Explode both START assembled by contract).
# Do NOT clear animation: some parts store a non-assembled object base transform, so we must
# evaluate the animation at frame 1 to get the true assembled state.
scene.frame_set(args.frame)
bpy.context.view_layer.update()

# drop any imported cameras/lights
for ob in list(bpy.data.objects):
    if ob.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(ob, do_unlink=True)

mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in mesh_objs:
    for corner in o.bound_box:
        wc = o.matrix_world @ Vector(corner)
        for i in range(3):
            mn[i] = min(mn[i], wc[i]); mx[i] = max(mx[i], wc[i])
center = (mn + mx) * 0.5
diag = (mx - mn).length

# camera
cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 72
cam = bpy.data.objects.new("Cam", cam_data); scene.collection.objects.link(cam)
cx, cy, cz = [float(v) for v in args.cam.split(",")]
cdir = Vector((cx, cy, cz)).normalized()
cam.location = center + cdir * diag * 1.75
cam.rotation_euler = (center - cam.location).normalized().to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

def area(name, vec, energy, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = (1, 1, 1)
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
    lo.location = center + Vector(vec).normalized() * diag * 1.7
    lo.rotation_euler = (center - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()

area("key",  ( 1.1, -1.3,  1.5), args.key,        diag * 1.4)
area("fill", (-1.4, -0.7,  0.9), args.key * 0.32, diag * 2.2)
area("rim",  (-0.5,  1.3,  1.1), args.key * 0.55, diag * 1.1)

# neutral soft world (for metal reflections + ambient)
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.66, 0.66, 0.67, 1.0)
bg.inputs[1].default_value = args.world

# shadow-catcher ground just below part (Z-up)
bpy.ops.mesh.primitive_plane_add(size=diag * 8, location=(center.x, center.y, mn.z - 0.0008))
bpy.context.active_object.is_shadow_catcher = True

scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = args.exposure
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass

def render(path, res, samples, transparent):
    scene.render.film_transparent = transparent
    scene.render.resolution_x = res; scene.render.resolution_y = res
    scene.cycles.samples = samples
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

render(args.qa, args.qa_res, args.qa_samples, False)       # opaque gray, easy to verify
if not args.skip_poster:
    render(args.poster, args.res, args.samples, True)      # transparent + contact shadow
print("RENDER_DONE")
print("BBOX", [round(v, 4) for v in (mx - mn)])
