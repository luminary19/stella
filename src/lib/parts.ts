/**
 * The 5 mechanism demos. Each maps to a Forge GLB at /forge/<slug>.glb with
 * exactly two clips (Run, Explode) + a poster at /forge/<slug>-poster.webp.
 * `camera`/`target` are the tasteful default framing; `hud` drives the drafting
 * overlay; `specRows` is the glass spec table.
 */
export interface PartSpec {
  slug: string;
  label: string;
  /** catalogue spec line (parts grid) */
  spec: string;
  /** one-line modal caption */
  caption: string;
  hud: {
    leader: string; // e.g. "Ø348.0 rotor dia"
    callout: string; // e.g. "6-PISTON"
    gdt: string; // e.g. "0.02 | A"
  };
  specRows: [string, string][];
  camera: [number, number, number];
  target: [number, number, number];
}

export const PARTS: PartSpec[] = [
  {
    slug: "v12-engine",
    label: "V12 ENGINE",
    spec: "6.5L · 65°",
    caption: "65° V12, drawn down to the bore.",
    hud: { leader: "Ø95.0 bore", callout: "V12 · 65°", gdt: "0.03 | A" },
    specRows: [
      ["MATERIAL", "aluminium"],
      ["CYLINDERS", "twelve"],
      ["DISPLACEMENT", "6.5 L"],
      ["REDLINE", "9,500 rpm"],
    ],
    camera: [1.6, 1.1, 4.6],
    target: [0, 0.1, 0],
  },
  {
    slug: "brake-caliper",
    label: "BRAKE CALIPER",
    spec: "6-piston monobloc",
    caption: "Rotate it. Explode it. Run the mechanism.",
    hud: { leader: "Ø348.0 rotor dia", callout: "6-PISTON", gdt: "0.02 | A" },
    specRows: [
      ["MATERIAL", "forged 2-piece"],
      ["PISTONS", "six"],
      ["WEIGHT", "3.9 kg"],
      ["FINISH", "anodized"],
    ],
    camera: [1.3, 0.7, 4.4],
    target: [0, 0, 0],
  },
  {
    slug: "turbocharger",
    label: "TURBOCHARGER",
    spec: "twin-scroll · 18,000 rpm",
    caption: "Twin-scroll housing, cut to the wheel.",
    hud: { leader: "Ø68.0 compressor", callout: "TWIN-SCROLL", gdt: "0.05 | A" },
    specRows: [
      ["TYPE", "twin-scroll"],
      ["WHEEL", "billet"],
      ["BEARING", "ball"],
      ["BOOST", "2.4 bar"],
    ],
    camera: [1.6, 0.9, 4.4],
    target: [0, 0, 0],
  },
  {
    slug: "gearbox",
    label: "GEARBOX",
    spec: "8-speed DCT",
    caption: "Eight ratios, meshed and timed.",
    hud: { leader: "8-SPEED DCT", callout: "DUAL-CLUTCH", gdt: "0.04 | A" },
    specRows: [
      ["TYPE", "dual-clutch"],
      ["RATIOS", "eight"],
      ["TORQUE", "900 Nm"],
      ["SHIFT", "< 50 ms"],
    ],
    camera: [1.7, 1.1, 4.6],
    target: [0, 0, 0],
  },
  {
    slug: "coilover",
    label: "COILOVER",
    spec: "2-way adjustable",
    caption: "Damper and spring, on stroke.",
    hud: { leader: "Ø60.0 spring", callout: "2-WAY", gdt: "0.05 | A" },
    specRows: [
      ["TYPE", "monotube"],
      ["ADJUST", "2-way"],
      ["SPRING", "60 N/mm"],
      ["BODY", "anodized"],
    ],
    camera: [1.4, 0.5, 4.8],
    target: [0, 0, 0],
  },
];

export const PARTS_BY_SLUG: Record<string, PartSpec> = Object.fromEntries(
  PARTS.map((p) => [p.slug, p])
);
