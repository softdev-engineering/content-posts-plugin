#!/usr/bin/env python3
"""Baja modelos, texturas y fondos de Poly Haven (licencia CC0, uso comercial libre) con md5 verificado, a
$REALISTA_ASSETS o $CONTENT_HOME/3d-assets/ (fuera del plugin: no se borran al actualizarlo y no van a git).
  bajar.py buscar <palabra en inglés>      nombres que la contienen (también en etiquetas y categorías)
  bajar.py <nombre> [nombre ...]           baja cada uno en 2k (un .blend con sus texturas, o el .hdr en hdri/)
  bajar.py todo                            baja el set base (recursos.txt) y lo que ya hayas usado
Es la única fuente permitida: no traer modelos de otros sitios."""
import hashlib, json, os, sys, urllib.request

B = os.path.dirname(os.path.abspath(__file__)); A = os.environ.get("REALISTA_ASSETS") or os.path.join(os.path.abspath(os.environ.get("CONTENT_HOME") or ".content"), "3d-assets"); API = "https://api.polyhaven.com"; LISTA = os.path.join(B, "recursos.txt"); MIOS = os.path.join(A, "recursos.txt")

def pide(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "content-tools"}), timeout=60)
def baja(f, dst):
    if not f["url"].startswith("https://dl.polyhaven.org/"): raise SystemExit(f"origen inesperado: {f['url']}")
    if os.path.exists(dst) and hashlib.md5(open(dst, "rb").read()).hexdigest() == f["md5"]: return
    d = pide(f["url"]).read()
    if hashlib.md5(d).hexdigest() != f["md5"]: raise SystemExit(f"md5 no coincide: {dst}")
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst + ".tmp", "wb").write(d); os.replace(dst + ".tmp", dst)
def lista(): return [n for p in (LISTA, MIOS) if os.path.exists(p) for n in open(p).read().split()]
def uno(n):
    f = json.load(pide(f"{API}/files/{n}"))
    if "hdri" in f: baja(f["hdri"]["2k"]["hdr"], os.path.join(A, "hdri", n + ".hdr"))
    else:
        b = (f["blend"].get("2k") or f["blend"]["1k"])["blend"]; baja(b, os.path.join(A, n, n + ".blend"))
        for p, t in b.get("include", {}).items():
            dst = os.path.normpath(os.path.join(A, n, p))
            if not dst.startswith(os.path.join(A, n) + os.sep): raise SystemExit(f"ruta inesperada: {p}")
            baja(t, dst)
    if n not in lista(): open(MIOS, "a").write(n + "\n")
    print("listo", n)

a = sys.argv[1:]
if not a: raise SystemExit(__doc__)
if a[0] != "buscar":
    if not os.environ.get("REALISTA_ASSETS") and not os.path.isdir(os.path.dirname(A)): raise SystemExit(f"no existe {os.path.dirname(A)}: corre esto en la raíz del proyecto o define CONTENT_HOME")
    os.makedirs(A, exist_ok=True); open(os.path.join(A, ".gitignore"), "w").write("*\n")
if a[0] == "buscar":
    q = a[1].lower(); d = json.load(pide(f"{API}/assets"))
    for n, v in sorted(d.items()):
        if q in n.lower() or any(q in x.lower() for x in v.get("tags", []) + v.get("categories", [])): print(["fondo", "textura", "modelo"][v["type"]], n)
else:
    for n in (lista() if a[0] == "todo" else a): uno(n)
