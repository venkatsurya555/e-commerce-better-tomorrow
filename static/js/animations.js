/* ============================================================================
   POMELO — GSAP & ScrollTrigger Motion Choreography
   ========================================================================== */

(function () {
  "use strict";

  const prefersReduced =
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Branded Preloader (shown once per session for snappy UX) */
  const preloader = document.getElementById("preloader");
  function hidePreloader() {
    if (!preloader) return;
    preloader.classList.add("is-hidden");
    setTimeout(() => preloader.remove(), 700);
  }

  if (preloader) {
    const alreadyShown = sessionStorage.getItem("pomelo_loader_seen");
    if (alreadyShown || prefersReduced) {
      preloader.remove();
    } else {
      sessionStorage.setItem("pomelo_loader_seen", "1");
      window.addEventListener("load", () => setTimeout(hidePreloader, 620));
      setTimeout(hidePreloader, 1600);
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    if (prefersReduced || typeof window.gsap === "undefined") {
      return;
    }

    if (window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
    }

    /* Hero staggered entrance */
    const heroEls = document.querySelectorAll("[data-hero-reveal]");
    if (heroEls.length > 0) {
      gsap.from(heroEls, {
        y: 34,
        opacity: 0,
        duration: 0.85,
        stagger: 0.1,
        ease: "power3.out",
        clearProps: "transform",
      });
    }

    /* Subtle hero image parallax on scroll */
    const heroFrame = document.querySelector(".hero-frame img");
    if (heroFrame && window.ScrollTrigger) {
      gsap.to(heroFrame, {
        yPercent: 8,
        scale: 1.07,
        ease: "none",
        scrollTrigger: {
          trigger: ".hero-section",
          start: "top top",
          end: "bottom top",
          scrub: true,
        },
      });
    }

    /* Section reveals */
    if (window.ScrollTrigger) {
      document.querySelectorAll("[data-scroll-reveal]").forEach((section) => {
        gsap.from(section, {
          y: 30,
          opacity: 0,
          duration: 0.72,
          ease: "power2.out",
          clearProps: "transform",
          scrollTrigger: {
            trigger: section,
            start: "top 86%",
            once: true,
          },
        });
      });

      /* Staggered grids (categories, products) */
      document.querySelectorAll("[data-stagger-grid]").forEach((grid) => {
        const items = grid.children;
        if (!items || items.length === 0) return;
        gsap.from(items, {
          y: 26,
          opacity: 0,
          duration: 0.65,
          stagger: 0.08,
          ease: "power2.out",
          clearProps: "transform",
          scrollTrigger: {
            trigger: grid,
            start: "top 85%",
            once: true,
          },
        });
      });
    }
  });
})();
