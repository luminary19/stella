# FORGE.md — STELLA

> Forge project memory. Every Forge skill + agent reads this FIRST, before any geometry,
> material, animation, or export work. Derived from `ATELIER.md` (Blueprint Bright, LOCKED).

## Asset
Five web-ready, **rigid-keyframe-animated** mechanical car parts for the STELLA landing page's
interactive 3D demos. Stylized-precise (clean topology + correct proportions + smooth motion),
NOT CAD-exact photoreal. The Blueprint aesthetic forgives simplification.

## Target
- **Engine / delivery:** three.js / R3F (web). glTF-Binary `.glb`.
- **Compression:** **Meshopt** (`EXT_meshopt_compression`) — NOT Draco (assets are animated;
  Draco is geometry-only and would drop the animation-friendly path). KTX2 optional, off by default.
- **Asset class:** web hero prop (animated assembly), one per part.

## Coordinate system
Y-up, right-handed (glTF standard), **meters**, forward -Z. Each part **centered at origin**,
real-ish scale (see per-part sizes in delegation briefs). Apply transforms before export.

## Budgets (per part, hard caps)
- **Triangles:** <= ~150k tris (aim 40k–100k; the hero may use more detail, others less).
- **File size:** <= ~4 MB after Meshopt.
- **Texture:** prefer procedural/solid PBR (no image textures needed for this brushed-metal look);
  if any baked map is used, 1k–2k max, ORM-packed (AO->R, Rough->G, Metal->B).

## Render
- **Engine:** **Cycles CPU** (headless Windows — EEVEE headless is UNSUPPORTED on Windows).
- **QA preview:** 640x480, 16 samples, Cycles CPU — render + Read the PNG to confirm geometry.
- **Poster (final):** ~1600px 3/4 hero, 96–192 samples, **transparent background** (film
  transparent) + shadow-catcher contact shadow, soft studio 3-point / area light. AgX view transform.
  **No baked colored lighting** — neutral studio so the part reads on paper-white `#F4F3EF`.

## PBR workflow — metallic-roughness, on-brand
Principled BSDF -> glTF metallic-roughness. Linear/sRGB discipline (base color = sRGB hex below).
| Role | Hex (sRGB) | Metallic | Roughness | Notes |
|---|---|---|---|---|
| Brushed steel (primary body) | `#C7CCD1` | 1.0 | 0.34 | slight anisotropic feel via mid roughness |
| Graphite (secondary) | `#3A3E44` | 0.85 | 0.5 | housings, carriers, brackets |
| Near-black hub | `#14161A` | 0.7 | 0.42 | hats, hubs, dark cores |
| **Blueprint-blue accent (EXACTLY ONE detail/part)** | `#2F6BDB` | 0.6 | 0.28 | anodized — ONE small detail per part (a ring, bolt collar, label band, cap). The on-brand signature. |
| Pad friction / non-metal (where apt) | `#9AA0A6` | 0.0 | 0.8 | brake pad blocks etc. |
Studio background for posters is transparent; do NOT bake the page bg into the material.

## Animation — EXACTLY TWO clips, named EXACTLY `Run` and `Explode`
Rigid-body **keyframe** animation only — NO skinning, NO armature. Animate object TRS keyframes.
- **`Run`** — looping mechanism motion (seamless loop: first & last frame identical pose; set
  cyclic so it tiles). Frames 1–120 @ 24fps (5.0s) unless a part needs a different period.
- **`Explode`** — disassembly from assembled (t=0) -> fully exploded (t=1). Frames 1–48 @ 24fps
  (2.0s). The site scrubs/reverses this, so motion must be monotonic & clean from 0->1.
- **Export mechanism (reliable multi-object naming):** give EVERY animated object an NLA track
  named `Run` and an NLA track named `Explode`; export with glTF `export_animation_mode='NLA_TRACKS'`.
  The exporter merges same-named tracks across all objects into ONE glTF animation per track name
  -> exactly two animations, `Run` and `Explode`. **VERIFY post-export** with gltf-transform inspect.

## Toolchain (verified present, 2026-06-26)
- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe` (bpy 5.1.2). Headless:
  `& "<blender>" --background --factory-startup --python-exit-code 1 --python <script.py> -- <args>`
- **Python:** `python` (3.14) — UTF-8 stdout wrapper in scripts; `python` not `python3`.
- **Meshopt:** `npx --yes @gltf-transform/cli@latest meshopt <in.glb> <out.glb>` (gltf-transform 4.4.0).
  Also use `gltf-transform inspect <glb>` to verify animation names + tris.
- **WebP poster:** ffmpeg at
  `C:\Users\hoang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg.exe`
  — `ffmpeg -i poster.png -c:v libwebp -lossless 0 -quality 90 -y poster.webp` (alpha preserved).
- `magick` (ImageMagick) and global `gltfpack` are NOT installed — use ffmpeg + gltf-transform instead.

## Output paths
- **Working / intermediate:** `.forge-build/out/<slug>_*.{blend,glb,png}` (QA renders, raw GLB).
- **DELIVERABLES (write ONLY here):** `forge-exports/<slug>.glb` + `forge-exports/<slug>-poster.webp`.
- **Manifest:** `forge-exports/manifest.json` — JSON array of
  `{slug, glb, poster, clips:["Run","Explode"], tris, bbox, sizeMB}`, updated as each part ships.
- **Do NOT touch the rest of the project tree** — another agent builds the website concurrently.

## The 5 parts (deliver progressively in this order)
| # | slug | Run (loop) | Explode (0->1) | Notes |
|---|---|---|---|---|
| 1 | `brake-caliper` | drilled/vented rotor spins + caliper pistons clamp slightly | pads / pistons / caliper halves / rotor / hat separate | **HERO — matches reference, do FIRST** |
| 2 | `turbocharger` | turbine + compressor wheels spin fast on shared shaft | housings + CHRA + wheels separate | |
| 3 | `gearbox` | meshing gears rotate (correct relative directions) | gears + shafts + casing separate | gear teeth must visibly mesh |
| 4 | `coilover` | coil spring compress/rebound w/ damper stroke (seamless) | spring / damper / mounts separate | |
| 5 | `v12-engine` | 12 pistons reciprocate + crank rotates | banks / heads / crank / pistons separate | **HARDEST — do LAST; if it can't hit the bar, ship a clean simplified V12 block w/ visible cylinders** |

## Determinism
Seed ALL randomness: `random.seed(0)`, fixed noise/Geometry-Nodes seeds, Cycles
`use_animated_seed=False`. Emit reproducible SOURCE (.py) — never hand-tweaked binaries.
Idempotent: same script + same seed -> byte-stable geometry, comparable PNG.

## Validation gate (forge-validate, per part, before delivery)
Loads clean; **exactly two animations named `Run` + `Explode`**; tris <= ~150k; size <= ~4 MB;
no flipped normals; centered at origin, Y-up, meters; QA render is non-black with the part visible.

## Atelier link
- **world:** Production with award-grade signature moments (the interactive 3D demos).
- **aesthetic:** Blueprint Bright — bright technical-blueprint / Swiss engineering; paper-white
  world `#F4F3EF`; brushed steel + graphite + near-black, one blueprint-blue anodized accent.
- **signature:** the half-blueprint-wireframe / half-photoreal-render reveal (site-side); parts
  must read cleanly as a neutral studio render so the site can overlay blue drafting annotations.
- **primary OKLCH hue:** ~258 (blueprint blue `#2F6BDB`).
