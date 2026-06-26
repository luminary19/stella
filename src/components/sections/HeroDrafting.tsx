"use client";

import { useEffect, useRef } from "react";
import styles from "./Hero.module.css";

/**
 * HeroDrafting — the signature blueprint overlay on the hero rotor:
 *  - a construction-circle wireframe strengthening the rotor's left (blueprint) half,
 *  - live drafting callouts (Ø380.0 / 32.0 / 48.5 / M12 x 1.25·6X EQ SP / GD&T // 0.05 A / datum A)
 * that DRAW IN on load via anime.js v4 — transform (scaleX/scaleY) + opacity ONLY
 * (compositor-safe). No-JS / reduced-motion: everything renders static + visible.
 * One SVG, viewBox 0 0 100 100, mapped 1:1 over the square rotor figure (center 50,50).
 */
const CX = 50;
const CY = 50;
const R = 40; // rotor disc radius in viewBox units

// Quantize trig output to a fixed precision so the SSR (Node) and client
// (browser) serializations of these SVG coords are byte-identical — cos/sin are
// implementation-defined at the last ulp, which otherwise trips React hydration.
const q = (n: number) => Number(n.toFixed(3));

const rings = [13, 21, 28, 35, R];
const spokes = Array.from({ length: 24 }, (_, i) => {
  const a = (i / 24) * Math.PI * 2;
  return {
    x1: q(CX + Math.cos(a) * 12),
    y1: q(CY + Math.sin(a) * 12),
    x2: q(CX + Math.cos(a) * (R - 1)),
    y2: q(CY + Math.sin(a) * (R - 1)),
  };
});
const bolts = Array.from({ length: 10 }, (_, i) => {
  const a = (i / 10) * Math.PI * 2 + 0.15;
  return { cx: q(CX + Math.cos(a) * 25), cy: q(CY + Math.sin(a) * 25) };
});

