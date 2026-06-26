import Image from "next/image";
import styles from "./Supercar.module.css";

/**
 * Supercar (06) — the cinematic moment: a near-full-bleed, bright cool-graded supercar
 * (the ONLY place the red --spark appears, and only as the car's body colour). A light
 * paper-tinted scrim keeps the lower-left caption readable; a glass "STELLA SPEC" tag
 * ties it back to the blueprint world. Faithful to design/comps/06-supercar.png.
 */
export default function Supercar() {
  return (
    <section className={styles.section} id="performance" aria-label="Performance">
      <div className={styles.media}>
        <Image
          src="/images/supercar.webp"
          alt="A red mid-engine supercar on a race track, graded bright and cool to sit against the paper-white site."
          fill
          sizes="100vw"
          className={styles.img}
        />
        <div className={styles.scrim} aria-hidden="true" />

        <div className={`glass ${styles.tag}`}>
          <span className={styles.tagText}>STELLA SPEC</span>
          <span className="datum" aria-hidden="true">A</span>
        </div>

        <div className={styles.copy} data-reveal>
          <p className={styles.lead}>The parts behind the performance</p>
          <p className={styles.sub}>Trusted by racing teams and supercar owners</p>
        </div>

        <div className={`dim-line ${styles.dimH}`} data-reveal="scale-x" aria-hidden="true">
          <span className="dim-line__value">480.0</span>
        </div>
      </div>
    </section>
  );
}
