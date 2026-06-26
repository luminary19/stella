import styles from "./Footer.module.css";

/**
 * Footer (07) — technical, minimal: a top dimension-line rule, the wordmark + datum,
 * three mono link columns, a final glass "Request a quote" CTA, and a bottom row with
 * fine print + the 5-chip colour legend. Faithful to design/comps/07-footer.png.
 */
const COLS: ReadonlyArray<{ h: string; links: ReadonlyArray<[string, string]> }> = [
  {
    h: "PARTS",
    links: [
      ["Engine", "#parts"],
      ["Caliper", "#parts"],
      ["Turbo", "#parts"],
      ["Gearbox", "#parts"],
      ["Coilover", "#parts"],
    ],
  },
  {
    h: "SHOP",
    links: [
      ["Process", "#process"],
      ["Materials", "#process"],
      ["Tolerances", "#specs"],
    ],
  },
  {
    h: "COMPANY",
    links: [
      ["About", "#"],
      ["Contact", "#contact"],
      ["Careers", "#"],
    ],
  },
];

const LEGEND: ReadonlyArray<[string, string]> = [
  ["#16386E", "navy"],
  ["#2F6BDB", "blue"],
  ["#9DC1F5", "azure"],
  ["#C7CCD1", "steel"],
  ["#DFE6F2", "grid"],
];

export default function Footer() {
  return (
    <footer className={styles.footer} id="contact" aria-labelledby="footer-brand">
      <div className="container--wide">
        <div className={`dim-line ${styles.topRule}`} aria-hidden="true">
          <span className="dim-line__value">1440</span>
        </div>

        <div className={styles.grid}>
          <div className={styles.brandCol}>
            <a className={styles.brand} href="#top" id="footer-brand" aria-label="STELLA — home">
              <span className="datum" aria-hidden="true">A</span>
              <span className={styles.wordmark}>STELLA</span>
            </a>
            <p className={styles.tagline}>Precision automotive mechanics.</p>
          </div>

          <nav className={styles.cols} aria-label="Footer">
            {COLS.map((col) => (
              <div className={styles.col} key={col.h}>
                <p className={styles.colHead}>{col.h}</p>
                <ul className={styles.colList}>
                  {col.links.map(([label, href]) => (
                    <li key={label}>
                      <a className={styles.colLink} href={href}>
                        {label}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>

          <div className={styles.ctaCol}>
            <p className={styles.ctaNote}>Built to your spec.</p>
            <a className={`btn btn--primary ${styles.cta}`} href="#contact">
              Request a quote
              <svg className="btn__arrow" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
                <path d="M3 8h9M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.4" />
              </svg>
            </a>
          </div>
        </div>

        <div className={styles.baseline}>
          <p className={styles.fine}>STELLA 2026</p>
          <ul className={`legend ${styles.legend}`}>
            {LEGEND.map(([hex, name]) => (
              <li className="legend__item" key={hex}>
                <span className="legend__chip" style={{ background: hex }} aria-hidden="true" />
                <span className="legend__hex">{hex}</span>
                <span className={styles.legendName}>{name}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </footer>
  );
}
