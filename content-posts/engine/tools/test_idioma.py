#!/usr/bin/env python3
"""Las revisiones de caption y guion en español (también sin `language`) y en inglés.
Uso: python3 engine/tools/test_idioma.py"""
import json, os, pathlib, subprocess, sys, tempfile

T = pathlib.Path(__file__).resolve().parent


def run(tool, lang, text):
    with tempfile.TemporaryDirectory() as home:
        cfg = {"brand_name": "Marca", **({"language": lang} if lang else {})}
        pathlib.Path(home, "config.json").write_text(json.dumps(cfg))
        r = subprocess.run([sys.executable, "-B", T / tool, "-", "--json"], input=text, capture_output=True,
                           text=True, env={**os.environ, "CONTENT_HOME": home})
        assert r.stdout, r.stderr
        return json.loads(r.stdout)


def status(a, check):
    return next((c["status"] for c in a["checks"] if c["check"] == check), None)


for lang in (None, "es"):
    assert run("caption-lint.py", lang, "Tres errores.\nComenta IA y te muestro.")["asks"] == ["comentar"]
    assert status(run("caption-lint.py", lang, "Hola a todos"), "PRIMERA LÍNEA") == "CORREGIR"
    assert status(run("caption-lint.py", lang, "Haz tu prueba gratis"), "VENTA") == "CORREGIR"
    assert run("reel-beats.py", lang, "Perdiste veinte reservas")["beats"][0]["concrete"] == 1

for ask, name in {"Save this for later.": "guardar", "Save these tips.": "guardar", "Share with a friend.": "enviar",
                  "Send it to a friend.": "enviar", "Comment WORD below.": "comentar",
                  "Follow us for more.": "seguir", "DM us today.": "dm", "Link in bio.": "link en bio",
                  "Reply WORD and we'll show you.": "responder"}.items():
    assert run("caption-lint.py", "en", ask)["asks"] == [name], ask
for lang in ("en", "en-US"):
    assert status(run("caption-lint.py", lang, "Hi everyone"), "PRIMERA LÍNEA") == "CORREGIR"
assert status(run("caption-lint.py", "en", "Start your free trial"), "VENTA") == "CORREGIR"
assert run("caption-lint.py", "en", "Three presets we love.")["asks"] == []
beats = run("reel-beats.py", "en", "You can't hear twenty presets\nReply and hear the presets")
assert beats["beats"][0]["words"] == 5 and beats["beats"][0]["concrete"] == 1
assert any("hear, presets" in t for t in beats["tips"])
print("ok")
