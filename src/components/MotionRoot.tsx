"use client";

import { useEffect } from "react";

/**
 * MotionRoot — single client provider mounted once in the layout.
 *  - flips body.motion-ready (progressive-enhancement gate; no-JS shows content)
 *  - IntersectionObserver toggles `.is-visible` on [data-reveal] / [data-draw]
 *  - Lenis smooth scroll wired into GSAP ScrollTrigger
 *  - smooth in-page anchor scrolling
 * Fully reduced-motion aware: when reduce is set, content is shown immediately,
 * no Lenis, no observers, native (instant) anchor jumps.
 */
export default function MotionRoot() {
  useEffect(() => {
    const body = document.body;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    body.classList.add("motion-ready");

    const targets = Array.from(
      document.querySelectorAll<HTMLElement>("[data-reveal],[data-draw]")
    );

    // Reduced motion: reveal everything now, skip smooth scroll + observers.
    if (reduce) {
      targets.forEach((el) => el.classList.add("is-visible"));
      const onClickReduced = (ev: MouseEvent) => {
        const a = (ev.target as HTMLElement)?.closest?.('a[href^="#"]');
        if (!a) return;
        const id = a.getAttribute("href");
        if (!id || id === "#") return;
        const el = document.querySelector(id);
        if (!el) return;
        ev.preventDefault();
        (el as HTMLElement).scrollIntoView({ behavior: "auto", block: "start" });
      };
      document.addEventListener("click", onClickReduced);
      return () => document.removeEventListener("click", onClickReduced);
    }

    // Reveal observer (one-shot per element).
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            e.target.classList.add("is-visible");
            io.unobserve(e.target);
          }
        }
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.1 }
    );
    targets.forEach((el) => io.observe(el));

    // Lenis + GSAP ScrollTrigger (lazy — keeps these out of the initial chunk).
    let lenis: import("lenis").default | null = null;
    let removeTicker: (() => void) | null = null;

    const onAnchorClick = (ev: MouseEvent) => {
      const a = (ev.target as HTMLElement)?.closest?.('a[href^="#"]');
      if (!a) return;
      const id = a.getAttribute("href");
      if (!id || id === "#") return;
      const el = document.querySelector(id);
      if (!el) return;
      ev.preventDefault();
      if (lenis) lenis.scrollTo(el as HTMLElement, { offset: -72 });
      else (el as HTMLElement).scrollIntoView({ behavior: "smooth", block: "start" });
    };

    (async () => {
      const [{ default: Lenis }, gsapMod, stMod] = await Promise.all([
        import("lenis"),
        import("gsap"),
        import("gsap/ScrollTrigger"),
      ]);
      const gsap = gsapMod.default ?? gsapMod;
      const ScrollTrigger = stMod.ScrollTrigger;
      gsap.registerPlugin(ScrollTrigger);

      lenis = new Lenis({ duration: 1.05, smoothWheel: true, wheelMultiplier: 1 });
      lenis.on("scroll", ScrollTrigger.update);
      const raf = (time: number) => lenis?.raf(time * 1000);
      gsap.ticker.add(raf);
      gsap.ticker.lagSmoothing(0);
      removeTicker = () => gsap.ticker.remove(raf);
    })();

    document.addEventListener("click", onAnchorClick);

    return () => {
      io.disconnect();
      document.removeEventListener("click", onAnchorClick);
      removeTicker?.();
      lenis?.destroy();
    };
  }, []);

  return null;
}
