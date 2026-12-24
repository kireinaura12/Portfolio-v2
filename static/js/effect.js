(function () {
    "use strict";

    const prefersReducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const header = document.querySelector(".site-header");
    const progressBar = document.querySelector(".scroll-progress");

    function updateScrollUI() {
        const y = window.scrollY || window.pageYOffset || 0;
        if (header) {
            header.classList.toggle("is-scrolled", y > 16);
        }
        if (progressBar) {
            const doc = document.documentElement;
            const maxScroll = Math.max(1, doc.scrollHeight - doc.clientHeight);
            const ratio = Math.min(1, Math.max(0, y / maxScroll));
            progressBar.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
        }
    }

    let scrollTicking = false;
    window.addEventListener(
        "scroll",
        function () {
            if (!scrollTicking) {
                scrollTicking = true;
                window.requestAnimationFrame(function () {
                    updateScrollUI();
                    scrollTicking = false;
                });
            }
        },
        { passive: true }
    );
    updateScrollUI();

    if (prefersReducedMotion) return;

    // Progressive scroll reveal
    document.documentElement.classList.add("js-motion");

    const revealGroups = [
        ".profile-photo",
        ".profile-text",
        ".background-header",
        ".education-item",
        ".preview-section-header",
        ".preview-card",
        ".project-tile",
        ".skill-button",
    ];

    const targets = [];
    revealGroups.forEach(function (selector) {
        const nodes = Array.from(document.querySelectorAll(selector));
        nodes.forEach(function (el, idx) {
            // Skip elements inside closed popover modals
            if (el.closest("[popover]")) return;
            el.classList.add("reveal");
            const delay = Math.min(idx % 6, 5) * 65;
            el.style.setProperty("--reveal-delay", delay + "ms");
            targets.push(el);
        });
    });

    if ("IntersectionObserver" in window && targets.length > 0) {
        const observer = new IntersectionObserver(
            function (entries) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: "0px 0px -36px 0px" }
        );
        targets.forEach(function (el) {
            observer.observe(el);
        });
    } else {
        targets.forEach(function (el) {
            el.classList.add("is-visible");
        });
    }

    // Gentle parallax on hero sparkles (pointer devices only)
    const hero = document.querySelector(".hero");
    const sparkles = hero ? Array.from(hero.querySelectorAll(".hero-sparkle")) : [];
    if (hero && sparkles.length > 0 && window.matchMedia("(pointer: fine)").matches) {
        hero.addEventListener("pointermove", function (event) {
            const rect = hero.getBoundingClientRect();
            const nx = (event.clientX - rect.left) / Math.max(1, rect.width) - 0.5;
            const ny = (event.clientY - rect.top) / Math.max(1, rect.height) - 0.5;
            sparkles.forEach(function (star, idx) {
                const depth = ((idx % 3) + 1) * 7;
                star.style.setProperty("--px", (nx * depth).toFixed(1) + "px");
                star.style.setProperty("--py", (ny * depth).toFixed(1) + "px");
            });
        });
        hero.addEventListener("pointerleave", function () {
            sparkles.forEach(function (star) {
                star.style.setProperty("--px", "0px");
                star.style.setProperty("--py", "0px");
            });
        });
    }
})();
