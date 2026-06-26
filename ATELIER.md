# ATELIER.md — STELLA

> Durable design brief. Every Atelier/Forge skill + agent reads this first.

## Project
- **Name:** STELLA — precision automotive mechanics (invented brand; *stella* = "star", Italian).
- **What:** Premium marketing/landing page for a precision car-parts machining shop. Centerpiece =
  real, interactive 3D demos of mechanical car parts (modelled in Blender via the Forge suite).
- **Root:** `C:\Users\hoang\Lumicity\Projects\Personal\Frotend-tests\stella`
- **Audience:** supercar owners, racing teams, automotive engineers, premium clients.
- **Register:** BRAND (distinctiveness is the bar) with production discipline.
- **World:** Production, with award-grade signature moments (the 3D demos + the half-blueprint reveal).

## Creative direction — LOCKED (#2 Blueprint Bright)
- **Reference image (aesthetic source of truth):**
  `C:\Users\hoang\Lumicity\Projects\Personal\Frotend-tests\stella\.atelier\moodboards\chosen-reference.png`
- **Aesthetic:** Bright technical-blueprint / Swiss engineering. Paper-white world, blueprint-blue
  drafting overlays (dimension lines, callout leaders, GD&T annotations, monospace specs), parts shown
  **half blue exploded-wireframe schematic / half photoreal render**. Faint engineering grid. Calm
  negative space.
- **Concept spine:** *"Every part — drawn and built to spec."* The site itself behaves like an
  engineering drawing you can rotate.
- **Signature moment:** the **half-blueprint / half-render reveal** — parts toggle/scrub between a blue
  exploded wireframe and a photoreal render, with live animated dimension callouts.
- **Palette (deconstructed from the reference):**
  - Paper bg `#F4F3EF` (warm off-white) · raised surface `#FBFAF7`
  - Blueprint blue (PRIMARY accent) `#2F6BDB` · deep navy `#16386E` · light azure `#9DC1F5` · grid line `#DFE6F2`
  - Brushed steel `#C7CCD1` · graphite text `#24282D` · near-black hub `#14161A`
  - Red spark (rare Ferrari nod) `#E2231A` — supercar-imagery moments ONLY, never a UI accent.
- **Type voice:** precise grotesque sans (display/UI) + technical monospace (data, annotations, specs,
  numbers). Foundations finalizes — leaning Geist Sans + Geist Mono (or Inter Tight + JetBrains Mono).
- **Layout archetype:** Swiss technical grid — strong baseline grid, hairline rules, dimension-line
  dividers, monospace labels w/ leader lines, data tables, asymmetric but rigorous.
- **Imagery:** photoreal Ferrari / supercar + Ferrari-parts photography, graded bright + cool to sit on
  paper-white (light scrims for text-over-image); 3D part posters from Forge; designed OG card + favicon
  (a blueprint datum-mark).
- **Motion budget:** purposeful + a few award moments — assembly-on-scroll, dimension lines drawing in,
  number tickers. Felt-not-seen for UI.

## Policies
- **Interactivity:** HIGH — interactive 3D demos (orbit / zoom / explode + play the mechanism).
- **Motion libraries:** GSAP + ScrollTrigger + Lenis (scroll choreography), anime.js (UI
  micro-interactions, number tickers, dimension-line draw), React Three Fiber + drei + three.js (3D
  demos). Respect `prefers-reduced-motion` everywhere.
- **Glassmorphism:** YES but RESTRAINED — blueprint-blue-tinted frosted glass for the primary
  buttons/pills + a few demo HUD panels, on the bright paper bg. NEVER glass-everywhere (slop tell).
- **Copy:** minimal, technical, confident. Specs over adjectives. Verb-first CTAs.

## Build stack
Next.js (App Router) + React + TypeScript · Tailwind v4 + shadcn/ui · React Three Fiber + drei + three ·
GSAP / ScrollTrigger / Lenis · anime.js. Static-export friendly; deploy-ready.

## 3D demos — Forge asset contract (5 parts)
Each part → web GLB `/forge/<slug>.glb` + poster `/forge/<slug>-poster.webp`:
| slug | Run clip (loop) | Explode clip (0→1) |
|---|---|---|
| `v12-engine` | pistons pump + crank spins | banks / heads / crank separate |
| `brake-caliper` | caliper pistons clamp + drilled rotor spins | pads / pistons / rotor / carrier separate |
| `turbocharger` | turbine + compressor wheels spin | housings / CHRA / wheels separate |
| `gearbox` | gears mesh + shafts rotate | gears / shafts / casing separate |
| `coilover` | spring compress/rebound damper stroke | spring / damper / mounts separate |

