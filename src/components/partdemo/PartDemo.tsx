"use client";

import { useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import * as Slider from "@radix-ui/react-slider";
import * as Switch from "@radix-ui/react-switch";
import type { PartSpec } from "@/lib/parts";
import PartPoster from "./PartPoster";
import styles from "./PartDemo.module.css";

const PartScene = dynamic(() => import("./PartScene"), { ssr: false });

export default function PartDemo({
  part,
  eyebrow = "LIVE DEMO",
}: {
  part: PartSpec;
  eyebrow?: string;
}) {
  const [explode, setExplode] = useState(0);
  const [running, setRunning] = useState(false);
  const [blueprint, setBlueprint] = useState(true);
  const [show3D, setShow3D] = useState(false);
  const [modelReady, setModelReady] = useState(false);
  const [posterError, setPosterError] = useState(false);
  const [supportsWebGL, setSupportsWebGL] = useState(true);
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let gl = false;
    try {
      const c = document.createElement("canvas");
      gl = !!(c.getContext("webgl2") || c.getContext("webgl"));
    } catch {
      gl = false;
    }
    setSupportsWebGL(gl);
    if (!gl || reduce) return; // static poster + explicit opt-in button
    // Lazy-mount the WebGL canvas: only init when the demo nears the viewport.
    // Inline (below-the-fold) instances wait until scrolled near; modal instances
    // are already in view on open, so this fires immediately for them.
    const el = wrapRef.current;
    if (!el) {
      setShow3D(true);
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setShow3D(true);
          io.disconnect();
        }
      },
      { rootMargin: "200px" }
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const poster = `/forge/${part.slug}-poster.webp`;
  const showStatic = !show3D || !modelReady;

  return (
    <div className={styles.demo} ref={wrapRef}>
      <div className={styles.head}>
        <span className="eyebrow">{eyebrow}</span>
        <p className={styles.caption}>{part.caption}</p>
      </div>

      <div
        className={styles.viewport}
        role="group"
        aria-label={`${part.label} interactive 3D demo. Use the controls below to explode, run and toggle the blueprint view.`}
      >
        {show3D && supportsWebGL && (
          <PartScene
            slug={part.slug}
            explode={explode}
            running={running}
            blueprint={blueprint}
            camera={part.camera}
            target={part.target}
            onReady={() => setModelReady(true)}
          />
        )}

        {/* Poster / static fallback — over the canvas until the model is ready,
            or as the full static fallback under reduced-motion / no WebGL. */}
        {showStatic && (
          <div className={styles.poster} data-static={!show3D || undefined} aria-hidden={show3D || undefined}>
            {posterError ? (
              <PartPoster label={part.label} className={styles.posterSvg} />
            ) : (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={poster}
                alt={`${part.label} blueprint poster`}
                width={1200}
                height={900}
                className={styles.posterImg}
                onError={() => setPosterError(true)}
                loading="lazy"
                decoding="async"
              />
            )}
            {!show3D && (
              <div className={styles.posterOverlay}>
                {supportsWebGL ? (
                  <button type="button" className={`btn btn--primary ${styles.loadBtn}`} onClick={() => setShow3D(true)}>
                    Load interactive 3D
                  </button>
                ) : (
                  <p className={styles.posterNote}>3D preview unavailable — showing the schematic.</p>
                )}
              </div>
            )}
          </div>
        )}

        {/* Drafting HUD (decorative; does not block orbit) */}
        <div className={styles.hud} aria-hidden="true">
          <div className={`${styles.leader} ${styles.leaderLeft}`}>
            <span className={styles.leaderLine} />
            <span className={styles.leaderLabel}>{part.hud.leader}</span>
          </div>
          <div className={`${styles.leader} ${styles.leaderRight}`}>
            <span className={styles.leaderLabel}>{part.hud.callout}</span>
            <span className={styles.leaderLine} />
          </div>
          <div className={`gd-frame ${styles.gdt}`}>
            {part.hud.gdt.split("|").map((cell, i) => (
              <span key={i}>{cell.trim()}</span>
            ))}
          </div>
          <span className={`datum ${styles.datumMark}`}>A</span>
          <span className={`${styles.tick} ${styles.tickTL}`} />
          <span className={`${styles.tick} ${styles.tickBR}`} />
        </div>

        {/* Glass spec panel (top-right) — real specs, kept readable to screen readers */}
        <div className={`glass ${styles.specPanel}`}>
          <table className="spec-table">
            <tbody>
              {part.specRows.map(([k, v]) => (
                <tr key={k}>
                  <th scope="row">{k}</th>
                  <td>{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Control bar */}
        <div className={`glass ${styles.controls}`}>
          <div className={styles.control}>
            <label className={styles.controlLabel} id={`${part.slug}-explode`}>
              Explode
            </label>
            <Slider.Root
              className={styles.slider}
              value={[explode]}
              min={0}
              max={1}
              step={0.01}
              onValueChange={([v]) => setExplode(v)}
              aria-labelledby={`${part.slug}-explode`}
            >
              <Slider.Track className={styles.sliderTrack}>
                <Slider.Range className={styles.sliderRange} />
              </Slider.Track>
              <Slider.Thumb className={styles.sliderThumb} aria-label="Explode amount" />
            </Slider.Root>
          </div>

          <div className={styles.controlDivider} aria-hidden="true" />

          <div className={styles.control}>
            <span className={styles.controlLabel}>Run</span>
            <button
              type="button"
              className={styles.runBtn}
              aria-pressed={running}
              aria-label={running ? "Pause mechanism" : "Run mechanism"}
              onClick={() => setRunning((r) => !r)}
            >
              {running ? (
                <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                  <rect x="3.5" y="2.5" width="3.2" height="11" fill="currentColor" />
                  <rect x="9.3" y="2.5" width="3.2" height="11" fill="currentColor" />
                </svg>
              ) : (
                <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
                  <path d="M4 2.6 L13 8 L4 13.4 Z" fill="currentColor" />
                </svg>
              )}
            </button>
          </div>

          <div className={styles.controlDivider} aria-hidden="true" />

          <div className={styles.control}>
            <label className={styles.controlLabel} htmlFor={`${part.slug}-bp`}>
              Blueprint
            </label>
            <Switch.Root
              id={`${part.slug}-bp`}
              className={styles.switch}
              checked={blueprint}
              onCheckedChange={setBlueprint}
            >
              <Switch.Thumb className={styles.switchThumb} />
            </Switch.Root>
          </div>
        </div>
      </div>
    </div>
  );
}
