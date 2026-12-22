#!/usr/bin/env python3
"""Story que promociona el post del día (carrusel, reel o reel-demo).

Uso: CONTENT_HOME=.content promo-story.py <dir del post> <dir de la story> [--palabra PALABRA] [--enlace]

Reel o reel-demo: los primeros 8 s del reel con "Nuevo reel" arriba y una tarjeta final de 2,5 s
("Míralo completo en nuestro perfil"); conserva la voz y la música del reel, y deja el gemelo sin música.
Carrusel: las 3 primeras láminas sobre fondo tinta con "Nuevo carrusel" y la misma tarjeta final, con la
música de MUSICA=<mp3> (sin ella, sale sin audio).
Con --palabra, la tarjeta final cierra con "o respóndeme PALABRA".
Con --enlace, deja libre la franja de y=1400 a y=1600 en todo el video para el sticker "Enlace" del post, que se
pone a mano desde el iPhone, y la tarjeta final dice "Míralo completo aquí".
Salida: <story>/pantalla-1.mp4 (+ pantalla-1-sin-musica.mp4 si viene de un reel) y story.md.
"""
import base64
import glob
import html
import mimetypes
import os
import subprocess
import sys
import tempfile

from chrome import captura
from home import CONFIG, HOME

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
CLIP_S, END_S = 8.0, 2.5
SLIDE_S = [3.5, 2.5, 2.5]
COL = CONFIG.get("colors") or {}
PINK, INK = COL.get("pink", "#ff2369"), COL.get("ink", "#0f1020")
NAME, HANDLE = html.escape(CONFIG.get("brand_name") or ""), html.escape(CONFIG.get("instagram_handle") or "")
EN = (CONFIG.get("language") or "es").lower().startswith("en")
TX = {"nuevo": "New", "carrusel": "carousel", "reel": "reel", "aqui": "Watch it here", "perfil": "See it all on our profile", "resp": "or reply"} if EN else \
     {"nuevo": "Nuevo", "carrusel": "carrusel", "reel": "reel", "aqui": "Míralo completo aquí", "perfil": "Míralo completo en nuestro perfil", "resp": "o respóndeme"}


def data(path):
    return f"data:{mimetypes.guess_type(path)[0] or 'font/ttf'};base64," + base64.b64encode(open(path, "rb").read()).decode()


FONT = next(p for p in (str(HOME / "brand/font.ttf"), f"{ENGINE}/historia/assets/jakarta.ttf") if os.path.exists(p))
LOGO = next((str(p) for e in ("svg", "png", "jpg", "webp") if (p := HOME / f"brand/logo.{e}").exists()), None)
CSS = f"""
@font-face {{ font-family: J; src: url('{data(FONT)}'); font-weight: 200 800; }}
html, body {{ margin: 0; width: {W}px; height: {H}px; font-family: J; overflow: hidden; }}
"""


def render(body, out):
    captura(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}", out, W, H)


def pill(text, top=250):
    return f"""<body style="background:transparent">
<div style="position:absolute;top:{top}px;left:0;right:0;text-align:center">
<span style="display:inline-block;background:{PINK};color:#fff;font-weight:800;font-size:58px;
padding:22px 48px;border-radius:60px;box-shadow:0 10px 40px #0006">{text}</span></div></body>"""


def end_card(kind, palabra, enlace=False):
    donde, top, logo = (TX["aqui"], 560, 1160) if enlace else (TX["perfil"], 640, 1330)
    extra = f'<div style="margin-top:56px;font-size:52px;font-weight:700;color:#fff">{TX["resp"]} <span style="color:{PINK}">{html.escape(palabra)}</span></div>' if palabra else ""
    img = f'<img src="{data(LOGO)}" style="height:96px;max-width:400px;object-fit:contain"><br>' if LOGO else ""
    return f"""<body style="background:{INK}">
<div style="position:absolute;top:{top}px;left:90px;right:90px;text-align:center;color:#fff">
<div style="font-size:50px;font-weight:700;color:{PINK}">{TX["nuevo"]} {TX[kind]}</div>
<div style="margin-top:28px;font-size:96px;font-weight:800;line-height:1.05">{donde}</div>
{extra}</div>
<div style="position:absolute;top:{logo}px;left:60px;right:60px;text-align:center;color:#fff">{img}<div style="font-size:{min(84, 1300 // max(1, len(NAME)))}px;font-weight:800;letter-spacing:-2px">{NAME}</div><div style="font-size:40px;font-weight:600;color:{PINK}">{HANDLE}</div></div></body>"""


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def from_reel(post, story, tmp, palabra, enlace):
    # con enlace, el sticker ocupa el lugar de la etiqueta
    render('<body style="background:transparent"></body>' if enlace else pill(f"{TX['nuevo']} {TX['reel']}", top=1440), f"{tmp}/pill.png")
    render(end_card("reel", palabra, enlace), f"{tmp}/end.png")
    total = CLIP_S + END_S
    vf = (f"[0:v]trim=0:{CLIP_S},setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS}[c];[c][1:v]overlay=0:0[a];"
          f"[2:v]loop=-1:1,trim=0:{END_S},setpts=PTS-STARTPTS,scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:d=0.3[e];"
          f"[a][e]concat=n=2:v=1:a=0,format=yuv420p[v];"
          f"[0:a]atrim=0:{total},asetpts=PTS-STARTPTS,afade=t=out:st={total - 1.2}:d=1.2[au]")
    for src, dst in (("reel.mp4", "pantalla-1.mp4"), ("reel-sin-musica.mp4", "pantalla-1-sin-musica.mp4")):
        path = os.path.join(post, src)
        if not os.path.exists(path):
            continue
        ff("-i", path, "-i", f"{tmp}/pill.png", "-i", f"{tmp}/end.png", "-filter_complex", vf,
           "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", os.path.join(story, dst))


