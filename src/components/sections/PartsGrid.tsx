"use client";

import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { PARTS } from "@/lib/parts";
import PartDemo from "@/components/partdemo/PartDemo";
import PartThumb from "./PartThumb";
import styles from "./PartsGrid.module.css";

/**
 * PartsGrid (02) — THE centerpiece catalogue: 5 flat Swiss cards (blueprint thumbnail
 * + mono label + spec + "Open demo →"). Each card is a Radix Dialog trigger; the modal
 * hosts the live <PartDemo> viewer (Radix = focus-trap + Esc + scroll-lock). Hairline
 * dividers via a 1px grid gap. Maps to design/comps/02-parts-grid.png.
 */
export default function PartsGrid() {
  const [openSlug, setOpenSlug] = useState<string | null>(null);

  return (
    <section className={`section ${styles.section}`} id="parts" aria-labelledby="parts-title">
      <div className="container--wide">
        <p className="eyebrow" data-reveal>
          05&nbsp;&nbsp;PARTS
        </p>

        <div className={styles.head}>
          <h2 className={styles.title} id="parts-title" data-reveal style={{ ["--reveal-delay" as string]: "60ms" }}>
            Five mechanisms,
            <br />
            drawn and built.
          </h2>
          <p className={styles.caption} data-reveal style={{ ["--reveal-delay" as string]: "140ms" }}>
            Each part runs and explodes in the browser.
          </p>
        </div>

        <div className={`dim-line ${styles.rule}`} data-reveal="scale-x" aria-hidden="true">
          <span className="dim-line__value">05</span>
        </div>

        <ul className={styles.cards} data-reveal>
          {PARTS.map((part, i) => (
            <li className={styles.cardCell} key={part.slug}>
              <Dialog.Root
                open={openSlug === part.slug}
                onOpenChange={(o) => setOpenSlug(o ? part.slug : null)}
              >
                <Dialog.Trigger asChild>
                  <button type="button" className={styles.card}>
                    <span className={styles.index} aria-hidden="true">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span className={styles.thumb}>
                      <PartThumb slug={part.slug} className={styles.thumbSvg} />
                    </span>
                    <span className={styles.cardBody}>
                      <span className={styles.label}>{part.label}</span>
                      <span className={styles.spec}>{part.spec}</span>
                      <span className={styles.open}>
                        Open demo
                        <svg className={styles.arrow} viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
                          <path d="M3 8h9M9 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.4" />
                        </svg>
                      </span>
                    </span>
                  </button>
                </Dialog.Trigger>

                <Dialog.Portal>
                  <Dialog.Overlay className={styles.overlay} />
                  <Dialog.Content className={styles.modal} aria-describedby={`${part.slug}-desc`}>
                    <Dialog.Title className="sr-only">{part.label} interactive demo</Dialog.Title>
                    <Dialog.Description id={`${part.slug}-desc`} className="sr-only">
                      {part.caption} Interactive 3D demo — rotate, explode, run the mechanism and toggle the blueprint view.
                    </Dialog.Description>
                    <PartDemo part={part} eyebrow={part.label} />
                    <Dialog.Close className={styles.close} aria-label="Close demo">
                      <svg viewBox="0 0 16 16" width="15" height="15" aria-hidden="true">
                        <path d="M3 3l10 10M13 3L3 13" fill="none" stroke="currentColor" strokeWidth="1.5" />
                      </svg>
                    </Dialog.Close>
                  </Dialog.Content>
                </Dialog.Portal>
              </Dialog.Root>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
