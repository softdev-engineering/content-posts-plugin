// Muñeco articulado (SVG + matemáticas): cada pose es función del segundo t, así el render es determinista.
const INK = MARCA.ink, PINK = MARCA.pink, PAPER = "#fbfaf6", SAND = "#f2d08a", SEA = "#2f9fc9", GREEN = "#18c37e";
const TX = MARCA.en ? { enviar: "Send message", enviado: "Sent" + (MARCA.handle ? " to " + MARCA.handle : ""), publicar: "Post", empieza: "Start today at", boton: ["Pay", "Paying"], hecho: ["Booking", "confirmed", "Payment received"] }
  : { enviar: "Enviar mensaje", enviado: "Enviado" + (MARCA.handle ? " a " + MARCA.handle : ""), publicar: "Publicar", empieza: "Empieza hoy en", boton: ["Pagar", "Pagando"], hecho: ["Reserva", "confirmada", "Pago recibido"] };
const el = (p, n, a = {}, txt) => { const e = document.createElementNS("http://www.w3.org/2000/svg", n); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; p.appendChild(e); return e; };
const at = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); };
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ez = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
const K = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const [a, u] = ks[i - 1], [b, v] = ks[i], e = ez((t - a) / (b - a)); return Array.isArray(u) ? u.map((q, j) => q + (v[j] - q) * e) : u + (v - u) * e; } return ks[ks.length - 1][1]; };
const popv = (t, t0, d = .4) => { const x = cl((t - t0) / d); if (x <= 0) return 0; const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const place = (e, x, y, s = 1, r = 0) => { e.setAttribute("transform", `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${r.toFixed(2)}) scale(${Math.max(s, .0001).toFixed(4)})`); e.setAttribute("visibility", s < .01 ? "hidden" : "inherit"); };
const ik = (ax, ay, bx, by, l1, l2, bend) => { let dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy) || 1; const m = l1 + l2 - .5; if (d > m) { bx = ax + dx * m / d; by = ay + dy * m / d; d = m; } d = Math.max(d, 12); const g = Math.atan2(dy, dx) + bend * Math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); return [ax + Math.cos(g) * l1, ay + Math.sin(g) * l1, bx, by]; };

const HAIR = {
  larga: { back: "M-76,-20 C-92,-112 92,-112 76,-20 C80,30 100,66 82,112 C56,134 30,118 0,122 C-30,118 -56,134 -82,112 C-100,66 -80,30 -76,-20Z", front: "M-65,4 C-76,-92 0,-112 32,-84 C74,-80 74,-22 65,4 C58,-24 44,-44 20,-54 C-4,-28 -46,-30 -65,4Z" },
  corta: { front: "M-64,2 C-78,-62 -58,-112 4,-106 C40,-120 84,-84 64,2 C60,-20 56,-34 44,-46 C16,-34 -18,-40 -40,-54 C-54,-42 -60,-20 -64,2Z" },
  canas: { front: "M-64,6 C-76,-62 -50,-100 0,-98 C50,-100 76,-62 64,6 C60,-24 52,-44 34,-54 C10,-62 -10,-62 -34,-54 C-52,-44 -60,-24 -64,6Z" },
  moña: { back: "M-68,-10 C-80,-100 80,-100 68,-10 C70,20 60,40 50,44 L-50,44 C-60,40 -70,20 -68,-10Z M-34,-104 a34,32 0 1,0 68,0 a34,32 0 1,0 -68,0Z", front: "M-64,2 C-72,-84 72,-84 64,2 C52,-40 20,-54 0,-54 C-20,-54 -52,-40 -64,2Z" },
  rizos: { circ: [[-58, -30, 32], [-44, -66, 34], [-10, -86, 36], [28, -80, 36], [54, -52, 33], [62, -16, 27], [-64, 4, 26], [66, 14, 22], [-62, 32, 20]], front: "M-60,-22 C-50,-92 50,-92 60,-22 C40,-46 -30,-52 -60,-22Z" },
};

