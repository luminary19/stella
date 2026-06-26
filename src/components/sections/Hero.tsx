import Image from "next/image";
import HeroDrafting from "./HeroDrafting";
import styles from "./Hero.module.css";

/**
 * Hero (01) — image-as-canvas: the half-blueprint / half-render brake rotor is the
 * dominant center-right visual; copy sits lower-left over open paper. The blueprint
 * drafting overlay (HeroDrafting) draws in on load. Faithful to design/comps/01-hero.png.
 */
export default function Hero() {
  return (
    <section className={styles.hero} id="top" aria-labelledby="hero-headline">
      <div className={`container--wide ${styles.inner}`}>
        <figure className={styles.figure}>
          <div className={styles.rotorBox}>
            <Image
              src="/images/hero-rotor.webp"
              alt="Cross-drilled brake rotor — left half blueprint wireframe, right half photoreal brushed steel."
              width={1100}
              height={1100}
              priority
              sizes="(max-width: 880px) 86vw, 52vw"
              className={styles.rotorImg}
            />
          </div>
          <HeroDrafting />
        </figure>

        <div className={styles.copy}>
          <h1 className={styles.headline} id="hero-headline" data-reveal style={{ ["--reveal-delay" as string]: "60ms" }}>
            Built to spec.
          </h1>
          <p className={styles.support} data-reveal style={{ ["--reveal-delay" as string]: "160ms" }}>
            Precision machined car parts, drawn and built to tolerance.
          </p>
          <div className={styles.actions} data-reveal style={{ ["--reveal-delay" as string]: "260ms" }}>
            <a className="btn btn--primary" href="#parts">
              Explore the parts
            </a>
            <a className="btn btn--ghost" href="#demo">
              Watch a demo
            </a>
          </div>
        </div>

        <div className={styles.scrollCue} aria-hidden="true">
          <span>Scroll</span>
          <span />
        </div>
      </div>
    </section>
  );
}
