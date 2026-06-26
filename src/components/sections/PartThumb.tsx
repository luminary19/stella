/**
 * PartThumb — per-part blueprint line-art thumbnail (--accent strokes on paper).
 * Deterministic inline SVG; one distinct schematic per slug. Matches the parts-grid
 * comp ("blueprint line-art thumbnail of the part") and stays perfectly on-brand
 * (real --accent line drawing, no raster dependency). Decorative — labelled by the
 * card heading, so aria-hidden.
 */
const VB = 132;
const C = VB / 2;

// Quantize trig output so SSR (Node) and client (browser) serialize these SVG
// coords identically — cos/sin differ at the last ulp across engines, which
// otherwise trips React hydration. (Turbo's volute path already does this.)
const q = (n: number) => Number(n.toFixed(3));

function ConstructionMarks() {
  // faint datum crosshair + corner ticks shared by every thumbnail
  return (
    <g stroke="var(--accent)" strokeWidth={0.5} opacity={0.28}>
      <line x1={C} y1={10} x2={C} y2={VB - 10} strokeDasharray="3 4" />
      <line x1={10} y1={C} x2={VB - 10} y2={C} strokeDasharray="3 4" />
    </g>
  );
}

function V12() {
  const bores = [0, 1, 2, 3, 4, 5];
  return (
    <g fill="none" stroke="var(--accent)" strokeWidth={1.1} strokeLinejoin="round">
      <ConstructionMarks />
      {/* crankcase block */}
      <path d="M26 96 L106 96 L98 70 L34 70 Z" opacity={0.9} />
      {/* left bank */}
      <path d="M34 70 L40 40 L62 40 L60 70 Z" />
      {/* right bank */}
      <path d="M72 70 L70 40 L92 40 L98 70 Z" />
      {/* cylinder bores */}
      {bores.slice(0, 3).map((i) => (
        <circle key={`l${i}`} cx={45 + i * 8} cy={49 + i * 0.5} r={4.2} opacity={0.85} />
      ))}
      {bores.slice(0, 3).map((i) => (
        <circle key={`r${i}`} cx={77 + i * 8} cy={49 + i * 0.5} r={4.2} opacity={0.85} />
      ))}
      {/* crank */}
      <circle cx={C} cy={92} r={9} opacity={0.7} />
      <circle cx={C} cy={92} r={2.4} fill="var(--accent)" stroke="none" />
      {/* sump */}
      <path d="M48 96 L84 96 L78 110 L54 110 Z" opacity={0.55} />
    </g>
  );
}

function Caliper() {
  const holes = Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2;
    return <circle key={i} cx={q(C + Math.cos(a) * 40)} cy={q(C + Math.sin(a) * 40)} r={2.6} />;
  });
  return (
    <g fill="none" stroke="var(--accent)" strokeWidth={1.1}>
      <ConstructionMarks />
      {/* rotor */}
      <circle cx={C} cy={C} r={50} opacity={0.85} />
      <circle cx={C} cy={C} r={30} opacity={0.6} />
      <circle cx={C} cy={C} r={15} opacity={0.9} />
      {holes}
      {/* caliper bridge over top arc */}
      <path d="M38 28 q28 -16 56 0 l-6 26 q-22 -12 -44 0 Z" fill="var(--surface)" opacity={0.95} />
      {/* pistons */}
      <circle cx={C - 14} cy={36} r={3.4} opacity={0.8} />
      <circle cx={C} cy={32} r={3.4} opacity={0.8} />
      <circle cx={C + 14} cy={36} r={3.4} opacity={0.8} />
    </g>
  );
}

