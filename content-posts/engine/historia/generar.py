#!/usr/bin/env python3
"""Arma index.html (HyperFrames 9:16) de una historia desde meta.json, assets/voz/voice.json, words.json, estilo.css, heroes.html y animacion.js."""
import json, pathlib, html

ROOT = pathlib.Path(__file__).parent
V = json.loads((ROOT / "assets/voz/voice.json").read_text())
W = json.loads((ROOT / "words.json").read_text())
LINES = V["lines"]
DUR = round(V["duration_s"] + 3.0, 2)
META = json.loads((ROOT / "meta.json").read_text())
BRAND = json.loads((ROOT / "brand.json").read_text()) if (ROOT / "brand.json").exists() else {}
NAME = html.escape(BRAND.get("brand_name") or "")
SERIE = META.get("serie") or BRAND.get("serie") or ""
VARS = "".join(f"--{k}:{v};" for k, v in (BRAND.get("colors") or {}).items())
KEY = META["keys"]
def _display(t):
    for said, shown in (json.loads((ROOT / "brand.json").read_text()).get("spoken_display") or {}).items() if (ROOT / "brand.json").exists() else []:
        t = t.replace(said, shown)
    return t


SHOW = [_display(l["text"]) for l in LINES]


MAX_CHARS, MAX_WORDS = 20, 4


def chunks(words):
    out, cur = [], []
    for k, w in enumerate(words):
        if cur and (len(" ".join(words[j] for j in cur + [k])) > MAX_CHARS or len(cur) >= MAX_WORDS):
            out.append(cur); cur = []
        cur.append(k)
        if w[-1] in ",.:;?!»" and len(cur) >= 2:
            out.append(cur); cur = []
    if cur:
        if out and len(cur) == 1 and len(" ".join(words[j] for j in out[-1] + cur)) <= MAX_CHARS + 6:
            out[-1] += cur
        else:
            out.append(cur)
    return out


CH = [chunks(SHOW[i].split()) for i in range(len(SHOW))]


def caption(i):
    words = SHOW[i].split()
    divs = []
    for j, ks in enumerate(CH[i]):
        spans = [f'<span class="{"w k" if words[k] in KEY[i] else "w"}" id="w{i}_{k}">{html.escape(words[k])}</span>' for k in ks]
        divs.append(f'<div class="cap" id="c{i}_{j}">{" ".join(spans)}</div>')
    return "".join(divs)


CSS = (ROOT / "estilo.css").read_text()
PERSONAS = (ROOT / "escenas.js").exists()
HERO = (ROOT / "heroes.html").read_text() if (ROOT / "heroes.html").exists() else ""
ANIM = (ROOT / "animacion.js").read_text()

word_js = []
seq = [(i, j, W[i][ks[0]]) for i in range(len(SHOW) - 1) for j, ks in enumerate(CH[i])]
for n, (i, j, t0) in enumerate(seq):
    word_js.append(f"tl.fromTo('#c{i}_{j}', {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: .18, ease: 'power2.out', immediateRender: false}}, {max(0, t0 - .1):.3f});")
    for k in CH[i][j]:
        word_js.append(f"tl.fromTo('#w{i}_{k}', {{opacity: .4}}, {{opacity: 1, duration: .1, immediateRender: false}}, {W[i][k]:.3f});")
    end = seq[n + 1][2] - .12 if n + 1 < len(seq) else LINES[-1]["start"] - .1
    word_js.append(f"tl.to('#c{i}_{j}', {{opacity: 0, duration: .1}}, {end:.3f});")

S = [round(l["start"], 3) for l in LINES]
COL = BRAND.get("colors") or {}
LOGO = next((f"assets/logos/brand.{e}" for e in ("svg", "png", "jpg", "webp") if (ROOT / f"assets/logos/brand.{e}").exists()), None)
MARCA = {"name": BRAND.get("brand_name") or "", "url": BRAND.get("brand_url") or "", "handle": BRAND.get("instagram_handle") or "", "logo": LOGO,
         "pink": COL.get("pink", "#ff2369"), "ink": COL.get("ink", "#0f1020"), "en": (BRAND.get("language") or "es").lower().startswith("en")}
PERSONAS_JS = f" const W = {json.dumps(W)}, LFIN = {LINES[-1]['end']}, MARCA = {json.dumps(MARCA, ensure_ascii=False)};" if PERSONAS else ""
CNT = f'{META["n"]} / {META.get("total", 10)}' if META.get("n") else ""
doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>historia {META["slug"]}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}:root{{{VARS}}}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{DUR}">
  <div id="hdr"><span><b>{NAME}</b>{" · " + SERIE if SERIE else ""}</span><span id="cnt">{CNT}</span></div>
  <div id="caps">{''.join(caption(i) for i in range(len(SHOW) - 1))}</div>
  {HERO}
  <audio id="voz" src="assets/voz/narracion.mp3" data-start="0" data-duration="{V['duration_s']}" data-track-index="1" data-volume="1"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
const S = {json.dumps(S)}, DUR = {DUR};{PERSONAS_JS}
{chr(10).join(word_js)}
{ANIM}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(doc)
print("index.html", DUR, "s")
