"use client";

import { useEffect, useRef } from "react";
import styles from "./SpecBand.module.css";

/**
 * SpecBand (05) — the one dark moment: a local navy ground (NOT a theme switch) with
 * four mono metric tickers framed by accent dimension lines. The numeric values count
 * up when the band scrolls into view; reduced-motion / no-JS shows the final value.
 * Faithful to design/comps/05-spec-band.png.
 */
interface Metric {
  value: string;
  label: string;
  note: string;
  dim: string;
  count?: { to: number; decimals?: number; prefix?: string; suffix?: string; group?: boolean };
}

const METRICS: ReadonlyArray<Metric> = [
  { value: "±0.01 mm", label: "TOLERANCE", note: "GD&T ISO 1101", dim: "50.00", count: { to: 0.01, decimals: 2, prefix: "±", suffix: " mm" } },
  { value: "5-AXIS", label: "MACHINING", note: "CAPABILITY ISO 230-1", dim: "5.00" },
  { value: "18,000", label: "RPM TESTED", note: "TEST METHOD ISO 1940-1", dim: "18.0", count: { to: 18000, group: true } },
  { value: "100%", label: "INSPECTED", note: "QA STANDARD ISO 9001", dim: "100", count: { to: 100, suffix: "%" } },
];

const DURATION = 1500;

function format(n: number, c: NonNullable<Metric["count"]>): string {
  let body: string;
  if (c.decimals != null) body = n.toFixed(c.decimals);
  else if (c.group) body = Math.round(n).toLocaleString("en-US");
  else body = String(Math.round(n));
  return `${c.prefix ?? ""}${body}${c.suffix ?? ""}`;
}

function Ticker({ m }: { m: Metric }) {
  const ref = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const el = ref.current;
    const c = m.count;
    if (!el || !c) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) {
      el.textContent = m.value;
      return;
    }

    let raf = 0;
    let started = false;

    const animateUp = () => {
      el.textContent = format(0, c);
      const t0 = performance.now();
      const step = (now: number) => {
        const p = Math.min(1, (now - t0) / DURATION);
        const eased = 1 - Math.pow(1 - p, 3);
        if (p < 1) {
          el.textContent = format(c.to * eased, c);
          raf = requestAnimationFrame(step);
        } else {
          el.textContent = m.value; // land on the exact authored string
        }
      };
      raf = requestAnimationFrame(step);
    };

    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting && !started) {
            started = true;
            animateUp();
            io.disconnect();
          }
        }
      },
      { threshold: 0.45 }
    );
    io.observe(el);

    return () => {
      cancelAnimationFrame(raf);
      io.disconnect();
    };
  }, [m]);

  // SSR / no-JS renders the final value (progressive enhancement).
  return (
    <span ref={ref} className={styles.value}>
      {m.value}
    </span>
  );
}

export default function SpecBand() {
  return (
    <section className={styles.band} id="specs" aria-labelledby="specs-title">
      <div className={`container--wide ${styles.inner}`}>
        <p className={`eyebrow eyebrow--dark ${styles.eyebrow}`} id="specs-title" data-reveal>
          BY THE NUMBERS
        </p>

        <div className={styles.row}>
          {METRICS.map((m) => (
            <div className={styles.metric} key={m.label} data-reveal>
              <span className={styles.dim} aria-hidden="true">
                <span className={styles.dimValue}>{m.dim}</span>
              </span>
              <Ticker m={m} />
              <span className={styles.label}>{m.label}</span>
              <span className={styles.note}>{m.note}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
