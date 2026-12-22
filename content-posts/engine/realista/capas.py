#!/usr/bin/env python3
"""Capas sobre el video 3D: velo para leer los subtítulos y cierre según el tipo. Escribe heroes.html, animacion.js y estilo.css
de la carpeta a partir de meta.json y la última frase de guion.json. Uso: capas.py <carpeta>"""
import html, json, pathlib, re, sys

D = pathlib.Path(sys.argv[1]).resolve(); B = pathlib.Path(__file__).parent
M = json.loads((D / "brand.json").read_text()); EN = (M.get("language") or "es").lower().startswith("en")
NOMBRE, URL = html.escape(M.get("brand_name") or ""), html.escape(M.get("brand_url") or "")
LOGO = next((f"assets/logos/brand.{e}" for e in ("svg", "png", "jpg", "webp") if (D / f"assets/logos/brand.{e}").exists()), None)
V = json.loads((D / "assets/voz/voice.json").read_text()); N = len(V["lines"]) - 1
frase = json.loads((D / "guion.json").read_text())["final"]["script"][-1].strip()
m = re.match(r"(Comenta|Respóndeme|Comment|Reply)\s+([A-ZÁÉÍÓÚÑ]{2,})\s+(.*)", frase)
dur = round((V["duration_s"] + 3) * 24) / 24
base = (B / "../historia/estilo.css").read_text()
(D / "estilo.css").write_text(base + """
/* Estilo realista: video de Blender a pantalla completa, velo arriba para leer los subtítulos */
#v3d { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#velo { position:absolute; left:0; top:0; width:1080px; height:640px; background:linear-gradient(rgba(8,8,16,.72), rgba(8,8,16,.6) 55%, rgba(8,8,16,0)); }
#velofin { position:absolute; left:0; top:0; width:1080px; height:1920px; background:rgba(15,16,32,.62); opacity:0; }
.cap { text-shadow:0 3px 18px rgba(0,0,0,.55); }
.w { opacity:.55; }
#hdr { color:rgba(255,255,255,.75); }
""")
R = 'style="color:var(--pink)"'
if m:
    verbo, pal, resto = m.groups(); boton = {"Comenta": "Publicar", "Respóndeme": "Enviar", "Comment": "Post", "Reply": "Send"}[verbo]
    texto = f'{verbo} <span {R}>{pal}</span><br>{resto}'
    caja = f"""<div class="card" id="cbox" style="left:80px;top:420px;width:920px;height:140px;border-radius:70px;display:flex;align-items:center;padding:0 40px 0 30px;gap:24px;box-sizing:border-box">
    <div style="width:84px;height:84px;border-radius:50%;background:var(--pink);flex:none"></div>
    <div style="flex:1;font-weight:800;font-size:56px"><span id="typed"></span><span id="caret" {R}>|</span></div>
    <div style="font-weight:800;font-size:40px;color:#1f8fc4">{boton}</div></div>"""
    js = f"""pop("#cbox", F + .6);
const typed = document.getElementById("typed"), o = {{ n: 0 }};
tl.to(o, {{ n: {len(pal)}, duration: .8, ease: "none", onUpdate: () => {{ typed.textContent = "{pal}".slice(0, Math.round(o.n)); }} }}, F + 1.1);
tl.fromTo("#caret", {{ opacity: 1 }}, {{ opacity: 0, duration: .4, ease: "steps(1)", repeat: 11, yoyo: true }}, F + .6);"""
else:   # "Mándaselo a alguien que …" o un saludo: solo la frase
    texto, caja, js = frase, "", ""
fin2 = json.loads((D / "meta.json").read_text()).get("firma", f"{'Start today at' if EN else 'Empieza hoy en'} <span {R}>{URL}</span>" if URL else "")
logo = f'<img src="{LOGO}" style="width:110px">' if LOGO else ""
(D / "heroes.html").write_text(f"""<video id="v3d" src="assets/3d.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}" data-track-index="0"></video>
<div id="velo"></div><div id="velofin"></div>
<div class="hero" id="h{N}" style="top:300px;height:1100px">
  <div id="cta" style="position:absolute;left:80px;top:0;width:920px;font-weight:800;font-size:96px;line-height:1.08;letter-spacing:-.03em">{texto}</div>
  {caja}
  <div id="fin" style="position:absolute;left:80px;top:680px;display:flex;align-items:center;gap:26px">{logo}<span style="font-weight:800;font-size:{min(110, 1400 // max(1, len(NOMBRE)))}px;letter-spacing:-.05em;white-space:nowrap">{NOMBRE}</span></div>
  <div id="fin2" style="position:absolute;left:80px;top:830px;font-weight:800;font-size:54px">{fin2}</div>
</div>
""")
(D / "animacion.js").write_text(f"""// Generado por realista/capas.py. El video 3D va de fondo; aquí solo van el velo y el cierre.
const E = "power3.out", F = S[{N}];
const pop = (s, t, k = .85) => tl.fromTo(s, {{ opacity: 0, scale: k }}, {{ opacity: 1, scale: 1, duration: .45, ease: "back.out(1.7)" }}, t);
tl.fromTo("#velofin", {{ opacity: 0 }}, {{ opacity: 1, duration: .5, ease: "power2.inOut" }}, F - .35);
tl.set("#h{N}", {{ opacity: 1 }}, F - .1);
tl.fromTo("#cta", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .5, ease: E }}, F);
{js}
pop("#fin", F + 2.5, .8);
tl.fromTo("#fin2", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: .5, ease: E }}, F + 3.0);
tl.to({{}}, {{ duration: .01 }}, DUR - .01);
""")
print("capas:", "cierre " + (m.group(1) + " " + m.group(2) if m else "solo texto"), f"· video de {dur:.2f} s")
