#!/usr/bin/env python3
"""Portada 1080x1920 de una historia: encabezado de la serie, gancho en pregunta y el objeto de una escena del reel.
Lee portada.json de la carpeta ({"titulo": "...", "clave": "...", "linea": n}), saca el objeto del mp4 final
a mitad de esa línea y deja portada-<slug>.jpg. Todo queda dentro del recorte 3:4 de la grilla del perfil.
Uso: portada.py <carpeta_historia>"""
import html, json, pathlib, subprocess, sys

D = pathlib.Path(sys.argv[1]).resolve()
B = pathlib.Path(__file__).parent
META = json.loads((D / "meta.json").read_text())
BRAND = json.loads((D / "brand.json").read_text()) if (D / "brand.json").exists() else {}
NAME = html.escape(BRAND.get("brand_name") or "")
SERIE = META.get("serie") or BRAND.get("serie") or ""
VARS = "".join(f"--{k}:{v};" for k, v in (BRAND.get("colors") or {}).items())
P = json.loads((D / "portada.json").read_text())
V = json.loads((D / "assets/voz/voice.json").read_text())
slug = META["slug"]
mp4 = D / f"historia-{slug}.mp4"
l = V["lines"][P["linea"]]
t = l["start"] + (l["end"] - l["start"]) * P.get("en", .8)
out = D / "portada"
ALTO = 1100 if (D / "escenas.js").exists() else 880   # estilo personas: la escena llega hasta abajo, sin corte
(out / "assets").mkdir(parents=True, exist_ok=True)
(out / "assets/jakarta.ttf").write_bytes((B / "assets/jakarta.ttf").read_bytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
                "-vf", f"crop=1080:{ALTO}:0:540", str(out / "assets/heroe.png")], check=True)
titulo = html.escape(P["titulo"]).replace(html.escape(P["clave"]), f'<span class="k">{html.escape(P["clave"]).replace(" ", "&nbsp;")}</span>', 1)
doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>portada {slug}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family:"PJS"; src:url("assets/jakarta.ttf"); font-weight:200 800; }}
:root {{ --pink:#ff2369; --ink:#0f1020; --mute:#8b8ca3; {VARS} }}
html, body {{ margin:0; background:var(--ink); font-family:"PJS", sans-serif; color:#fff; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:var(--ink); }}
#hdr {{ position:absolute; left:80px; right:80px; top:300px; display:flex; justify-content:space-between; font-size:34px; font-weight:600; letter-spacing:.06em; color:var(--mute); }}
#hdr b {{ color:#fff; font-weight:800; letter-spacing:-.02em; }}
#cnt {{ color:var(--pink); font-weight:800; }}
#t {{ position:absolute; z-index:2; left:80px; right:80px; top:400px; font-size:{P.get("tam", 112 if len(P["titulo"]) <= 32 else 96)}px; font-weight:800; line-height:1.02; letter-spacing:-.035em; }}
#t .k {{ color:var(--pink); }}
#h {{ position:absolute; left:0; top:{P.get("top", 820)}px; width:1080px; height:{ALTO}px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="1">
  <div id="hdr"><span><b>{NAME}</b>{" · " + SERIE if SERIE else ""}</span><span id="cnt">{(str(META["n"]) + " / " + str(META.get("total", 10))) if META.get("n") else ""}</span></div>
  <div id="t">{titulo}</div>
  <img id="h" src="assets/heroe.png" alt="" />
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.to({{}}, {{ duration: 1 }}, 0);
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
(out / "index.html").write_text(doc)
subprocess.run(["npx", "hyperframes", "snapshot", "--at", "0.5", "--no-end", "-o", "snap"], cwd=out, capture_output=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "snap/frame-00-at-0.5s.png"), "-q:v", "2",
                str(D / f"portada-{slug}.jpg")], check=True)
print(f"portada-{slug}.jpg  (objeto de la línea {P['linea']} a {t:.1f} s)")
