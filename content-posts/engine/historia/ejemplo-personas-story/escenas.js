/* Ejemplo de story con personas (4 frases, segunda persona, alojamientos). Se junta con ../personas.js al armar. */
const monte = (s, d, c) => P(s, d, c);

/* 0 · la cabaña y la pregunta */
{ const s = svg(0); R(s, 0, 0, 1080, 1920, "#cdebf5"); const sol = solRayos(s, 190, 610, 70); monte(s, "M-60,1300 L260,800 L520,1180 L760,860 L1160,1300Z", "#7fb9a0"); monte(s, "M-40,1330 Q300,1080 620,1240 T1120,1200 V1920 H-40Z", "#4fae83"); R(s, 0, 1520, 1080, 400, "#3b9a70"); const hum = cabana(s, 330, 1540, 1); const pinos = [[1000, 1530, 1.1], [70, 1600, .9]].map(([x, y, k]) => { const g = el(s, "g"); R(g, -12, -50, 24, 60, "#7a5230"); ["M-90,-40 L0,-190 L90,-40Z", "M-72,-130 L0,-265 L72,-130Z", "M-52,-215 L0,-325 L52,-215Z"].forEach((d) => P(g, d, "#1f7d58")); return [g, x, y, k]; });
  const m = persona(s, { ...DON, seed: .4 }); celular(m.arms.r.prop); const b = globo(s, "¿Sí existe esta cabaña?", 640, "#fff", INK);
  D[0] = (t) => { sol(t); hum(t); pinos.forEach(([g, x, y, k], i) => place(g, x, y, k, Math.sin(t * 1.5 + i) * 1.2)); const p = w(0, 5) - .1; m.draw(t, { x: 790, y: 1330, s: 1.25, lean: Math.sin(t * 2) * .8, tilt: K(t, [[p, -3], [p + .4, 7]]), look: K(t, [[p, [-.3, 0]], [p + .3, [-.1, 1]], [p + 1.4, [-.1, 1]], [p + 1.7, [0, 0]]]), smile: K(t, [[p + .3, .9], [p + 1, -.4]]), open: K(t, [[0, .5], [p, .3], [p + .3, 0]]), brow: K(t, [[p, .3], [p + .4, 1.3]]), hl: K(t, [[0, [-170, -230]], [p - .1, [-170, -230]], [p + .3, [-78, -20]]]), bl: 1, hr: K(t, [[p, [84, -20]], [p + .3, [52, -112]]]), br: -1, pr: 5 }); place(b, 380, 590, popv(t, p + .15, .4)); }; }

/* 1 · te deja en visto */
{ const s = svg(1); R(s, 0, 0, 1080, 1920, INK); C(s, 540, 1330, 450, "#1f2142"); const v = persona(s, { ...LU, sombra: 0 }); celular(v.arms.r.prop); const a = globo(s, "¿Me mandas el anticipo?", 660, GREEN), vi = T(s, 0, 0, 44, "#8b8ca3", "Visto"), q = T(s, 0, 0, 170, PINK, "?", { "text-anchor": "middle" });
  D[1] = (t) => { const p = w(1, 3), z = w(1, 11); v.draw(t, { x: 540, y: 1700, s: 2.05, lean: K(t, [[z - .5, 0], [z, 4]]), tilt: K(t, [[p, 0], [p + .4, -8], [z, -8], [z + .3, 7]]), look: K(t, [[p, [.1, 1]], [z - .4, [.1, 1]], [z, [-.9, -.2]]]), smile: K(t, [[p, .5], [p + .4, -.5]]), brow: K(t, [[p, 0], [p + .3, .8]]), ang: K(t, [[p, 0], [p + .4, -.9]]), ceja: K(t, [[p, 0], [p + .4, 1]]), hl: [-72, -40], bl: 1, hr: K(t, [[z - .3, [36, -104]], [z + .15, [78, -34]]]), br: -1, pr: K(t, [[z - .3, 4], [z + .15, 70]]) }); place(a, 340, 560, popv(t, p - .1, .4)); at(vi, { x: 890, y: 730, opacity: K(t, [[z - .1, 0], [z + .1, 1]]) }); place(q, 215, 960 + Math.sin(t * 5) * 8, popv(t, p + .7, .4), -10); }; }

/* 2 · con la marca */
{ const s = svg(2); R(s, 0, 0, 1080, 1920, PAPER); C(s, 540, 1050, 500, "#ffe4ee"); R(s, 0, 1655, 1080, 265, "#f3ece0"); const tel = telefono(s, { titulo: "Cabaña", sub: "2 noches · 2 personas", precio: "$480.000", dibujo: (g) => { P(g, "M-156,-110 L-70,-210 L10,-130 L80,-195 L156,-110 V-94 Q156,-70 132,-70 H-132 Q-156,-70 -156,-94Z", "#4fae83"); cabana(g, 0, -78, .24); } }); const a = persona(s, { ...LU }), m = persona(s, { ...DON, seed: 1.7 });
  D[2] = (t) => { const p = w(2, 8), c = w(2, 13) - .3; tel(t, { x: 540, y: 1040 + K(t, [[S[2] - .3, 700], [S[2] + .35, 0]]) + Math.sin(t * 2) * 5, paga: p, confirma: c }); const al = K(t, [[c, 0], [c + .3, 1]]);
    a.draw(t, { x: 200, y: 1345, s: 1.28, tilt: 3, look: [.9, .1], smile: 1, open: .5 * al, brow: .2 + al, hr: K(t, [[p - .45, [90, -40]], [p, [172, -56]], [p + .3, [168, -62]], [c, [92, -50]]]), br: -1, hl: [-84, -14] });
    m.draw(t, { x: 890, y: 1345 - Math.abs(Math.sin((t - c) * 7)) * 24 * al, s: 1.28, tilt: -3, look: [-.8, 0], smile: 1, open: .7 * al, brow: al, hl: K(t, [[c, [-58, -46]], [c + .3, [-112, -345]]]), bl: t > c + .12 ? -1 : 1, hr: K(t, [[c, [58, -46]], [c + .3, [112, -345]]]), br: t > c + .12 ? 1 : -1 }); }; }

/* 3 · cierre */
cierreStory("CABAÑA", "Respóndeme <b>CABAÑA</b><br>y te muestro<br>cómo se ve.", DON);

montar({ claro: [0, 2], foco: { 1: [540, 560], 2: [540, 1000], 3: [860, 1500] } });