function persona(parent, c) {
  const g = el(parent, "g");
  const shadow = el(g, "ellipse", { cx: 0, cy: 250, rx: 95, ry: 14, fill: INK, opacity: c.sombra === 0 ? 0 : .14 });
  const legs = ["l", "r"].map(() => { const q = {}; q.p = el(g, "path", { stroke: c.pants, "stroke-width": 46, "stroke-linecap": "round", "stroke-linejoin": "round", fill: "none" }); q.f = el(g, "path", { fill: c.shoe || "#fff" }); return q; });
  if (c.pants2) legs[0].p.setAttribute("stroke", c.pants2);
  const body = el(g, "g");
  const headB = el(body, "g");
  const H = HAIR[c.hair];
  if (H.back) el(headB, "path", { d: H.back, fill: c.hairC });
  if (H.circ) H.circ.forEach(([x, y, r]) => el(headB, "circle", { cx: x, cy: y, r, fill: c.hairC }));
  const mkArm = () => { const a = el(body, "g"); return { g: a, skin: el(a, "path", { stroke: c.skin, "stroke-width": 31, "stroke-linecap": "round", "stroke-linejoin": "round", fill: "none" }), sl: el(a, "path", { stroke: c.top2, "stroke-width": 47, "stroke-linecap": "round", "stroke-linejoin": "round", fill: "none" }), prop: el(a, "g"), hand: el(a, "circle", { r: 20, fill: c.skin }), th: el(a, "path", { stroke: c.skin, "stroke-width": 13, "stroke-linecap": "round" }) }; };
  const atras = c.brazoAtras ? mkArm() : null;
  el(body, "path", { d: "M-15,-250 h30 v44 q-15,16 -30,0Z", fill: c.skin2 });
  el(body, "path", { d: "M-30,-222 Q-68,-218 -73,-180 L-56,10 Q0,30 56,10 L73,-180 Q68,-218 30,-222 Q0,-196 -30,-222Z", fill: c.top });
  if (c.rayas) for (let i = 0; i < 4; i++) el(body, "rect", { x: -62 + i * 2.5, y: -160 + i * 42, width: 124 - i * 5, height: 14, fill: c.rayas });
  if (c.cuello) el(body, "path", { d: "M-31,-223 Q0,-196 31,-223 L20,-180 L0,-196 L-20,-180Z", fill: c.cuello });
  if (c.carnet) { el(body, "path", { d: "M-24,-212 L0,-104 L24,-212", stroke: INK, "stroke-width": 5, fill: "none" }); el(body, "rect", { x: -20, y: -106, width: 40, height: 52, rx: 7, fill: "#fff" }); el(body, "circle", { cx: 0, cy: -86, r: 9, fill: PINK }); el(body, "rect", { x: -11, y: -70, width: 22, height: 5, rx: 2, fill: "#c9ccd8" }); }
  const head = el(body, "g");
  [-61, 61].forEach((x) => el(head, "circle", { cx: x, cy: 4, r: 14, fill: c.skin2 }));
  el(head, "path", { d: "M-61,-18 C-62,-88 62,-88 61,-18 C62,38 32,74 0,74 C-32,74 -62,38 -61,-18Z", fill: c.skin });
  const face = el(head, "g");
  if (c.barba) el(face, "path", { d: "M-50,20 C-46,62 -24,76 0,76 C24,76 46,62 50,20 C36,26 26,16 0,18 C-26,16 -36,26 -50,20Z", fill: c.hairC, opacity: c.barba });
  [-37, 37].forEach((x) => el(face, "circle", { cx: x, cy: 24, r: 12, fill: PINK, opacity: .2 }));
  const eyes = [-24, 24].map((x) => ({ x, w: el(face, "ellipse", { cx: x, cy: -4, rx: 13, ry: 14, fill: "#fff" }), e: el(face, "ellipse", { cx: x, cy: -4, fill: "#1b1226" }), s: el(face, "circle", { r: 2.4, fill: "#fff" }), b: el(face, "path", { stroke: c.cejas || c.hairC, "stroke-width": 7, "stroke-linecap": "round", fill: "none" }) }));
  el(face, "path", { d: "M-2,2 Q9,18 -3,19", stroke: c.skin2, "stroke-width": 5, "stroke-linecap": "round", fill: "none" });
  const m1 = el(face, "path", { fill: "#7a1f3a" }), m2 = el(face, "path", { stroke: "#5a1830", "stroke-width": 6, "stroke-linecap": "round", fill: "none" }), m3 = el(face, "path", { fill: "#fff" });
  if (c.aretes) [-63, 63].forEach((x) => el(head, "circle", { cx: x, cy: 25, r: 8, fill: "#ffd166" }));
  if (c.gafas) { const q = el(face, "g"); [-26, 26].forEach((x) => el(q, "rect", { x: x - 23, y: -21, width: 46, height: 34, rx: 13, fill: INK })); el(q, "path", { d: "M-5,-8 h10", stroke: INK, "stroke-width": 6 }); [-34, 18].forEach((x) => el(q, "path", { d: `M${x},4 l12,-18`, stroke: "#fff", "stroke-width": 4, opacity: .5, "stroke-linecap": "round" })); }
  if (H.front) el(head, "path", { d: H.front, fill: c.hairC });
  if (c.sombrero) { el(head, "ellipse", { cx: 0, cy: -46, rx: 112, ry: 22, fill: "#e9c27a" }); el(head, "path", { d: "M-60,-50 C-60,-128 60,-128 60,-50 Q0,-34 -60,-50Z", fill: SAND }); el(head, "path", { d: "M-61,-62 Q0,-44 61,-62 L60,-48 Q0,-32 -60,-48Z", fill: PINK }); }
  const arms = { l: atras || mkArm(), r: mkArm() };
  const seed = c.seed || 0;
  const drawArm = (A, sx, sy, h, bend) => { const [ex, ey, hx, hy] = ik(sx, sy, h[0], h[1], 96, 92, bend); at(A.skin, { d: `M${sx},${sy} L${ex.toFixed(1)},${ey.toFixed(1)} L${hx.toFixed(1)},${hy.toFixed(1)}` }); at(A.sl, { d: `M${sx},${sy} L${(sx + (ex - sx) * .62).toFixed(1)},${(sy + (ey - sy) * .62).toFixed(1)}` }); at(A.hand, { cx: hx, cy: hy }); const a = Math.atan2(hy - ey, hx - ex); const o = A === arms.l ? 1 : -1; at(A.th, { d: `M${hx},${hy} l${(Math.cos(a + o * .9) * 24).toFixed(1)},${(Math.sin(a + o * .9) * 24).toFixed(1)}` }); return [hx, hy, a]; };
  return { g, arms, draw(t, p) {
    const br = Math.sin(t * 2.6 + seed) * 2.2, s = p.s || 1;
    g.setAttribute("transform", `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)}) scale(${(p.flip ? -s : s).toFixed(4)} ${s.toFixed(4)})`);
    const F = [p.fl || [-30, 241], p.fr || [30, 241]];
    legs.forEach((q, i) => { const hx = i ? 25 : -25, [kx, ky, fx, fy] = ik(hx, 0, F[i][0], F[i][1], 120, 122, -1); at(q.p, { d: `M${hx},0 L${kx.toFixed(1)},${ky.toFixed(1)} L${fx.toFixed(1)},${(fy - 8).toFixed(1)}` }); const d = p.lado ? 1 : (i ? 1 : -1), r = F[i][2] || 0; at(q.f, { d: "M-22,-14 h26 q34,4 36,30 h-62Z", transform: `translate(${fx.toFixed(1)} ${fy.toFixed(1)}) rotate(${r}) scale(${d} 1)` }); });
    shadow.setAttribute("cy", 251 - (p.dy || 0));
    body.setAttribute("transform", `rotate(${(p.lean || 0).toFixed(2)}) translate(0 ${(-br * .5).toFixed(2)})`);
    const hd = `translate(${p.hx || 0} ${(-296 - br + (p.hy || 0)).toFixed(2)}) rotate(${((p.tilt || 0) + Math.sin(t * 1.7 + seed) * 1.1).toFixed(2)} 0 70)`;
    head.setAttribute("transform", hd); headB.setAttribute("transform", hd);
    const lk = p.look || [0, 0]; face.setAttribute("transform", `translate(${(lk[0] * 13).toFixed(2)} ${(lk[1] * 8).toFixed(2)})`);
    const bt = (t + seed * 1.37) % 2.7, bl = bt < .16 ? Math.abs(bt - .08) / .08 : 1, wide = p.wide || 0;
    eyes.forEach((q, i) => { const o = i ? 1 : -1, ex = q.x + lk[0] * 5, ey = -4 + lk[1] * 5; q.w.setAttribute("opacity", wide > .02 ? 1 : 0); at(q.w, { rx: 9 + wide * 8, ry: (9 + wide * 9) * bl }); at(q.e, { cx: ex, cy: ey, rx: 7.5 - wide * 1.5, ry: (10 - wide * 2.5) * Math.max(bl * (p.ojos == null ? 1 : p.ojos), .12) }); at(q.s, { cx: ex + 2.5, cy: ey - 3.5, opacity: bl > .6 ? 1 : 0 }); const by = -30 - (p.brow || 0) * 9 - (i && p.ceja ? p.ceja * 10 : 0), an = (p.ang || 0) * 8 * o; at(q.b, { d: `M${q.x - 13},${(by - an * -1 + 0).toFixed(1)} Q${q.x},${(by - 7).toFixed(1)} ${q.x + 13},${(by - an).toFixed(1)}` }); });
    const sm = p.smile == null ? .8 : p.smile, op = p.open || 0, w = p.boca || 20, y = 36;
    if (op > .06 && sm > .1) { at(m1, { d: `M${-w},${y} Q0,${y + 5} ${w},${y} Q${w - 2},${y + 8 + op * 30} 0,${y + 9 + op * 31} Q${-w + 2},${y + 8 + op * 30} ${-w},${y}Z`, visibility: "inherit" }); at(m3, { d: `M${-w + 3},${y + 1} Q0,${y + 5} ${w - 3},${y + 1} L${w - 6},${y + 9} Q0,${y + 13} ${-w + 6},${y + 9}Z`, visibility: "inherit" }); m2.setAttribute("visibility", "hidden"); }
    else if (op > .06) { const rx = 9 + op * 6, ry = 5 + op * 17; at(m1, { d: `M${-rx},${y + 6} a${rx},${ry} 0 1,0 ${2 * rx},0 a${rx},${ry} 0 1,0 ${-2 * rx},0Z`, visibility: "inherit" }); m2.setAttribute("visibility", "hidden"); m3.setAttribute("visibility", "hidden"); }
    else { at(m2, { d: `M${-w},${y - sm * 2 + (p.mueca || 0) * 5} Q0,${y + sm * 17} ${w},${y - sm * 2 - (p.mueca || 0) * 9}`, visibility: "inherit" }); m1.setAttribute("visibility", "hidden"); m3.setAttribute("visibility", "hidden"); }
    const L = drawArm(arms.l, -58, -192, p.hl || [-82, -12], p.bl == null ? 1 : p.bl), R = drawArm(arms.r, 58, -192, p.hr || [82, -12], p.br == null ? -1 : p.br);
    arms.l.prop.setAttribute("transform", `translate(${L[0].toFixed(1)} ${L[1].toFixed(1)}) rotate(${p.pl || 0})`); arms.r.prop.setAttribute("transform", `translate(${R[0].toFixed(1)} ${R[1].toFixed(1)}) rotate(${p.pr || 0})`);
  } };
}
const camina = (t, v = 7.4, A = 58) => { const f = (p) => [Math.sin(p) * A, 235 - Math.max(0, Math.cos(p)) * 40, Math.cos(p) > 0 ? 18 * Math.sin(p + 2.4) : 0]; const p = t * v; return { fl: f(p), fr: f(p + Math.PI), bob: -Math.abs(Math.sin(p)) * -9, sw: Math.sin(p) }; };
const celular = (g, atras = true) => { el(g, "rect", { x: -33, y: -78, width: 66, height: 124, rx: 13, fill: INK }); if (atras) { el(g, "rect", { x: -25, y: -70, width: 24, height: 28, rx: 8, fill: "#34365a" }); el(g, "circle", { cx: -13, cy: -56, r: 6, fill: "#8b8ca3" }); } else el(g, "rect", { x: -27, y: -70, width: 54, height: 108, rx: 8, fill: "#dff3fb" }); return g; };
const M = { skin: "#d39a70", skin2: "#b97e56", hair: "larga", hairC: "#3a2026", top: PINK, top2: "#e11a5b", cuello: "#fff", carnet: 1, aretes: 1, pants: "#23264a", shoe: "#fff", seed: 0 };
const VIVO = { skin: "#edbd96", skin2: "#d39d74", hair: "corta", hairC: "#4b3428", top: "#5b63c7", top2: "#474fae", pants: "#2c2e4e", shoe: "#fff", barba: .28, seed: 1.1 };
const ROSA = { skin: "#8f5b3d", skin2: "#75472e", hair: "rizos", hairC: "#20151c", top: "#ffb72b", top2: "#e79c0c", pants: "#2f6f9f", shoe: "#fff", aretes: 1, seed: 2.3 };
const DON = { skin: "#e6b48d", skin2: "#cb9469", hair: "canas", hairC: "#d9dbe4", cejas: "#a9acba", top: SEA, top2: "#2384a9", cuello: "#fff", pants: "#c7a76f", shoe: "#5a4030", seed: 3.1 };
const LU = { skin: "#c58a62", skin2: "#a86f49", hair: "moña", hairC: "#6b3a22", top: "#fff", top2: "#dfe3ee", rayas: GREEN, pants: "#3b3e66", shoe: PINK, seed: 4.2 };
const svg = (i) => { const d = document.createElement("div"); d.className = "sc"; d.id = "s" + i; document.getElementById("root").appendChild(d); return el(d, "svg", { width: 1080, height: 1920, viewBox: "0 0 1080 1920" }); };
const R = (p, x, y, w, h, fill, rx = 0, o = {}) => el(p, "rect", { x, y, width: w, height: h, rx, fill, ...o });
const T = (p, x, y, s, fill, str, o = {}) => el(p, "text", { x, y, "font-size": s, fill, "letter-spacing": "-.02em", ...o }, str);
const C = (p, x, y, r, fill, o = {}) => el(p, "circle", { cx: x, cy: y, r, fill, ...o });
const P = (p, d, fill, o = {}) => el(p, "path", { d, fill, ...o });
const palma = (p, x, y, h, op = 1) => { const g = el(p, "g", { opacity: op }); P(g, `M${x},${y} Q${x + 26},${y - h * .5} ${x - 6},${y - h}`, "none", { stroke: "#8a5f3c", "stroke-width": 24, "stroke-linecap": "round" }); const c = el(g, "g"); const X = x - 6, Y = y - h; ["-170,30 -90,-70", "-130,110 -110,0", "160,40 90,-70", "120,120 110,0", "-60,-90 -50,-90", "90,-80 50,-90"].forEach((q, i) => { const [a, b] = q.split(" ").map((z) => z.split(",").map(Number)); P(c, `M${X},${Y} Q${X + b[0]},${Y + b[1]} ${X + a[0]},${Y + a[1]} Q${X + b[0] * .6},${Y + b[1] * .3 + 14} ${X},${Y}Z`, i % 2 ? "#0fa368" : GREEN); }); return (t, k = 0) => c.setAttribute("transform", `rotate(${(Math.sin(t * 1.8 + k) * 3).toFixed(2)} ${X} ${Y})`); };
const solRayos = (p, x, y, r) => { const g = el(p, "g"); for (let i = 0; i < 12; i++) R(g, -7, -r - 46, 14, 30, "#ffc53d", 7, { transform: `rotate(${i * 30})` }); C(g, 0, 0, r, "#ffd166"); return (t) => place(g, x, y, 1, t * 14); };
const recibo = (p, { titulo = "Transferencia enviada", valor = "$240.000", pie = "Comprobante" } = {}) => { const g = el(p, "g"); R(g, -205, -250, 410, 500, "#fff", 30, { stroke: "#e9e5dc", "stroke-width": 3 }); C(g, 0, -170, 44, "#e6f8f0"); P(g, "M-20,-170 l14,16 l28,-32", "none", { stroke: GREEN, "stroke-width": 11, "stroke-linecap": "round", "stroke-linejoin": "round" }); const m = { "text-anchor": "middle" }; T(g, 0, -82, 34, INK, titulo, m); const v = T(g, 0, 2, 76, INK, valor, { ...m, "letter-spacing": "-.04em" }); [[55, 300], [100, 240], [145, 280]].forEach(([y, w]) => R(g, -w / 2, y, w, 18, "#e3e5ec", 9)); T(g, 0, 216, 30, "#76747f", pie, m); return { g, v }; };
const w = (i, k) => W[i][k]; // segundo en que se dice la palabra k de la frase i
const D = [];                // D[i] = (t) => dibuja la escena de la frase i

