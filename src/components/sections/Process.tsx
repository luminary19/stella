import Image from "next/image";
import styles from "./Process.module.css";

/**
 * Process (04) — Swiss capabilities strip: asymmetric ~60/40 split. Left = eyebrow +
 * headline + 4 capability columns (vertical dimension-line dividers) + a mono general-
 * notes spec table with a boxed datum. Right = a bright cool-graded parts photo framed
 * by hairline dimension lines (no red). Faithful to design/comps/04-process.png.
 */
const CAPS: ReadonlyArray<{ h: string; s: string }> = [
  { h: "5-AXIS CNC", s: "Simultaneous milling" },
  { h: "TOLERANCE", s: "±0.01 mm" },
  { h: "MATERIALS", s: "Billet alloy & titanium" },
  { h: "FINISHING", s: "Anodize · DLC · bead-blast" },
];

const NOTES: ReadonlyArray<[string, string]> = [
  ["UNITS", "MM"],
  ["TOLERANCE", "ISO 2768-mK"],
  ["SURFACE", "Ra 0.8 µm"],
  ["METHOD", "CNC MACHINED"],
];

export default function Process() {
  return (
    <section className={`section ${styles.section}`} id="process" aria-labelledby="process-title">
      <div className={`container--wide ${styles.inner}`}>
        <div className={styles.left}>
          <p className="eyebrow" data-reveal>
            <span className={styles.cross} aria-hidden="true" />
            02&nbsp;&nbsp;PROCESS
          </p>

          <h2
            className={styles.title}
            id="process-title"
            data-reveal
            style={{ ["--reveal-delay" as string]: "60ms" }}
          >
            Held to one hundredth of a millimetre
          </h2>

          <div className={styles.caps} data-reveal style={{ ["--reveal-delay" as string]: "140ms" }}>
            {CAPS.map((c) => (
              <div className={styles.cap} key={c.h}>
                <span className={styles.capHead}>{c.h}</span>
                <span className={styles.capSpec}>{c.s}</span>
              </div>
            ))}
          </div>

          <div className={styles.notes} data-reveal style={{ ["--reveal-delay" as string]: "220ms" }}>
            <table className="spec-table">
              <tbody>
                {NOTES.map(([k, v]) => (
                  <tr key={k}>
                    <th scope="row">{k}</th>
                    <td>{v}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className={styles.datumNote}>
              <span className="datum" aria-hidden="true">A</span>
              PRIMARY MOUNTING FACE
            </p>
          </div>
        </div>

        <figure className={styles.figure} data-reveal style={{ ["--reveal-delay" as string]: "120ms" }}>
          <div className={styles.imgWrap}>
            <Image
              src="/images/process-parts.webp"
              alt="Precision-machined automotive parts in billet metal and brushed steel, arranged on a bright surface."
              width={1024}
              height={1536}
              sizes="(max-width: 900px) 90vw, 38vw"
              className={styles.img}
            />
            <span className={styles.dimV} aria-hidden="true">
              <span className={styles.dimVValue}>&#216;420.0</span>
            </span>
          </div>
          <div className={`dim-line ${styles.dimH}`} data-reveal="scale-x" aria-hidden="true">
            <span className="dim-line__value">648.0</span>
          </div>
        </figure>
      </div>
    </section>
  );
}
