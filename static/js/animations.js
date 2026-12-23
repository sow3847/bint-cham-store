(function () {
  "use strict";

  var reducedMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- Preloader ----------
  var preloader = document.getElementById("site-preloader");
  function hidePreloader() {
    if (!preloader) return;
    preloader.classList.add("is-hidden");
    try {
      sessionStorage.setItem("bent_alsham_loaded", "1");
    } catch (_e) {}
  }

  if (preloader) {
    var alreadySeen = false;
    try {
      alreadySeen = sessionStorage.getItem("bent_alsham_loaded") === "1";
    } catch (_e) {}
    if (reducedMotion || alreadySeen) {
      preloader.classList.add("is-hidden");
    } else {
      window.addEventListener("load", function () {
        window.setTimeout(hidePreloader, 380);
      });
      // Safety fallback so preloader never blocks
      window.setTimeout(hidePreloader, 1250);
    }
  }

  // ---------- Scrolled header state ----------
  var header = document.getElementById("site-header");
  if (header) {
    function syncHeader() {
      if (window.scrollY > 24) {
        header.classList.add("is-scrolled");
      } else {
        header.classList.remove("is-scrolled");
      }
    }
    syncHeader();
    window.addEventListener("scroll", syncHeader, { passive: true });
  }

  // ---------- Smooth internal page transitions ----------
  var transitionVeil = document.getElementById("page-transition");
  if (transitionVeil && !reducedMotion) {
    window.addEventListener("pageshow", function () {
      transitionVeil.classList.remove("is-active");
    });

    document.addEventListener("click", function (event) {
      var link = event.target.closest("a");
      if (!link) return;
      if (
        link.target === "_blank" ||
        link.hasAttribute("download") ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
        event.button !== 0
      ) {
        return;
      }
      var href = link.getAttribute("href");
      if (
        !href ||
        href.charAt(0) === "#" ||
        href.indexOf("tel:") === 0 ||
        href.indexOf("mailto:") === 0 ||
        href.indexOf("javascript:") === 0
      ) {
        return;
      }
      try {
        var url = new URL(link.href, window.location.origin);
        if (url.origin !== window.location.origin) return;
        if (url.pathname === window.location.pathname && url.search === window.location.search && url.hash) {
          return;
        }
        event.preventDefault();
        transitionVeil.classList.add("is-active");
        window.setTimeout(function () {
          window.location.href = url.href;
        }, 160);
      } catch (_e) {}
    });
  }

  // ---------- GSAP + ScrollTrigger ----------
  if (reducedMotion) return;

  function bootGSAP() {
    if (typeof window.gsap === "undefined") return false;
    var gsap = window.gsap;
    var hasST = typeof window.ScrollTrigger !== "undefined";
    if (hasST) gsap.registerPlugin(window.ScrollTrigger);

    // Hero staggered entrance
    var heroItems = document.querySelectorAll(".hero-stagger");
    if (heroItems.length) {
      gsap.from(heroItems, {
        y: 26,
        opacity: 0,
        duration: 0.9,
        ease: "power3.out",
        stagger: 0.1,
        clearProps: "transform,opacity",
      });
    }

    var medallion = document.querySelector(".hero-medallion");
    if (medallion) {
      gsap.from(medallion, {
        scale: 0.88,
        opacity: 0,
        duration: 1.05,
        ease: "power3.out",
        delay: 0.15,
        clearProps: "transform,opacity",
      });
    }

    if (!hasST) return true;

    // Smooth scroll reveals for headings, cards, and bands
    var revealEls = document.querySelectorAll("[data-reveal], .product-card, .contact-card");
    revealEls.forEach(function (el) {
      el.classList.remove("will-reveal");
      gsap.from(el, {
        y: 26,
        opacity: 0,
        duration: 0.72,
        ease: "power2.out",
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: el,
          start: "top 88%",
          once: true,
        },
      });
    });

    // Gentle parallax elements
    document.querySelectorAll("[data-parallax]").forEach(function (el) {
      var factor = parseFloat(el.getAttribute("data-parallax")) || -0.1;
      gsap.to(el, {
        y: factor * 220,
        ease: "none",
        scrollTrigger: {
          trigger: el.closest("section") || el,
          start: "top bottom",
          end: "bottom top",
          scrub: 0.6,
        },
      });
    });

    return true;
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (!bootGSAP()) {
      window.setTimeout(bootGSAP, 450);
    }
  });
})();