// Cabaña de montaña (alojamientos): x,y = centro del piso.
const cabana = (s, x, y, k = 1) => { const g = el(s, "g", { transform: `translate(${x} ${y}) scale(${k})` }); R(g, -250, -330, 500, 330, "#b9794a"); for (let i = 1; i < 6; i++) R(g, -250, -330 + i * 55, 500, 5, "#9d6238"); R(g, 110, -590, 64, 150, "#8b8ca3"); P(g, "M-310,-320 L0,-590 L310,-320Z", INK); P(g, "M-250,-330 L0,-545 L250,-330Z", "#a86b3f"); C(g, 0, -412, 44, "#ffd166", { stroke: "#fff", "stroke-width": 10 }); R(g, -60, -220, 120, 220, PINK, 8); C(g, 36, -106, 8, "#ffd166"); [-205, 95].forEach((X) => { R(g, X, -230, 110, 110, "#ffe9a8", 8, { stroke: "#fff", "stroke-width": 9 }); R(g, X + 51, -230, 8, 110, "#fff"); }); const hs = [0, 1, 2].map(() => C(g, 0, 0, 20, "#fff")); return (t) => hs.forEach((q, i) => { const u = (t * .45 + i / 3) % 1; at(q, { cx: 142 + Math.sin(u * 6 + i) * 14, cy: -600 - u * 150, r: 16 + u * 26, opacity: .85 * (1 - u) }); }); };

