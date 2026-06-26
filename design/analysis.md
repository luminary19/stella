# STELLA — Comp Analysis (the build spec)

> **Read this with `design/tokens.css` open.** Every comp in `design/comps/NN-name.png` is the
> source of truth for its section; this file is the written transcription a build-engineer
> implements from **cold**. One comp per section, none cropped, all rendered under the single
> LOCKED STYLE SPEC ("Blueprint Bright") and anchored to `.atelier/moodboards/chosen-reference.png`.
> Direction is LOCKED in `ATELIER.md` (#2 Blueprint Bright) — do not re-derive it.

Aesthetic in one line: **a Swiss engineering drawing you can rotate** — warm paper-white, faint
engineering grid, blueprint-blue drafting overlays (dimension lines, leader/extension lines,
arrowheads, GD&T feature-control frames, boxed datum marks), monospace specs, and mechanical parts
shown **half blue exploded-wireframe / half photoreal render**. Calm negative space. No glow, no
gradient slop, tight technical radii.

---

## 0. Global system (applies to every section)

### Palette — hex + COMPUTED contrast (sRGB WCAG 2.x; do not re-assume)
| Token | Hex | Role | Key contrast |
|---|---|---|---|
| `--bg` | `#F4F3EF` | warm paper, page ground | — |
| `--surface` | `#FBFAF7` | raised cards/panels | — |
| `--ink` | `#24282D` | primary text | **13.35:1** on paper (AAA) |
| `--ink-soft` | `#565D67` | muted/secondary text, captions | **5.99:1** on paper (AA) |
| `--hub` | `#14161A` | near-black, max-contrast marks | **16.31:1** on paper |
| `--accent` | `#2F6BDB` | blueprint-blue — FILLS, large display, icons, **dimension lines** | **4.45:1 on paper → FAILS AA for small text** |
| `--accent-deep` / `--navy` | `#16386E` | small accent TEXT + links; dark spec-band ground | **10.36:1** on paper (AAA) |
| `--azure` | `#9DC1F5` | light schematic line; text **on navy** | 1.66:1 on paper (decorative); **6.24:1 on navy** (AA) |
| `--grid` | `#DFE6F2` | faint engineering grid / hairline rule | 1.13:1 (decorative only) |
| `--steel` | `#C7CCD1` | brushed-steel surfaces/chips | 1.46:1 (decorative only) |
| `--spark` | `#E2231A` | RARE red — **supercar imagery ONLY**, never UI | n/a |
| white on `--accent` | `#FFF`/`#2F6BDB` | primary-button label | **4.94:1** (AA) |

**THE AA RULE (non-negotiable):** blueprint-blue `#2F6BDB` is **fills / large type / icons / dimension
lines only**. Any small accent **text** (eyebrows, inline links, card "Open demo", prices) uses
`--accent-deep` (navy `#16386E`, 10.4:1). Drafting **leader/dimension lines + arrowheads** may stay
`--accent` (graphic, not body copy); small **callout numerals that must be read as content** should
render in `--accent-deep`. azure/steel/grid are decorative — **never** body text on paper.

### Type
- **Display + UI:** `--font-sans` = Geist Sans / Inter Tight (precise grotesque). Tight tracking on
  large sizes (`--tracking-tight` / `--tracking-snug`), `--leading-display` 1.02 on hero.
- **ALL data, specs, numbers, labels, eyebrows, annotations, nav, fine print:** `--font-mono` =
  Geist Mono / JetBrains Mono. Uppercase mono labels use `--tracking-wide` (0.08em).
- Fluid scale `--text-2xs … --text-4xl` (see tokens.css). Hero display = `--text-4xl` (~60→108px).

### Structure / spacing / radius / motion
- 8-pt spacing scale; **32px baseline grid** (`--grid-unit`) is also the visible engineering grid module.
- `--container-max` 1280px; `--gutter` clamp(16→64px); `--section-py` clamp(64→128px).
- Radii **tight**: `--radius-xs 2 / sm 4 / md 6 / lg 8` (cap 8px; nothing pillowy, no full pills).
- Hairlines `--hairline-w` 1px in `--grid`/`--border`; **dimension-line dividers** = thin `--accent`
  rules with end ticks (and optional dim value), used instead of plain borders where it reads technical.
- **Glass (restrained):** `--glass-fill` (frosted, blue-tinted) for the nav bar + a few HUD panels;
  `--glass-fill-strong` (high-opacity accent) for the **primary CTA** only. `backdrop-filter: blur` +
  1px `--glass-border` + inset top highlight. NEVER glass-everywhere.
- **Motion:** `--ease-technical` for UI snaps; `--ease-draw` (+ `--dur-draw` 900ms) for dimension lines
  drawing in (animate `stroke-dashoffset`); `--ease-out` for assembly/reveal. Respect reduced-motion.

### Recurring components (shared library — build once, reuse)
1. **Datum mark** — small square (`--radius-xs`, 1px `--datum-ink` border) containing a letter (usually
   `A`), mono. Appears in nav, footer, HUD tags, beside the wordmark.
2. **Dimension line** — thin `--accent` line, extension lines + arrowheads at both ends, optional mono
   dim value centered above (e.g. `380.0`). Horizontal (section tops) and vertical (framing images).
3. **GD&T feature-control frame** — boxed mono cells, e.g. `// 0.05 | A` (parallelism) or `0.02 | A`.
4. **Leader callout** — short angled `--accent` line + arrowhead from a part feature to a mono label.
5. **Mono spec table** — 2-col label/value rows, hairline row rules, `--ink-soft` values, mono `--text-2xs`.
6. **Glass pill button** — `--radius-md`; primary = `--glass-fill-strong` + white label; secondary/ghost
   = transparent + 1px `--border` + `--ink` label; tertiary = inline `--link` text + `→`.
7. **Part render** — the signature half-wireframe(`--accent` line-art on left)/half-photoreal(right) asset.
8. **Color-chip legend** — row of 5 small `--radius-xs` chips (navy/blue/azure/steel/grid) + tiny hex labels.

---

## 1. `01-hero.png` — Hero + sticky nav
**Composition anchor:** image-as-canvas / asymmetric offset (NOT cloned left-text/right-image): the part
is the canvas center-right, text sits lower-left over open paper, nav pinned full-width on top.
**Background:** warm paper `--bg` + faint 32px engineering grid; very calm negative space.

**Sticky nav (persistent chrome, frosted glass `--glass-fill`, full-width, height ~64–72px):**
- Left: a **datum mark** `[A]` + wordmark **`STELLA`** (sans, caps, ~`--text-md`, `--tracking-wide`, `--ink`).
- Right cluster: mono links **`Parts`  `Process`  `Specs`  `Contact`** (`--font-mono`, `--text-xs/sm`,
  `--ink`; active/hover → `--link`), then the **primary glass pill `Request a quote`**
  (`--glass-fill-strong`, white label, `--radius-md`).

**Hero visual:** one **large cross-drilled brake rotor**, 3/4 angle, center-right. LEFT half =
blueprint-blue exploded **wireframe** (concentric construction circles, radial spokes, hatching, thin
line-art in `--accent`); RIGHT half = **photoreal** PBR (drilled metallic face, black hat/bell, brushed
steel, soft cool studio light). Matches `chosen-reference.png` exactly.

**Drafting HUD around the part** (all `--accent` lines, mono numerals; render small numerals in
`--accent-deep` for AA): top diameter **`Ø380.0`** (extension lines + arrows), right thickness **`32.0`**,
bottom linear **`48.5`**, left **`M12 x 1.25`** over **`6X EQ SP`**, GD&T frame **`// 0.05 | A`**, boxed
datum **`A`**.

**Text block (lower-left, over paper):**
- Display headline **`Built to spec.`** — `--font-sans`, `--text-4xl`, weight 600–700, `--tracking-tight`,
  `--leading-display`, `--ink`.
- Supporting line **`Precision machined car parts, drawn and built to tolerance.`** — `--font-mono`,
  `--text-sm/base`, `--ink-soft`, max ~2 lines, `--measure`-constrained.
- Button row: primary glass **`Explore the parts`** (`--glass-fill-strong` + white) + ghost
  **`Watch a demo`** (transparent, 1px `--border`, `--ink`). Gap `--space-sm`.

**Spacing:** nav padding-x `--gutter`; text block bottom/left offset ~`--space-2xl`; headline→support
`--space-md`; support→buttons `--space-lg`. **Radius:** buttons/pill `--radius-md`. Reduced-motion:
dimension lines appear static (no draw-in).

---

## 2. `02-parts-grid.png` — Parts catalogue (THE centerpiece grid)
**Composition anchor:** top-left lead + a single rigorous 5-up Swiss row. **Background:** `--bg` + faint grid.
A horizontal **dimension line** with end ticks spans the full width above the cards.

**Header (top-left):**
- Eyebrow **`05 PARTS`** — mono, `--text-xs`, `--tracking-wide`, **`--accent-deep`** (AA).
- Headline **`Five mechanisms, drawn and built.`** — sans, `--text-2xl`, weight 600, `--tracking-snug`,
  `--ink`, 2 lines.
- Caption (right of headline) **`Each part runs and explodes in the browser.`** — mono, `--text-sm`, `--ink-soft`.

**Card row — 5 EQUAL cards**, separated by hairline `--border` rules / dimension-line dividers; gap
`--space-md`; cards are `--surface` with a faint `--accent` tint, 1px `--border`, **`--radius-sm` (4px)**.
**No cards-inside-cards.** Each card top→bottom:
1. **Blueprint line-art thumbnail** of the part (`--accent` line drawing on paper), ~square, top of card.
2. **Mono label** (`--font-mono`, `--text-sm`, `--ink`, `--tracking-wide`).
3. **Mono spec line** (`--text-xs`, `--ink-soft`).
4. **`Open demo →`** affordance — mono `--text-xs`, **`--link`** (navy, AA), arrow glyph; hover → `--accent`.

| # | Label | Spec line |
|---|---|---|
| 1 | `V12 ENGINE` | `6.5L · 65°` |
| 2 | `BRAKE CALIPER` | `6-piston monobloc` |
| 3 | `TURBOCHARGER` | `twin-scroll · 18,000 rpm` |
| 4 | `GEARBOX` | `8-speed DCT` |
| 5 | `COILOVER` | `2-way adjustable` |

**Card internal padding** `--space-md`; thumbnail→label `--space-sm`; label→spec `--space-2xs`;
spec→affordance `--space-sm`. **Responsive:** 5-up desktop → 2/3-up tablet → 1-up stacked mobile (keep
hairline dividers as top borders when stacked). These map to the 5 Forge GLB demos (`v12-engine`,
`brake-caliper`, `turbocharger`, `gearbox`, `coilover`).

---

## 3. `03-featured-demo.png` — Interactive part viewer (static mockup of the centerpiece)
**Composition anchor:** stacked-center; full-width viewport panel framed in calm paper margins.
**Background:** `--bg`; the viewport is `--surface` with 1px `--border`, **`--radius-lg` (8px)**.

**Header (top-left of panel):** eyebrow **`LIVE DEMO`** (mono, `--text-xs`, `--tracking-wide`,
`--accent-deep`) + caption **`Rotate it. Explode it. Run the mechanism.`** (sans, `--text-lg`, `--ink`).

**Viewport content:** a **brake caliper + drilled rotor** assembly centered, in the signature **half
exploded-wireframe (`--accent`) / half photoreal brushed-steel** state, soft cool studio light.

**Live drafting HUD (overlay, `--accent`):**
- Left leader callout **`Ø348.0 rotor dia`** on a dimension line.
- Callout **`6-PISTON`** pointing at the caliper.
- GD&T frame **`0.02 | A`** (boxed) near the rotor; small boxed datum **`A`** bottom-right; corner dim ticks.

**Spec panel (docked top-right inside viewport, frosted `--glass-fill`, `--radius-md`):** mono rows —
`MATERIAL  forged 2-piece` · `PISTONS  six` · `WEIGHT  3.9 kg` · `FINISH  anodized` (`--text-2xs`,
label `--ink-soft` / value `--ink`).

**Control bar (bottom-center, frosted `--glass-fill`, `--radius-md`):** three controls in a row —
1. **`Explode`** label + horizontal **slider** (thin track `--border`, square `--accent` handle near mid,
   `--radius-xs`) — scrubs the GLB `Explode` clip 0→1.
2. **`Run`** — round play/pause toggle (`--accent` icon) — plays the looping `Run` clip.
3. **`Blueprint`** — small toggle switch shown **ON** (`--accent` fill, white knob) — toggles wireframe.

**Build note:** this is the R3F viewer shell; controls map to drei/three demo state. Keyboard-operable,
canvas needs an accessible fallback (poster `+ spec table`). Spacing: panel inset `--space-lg`; controls
gap `--space-md`.

---

## 4. `04-process.png` — Process & capabilities
**Composition anchor:** asymmetric editorial split ~60/40 (text-left, image-right — used **once**, here).
**Background:** `--bg`.

**Left ~60%:**
- A small crosshair/target glyph + eyebrow **`02 PROCESS`** (mono, `--text-xs`, `--tracking-wide`, `--accent-deep`).
- Headline **`Held to one hundredth of a millimetre`** — sans, `--text-3xl`, weight 600, `--tracking-snug`,
  `--ink`, ~3 lines. A small mono leader note annotates it (drafting flavor).
- **4 capability columns** separated by **vertical dimension-line dividers** (thin `--accent`, end ticks).
  Each: mono heading (`--text-xs`, `--tracking-wide`, `--ink`) + mono spec (`--text-xs`, `--ink-soft`):

  | Heading | Spec |
  |---|---|
  | `5-AXIS CNC` | `Simultaneous milling` |
  | `TOLERANCE` | `±0.01 mm` |
  | `MATERIALS` | `Billet alloy & titanium` |
  | `FINISHING` | `Anodize · DLC · bead-blast` |

- **Mono spec table (bottom-left):** `UNITS  MM` · `TOLERANCE  ISO 2768-mK` · `SURFACE  Ra 0.8 µm` ·
  `METHOD  CNC MACHINED`, plus a boxed datum **`A` — PRIMARY MOUNTING FACE** and small `GENERAL NOTES`
  (`--text-2xs`, `--ink-soft`). *(ISO strings are sample spec content — keep believable, not load-bearing.)*

**Right ~40%:** a **bright cool-graded photoreal photo** of precision-machined parts — engine block,
drilled rotor, gear, pistons, conrods in billet metal/brushed steel — flush to the right edge, 1px
`--border`, faint paper scrim, framed by blueprint **dimension lines** (`Ø` vertical `420.0`, bottom
`648.0`). **No red** (metal only; red is reserved for §6). Grade: bright, cool, sits on paper-white.

**Spacing:** column gap `--space-lg`; headline→columns `--space-xl`; image inset hairline only.

---

## 5. `05-spec-band.png` — Spec / metrics band (the one dark moment)
**Composition anchor:** centered oversized metrics strip. **Background:** **deep navy `--navy` (`#16386E`)**
ground with a faint lighter-navy grid — the single darker band in the page for rhythm/contrast.
**This is a LOCAL dark ground, not a theme switch** → use `--text-on-dark` + `--azure`.

- Eyebrow (centered top) **`BY THE NUMBERS`** — mono, `--text-xs`, `--tracking-wide`, **`--azure`** (6.24:1 AA).
- **4 metric tickers** in a row, each **framed by blueprint `--accent` dimension lines** (extension ticks +
  a small dim value above, e.g. `50.00`), separated by hairline vertical rules:

  | Value (white, mono, `--text-2xl`) | Label (azure, mono, `--text-xs`, `--tracking-wide`) | micro-note (`--text-2xs`, azure) |
  |---|---|---|
  | `±0.01 mm` | `TOLERANCE` | `GD&T ISO 1101` |
  | `5-AXIS` | `MACHINING` | `CAPABILITY ISO 230-1` |
  | `18,000` | `RPM TESTED` | `TEST METHOD ISO 1940-1` |
  | `100%` | `INSPECTED` | `QA STANDARD ISO 9001` |

- Each numeral is a **real measured spec with unit + label** (never a giant meaningless outline numeral).
  Values `--text-on-dark` white; labels/notes `--azure` (keep ≥`--text-xs` so AA holds). Tabular-nums.
- **Spacing:** band padding-y `--space-3xl`; ticker gap `--space-xl`; value→label `--space-2xs`. Number
  tickers count up on scroll (`--ease-out`); dimension frames draw in (`--ease-draw`).

---

## 6. `06-supercar.png` — Supercar editorial (the cinematic moment)
**Composition anchor:** image-as-entire-visual + bottom-left overlaid caption. **Background:** near-full-bleed
**cool-graded red Ferrari-style supercar** on a track — **the ONLY place `--spark` `#E2231A` appears**, and
only as the car's natural body color, never as a UI element.

- Image graded **bright + cool** to sit against the paper-white site; a **light gradient scrim** lower-left
  keeps text readable.
- Overlay text (lower-left, mono): **`The parts behind the performance`** (`--text-md`, white/`--ink` on
  scrim) + **`Trusted by racing teams and supercar owners`** (`--text-sm`, lighter).
- **Top-right HUD tag** (frosted `--glass-fill`, `--radius-md`): mono **`STELLA SPEC`** + datum **`[A]`** —
  ties the editorial image back to the blueprint world.
- Blueprint **dimension lines** frame the image (left `Ø380.0` vertical, bottom `480.0`) + boxed datum
  **`A`** bottom-left — restrained, hairline.
- **Build note:** real `<img>`/`next/image`, not CSS bg, for LCP; provide alt text; scrim is a
  pseudo-element gradient (paper-tinted, low chroma — not an AI glow). Near-full-bleed with `--gutter`
  safe margins for text.

---

## 7. `07-footer.png` — Technical footer
**Composition anchor:** hairline top rule + multi-column link block + final CTA. **Background:** `--bg`.

- **Top rule:** full-width **dimension line** with end ticks + dim value **`1440`** (drafting flavor).
- **Left block:** datum **`[A]`** + wordmark **`STELLA`** (sans caps, `--text-lg`, `--ink`); below,
  **`Precision automotive mechanics.`** (mono, `--text-xs`, `--ink-soft`).
- **Center: 3 mono link columns** (heading `--text-2xs` `--tracking-wide` `--accent-deep`; links `--text-xs`
  **`--link`** navy, hover `--accent`):
  - **`PARTS`** → `Engine` · `Caliper` · `Turbo` · `Gearbox` · `Coilover`
  - **`SHOP`** → `Process` · `Materials` · `Tolerances`
  - **`COMPANY`** → `About` · `Contact` · `Careers`
- **Right block:** small mono **`Built to your spec.`** above the **primary glass CTA `Request a quote →`**
  (`--glass-fill-strong` + white, `--radius-md`).
- **Bottom hairline row:** fine print **`STELLA 2026`** (mono `--text-2xs`, `--ink-soft`) on the left;
  **5-chip color legend** on the right — chips (`--radius-xs`) for navy `#16386E`, blue `#2F6BDB`, azure
  `#9DC1F5`, steel `#C7CCD1`, grid `#DFE6F2` with tiny mono hex labels.
- **Spacing:** footer padding-y `--space-3xl`; column gap `--space-xl`; row→row `--space-lg`.

---

## 8. Anti-slop confirmations (verified against every comp)
- No SaaS purple/blue gradients, no glow halos, no floating blobs/orbs.
- Glass is **restrained** — nav + a few HUD/CTA panels only, never glass-everywhere.
- Not everything-centered; >=3 distinct composition anchors, hero is **not** cloned left-text/right-image.
- No gradient text; numerals are real specs with units (no giant meaningless outline numbers).
- Real, believable brand (STELLA) + specific copy; no fake-stat triplets, no logo-marquee.
- No cards-inside-cards (parts grid is flat cards with hairline dividers).
- Tight technical radii (<=8px), 1px hairlines, dimension-line dividers — nothing pillowy.
- `--spark` red confined to the supercar image (section 6) only.
- AA: accent split enforced (`--accent` fills / `--accent-deep` small text); azure/steel/grid never text on paper.
