const E = "power3.out", B = "back.out(1.7)";
const heroIn = (i, d = 0) => tl.fromTo(`#h${i}`, { opacity: 0, scale: .92, y: 40 }, { opacity: 1, scale: 1, y: 0, duration: .5, ease: E }, S[i] - .1 + d);
const heroOut = (i) => tl.to(`#h${i}`, { opacity: 0, scale: .96, y: -30, duration: .25, ease: "power2.in" }, S[i + 1] - .4);
const pop = (sel, t, from = .6) => tl.fromTo(sel, { opacity: 0, scale: from }, { opacity: 1, scale: 1, duration: .45, ease: B }, t);

tl.fromTo("#hdr", { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: .5, ease: E }, 0);
for (let i = 0; i < 8; i++) { heroIn(i); heroOut(i); }
tl.fromTo("#h8", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: .5, ease: E }, S[8] - .1);

tl.fromTo("#isla", { y: 80 }, { y: 0, duration: .8, ease: E }, 0);
tl.fromTo("#sol", { scale: .4, transformOrigin: "620px 120px" }, { scale: 1, duration: .8, ease: B }, .2);
tl.fromTo("#bote", { x: 0 }, { x: -380, duration: 2.6, ease: "sine.inOut" }, 0);
tl.fromTo("#hojas", { rotation: -3, svgOrigin: "380 200" }, { rotation: 3, duration: 1.2, ease: "sine.inOut", repeat: 1, yoyo: true }, 0);
pop("#sofia", .5);

tl.to("#gbar", { opacity: .25, scale: .92, duration: .4, ease: "power2.out" }, S[1] + .5);
tl.to("#gbar", { y: 40, duration: .4 }, S[1] + .5);
pop("#gpt", S[1] + 1.0, .3);
tl.fromTo("#ring", { opacity: .9, scale: 1 }, { opacity: 0, scale: 1.4, duration: .9, ease: "power2.out", immediateRender: false }, S[1] + 1.5);

tl.fromTo("#lista", { y: -560 }, { y: 0, duration: 1.4, ease: "steps(14)" }, S[2] + .4);
["#a0", "#a1", "#a2"].forEach((s, k) => tl.fromTo(s, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: .3, ease: E }, S[2] + 1.0 + k * .4));

tl.fromTo("#tuya", { y: 240, opacity: 0 }, { y: 0, opacity: 1, duration: .3, ease: E }, S[3] - .1);
tl.to("#tuya", { y: -150, duration: .25, ease: "power2.out" }, S[3] + .25);
tl.to("#tuya", { y: 60, rotation: -8, duration: .4, ease: "bounce.out" }, S[3] + .5);
tl.to("#tuya", { filter: "grayscale(1)", opacity: .55, duration: .3 }, S[3] + .7);
pop("#xx", S[3] + .7, .3);

pop("#pdf", S[4] + .3);
pop("#audio", S[4] + 1.5);
tl.fromTo("#wave rect", { scaleY: .3, transformOrigin: "50% 50%" }, { scaleY: 1, duration: .25, ease: "sine.inOut", stagger: { each: .05, repeat: 7, yoyo: true } }, S[4] + 1.8);
pop("#bot", S[4] + 2.3, .7);
tl.to("#bot .eye", { x: -18, duration: .3, ease: "sine.inOut", repeat: 5, yoyo: true }, S[4] + 2.8);
pop("#qq", S[4] + 3.6, .3);
(function () {
  const box = document.getElementById("dots4"); let h = "";
  for (let k = 0; k < 14; k++) h += `<div class="dot" id="d4_${k}" style="left:${300 + (k % 2) * 80}px;top:${150 + (k * 37) % 420}px"></div>`;
  box.innerHTML = h;
  for (let k = 0; k < 14; k++) {
    const t = S[4] + 2.6 + k * .12;
    tl.fromTo(`#d4_${k}`, { opacity: 0, x: 0, y: 0 }, { opacity: 1, immediateRender: false, x: 260 + (k % 3) * 30, y: (k % 2 ? 1 : -1) * (40 + k * 6), duration: .7, ease: "power1.in" }, t);
    tl.to(`#d4_${k}`, { y: 700, opacity: 0, duration: .6, ease: "power2.in" }, t + .7);
  }
})();

pop("#tuya5", S[5] + .1, .85); pop("#otra", S[5] + .1, .85); pop("#ticket", S[5] + .3, .7);
tl.to("#ticket", { x: 300, y: -260, scale: .55, rotation: 6, duration: .8, ease: "power3.inOut" }, S[5] + 1.0);
tl.to("#tuya5", { filter: "grayscale(1)", opacity: .5, duration: .4 }, S[5] + 1.3);
tl.to("#otra", { scale: 1.06, duration: .2, yoyo: true, repeat: 1 }, S[5] + 1.7);

["#c0", "#c1", "#c2"].forEach((s, k) => pop(s, S[6] + .6 + k * .35, .5));
["#l0", "#l1", "#l2"].forEach((s, k) => tl.fromTo(s, { strokeDasharray: 260, strokeDashoffset: 260 }, { strokeDashoffset: 0, duration: .5, ease: "power2.out" }, S[6] + 1.9 + k * .2));
["#b0", "#b1", "#b2"].forEach((s, k) => pop(s, S[6] + 2.2 + k * .2, .4));

tl.fromTo("#cal", { rotationX: -90, transformOrigin: "50% 0%" }, { rotationX: 0, duration: .6, ease: B }, S[7]);
pop("#rep", S[7] + .5, .85); pop("#r0", S[7] + 1.0, .85); pop("#r1", S[7] + 1.4, .85);

tl.fromTo("#cta", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .5, ease: E }, S[8]);
pop("#cbox", S[8] + .6, .85);
tl.call(() => {}, null, S[8] + .6);
const typed = document.getElementById("typed");
const typeObj = { n: 0 };
tl.to(typeObj, { n: 2, duration: .5, ease: "steps(2)", onUpdate: () => { typed.textContent = "IA".slice(0, Math.round(typeObj.n)); } }, S[8] + 1.2);
tl.fromTo("#caret", { opacity: 1 }, { opacity: 0, duration: .4, ease: "steps(1)", repeat: 9, yoyo: true }, S[8] + .6);
pop("#fin", S[8] + 2.6, .8);
tl.fromTo("#fin2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .5, ease: E }, S[8] + 3.1);
tl.to({}, { duration: .01 }, DUR - .01);