// Celular con el logo y el nombre de la marca: muestra el producto y, al pagar, la confirmación. boton = [antes, durante] y hecho = [línea 1, línea 2, etiqueta] cambian los textos ("Agendar", "Cita"…). dibujo(g) pinta la foto (312x200, centro en 0,-170).
const lanchaMini = (a) => { P(a, "M-156,-130 Q-60,-175 20,-140 T156,-150 V-94 Q156,-70 132,-70 H-132 Q-156,-70 -156,-94Z", SEA); C(a, 96, -218, 26, "#ffd166"); P(a, "M-50,-140 h90 l-18,26 h-56Z", "#fff"); P(a, "M-4,-146 v-62 l36,58Z", PINK); };
const telefono = (s, { titulo, sub, precio, dibujo = lanchaMini, boton = TX.boton, hecho = TX.hecho }) => { const f = el(s, "g"); R(f, -205, -400, 410, 800, INK, 58); R(f, -186, -381, 372, 762, "#fff", 42); const tm = Math.min(48, 380 / MARCA.name.length), an = tm * .56 * MARCA.name.length, x0 = -(an + (MARCA.logo ? 60 : 0)) / 2; if (MARCA.logo) el(f, "image", { href: MARCA.logo, x: x0, y: -352, width: 52, height: 52 }); T(f, x0 + (MARCA.logo ? 60 : 0), -310, tm, INK, MARCA.name, { "letter-spacing": "-.05em" });
  const a = el(f, "g"); R(a, -156, -270, 312, 200, "#9fdcef", 24); dibujo(a); T(a, -152, -14, 40, INK, titulo); T(a, -152, 36, 32, "#76747f", sub); T(a, -152, 120, 58, INK, precio); const bt = el(a, "g"); R(bt, -156, -52, 312, 104, PINK, 30); const btt = T(bt, 0, 15, 44, "#fff", boton[0], { "text-anchor": "middle" });
  const k = el(f, "g"), ck = el(k, "g"), mm = { "text-anchor": "middle" }; C(ck, 0, 0, 92, GREEN); const pk = P(ck, "M-40,2 l28,30 l54,-60", "none", { stroke: "#fff", "stroke-width": 20, "stroke-linecap": "round", "stroke-linejoin": "round", "stroke-dasharray": 125 }); T(k, 0, 80, 52, INK, hecho[0], mm); T(k, 0, 138, 52, INK, hecho[1], mm); R(k, -150, 190, 300, 84, "#e6f8f0", 26); T(k, 0, 244, 36, "#0c8a57", hecho[2], mm);
  return (t, { x, y, s: sc = 1, paga: p, confirma: c }) => { place(f, x, y, sc); const sw = K(t, [[c - .12, 0], [c + .12, 1]]); a.setAttribute("opacity", cl(1 - sw * 2)); k.setAttribute("opacity", cl(sw * 2 - 1)); place(bt, 0, 230, 1 - .08 * K(t, [[p, 0], [p + .1, 1], [p + .3, 0]])); btt.textContent = t < p + .25 ? boton[0] : boton[1] + ".".repeat(1 + Math.floor(t * 6) % 3); place(ck, 0, -110, popv(t, c, .45)); pk.setAttribute("stroke-dashoffset", K(t, [[c + .15, 125], [c + .5, 0]])); }; };

