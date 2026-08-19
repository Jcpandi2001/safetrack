document.addEventListener("DOMContentLoaded", () => {
    gsap.registerPlugin(ScrollTrigger);

    // Lenis   
    const lenis = new Lenis({
        duration: 1.2,
        smoothWheel: true,
    });

    function raf(time) {
        lenis.raf(time);
        requestAnimationFrame(raf);
    }
    requestAnimationFrame(raf);
    lenis.on("scroll", ScrollTrigger.update);

    function initAnimations() {

        ScrollTrigger.getAll().forEach(st => st.kill());
        const mm = gsap.matchMedia();

        mm.add("(max-width:999px)", () => {
            gsap.set([
                ".sticky-header h1",
                ".card-container",
                ".card",
                ".outro"
            ], {
                clearProps: "all"
            });

        });

    
        mm.add("(min-width:1000px)", () => {

            gsap.set(".sticky-header h1", {
                y: 40,
                opacity: 0
            });

            gsap.set(".card-container", {
                width: "75%",
                gap: 0
            });

            gsap.set(".card", {
                rotationY: 0
            });

            gsap.set(".outro", {
                y: "100vh"
            });

            gsap.set("#card-1", {
                borderRadius: "20px 0 0 20px"
            });

            gsap.set("#card-2", {
                borderRadius: "0"
            });

            gsap.set("#card-3", {
                borderRadius: "0 20px 20px 0"
            });

            // Sticky Timeline
            const tl = gsap.timeline({
                scrollTrigger: {

                    trigger: ".sticky-section",
                    pin: ".sticky",
                    start: "top top",
                    end:"bottom top",
                    scrub: true,
                    pinSpacing: true,
                    markers: true
                }

            });
            // Header
            tl.to(".sticky-header h1", {
                y: 0,
                opacity: 1,
                duration: 1,
                ease: "none"
            });
            // Width
            tl.to(".card-container", {
                width: "80%",
                duration: 1,
                ease: "none"
            });
            // Gap
            tl.to(".card-container", {
                gap: 20,
                duration: 1,
                ease: "none"
            });
            tl.to(".card", {
                borderRadius: "20px",
                duration: 1,
                ease: "none"
            }, "<");
            // Flip
            tl.to(".card", {
                rotationY: 180,
                duration: 1,
                stagger: 0.15,
                ease: "power2.inOut"
            });
            tl.to("#card-1", {
                y: 30,
                rotationZ: -15,
                duration: 1,
                ease: "power2.inOut"
            }, "<");
            tl.to("#card-3", {
                y: 30,
                rotationZ: 15,
                duration: 1,
                ease: "power2.inOut"
            }, "<");
        });

        ScrollTrigger.refresh();
    }

    initAnimations();

    let resizeTimer;
    window.addEventListener("resize", () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            initAnimations();
        }, 250);
    });
});