export default function HeroDrafting() {
  const ref = useRef<SVGSVGElement>(null);

  useEffect(() => {
    const svg = ref.current;
    if (!svg) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) return; // static, already visible

    let cancelled = false;
    const dx = Array.from(svg.querySelectorAll<SVGElement>("[data-dx]"));
    const dy = Array.from(svg.querySelectorAll<SVGElement>("[data-dy]"));
    const fade = Array.from(svg.querySelectorAll<SVGElement>("[data-fade]"));
    const con = svg.querySelector<SVGElement>("[data-con]");

    // Hide synchronously so anime draws from zero (one paint may show final state — acceptable PE).
    dx.forEach((el) => (el.style.transform = "scaleX(0)"));
    dy.forEach((el) => (el.style.transform = "scaleY(0)"));
    fade.forEach((el) => (el.style.opacity = "0"));
    if (con) con.style.opacity = "0";

    (async () => {
      const { animate, stagger } = await import("animejs");
      if (cancelled) return;
      if (con) animate(con, { opacity: [0, 1], duration: 900, ease: "out(2)", delay: 120 });
      animate(dx, { scaleX: [0, 1], duration: 680, ease: "out(3)", delay: stagger(70, { start: 220 }) });
      animate(dy, { scaleY: [0, 1], duration: 600, ease: "out(3)", delay: stagger(70, { start: 320 }) });
      animate(fade, {
        opacity: [0, 1],
        translateY: [4, 0],
        duration: 560,
        ease: "out(2)",
        delay: stagger(55, { start: 520 }),
      });
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <svg
      ref={ref}
      className={styles.drafting}
      viewBox="0 0 100 100"
      aria-hidden="true"
    >
      <defs>
        <clipPath id="hero-left-half">
          <rect x="0" y="0" width="50" height="100" />
        </clipPath>
      </defs>

      {/* construction wireframe — clipped to the left (blueprint) half */}
      <g data-con clipPath="url(#hero-left-half)">
        <g className={styles.dLineSoft} fill="none">
          {spokes.map((s, i) => (
            <line key={i} x1={s.x1} y1={s.y1} x2={s.x2} y2={s.y2} opacity={0.35} />
          ))}
        </g>
        <g fill="none" stroke="var(--accent)">
          {rings.map((r, i) => (
            <circle key={r} cx={CX} cy={CY} r={r} strokeWidth={i === 0 ? 0.7 : 0.5} opacity={0.5} />
          ))}
          {bolts.map((b, i) => (
            <circle key={i} cx={b.cx} cy={b.cy} r={2.6} strokeWidth={0.5} opacity={0.6} />
          ))}
        </g>
      </g>

      {/* ---- TOP: diameter Ø380.0 ---- */}
      <g>
        <line className={`${styles.dLine} ${styles.dxOrigin}`} data-dx x1="20" y1="6.5" x2="80" y2="6.5" />
        <line className={styles.dLineSoft} data-fade x1="20" y1="6.5" x2="20" y2="11" />
        <line className={styles.dLineSoft} data-fade x1="80" y1="6.5" x2="80" y2="11" />
        <path className={styles.dArrow} data-fade d="M20 6.5 l2.4 -1.1 v2.2 z" />
        <path className={styles.dArrow} data-fade d="M80 6.5 l-2.4 -1.1 v2.2 z" />
        <text data-fade x="50" y="5" fontSize="2.7" textAnchor="middle">
          &#216;380.0
        </text>
      </g>

      {/* ---- RIGHT: thickness 32.0 ---- */}
      <g data-mobile-hide>
        <line className={`${styles.dLine} ${styles.dyOrigin}`} data-dy x1="92" y1="42" x2="92" y2="58" />
        <line className={styles.dLineSoft} data-fade x1="88" y1="42" x2="92" y2="42" />
        <line className={styles.dLineSoft} data-fade x1="88" y1="58" x2="92" y2="58" />
        <text data-fade x="92" y="39" fontSize="2.6" textAnchor="middle">
          32.0
        </text>
      </g>

      {/* ---- BOTTOM: linear 48.5 ---- */}
      <g>
        <line className={`${styles.dLine} ${styles.dxOrigin}`} data-dx x1="40" y1="93" x2="68" y2="93" />
        <path className={styles.dArrow} data-fade d="M40 93 l2.4 -1.1 v2.2 z" />
        <path className={styles.dArrow} data-fade d="M68 93 l-2.4 -1.1 v2.2 z" />
        <text data-fade x="54" y="91.4" fontSize="2.6" textAnchor="middle">
          48.5
        </text>
      </g>

      {/* ---- LEFT: bolt callout M12 x 1.25 / 6X EQ SP ---- */}
      <g data-mobile-hide>
        <line className={`${styles.dLineSoft} ${styles.dxOrigin}`} data-dx x1="11" y1="34" x2="41" y2="40" />
        <path className={styles.dArrow} data-fade d="M41 40 l-2.6 -0.2 l1 2.1 z" />
        <text data-fade x="10.5" y="31.5" fontSize="2.5" textAnchor="start">
          M12 x 1.25
        </text>
        <text data-fade x="10.5" y="35" fontSize="2.5" textAnchor="start" fill="var(--ink-soft)">
          6X EQ SP
        </text>
      </g>

      {/* ---- LEFT: GD&T feature-control frame // 0.05 | A ---- */}
      <g data-fade data-mobile-hide className={styles.dLine}>
        <rect x="7" y="50.5" width="22" height="6" fill="var(--surface)" strokeWidth={0.4} />
        <line x1="13.5" y1="50.5" x2="13.5" y2="56.5" strokeWidth={0.4} />
        <line x1="23" y1="50.5" x2="23" y2="56.5" strokeWidth={0.4} />
        <text x="10.2" y="54.7" fontSize="2.5" textAnchor="middle">
          //
        </text>
        <text x="18.2" y="54.7" fontSize="2.4" textAnchor="middle">
          0.05
        </text>
        <text x="26" y="54.7" fontSize="2.5" textAnchor="middle">
          A
        </text>
      </g>

      {/* ---- datum A (lower, near copy) ---- */}
      <g data-fade className={styles.dLine}>
        <rect x="42" y="64" width="5.4" height="5.4" rx="0.6" fill="var(--surface)" strokeWidth={0.5} />
        <text x="44.7" y="68" fontSize="3" textAnchor="middle">
          A
        </text>
      </g>
    </svg>
  );
}
