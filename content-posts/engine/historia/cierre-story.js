tl.fromTo("#cta", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .5, ease: E }, S[8]);
pop("#cbox", S[8] + .6, .9);
tl.to("#phm", { opacity: 0, duration: .15 }, S[8] + 1.1);
[...document.querySelectorAll("#cbox .tl")].forEach((s, k) => tl.to(s, { opacity: 1, duration: .05 }, S[8] + 1.15 + k * .12));
tl.to("#sendp", { fill: "#ff2369", stroke: "#ff2369", duration: .2 }, S[8] + 1.8);
tl.fromTo("#ringg", { opacity: .9, scale: 1 }, { opacity: 0, scale: 1.08, duration: .7, ease: "power2.out", immediateRender: false }, S[8] + 1.8);
tl.fromTo("#sent", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: .3, ease: E }, S[8] + 2.0);
pop("#fin", S[8] + 2.4, .8);
tl.fromTo("#fin2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .5, ease: E }, S[8] + 2.9);