**Contract:** Y-up, meters, centered at origin · Meshopt-compressed (≤ ~4 MB each) · PBR
metallic-rough, on-brand (brushed steel / graphite / black + one blueprint-blue anodized accent) ·
EXACTLY two animation clips named `Run` (looping) and `Explode` (0→1 disassembly; viewer scrubs/reverses
it). Forge stages exports to `\forge-exports\`; integration copies them into `\public\forge\`.

## Anti-references / do-not
No dark carbon-fibre car-site cliché · no SaaS purple gradients · no glass-everywhere · no rainbow
charts · no centered "three equal cards" hero · no verbose marketing copy.

## Tokens
**Full system -> `design/tokens.css`** (role-named, OKLCH-first; build-engineer wires it into
`app/globals.css` as Tailwind v4 `@theme` -> shadcn vars). Authored by atelier-design-lead from the LOCKED
palette + the reference image; per-section spec in `design/analysis.md`. Contrast computed, not assumed.

- **Grounds:** `--bg` paper `#F4F3EF` - `--surface` `#FBFAF7` - `--surface-sunk`. **Ink:** `--ink` `#24282D`
  (13.4:1) - `--ink-soft` `#565D67` (5.99:1 muted AA) - `--hub` `#14161A` (16.3:1).
- **Accent SPLIT (the AA decision):** `--accent` blueprint-blue `#2F6BDB` = **4.45:1 on paper -> FAILS AA for
  small text**, so it is fills / large display / icons / dimension lines ONLY. `--accent-deep` = navy
  `#16386E` = **10.4:1** for small accent TEXT + links (`--link`). White on SOLID `--accent` = 4.94:1 ->
  button labels pass AA.
- **Support:** `--navy` `#16386E` (dark spec-band ground; pair `--text-on-dark` / `--azure` = 6.24:1 on navy)
  - `--azure` `#9DC1F5` - `--grid` `#DFE6F2` - `--steel` `#C7CCD1` are **decorative only** (~1.1-1.7:1 on
  paper, never text). `--spark` `#E2231A` = supercar imagery ONLY, never a UI accent.
- **Type:** `--font-sans` Geist Sans / Inter Tight (display + UI) - `--font-mono` Geist Mono / JetBrains Mono
  (ALL data, specs, numbers, annotations). Fluid `clamp()` scale `--text-2xs ... --text-4xl` (hero ~60->108px).
- **Space:** 8-pt `--space-3xs(4) ... --space-5xl(160)`; `--section-py` clamp(4->8rem); `--gutter`,
  `--container-max 1280`. **Radii (tight/technical, cap 8px):** `--radius-xs 2 / sm 4 / md 6 / lg 8`.
- **Lines/Glass/Motion:** `--hairline-w 1px`, `--rule-dim` (blueprint dimension line), `--datum-ink`, faint
  `--grid-line` (engineering-grid recipe in file); restrained `--glass-fill` (frosted nav/HUD) +
  `--glass-fill-strong` (primary CTA) ONLY; easings `--ease-technical` (UI) + `--ease-draw` (dimension
  lines) + `--ease-out`, `--dur-draw 900ms`, reduced-motion collapses durations.

## Pipeline status
- [x] direction LOCKED (Blueprint Bright) + reference image + ATELIER.md
- [x] design system: 7 section comps (`design/comps/`) + `design/analysis.md` + role-named OKLCH tokens
      (`design/tokens.css` → `src/app/globals.css`). Accent split computed for AA.
- [x] build: Next 16 + R3F/drei/three + GSAP/Lenis + anime.js v4 + Radix (shadcn substrate). 8 sections
      faithful to comps at desktop + mobile (`design/shots/`). `npm run build` CLEAN. Real mobile nav.
- [x] centerpiece: `<PartDemo slug>` proven live on PLACEHOLDER GLBs — orbit/zoom, Explode scrub 0→1,
      Run loop, Blueprint half-wireframe/half-render toggle, drafting HUD, poster + reduced-motion/no-WebGL
      fallback, lazy 3D (`design/shots/centerpiece/`). Coded strictly to the GLB contract.
- [~] ship: live-verified; one mobile overflow fixed (Process). Formal perf/a11y gate + adversarial review
      PARTIAL (subagent budget) — build is gate-aware by construction (computed/split AA, reduced-motion,
      PE reveals, accessible 3D fallback, dimensioned images, focus mgmt, skip link).
- [ ] Forge: 5 real parts → GLB + poster (per contract) — IN PROGRESS (`.forge-build/` has brake-caliper).
      INTEGRATE: copy `forge-exports/<slug>.glb` → `public/forge/<slug>.glb` (overwrite placeholder; ZERO
      viewer change), then add `public/forge/<slug>-poster.webp`.