def from_carousel(post, story, tmp, palabra, enlace):
    slides = sorted(glob.glob(os.path.join(post, "slide-*.png")))[:3]
    if not slides:
        raise SystemExit(f"no hay láminas en {post}")
    render(pill(f"{TX['nuevo']} {TX['carrusel']}", top=190 if enlace else 250), f"{tmp}/pill.png")
    render(end_card("carrusel", palabra, enlace), f"{tmp}/end.png")
    inputs, parts = [], []
    sw, y = (800, "350") if enlace else (918, "(oh-ih)/2+40")
    for i, s in enumerate(slides):
        inputs += ["-loop", "1", "-t", str(SLIDE_S[i]), "-i", s]
        parts.append(f"[{i}:v]scale={sw}:-1,pad={W}:{H}:(ow-iw)/2:{y}:color=0x{INK.lstrip("#")},fps={FPS},format=yuv420p,"
                     f"fade=t=in:d=0.25[s{i}]")
    n = len(slides)
    inputs += ["-loop", "1", "-t", str(END_S), "-i", f"{tmp}/end.png", "-i", f"{tmp}/pill.png"]
    parts.append(f"[{n}:v]scale={W}:{H},fps={FPS},format=yuv420p,fade=t=in:d=0.3[e]")
    seq = "".join(f"[s{i}]" for i in range(n))
    parts.append(f"{seq}concat=n={n}:v=1:a=0[sl];[sl][{n + 1}:v]overlay=0:0[slp];[slp][e]concat=n=2:v=1:a=0,format=yuv420p[v]")
    ff(*inputs, "-filter_complex", ";".join(parts), "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
       "-movflags", "+faststart", os.path.join(story, "pantalla-1.mp4"))
    if os.environ.get("MUSICA"):
        out = os.path.join(story, "pantalla-1.mp4")
        os.replace(out, os.path.join(story, "pantalla-1-sin-musica.mp4"))
        subprocess.run(["bash", f"{ENGINE}/tools/music.sh", "mix", os.path.join(story, "pantalla-1-sin-musica.mp4"), os.environ["MUSICA"], out, "0"], check=True)


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    post, story = argv[0], argv[1]
    palabra = argv[argv.index("--palabra") + 1].upper() if "--palabra" in argv else None
    enlace = "--enlace" in argv
    os.makedirs(story, exist_ok=True)
    is_reel = os.path.exists(os.path.join(post, "reel.mp4"))
    with tempfile.TemporaryDirectory() as tmp:
        (from_reel if is_reel else from_carousel)(post, story, tmp, palabra, enlace)
    kind = "reel" if is_reel else "carrusel"
    with open(os.path.join(story, "story.md"), "w") as f:
        f.write(f"# Story que promociona el {kind} del día\n\n- Post: `{os.path.relpath(post, HOME)}`\n"
                f"- Pantalla 1: adelanto del {kind} + \"{TX['aqui'] if enlace else TX['perfil']}\""
                + (f" + \"{TX['resp']} {palabra}\"" if palabra else "") + "\n"
                f"- Audio: {'el del reel (voz y música)' if is_reel else 'la música del carrusel (MUSICA=<mp3>)'}\n"
                + ("- Sticker \"Enlace\" a mano desde el iPhone: URL del post publicado, centrado en x=540, y=1500\n" if enlace else ""))
    print(os.path.join(story, "pantalla-1.mp4"))


if __name__ == "__main__":
    main(sys.argv[1:])
