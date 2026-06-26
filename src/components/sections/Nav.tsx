"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./Nav.module.css";

const LINKS = [
  { label: "Parts", href: "#parts" },
  { label: "Process", href: "#process" },
  { label: "Specs", href: "#specs" },
  { label: "Contact", href: "#contact" },
];

export default function Nav() {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const panelRef = useRef<HTMLDivElement>(null);
  const burgerRef = useRef<HTMLButtonElement>(null);
  const prevFocus = useRef<HTMLElement | null>(null);

  // sticky state past a small threshold
  useEffect(() => {
    let raf = 0;
    const onScroll = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => setScrolled(window.scrollY > 8));
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      cancelAnimationFrame(raf);
    };
  }, []);

  // mobile menu: focus trap, Esc-to-close, scroll lock, restore focus.
  useEffect(() => {
    if (!open) return;
    const panel = panelRef.current;
    if (!panel) return;
    prevFocus.current = document.activeElement as HTMLElement;
    const getFocusables = () =>
      Array.from(
        panel.querySelectorAll<HTMLElement>('a[href], button:not([disabled])')
      );
    getFocusables()[0]?.focus();

    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        setOpen(false);
        return;
      }
      if (e.key !== "Tab") return;
      const f = getFocusables();
      if (f.length === 0) return;
      const first = f[0];
      const last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = prevOverflow;
      prevFocus.current?.focus?.();
    };
  }, [open]);

  return (
    <>
      <header className={`${styles.nav} ${scrolled ? styles.scrolled : ""}`}>
        <div className={`container ${styles.inner}`}>
          <a className={styles.brand} href="#top" aria-label="STELLA — home">
            <span className="datum" aria-hidden="true">
              A
            </span>
            <span className={styles.wordmark}>STELLA</span>
          </a>

          <nav className={styles.links} aria-label="Primary">
            {LINKS.map((l) => (
              <a key={l.href} className={styles.link} href={l.href}>
                {l.label}
              </a>
            ))}
            <a className={`btn btn--primary ${styles.cta}`} href="#contact">
              Request a quote
            </a>
          </nav>

          <button
            ref={burgerRef}
            type="button"
            className={styles.burger}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((v) => !v)}
          >
            <span className={`${styles.burgerBar} ${open ? styles.burgerBarA : ""}`} />
            <span className={`${styles.burgerBar} ${open ? styles.burgerBarB : ""}`} />
          </button>
        </div>
      </header>

      {/* Mobile menu — SIBLING of the glass header (not a descendant) so the
          fixed overlay is positioned to the viewport, not the header's
          backdrop-filter containing block. */}
      <div
        id="mobile-menu"
        ref={panelRef}
        className={`${styles.menu} ${open ? styles.menuOpen : ""}`}
        hidden={!open}
      >
        <div className={styles.menuInner}>
          <ul className={styles.menuList}>
            {LINKS.map((l) => (
              <li key={l.href}>
                <a className={styles.menuLink} href={l.href} onClick={() => setOpen(false)}>
                  <span className={styles.menuIndex} aria-hidden="true">
                    {String(LINKS.indexOf(l) + 1).padStart(2, "0")}
                  </span>
                  {l.label}
                </a>
              </li>
            ))}
          </ul>
          <a className={`btn btn--primary ${styles.menuCta}`} href="#contact" onClick={() => setOpen(false)}>
            Request a quote
          </a>
        </div>
      </div>
    </>
  );
}
