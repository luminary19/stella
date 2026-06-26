/**
 * PartPoster — branded inline-SVG blueprint silhouette. Used as the onError
 * fallback for the raster poster, and as the static fallback when WebGL is
 * unavailable. Deterministic, tiny, no network — a missing/failed poster never
 * shows a broken image.
 */
export default function PartPoster({
  label = "PART",
  className,
}: {
  label?: string;
  className?: string;
}) {
  const cx = 110;
  const cy = 96;
  const rings = [22, 40, 62, 80];
  const spokes = Array.from({ length: 12 }, (_, i) => {
    const a = (i / 12) * Math.PI * 2;
    return (
      <line
        key={i}
        x1={cx + Math.cos(a) * 22}
        y1={cy + Math.sin(a) * 22}
        x2={cx + Math.cos(a) * 80}
        y2={cy + Math.sin(a) * 80}
        stroke="var(--accent)"
        strokeWidth={0.6}
        opacity={0.25}
      />
    );
  });
  const bolts = Array.from({ length: 8 }, (_, i) => {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    return (
      <circle
        key={i}
        cx={cx + Math.cos(a) * 50}
        cy={cy + Math.sin(a) * 50}
        r={3}
        fill="none"
        stroke="var(--accent)"
        strokeWidth={0.9}
        opacity={0.55}
      />
    );
  });
  return (
    <svg
      className={className}
      viewBox="0 0 220 200"
      role="img"
      aria-label={`${label} blueprint schematic`}
      style={{ width: "100%", height: "100%", display: "block" }}
    >
      <rect width="220" height="200" fill="var(--surface)" />
      {spokes}
      {rings.map((r, i) => (
        <circle
          key={r}
          cx={cx}
          cy={cy}
          r={r}
          fill="none"
          stroke="var(--accent)"
          strokeWidth={i === 0 ? 1.4 : 0.8}
          opacity={0.3 + i * 0.08}
        />
      ))}
      {bolts}
      <rect x="12" y="12" width="20" height="20" rx="2" fill="none" stroke="var(--accent-deep)" strokeWidth={1} />
      <text x="22" y="26" fontFamily="var(--font-mono)" fontSize="11" fill="var(--accent-deep)" textAnchor="middle">
        A
      </text>
      <text x="12" y="186" fontFamily="var(--font-mono)" fontSize="11" letterSpacing="1.5" fill="var(--ink-soft)">
        {label}
      </text>
    </svg>
  );
}
