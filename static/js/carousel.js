(function () {
    "use strict";

    const AUTOPLAY_MS = 4500;
    const SWIPE_THRESHOLD = 40;
    const prefersReducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function initCarousel(carousel) {
        if (carousel.dataset.carouselReady === "true") return;

        const track = carousel.querySelector(".carousel__track");
        if (!track) return;

        const slides = Array.from(track.querySelectorAll(".carousel__slide"));
        if (slides.length <= 1) {
            carousel.classList.add("carousel--single");
            carousel.dataset.carouselReady = "true";
            return;
        }

        let currentIndex = 0;
        let timer = null;
        let touchStartX = null;

        // Build pagination dots
        const dotsWrap = document.createElement("div");
        dotsWrap.className = "carousel__dots";
        dotsWrap.setAttribute("role", "tablist");
        dotsWrap.setAttribute("aria-label", "Slide navigation");

        const dots = slides.map(function (_, idx) {
            const dot = document.createElement("button");
            dot.type = "button";
            dot.className = "carousel__dot";
            dot.setAttribute("role", "tab");
            dot.setAttribute("aria-label", "Go to slide " + (idx + 1));
            dot.addEventListener("click", function (event) {
                event.stopPropagation();
                goTo(idx);
                restartAutoplay();
            });
            dotsWrap.appendChild(dot);
            return dot;
        });

        // Build prev/next controls
        const prevBtn = document.createElement("button");
        prevBtn.type = "button";
        prevBtn.className = "carousel__btn carousel__btn--prev";
        prevBtn.setAttribute("aria-label", "Previous slide");
        prevBtn.innerHTML = "&#8249;";
        prevBtn.addEventListener("click", function (event) {
            event.stopPropagation();
            goTo(currentIndex - 1);
            restartAutoplay();
        });

        const nextBtn = document.createElement("button");
        nextBtn.type = "button";
        nextBtn.className = "carousel__btn carousel__btn--next";
        nextBtn.setAttribute("aria-label", "Next slide");
        nextBtn.innerHTML = "&#8250;";
        nextBtn.addEventListener("click", function (event) {
            event.stopPropagation();
            goTo(currentIndex + 1);
            restartAutoplay();
        });

        carousel.appendChild(prevBtn);
        carousel.appendChild(nextBtn);
        carousel.appendChild(dotsWrap);
        carousel.setAttribute("tabindex", "0");
        carousel.setAttribute("aria-roledescription", "carousel");

        function goTo(index) {
            currentIndex = (index + slides.length) % slides.length;
            track.style.transform = "translateX(-" + currentIndex * 100 + "%)";
            dots.forEach(function (dot, i) {
                const active = i === currentIndex;
                dot.classList.toggle("is-active", active);
                dot.setAttribute("aria-selected", String(active));
            });
        }

        function stopAutoplay() {
            if (timer !== null) {
                window.clearInterval(timer);
                timer = null;
            }
        }

        function startAutoplay() {
            if (prefersReducedMotion || timer !== null) return;
            timer = window.setInterval(function () {
                goTo(currentIndex + 1);
            }, AUTOPLAY_MS);
        }

        function restartAutoplay() {
            stopAutoplay();
            startAutoplay();
        }

        // Pause on hover or keyboard focus
        carousel.addEventListener("mouseenter", stopAutoplay);
        carousel.addEventListener("mouseleave", startAutoplay);
        carousel.addEventListener("focusin", stopAutoplay);
        carousel.addEventListener("focusout", startAutoplay);

        // Keyboard support
        carousel.addEventListener("keydown", function (event) {
            if (event.key === "ArrowLeft") {
                event.preventDefault();
                goTo(currentIndex - 1);
                restartAutoplay();
            } else if (event.key === "ArrowRight") {
                event.preventDefault();
                goTo(currentIndex + 1);
                restartAutoplay();
            }
        });

        // Touch swipe support
        carousel.addEventListener(
            "touchstart",
            function (event) {
                if (event.touches.length === 1) {
                    touchStartX = event.touches[0].clientX;
                    stopAutoplay();
                }
            },
            { passive: true }
        );

        carousel.addEventListener(
            "touchend",
            function (event) {
                if (touchStartX === null) return;
                const deltaX = event.changedTouches[0].clientX - touchStartX;
                touchStartX = null;
                if (Math.abs(deltaX) > SWIPE_THRESHOLD) {
                    goTo(deltaX < 0 ? currentIndex + 1 : currentIndex - 1);
                }
                startAutoplay();
            },
            { passive: true }
        );

        carousel.dataset.carouselReady = "true";
        goTo(0);
        startAutoplay();
    }

    function initAll() {
        document.querySelectorAll("[data-carousel]").forEach(initCarousel);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initAll);
    } else {
        initAll();
    }
})();
