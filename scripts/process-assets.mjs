/**
 * process-assets.mjs — grade + convert codex PNGs to web WebP, build the OG
 * card, and rasterize per-part blueprint posters.  Run after gen-assets.ps1.
 *   node scripts/process-assets.mjs
 */
import sharp from "sharp";
import { writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");
const RAW = join(ROOT, "public", "images", "_raw");
const IMG = join(ROOT, "public", "images");
const FORGE = join(ROOT, "public", "forge");
mkdirSync(IMG, { recursive: true });
mkdirSync(FORGE, { recursive: true });

// ---- 1. photographic assets -------------------------------------------------
async function photo(srcRel, destRel, width, mods) {
  const src = join(RAW, srcRel);
  const dest = join(IMG, destRel);
  await sharp(src)
    .resize({ width, withoutEnlargement: true })
    .modulate(mods)
    .webp({ quality: 86 })
    .toFile(dest);
  const meta = await sharp(dest).metadata();
  console.log(`  ${destRel}  ${meta.width}x${meta.height}`);
}

// ---- 2. blueprint poster (shared visual language with the in-app fallback) --
const COLORS = { paper: "#F4F3EF", surface: "#FBFAF7", accent: "#2F6BDB", navy: "#16386E", ink: "#24282D", soft: "#565D67", grid: "#DFE6F2" };

function posterSvg(slug, label, spec) {
  const W = 1200, H = 900, cx = W / 2, cy = H / 2 - 20;
  const rings = [70, 130, 195, 255, 300];
  const ringEls = rings
    .map((r, i) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${COLORS.accent}" stroke-width="${i === 0 ? 2 : 1.1}" opacity="${0.32 + i * 0.06}"/>`)
    .join("");
  const spokes = Array.from({ length: 12 }, (_, i) => {
    const a = (i / 12) * Math.PI * 2;
    return `<line x1="${cx + Math.cos(a) * 70}" y1="${cy + Math.sin(a) * 70}" x2="${cx + Math.cos(a) * 300}" y2="${cy + Math.sin(a) * 300}" stroke="${COLORS.accent}" stroke-width="1" opacity="0.22"/>`;
  }).join("");
  const bolts = Array.from({ length: 8 }, (_, i) => {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    return `<circle cx="${cx + Math.cos(a) * 160}" cy="${cy + Math.sin(a) * 160}" r="9" fill="none" stroke="${COLORS.accent}" stroke-width="1.4" opacity="0.55"/>`;
  }).join("");
  const grid = `<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="${COLORS.grid}" stroke-width="1"/></pattern></defs>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${grid}
  <rect width="${W}" height="${H}" fill="${COLORS.surface}"/>
  <rect width="${W}" height="${H}" fill="url(#g)" opacity="0.6"/>
  ${spokes}${ringEls}${bolts}
  <rect x="40" y="40" width="46" height="46" rx="3" fill="none" stroke="${COLORS.navy}" stroke-width="2"/>
  <text x="63" y="72" font-family="monospace" font-size="26" fill="${COLORS.navy}" text-anchor="middle">A</text>
  <text x="40" y="${H - 70}" font-family="monospace" font-size="34" letter-spacing="3" fill="${COLORS.ink}">${label}</text>
  <text x="40" y="${H - 38}" font-family="monospace" font-size="22" fill="${COLORS.soft}">${spec}</text>
  <line x1="${W - 360}" y1="${H - 52}" x2="${W - 40}" y2="${H - 52}" stroke="${COLORS.accent}" stroke-width="1.2"/>
  <text x="${W - 40}" y="${H - 64}" font-family="monospace" font-size="20" fill="${COLORS.accent}" text-anchor="end">SCHEMATIC</text>
</svg>`;
}

const POSTERS = [
  ["v12-engine", "V12 ENGINE", "6.5L / 65deg"],
  ["brake-caliper", "BRAKE CALIPER", "6-piston monobloc"],
  ["turbocharger", "TURBOCHARGER", "twin-scroll"],
  ["gearbox", "GEARBOX", "8-speed DCT"],
  ["coilover", "COILOVER", "2-way adjustable"],
];

// ---- 3. OG card -------------------------------------------------------------
function ogSvg() {
  const W = 1200, H = 630;
  const grid = `<defs><pattern id="og" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="${COLORS.grid}" stroke-width="1"/></pattern></defs>`;
  const chips = ["#16386E", "#2F6BDB", "#9DC1F5", "#C7CCD1", "#DFE6F2"]
    .map((c, i) => `<rect x="${860 + i * 60}" y="500" width="44" height="44" rx="2" fill="${c}" stroke="${COLORS.grid}"/>`)
    .join("");
  // schematic rotor motif on the right
  const cx = 940, cy = 280;
  const rings = [60, 110, 165, 210]
    .map((r, i) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${COLORS.accent}" stroke-width="${i === 0 ? 2 : 1}" opacity="${0.4 + i * 0.05}"/>`)
    .join("");
  const bolts = Array.from({ length: 8 }, (_, i) => {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    return `<circle cx="${cx + Math.cos(a) * 140}" cy="${cy + Math.sin(a) * 140}" r="7" fill="none" stroke="${COLORS.accent}" stroke-width="1.3" opacity="0.6"/>`;
  }).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  ${grid}
  <rect width="${W}" height="${H}" fill="${COLORS.paper}"/>
  <rect width="${W}" height="${H}" fill="url(#og)" opacity="0.7"/>
  ${rings}${bolts}
  <rect x="72" y="78" width="52" height="52" rx="3" fill="none" stroke="${COLORS.navy}" stroke-width="2.4"/>
  <text x="98" y="115" font-family="monospace" font-size="30" fill="${COLORS.navy}" text-anchor="middle">A</text>
  <text x="146" y="118" font-family="sans-serif" font-weight="700" font-size="40" letter-spacing="6" fill="${COLORS.ink}">STELLA</text>
  <text x="74" y="300" font-family="sans-serif" font-weight="700" font-size="104" letter-spacing="-3" fill="${COLORS.ink}">Built to spec.</text>
  <text x="78" y="372" font-family="monospace" font-size="26" fill="${COLORS.soft}">Precision machined car parts, drawn and built to tolerance.</text>
  <line x1="78" y1="430" x2="720" y2="430" stroke="${COLORS.accent}" stroke-width="1.4"/>
  <text x="78" y="540" font-family="monospace" font-size="22" letter-spacing="3" fill="${COLORS.accent}">STELLA / PRECISION AUTOMOTIVE MECHANICS</text>
  ${chips}
</svg>`;
}

async function main() {
  console.log("photographic assets:");
  await photo("supercar/photoreal-red-mid-engine-italian-superca.png", "supercar.webp", 1600, { brightness: 1.05, saturation: 0.94 });
  await photo("process-parts/top-down-arrangement-of-precision-machin.png", "process-parts.webp", 1100, { brightness: 1.06, saturation: 0.9 });
  await photo("hero-rotor/a-single-cross-drilled-automotive-brake-2.png", "hero-rotor.webp", 1100, { brightness: 1.02, saturation: 1.0 });

  console.log("posters:");
  for (const [slug, label, spec] of POSTERS) {
    const dest = join(FORGE, `${slug}-poster.webp`);
    await sharp(Buffer.from(posterSvg(slug, label, spec))).webp({ quality: 88 }).toFile(dest);
    console.log(`  ${slug}-poster.webp`);
  }

  console.log("og card:");
  await sharp(Buffer.from(ogSvg())).png().toFile(join(ROOT, "public", "og.png"));
  console.log("  og.png");
}

main().catch((e) => { console.error(e); process.exit(1); });
