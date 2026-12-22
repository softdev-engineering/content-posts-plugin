#!/usr/bin/env python3
"""Portada 1080x1920 del estilo realista: un cuadro 3D a pantalla completa con el gancho arriba.
portada.json: {"titulo": "¿…?", "clave": "palabra en rosado", "cuadro": n}. Deja portada-<slug>.jpg. Uso: portada.py <carpeta>"""
import base64, html, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from chrome import captura

D = pathlib.Path(sys.argv[1]).resolve()
M = json.loads((D / "meta.json").read_text()); P = json.loads((D / "portada.json").read_text())
BR = json.loads((D / "brand.json").read_text()); ROSA = (BR.get("colors") or {}).get("pink", "#ff2369"); SERIE = M.get("serie") or BR.get("serie") or ""
b64 = lambda f: base64.b64encode(pathlib.Path(f).read_bytes()).decode()
t = html.escape(P["titulo"]).replace(html.escape(P["clave"]), f'<span style="color:{ROSA}">{html.escape(P["clave"])}</span>', 1)
tam = P.get("tam", 118 if len(P["titulo"]) <= 32 else 100)
doc = (f"""<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:J;src:url(data:font/ttf;base64,{b64(D / 'assets/jakarta.ttf')});font-weight:200 800}}
*{{margin:0;font-family:J}}body{{width:1080px;height:1920px;overflow:hidden;color:#fff;background:url(data:image/png;base64,{b64(D / f"cuadros/f{P['cuadro']:04d}.png")}) center/cover}}
.v{{position:absolute;inset:0 0 auto;height:860px;background:linear-gradient(rgba(8,8,16,.82),rgba(8,8,16,.7) 60%,rgba(8,8,16,0))}}
.h{{position:absolute;left:80px;top:270px;font-size:34px;font-weight:600;color:rgba(255,255,255,.75)}}.t{{position:absolute;left:80px;right:80px;top:335px;font-size:{tam}px;font-weight:800;line-height:1.02;letter-spacing:-.035em}}</style>
<div class="v"></div><div class="h"><b style="color:#fff;font-weight:800">{html.escape(BR.get('brand_name') or '')}</b>{' · ' + html.escape(SERIE) if SERIE else ''}</div><div class="t">{t}</div>""")
png = D / "portada.png"
captura(doc, png, 1080, 1920)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", "2", str(D / f"portada-{M['slug']}.jpg")], check=True)
print(D / f"portada-{M['slug']}.jpg")
