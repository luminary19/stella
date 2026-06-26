import sys
sys.stdout.reconfigure(encoding="utf-8")
import math, random, os

random.seed(0)

try:
    import bpy, bmesh
    from mathutils import Vector

    def main():
        # ── Clear scene ──────────────────────────────────────────────────────
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete(use_global=False)
        for blk in (bpy.data.meshes, bpy.data.materials,
                    bpy.data.actions, bpy.data.armatures):
            for item in list(blk):
                blk.remove(item)

        scene = bpy.context.scene
        scene.render.fps = 24
        scene.frame_start = 1
        scene.frame_end = 120

        # ── Materials ─────────────────────────────────────────────────────────
        def make_mat(name, hex_col, metallic, roughness):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nodes = m.node_tree.nodes
            pb = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if pb is None:
                pb = nodes.new('ShaderNodeBsdfPrincipled')
            r = int(hex_col[1:3], 16) / 255
            g = int(hex_col[3:5], 16) / 255
            b = int(hex_col[5:7], 16) / 255
            pb.inputs["Base Color"].default_value = (r, g, b, 1)
            pb.inputs["Metallic"].default_value = metallic
            pb.inputs["Roughness"].default_value = roughness
            return m

        mat_graphite = make_mat("graphite", "#3A3E44", 0.85, 0.50)
        mat_steel    = make_mat("steel",    "#C7CCD1", 1.00, 0.34)
        mat_blue     = make_mat("blue",     "#2F6BDB", 0.60, 0.28)

        def assign(obj, mat):
            obj.data.materials.clear()
            obj.data.materials.append(mat)

        def link_obj(obj):
            bpy.context.collection.objects.link(obj)
            return obj

        def apply_tf(obj):
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            obj.select_set(False)

        def set_spin_origin(obj, cy, cz):
            """Snap object origin onto the part's spin axis (line through (0,cy,cz) ∥ X),
            keeping world geometry fixed. Lets rotation_euler about X spin IN PLACE
            instead of orbiting the world axis."""
            for v in obj.data.vertices:
                v.co.y -= cy
                v.co.z -= cz
            obj.location = (0.0, cy, cz)

        # ── Engine geometry constants ─────────────────────────────────────────
        VANGLE    = math.radians(30)
        N         = 6
        PITCH     = 0.07
        ENG_LEN   = PITCH * (N - 1)        # 0.35 m
        CYL_XS    = [-(ENG_LEN/2) + i*PITCH for i in range(N)]
        CYL_R     = 0.024
        CYL_H     = 0.10
        STROKE    = 0.04
        BLOCK_H   = 0.09
        BLOCK_W   = 0.060
        BLOCK_L   = ENG_LEN/2 + 0.025

        # Resolution constants (tuned for ~30k target)
        SEG_BARREL  = 36   # sides on barrel cylinders
        RING_BARREL = 10   # height loops on barrels
        SEG_CRANK   = 32   # sides on crank journals/pins
        RING_CRANK  = 6    # height loops on crank segments
        SEG_PISTON  = 28   # sides on pistons
        RING_PISTON = 6    # height loops on pistons

        # ── Low-level bmesh primitives ────────────────────────────────────────
        def box_bm(bm, x0, x1, y0, y1, z0, z1):
            v = [
                Vector((x0,y0,z0)), Vector((x1,y0,z0)),
                Vector((x1,y1,z0)), Vector((x0,y1,z0)),
                Vector((x0,y0,z1)), Vector((x1,y0,z1)),
                Vector((x1,y1,z1)), Vector((x0,y1,z1)),
            ]
            bvs = [bm.verts.new(vv) for vv in v]
            for f in [(0,1,2,3),(4,5,6,7),(0,1,5,4),
                      (2,3,7,6),(0,3,7,4),(1,2,6,5)]:
                bm.faces.new([bvs[i] for i in f])

        def cyl_z_bm(bm, cx, cy, z0, z1, r, segs=24, rings=1):
            """Cylinder along local Z from z0 to z1, with ring divisions."""
            dz = (z1 - z0) / rings
            all_rings = []
            for ri in range(rings + 1):
                z = z0 + ri * dz
                ring = []
                for s in range(segs):
                    a = 2*math.pi*s/segs
                    ring.append(bm.verts.new(
                        Vector((cx + r*math.cos(a), cy + r*math.sin(a), z))))
                all_rings.append(ring)
            for ri in range(rings):
                rb = all_rings[ri]; rt = all_rings[ri+1]
                for s in range(segs):
                    bm.faces.new([rb[s], rb[(s+1)%segs],
                                  rt[(s+1)%segs], rt[s]])
            cb = bm.verts.new(Vector((cx, cy, z0)))
            ct = bm.verts.new(Vector((cx, cy, z1)))
            for s in range(segs):
                bm.faces.new([cb, all_rings[0][(s+1)%segs], all_rings[0][s]])
                bm.faces.new([ct, all_rings[-1][s], all_rings[-1][(s+1)%segs]])

        def cyl_x_bm(bm, x0, x1, cy, cz, r, segs=24, rings=1):
            """Cylinder along X axis at world-Y=cy, world-Z=cz, with ring divisions."""
            dx = (x1 - x0) / rings
            all_rings = []
            for ri in range(rings + 1):
                x = x0 + ri * dx
                ring = []
                for s in range(segs):
                    a = 2*math.pi*s/segs
                    ring.append(bm.verts.new(
                        Vector((x, cy + r*math.cos(a), cz + r*math.sin(a)))))
                all_rings.append(ring)
            for ri in range(rings):
                rl = all_rings[ri]; rr = all_rings[ri+1]
                for s in range(segs):
                    bm.faces.new([rl[s], rr[s],
                                  rr[(s+1)%segs], rl[(s+1)%segs]])
            cl = bm.verts.new(Vector((x0, cy, cz)))
            cr_v = bm.verts.new(Vector((x1, cy, cz)))
            for s in range(segs):
                bm.faces.new([cl, all_rings[0][(s+1)%segs], all_rings[0][s]])
                bm.faces.new([cr_v, all_rings[-1][s], all_rings[-1][(s+1)%segs]])

        def disk_x_bm(bm, x0, x1, r, segs=32):
            """Solid disk / web cylinder along X, full radius (counterweight shape)."""
            cyl_x_bm(bm, x0, x1, 0, 0, r, segs=segs, rings=2)

        # ── Bank blocks + 6 barrels ───────────────────────────────────────────
        def make_bank(name, sign):
            bm = bmesh.new()

            # Main block base
            box_bm(bm, -BLOCK_L, BLOCK_L,
                   -BLOCK_W/2, BLOCK_W/2,
                   0, BLOCK_H)

            # Oil sump skirt below block (adds mass/readability)
            sump_w = BLOCK_W * 0.7
            box_bm(bm, -BLOCK_L*0.9, BLOCK_L*0.9,
                   -sump_w/2, sump_w/2,
                   -0.03, 0)

            # Coolant rib strips on block sides (visual detail)
            rib_h = BLOCK_H * 0.4
            for rib_x in CYL_XS:
                box_bm(bm, rib_x - 0.006, rib_x + 0.006,
                       -BLOCK_W/2 - 0.005, -BLOCK_W/2,
                       BLOCK_H*0.3, BLOCK_H*0.3 + rib_h)
                box_bm(bm, rib_x - 0.006, rib_x + 0.006,
                        BLOCK_W/2, BLOCK_W/2 + 0.005,
                        BLOCK_H*0.3, BLOCK_H*0.3 + rib_h)

            # 6 barrel cylinders standing up from top of block
            for xi in CYL_XS:
                cyl_z_bm(bm, xi, 0,
                          BLOCK_H, BLOCK_H + CYL_H,
                          CYL_R,
                          segs=SEG_BARREL, rings=RING_BARREL)

            bm.normal_update()
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me); bm.free()
            obj = link_obj(bpy.data.objects.new(name, me))
            assign(obj, mat_graphite)
            tilt = sign * VANGLE
            obj.rotation_euler = (tilt, 0, 0)
            obj.location = (0, sign * 0.008, 0)
            apply_tf(obj)
            return obj

        bank_left  = make_bank("bank_left",  +1)
        bank_right = make_bank("bank_right", -1)

        # ── Cylinder heads ────────────────────────────────────────────────────
        def make_head(name, sign):
            bm = bmesh.new()
            HH = 0.045
            HW = BLOCK_W / 2
            HL = BLOCK_L

            # Head block
            box_bm(bm, -HL, HL, -HW, HW, 0, HH)

            # Cam cover main ridge
            RH = 0.028; RW = HW * 0.55; RL = HL * 0.90
            box_bm(bm, -RL, RL, -RW, RW, HH, HH + RH)

            # Cam lobe bumps along top (one per cylinder = 6 small boxes)
            BW = RW * 0.5; BH = 0.012; BL = 0.016
            for xi in CYL_XS:
                box_bm(bm, xi - BL, xi + BL, -BW, BW, HH + RH, HH + RH + BH)

            # Spark plug boss cylinders (one per cylinder, offset from cam)
            for xi in CYL_XS:
                cyl_z_bm(bm, xi, HW * 0.3,
                          0, HH + RH,
                          0.009,
                          segs=12, rings=3)

            # End face plates
            END_T = 0.010
            box_bm(bm, -HL, -HL+END_T, -HW, HW, 0, HH+RH)
            box_bm(bm,  HL-END_T, HL,  -HW, HW, 0, HH+RH)

            bm.normal_update()
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me); bm.free()
            obj = link_obj(bpy.data.objects.new(name, me))
            assign(obj, mat_graphite)
            tilt = sign * VANGLE
            z_local = BLOCK_H + CYL_H
            dy = -z_local * math.sin(tilt)
            dz =  z_local * math.cos(tilt)
            obj.rotation_euler = (tilt, 0, 0)
            obj.location = (0, sign * 0.008 + dy, dz)
            apply_tf(obj)
            return obj

        head_left  = make_head("head_left",  +1)
        head_right = make_head("head_right", -1)

        # ── Crankshaft ────────────────────────────────────────────────────────
        def make_crankshaft():
            bm = bmesh.new()

            SR       = 0.016   # main journal radius
            TR       = 0.013   # throw pin radius
            THROW_R  = 0.032   # throw offset (eccentricity)
            WEB_R    = THROW_R + 0.010
            JOURNAL_W = 0.012
            THROW_W   = 0.012
            WEB_W     = 0.009

            x_start = CYL_XS[0] - PITCH/2 - 0.015

            x = x_start
            for i in range(N):
                xi   = CYL_XS[i]
                jlen = (xi - x) - WEB_W * 2 - THROW_W
                if i == 0:
                    jlen = xi - x - WEB_W - THROW_W
                jlen = max(jlen, JOURNAL_W)

                phase  = 2*math.pi * i / N
                pin_y  = THROW_R * math.cos(phase)
                pin_z  = THROW_R * math.sin(phase)

                # Main journal
                cyl_x_bm(bm, x, x + jlen, 0, 0, SR,
                          segs=SEG_CRANK, rings=RING_CRANK)
                x += jlen

                # Left counterweight web (disk)
                disk_x_bm(bm, x, x + WEB_W, WEB_R, segs=SEG_CRANK)
                x += WEB_W

                # Throw pin journal
                cyl_x_bm(bm, x, x + THROW_W, pin_y, pin_z, TR,
                          segs=SEG_CRANK, rings=RING_CRANK)
                x += THROW_W

                # Right counterweight web (disk)
                disk_x_bm(bm, x, x + WEB_W, WEB_R, segs=SEG_CRANK)
                x += WEB_W

            # Final journal to end
            x_end = CYL_XS[-1] + PITCH/2 + 0.015
            cyl_x_bm(bm, x, x_end, 0, 0, SR,
                     segs=SEG_CRANK, rings=RING_CRANK)

            bm.normal_update()
            me = bpy.data.meshes.new("crankshaft")
            bm.to_mesh(me); bm.free()
            obj = link_obj(bpy.data.objects.new("crankshaft", me))
            assign(obj, mat_steel)
            obj.location = (0, 0, -0.055)
            apply_tf(obj)
            return obj

        crankshaft = make_crankshaft()
        # Crank journals run along X at Z=-0.055; snap origin onto that axis so Run spins
        # it IN PLACE (was orbiting the world X axis -> a 110 mm wobble).
        set_spin_origin(crankshaft, 0.0, -0.055)

        # ── Pistons ───────────────────────────────────────────────────────────
        def make_piston(name, sign, cyl_idx):
            bm = bmesh.new()
            PR = CYL_R * 0.86
            PH = 0.032

            # Main body with piston ring groove sections
            GROOVE_D = 0.003    # groove depth
            GROOVE_W = 0.004    # groove width
            groove_zs = [PH*0.7, PH*0.55, PH*0.40]   # 3 ring grooves

            # Build piston body as segments between grooves
            z_segs = sorted([0, PH] + groove_zs + [gz + GROOVE_W for gz in groove_zs])
            for si in range(len(z_segs)-1):
                z0s = z_segs[si]; z1s = z_segs[si+1]
                if z1s - z0s < 1e-5:
                    continue
                in_groove = any(abs(z0s - gz) < 1e-4 for gz in groove_zs)
                rr = PR - GROOVE_D if in_groove else PR
                cyl_z_bm(bm, 0, 0, z0s, z1s, rr,
                          segs=SEG_PISTON, rings=max(1, RING_PISTON//3))

            # Piston crown (flat top disk cap)
            ct = bm.verts.new(Vector((0, 0, PH)))
            cap_v = [bm.verts.new(Vector((PR*math.cos(2*math.pi*s/SEG_PISTON),
                                          PR*math.sin(2*math.pi*s/SEG_PISTON), PH)))
                     for s in range(SEG_PISTON)]
            for s in range(SEG_PISTON):
                bm.faces.new([ct, cap_v[s], cap_v[(s+1)%SEG_PISTON]])

            # Piston skirt bottom
            cb = bm.verts.new(Vector((0, 0, 0)))
            bot_v = [bm.verts.new(Vector((PR*math.cos(2*math.pi*s/SEG_PISTON),
                                           PR*math.sin(2*math.pi*s/SEG_PISTON), 0)))
                     for s in range(SEG_PISTON)]
            for s in range(SEG_PISTON):
                bm.faces.new([cb, bot_v[(s+1)%SEG_PISTON], bot_v[s]])

            bm.normal_update()
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me); bm.free()
            obj = link_obj(bpy.data.objects.new(name, me))
            assign(obj, mat_steel)

            xi   = CYL_XS[cyl_idx]
            tilt = sign * VANGLE
            z_loc = BLOCK_H + CYL_H * 0.55
            dy   = -z_loc * math.sin(tilt)
            dz   =  z_loc * math.cos(tilt)
            obj.rotation_euler = (tilt, 0, 0)
            obj.location = (xi, sign * 0.008 + dy, dz)
            apply_tf(obj)
            return obj

        piston_objs = []
        for i in range(N):
            piston_objs.append(make_piston(f"piston_{i+1}",  +1, i))
        for i in range(N):
            piston_objs.append(make_piston(f"piston_{i+7}", -1, i))

        # ── Blue intake plenum — the prominent valley CROWN (the single blue accent) ──
        # Raised to ZB=0.150 and enlarged so it stands proud in the V and clearly reads
        # blueprint-blue from the 3/4 hero (was a small narrow cover buried in the valley).
        def make_blue_cover():
            bm = bmesh.new()
            CL  = ENG_LEN/2 + 0.020
            BW  = 0.078; TW = 0.052; H = 0.080; ZB = 0.150

            # Main trapezoid body
            v = [
                Vector((-CL,-BW/2,ZB)), Vector((CL,-BW/2,ZB)),
                Vector((CL, BW/2,ZB)),  Vector((-CL, BW/2,ZB)),
                Vector((-CL,-TW/2,ZB+H)), Vector((CL,-TW/2,ZB+H)),
                Vector((CL, TW/2,ZB+H)),  Vector((-CL, TW/2,ZB+H)),
            ]
            bvs = [bm.verts.new(vv) for vv in v]
            for f in [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)]:
                bm.faces.new([bvs[i] for i in f])

            # Fuel rail / injector boss bumps along the crown top (6, taller & prouder)
            for xi in CYL_XS:
                cyl_z_bm(bm, xi, 0, ZB+H, ZB+H+0.024, 0.009,
                          segs=12, rings=3)

            # End flanges
            FT = 0.012; FH = H*0.55
            box_bm(bm, -CL-FT, -CL, -BW/2, BW/2, ZB, ZB+FH)
            box_bm(bm,  CL, CL+FT, -BW/2, BW/2, ZB, ZB+FH)

            bm.normal_update()
            me = bpy.data.meshes.new("blue_vee_cover")
            bm.to_mesh(me); bm.free()
            obj = link_obj(bpy.data.objects.new("blue_vee_cover", me))
            assign(obj, mat_blue)
            apply_tf(obj)
            return obj

        blue_vee_cover = make_blue_cover()

        # ── Blender 5.x compatible fcurve iteration ───────────────────────────
        def iter_fcurves(act):
            try:
                yield from act.fcurves
            except AttributeError:
                for layer in act.layers:
                    for strip in layer.strips:
                        try:
                            for cb in strip.channelbags:
                                yield from cb.fcurves
                        except AttributeError:
                            pass

        def linear_fcurves(act):
            for fc in iter_fcurves(act):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

        def ensure_anim(obj):
            if obj.animation_data is None:
                obj.animation_data_create()

        def push_to_nla(obj, track_name, f_start, f_end):
            act = obj.animation_data.action
            track = obj.animation_data.nla_tracks.new()
            track.name = track_name
            strip = track.strips.new(track_name, int(f_start), act)
            strip.frame_start = f_start
            strip.frame_end   = f_end
            obj.animation_data.action = None

        def key_loc(obj, frame, loc):
            obj.location = Vector(loc)
            obj.keyframe_insert("location", frame=frame)

        # ══════════════════════════════════════════════════════════════════════
        # RUN clip — frames 1..120  (2 full crank turns → seamless)
        # ══════════════════════════════════════════════════════════════════════

        # Crankshaft: 2 full rotations about X
        ensure_anim(crankshaft)
        crank_act = bpy.data.actions.new("crankshaft_Run")
        crankshaft.animation_data.action = crank_act
        crankshaft.rotation_euler = (0, 0, 0)
        crankshaft.keyframe_insert("rotation_euler", frame=1)
        crankshaft.rotation_euler = (4*math.pi, 0, 0)
        crankshaft.keyframe_insert("rotation_euler", frame=120)
        linear_fcurves(crank_act)
        push_to_nla(crankshaft, "Run", 1, 120)

        # Pistons: reciprocate along bore axis, phase-spread
        for idx, pobj in enumerate(piston_objs):
            bank_idx = idx // N
            cyl_idx  = idx % N
            sign     = +1 if bank_idx == 0 else -1
            phase    = 2*math.pi * cyl_idx / N
            tilt     = sign * VANGLE
            dy_hat   = -math.sin(tilt)
            dz_hat   =  math.cos(tilt)

            base = pobj.location.copy()
            ensure_anim(pobj)
            act = bpy.data.actions.new(f"{pobj.name}_Run")
            pobj.animation_data.action = act

            STEPS = 48
            for fi in range(STEPS + 1):
                frame = 1 + fi * (120 - 1) / STEPS
                theta = phase + 4*math.pi * fi / STEPS
                ofs   = (STROKE / 2) * math.cos(theta)
                key_loc(pobj, frame,
                    (base.x, base.y + ofs*dy_hat, base.z + ofs*dz_hat))
            linear_fcurves(act)
            push_to_nla(pobj, "Run", 1, 120)

        # Static objects: single-frame hold so they own a Run NLA track
        for sobj in [bank_left, bank_right, head_left, head_right, blue_vee_cover]:
            ensure_anim(sobj)
            act = bpy.data.actions.new(f"{sobj.name}_Run")
            sobj.animation_data.action = act
            bloc = sobj.location.copy()
            key_loc(sobj, 1,   (bloc.x, bloc.y, bloc.z))
            key_loc(sobj, 120, (bloc.x, bloc.y, bloc.z))
            linear_fcurves(act)
            push_to_nla(sobj, "Run", 1, 120)

        # ══════════════════════════════════════════════════════════════════════
        # EXPLODE clip — frames 1..48  (monotonic 0→1, assembled at frame 1)
        # ══════════════════════════════════════════════════════════════════════
        EF = 48

        def explode_loc(obj, delta, act_name):
            ensure_anim(obj)
            act = bpy.data.actions.new(act_name)
            obj.animation_data.action = act
            b = obj.location.copy()
            key_loc(obj, 1,  (b.x, b.y, b.z))
            key_loc(obj, EF, (b.x+delta[0], b.y+delta[1], b.z+delta[2]))
            linear_fcurves(act)
            push_to_nla(obj, "Explode", 1, EF)

        explode_loc(bank_left,      ( 0, -0.18,  0.04), "bank_left_Explode")
        explode_loc(bank_right,     ( 0,  0.18,  0.04), "bank_right_Explode")
        explode_loc(head_left,      ( 0, -0.22,  0.14), "head_left_Explode")
        explode_loc(head_right,     ( 0,  0.22,  0.14), "head_right_Explode")
        explode_loc(blue_vee_cover, ( 0,  0.00,  0.18), "blue_vee_cover_Explode")
        explode_loc(crankshaft,     ( 0,  0.00, -0.16), "crankshaft_Explode")

        for idx, pobj in enumerate(piston_objs):
            bank_idx = idx // N
            sign     = +1 if bank_idx == 0 else -1
            tilt     = sign * VANGLE
            pull     = 0.14
            explode_loc(pobj,
                        (0, sign * pull * 0.45, pull * 1.1),
                        f"{pobj.name}_Explode")

        # ── Export GLB ────────────────────────────────────────────────────────
        args = sys.argv
        if '--' in args:
            rest = args[args.index('--')+1:]
            out_path = rest[1] if len(rest) > 1 else rest[0]
        else:
            out_path = ("C:/Users/hoang/Lumicity/Projects/Personal/"
                        "Frotend-tests/stella/.forge-build/out/v12-engine_raw.glb")

        os.makedirs(os.path.dirname(out_path), exist_ok=True)

        # Save a .blend with the authored Run+Explode NLA tracks intact (for clean QA).
        bpy.ops.wm.save_as_mainfile(filepath=out_path[:-4] + ".blend")

        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(
            filepath=out_path,
            export_format='GLB',
            export_yup=True,
            export_apply=True,
            export_animations=True,
            export_animation_mode='NLA_TRACKS',
            export_nla_strips_merged_animation_name='',
            export_optimize_animation_size=False,
            export_draco_mesh_compression_enable=False,
        )

        total_tris = 0
        for obj in bpy.data.objects:
            if obj.type == 'MESH':
                for poly in obj.data.polygons:
                    total_tris += max(1, len(poly.vertices) - 2)

        sz = os.path.getsize(out_path) / (1024*1024)
        print(f"TRIS:{total_tris}")
        print(f"SIZE_MB:{sz:.2f}")
        print(f"OUT:{out_path}")

    main()

except Exception as exc:
    import traceback
    traceback.print_exc()
    print(f"ERROR: {exc}", file=sys.stderr)
    sys.exit(1)
