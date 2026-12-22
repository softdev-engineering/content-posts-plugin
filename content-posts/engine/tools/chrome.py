#!/usr/bin/env python3
"""Captura un HTML con Chrome sin ventana, a un tamaño exacto: chrome.py <html> <salida.png> <ancho> <alto> [densidad]
Fondo transparente si el HTML no pone uno. Chrome sale de $CHROME, del sistema o del que baja `npx hyperframes`."""
import base64, glob, os, pathlib, shutil, subprocess, sys, tempfile

SITIOS = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]


def buscar():
    hechos = sorted(glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell")))
    for c in [os.environ.get("CHROME"), *SITIOS, *map(shutil.which, ("google-chrome", "chromium", "chromium-browser")), *hechos[-1:]]:
        if c and os.path.exists(c):
            return c
    sys.exit("No encuentro Chrome: instálalo o define CHROME=<ruta>")


def captura(html, salida, w, h, densidad=1):
    """html = texto. Va en un marco del tamaño pedido dentro de una ventana más grande (Chrome no abre ventanas angostas) y se recorta."""
    datos = base64.b64encode(html.encode()).decode()
    marco = (f'<!doctype html><style>html,body{{margin:0;background:transparent}}iframe{{position:absolute;left:0;top:0;border:0;width:{w}px;height:{h}px}}</style>'
             f'<iframe src="data:text/html;charset=utf-8;base64,{datos}"></iframe>')
    with tempfile.TemporaryDirectory() as t:
        pagina, bruto = pathlib.Path(t, "p.html"), pathlib.Path(t, "p.png")
        pagina.write_text(marco)
        subprocess.run([buscar(), "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/perfil", f"--window-size={max(w, 600)},{h + 200}",
                        f"--force-device-scale-factor={densidad}", "--default-background-color=00000000", "--virtual-time-budget=3000",
                        f"--screenshot={bruto}", pagina.as_uri()], check=True, capture_output=True, timeout=90)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-vf", f"crop={round(w * densidad)}:{round(h * densidad)}:0:0", str(salida)], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    captura(pathlib.Path(sys.argv[1]).read_text(), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else 1)
