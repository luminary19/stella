import { PARTS_BY_SLUG } from "@/lib/parts";
import PartDemo from "@/components/partdemo/PartDemo";
import styles from "./FeaturedDemo.module.css";

/**
 * FeaturedDemo (03) — the interactive part viewer inline, full-width: the brake
 * caliper + drilled rotor in the signature half-wireframe / half-photoreal state,
 * with the live drafting HUD, glass spec panel, and Explode / Run / Blueprint
 * controls. Faithful to design/comps/03-featured-demo.png.
 */
export default function FeaturedDemo() {
  return (
    <section className={`section ${styles.section}`} id="demo" aria-label="Interactive part viewer">
      <div className="container--wide">
        <div className={styles.frame} data-reveal>
          <PartDemo part={PARTS_BY_SLUG["brake-caliper"]} eyebrow="LIVE DEMO" />
        </div>
      </div>
    </section>
  );
}