// Celular con una pantalla REAL (reel-demo): img de 372 px de ancho útil; alto = alto real de la imagen a ese ancho; baja = px que se desliza hacia arriba.
let nPant = 0;
const pantalla = (s, src, alto) => { const f = el(s, "g"), id = "pant" + nPant++; R(f, -205, -420, 410, 840, INK, 58); const cp = el(el(f, "defs"), "clipPath", { id }); R(cp, -186, -401, 372, 802, "#fff", 42); const q = el(f, "g", { "clip-path": `url(#${id})` }); R(q, -186, -401, 372, 802, "#fff"); const im = el(q, "image", { href: src, x: -186, y: -401, width: 372, height: alto, preserveAspectRatio: "xMidYMin slice" }); return (t, { x, y, s: sc = 1, baja = 0 }) => { place(f, x, y, sc); im.setAttribute("y", -401 - baja); }; };

const globo = (s, txt, wd, fill = GREEN, col = "#fff") => { const g = el(s, "g"); R(g, 0, 0, wd, 112, fill, 40); T(g, wd / 2, 72, 46, col, txt, { "text-anchor": "middle" }); return g; };

/* Cierres: la última frase. html = texto grande, con la PALABRA en <b>. quien = personaje del elenco que señala la caja. */
const E = "power3.out", B = "back.out(1.7)";
const pop = (sel, t, from = .6) => tl.fromTo(sel, { opacity: 0, scale: from }, { opacity: 1, scale: 1, duration: .45, ease: B }, t);
const cierreBase = (tipo, palabra, htmlTxt, quien) => { const n = S.length - 1, z = S[n], fin = LFIN, s = svg(n); R(s, 0, 0, 1080, 1920, INK); C(s, 850, 1760, 380, "#1f2142"); const m = persona(s, { ...quien, sombra: 0, seed: 2 }), pb = z + 2.3;
  D[n] = (t) => { const e = K(t, [[z - .1, 0], [z + .6, 1]]), pt = Math.sin(t * 6) * 6; m.draw(t, { x: 835, y: 2500 - e * 720, s: 1.5, tilt: K(t, [[z, -6], [pb, -4], [pb + .4, 5]]), look: K(t, [[z + .4, [0, -.1]], [z + .8, [-.5, -1]], [pb, [-.5, -1]], [pb + .4, [0, 0]]]), smile: 1, open: t < fin ? .2 + Math.abs(Math.sin(t * 9)) * .45 : .45, brow: .8, hl: K(t, [[z + .4, [-90, -20]], [z + .85, [-128, -352]], [pb + .8, [-128, -352]], [pb + 1.2, [-70, -40]]]).map((q, i) => q + (i && t < pb + .8 ? pt : 0)), bl: K(t, [[z + .5, 1], [z + .55, -1], [pb + .9, -1], [pb + .95, 1]]) < 0 ? -1 : 1, hr: K(t, [[pb + .8, [80, -20]], [pb + 1.2, [128, -350]]]).map((q, i) => q + (!i && t > pb + 1.1 ? Math.sin(t * 11) * 26 * cl((DUR - .4 - t) * 2) : 0)), br: t > pb + .95 ? 1 : -1 }); };
  const d = document.createElement("div"); d.id = "cierre"; const letras = [...palabra].map((c) => `<span class="tl">${c}</span>`).join("");
  d.innerHTML = `<div id="cta">${htmlTxt}</div>` + (tipo === "story" ? `<div id="cbox" class="caja-story"><span id="phm">${TX.enviar}</span><span id="typed">${letras}</span><svg width="70" height="70" viewBox="0 0 24 24"><path id="sendp" d="M3 11.5 21 3l-6.5 18-3-7.5z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg></div><div id="sent">${TX.enviado}</div>` : `<div id="cbox" class="caja-reel"><i></i><span id="typed">${letras}</span><span id="pub">${TX.publicar}</span></div>`) + `<div id="fin" style="font-size:${Math.min(104, 1300 / MARCA.name.length)}px">${MARCA.logo ? `<img src="${MARCA.logo}" alt="">` : ""}<span>${MARCA.name}</span></div>` + (MARCA.url ? `<div id="fin2">${TX.empieza}<br><b>${MARCA.url}</b></div>` : `<div id="fin2"></div>`);
  document.getElementById("root").appendChild(d);
  tl.fromTo("#cierre", { opacity: 0 }, { opacity: 1, duration: .3, ease: E }, z - .05); tl.fromTo("#cta", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .5, ease: E }, z); pop("#cbox", z + .6, .85);
  const paso = Math.min(.2, .9 / palabra.length); d.querySelectorAll(".tl").forEach((q, k) => tl.fromTo(q, { opacity: 0 }, { opacity: 1, duration: .04 }, z + 1.15 + k * paso));
  if (tipo === "story") { tl.to("#phm", { opacity: 0, duration: .1 }, z + 1.05); tl.to("#sendp", { fill: PINK, stroke: PINK, duration: .2 }, z + 2.2); tl.fromTo("#sent", { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: .3, ease: E }, z + 2.35); }
  else tl.fromTo("#pub", { scale: 1 }, { scale: .85, duration: .12, yoyo: true, repeat: 1, immediateRender: false }, z + 2.2);
  pop("#fin", z + 2.7, .8); tl.fromTo("#fin2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .5, ease: E }, z + 3.1); };
const cierreReel = (palabra, htmlTxt, quien = M) => cierreBase("reel", palabra, htmlTxt, quien);
const cierreStory = (palabra, htmlTxt, quien = M) => cierreBase("story", palabra, htmlTxt, quien);

/* Última línea de escenas.js. claro: frases con fondo claro (subtítulo en tinta). foco: punto desde donde se abre el círculo de cada escena. */
const montar = ({ claro = [], foco = {} } = {}) => { const N = S.length; for (let i = 0; i < N; i++) if (!D[i]) throw new Error("falta la escena D[" + i + "]"); document.querySelectorAll("#caps .cap").forEach((q) => { if (claro.includes(+q.id.slice(1).split("_")[0])) q.style.color = INK; });
  const dibuja = (t) => { let act = 0; for (let i = 0; i < N; i++) { const a = i ? S[i] - .34 : -1, b = i < N - 1 ? S[i + 1] + .12 : 1e9, d = document.getElementById("s" + i), on = t >= a && t < b; d.style.visibility = on ? "visible" : "hidden"; if (!on) continue; if (t > S[i] - .12) act = i; const q = i ? ez((t - a) / .4) : 1, f = foco[i] || [540, 1200]; d.style.clipPath = q < 1 ? `circle(${(q * 1750).toFixed(1)}px at ${f[0]}px ${f[1]}px)` : "none"; D[i](t); } const c = claro.includes(act); document.querySelector("#hdr b").style.color = c ? INK : "#fff"; document.getElementById("hdr").style.color = c ? "#5f6078" : "#a5a6ba"; };
  const reloj = { _t: 0, get t() { return this._t; }, set t(v) { this._t = v; dibuja(v); } }; tl.fromTo(reloj, { t: 0 }, { t: DUR, duration: DUR, ease: "none" }, 0); dibuja(0); };