function Turbo() {
  // volute spiral
  let d = `M ${C} ${C}`;
  const turns = 2.6;
  const steps = 120;
  for (let i = 1; i <= steps; i++) {
    const t = (i / steps) * turns * Math.PI * 2;
    const r = 6 + (i / steps) * 46;
    d += ` L ${(C + Math.cos(t) * r).toFixed(2)} ${(C + Math.sin(t) * r * 0.92).toFixed(2)}`;
  }
  const blades = Array.from({ length: 10 }, (_, i) => {
    const a = (i / 10) * Math.PI * 2;
    return (
      <line
        key={i}
        x1={q(C + Math.cos(a) * 5)}
        y1={q(C + Math.sin(a) * 5)}
        x2={q(C + Math.cos(a + 0.5) * 17)}
        y2={q(C + Math.sin(a + 0.5) * 17)}
        opacity={0.8}
      />
    );
  });
  return (
    <g fill="none" stroke="var(--accent)" strokeWidth={1.1} strokeLinecap="round">
      <ConstructionMarks />
      <path d={d} opacity={0.7} />
      <circle cx={C} cy={C} r={22} opacity={0.9} />
      <circle cx={C} cy={C} r={4} fill="var(--accent)" stroke="none" />
      {blades}
      {/* outlet snout */}
      <path d="M104 56 l20 -6 v22 l-20 -4" opacity={0.7} />
    </g>
  );
}

function Gearbox() {
  const teeth = (cx: number, cy: number, r: number, n: number) =>
    Array.from({ length: n }, (_, i) => {
      const a = (i / n) * Math.PI * 2;
      return (
        <line
          key={i}
          x1={q(cx + Math.cos(a) * r)}
          y1={q(cy + Math.sin(a) * r)}
          x2={q(cx + Math.cos(a) * (r + 5))}
          y2={q(cy + Math.sin(a) * (r + 5))}
          opacity={0.85}
        />
      );
    });
  return (
    <g fill="none" stroke="var(--accent)" strokeWidth={1.1} strokeLinecap="round">
      <ConstructionMarks />
      {/* big gear */}
      <circle cx={50} cy={56} r={28} opacity={0.9} />
      <circle cx={50} cy={56} r={7} opacity={0.7} />
      {teeth(50, 56, 28, 18)}
      {/* small gear meshed */}
      <circle cx={94} cy={84} r={17} opacity={0.9} />
      <circle cx={94} cy={84} r={5} opacity={0.7} />
      {teeth(94, 84, 17, 12)}
      {/* shaft */}
      <line x1={50} y1={56} x2={20} y2={56} opacity={0.6} />
      <line x1={94} y1={84} x2={120} y2={84} opacity={0.6} />
    </g>
  );
}

function Coilover() {
  const coils = 7;
  const top = 24;
  const bot = 104;
  const w = 20;
  let d = `M ${C - w} ${top}`;
  for (let i = 0; i <= coils; i++) {
    const y = top + ((bot - top) / coils) * i;
    d += ` L ${C + (i % 2 === 0 ? w : -w)} ${y}`;
  }
  return (
    <g fill="none" stroke="var(--accent)" strokeWidth={1.1} strokeLinecap="round" strokeLinejoin="round">
      <ConstructionMarks />
      {/* damper rod */}
      <line x1={C} y1={14} x2={C} y2={118} opacity={0.45} />
      {/* spring */}
      <path d={d} opacity={0.9} />
      {/* top mount eye */}
      <circle cx={C} cy={14} r={7} opacity={0.85} />
      <circle cx={C} cy={14} r={2.4} fill="var(--accent)" stroke="none" />
      {/* lower body */}
      <rect x={C - 9} y={104} width={18} height={16} rx={2} opacity={0.8} />
      <circle cx={C} cy={120} r={5} opacity={0.7} />
    </g>
  );
}

const MAP: Record<string, () => React.ReactElement> = {
  "v12-engine": V12,
  "brake-caliper": Caliper,
  turbocharger: Turbo,
  gearbox: Gearbox,
  coilover: Coilover,
};

export default function PartThumb({ slug, className }: { slug: string; className?: string }) {
  const Shape = MAP[slug] ?? Caliper;
  return (
    <svg
      className={className}
      viewBox={`0 0 ${VB} ${VB}`}
      role="img"
      aria-hidden="true"
      focusable="false"
      style={{ width: "100%", height: "100%", display: "block" }}
    >
      <Shape />
    </svg>
  );
}
