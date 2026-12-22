#!/usr/bin/env python3
"""
caption-lint.py - revisa un caption de Instagram y muestra lo que el feed deja
ver antes del "... más".

Port al español de caption.py (Jake Schincariol, instagram-agent-skill, MIT),
con las reglas de la máquina de contenido de la marca ($CONTENT_HOME/brand.md y
strategy.md) en vez de las genéricas:

  CORREGIR (salida 2)
    - más de 2.200 caracteres, o más de 5 hashtags (tope de Instagram);
    - abre con hashtag, mención, emoji, saludo o línea vacía;
    - guion largo (— o –): se ve "muy IA";
    - "Tripii" o "TRIPII": la marca va en minúscula;
    - caracteres invisibles (zero-width, BOM);
    - el nicho no aparece en el caption (--nicho);
    - pide la prueba gratis sin ser la pieza de venta (falta --venta).
  REVISAR (salida 1)
    - la primera línea no cabe en la ventana visible (~125 caracteres);
    - nada concreto (cifra, nombre, sigla) en la ventana visible;
    - el nicho no está en la ventana visible;
    - "agencia(s)" sin "de viajes" cerca;
    - menos de 3 hashtags, hashtags genéricos o dentro de la ventana visible;
    - un link en el cuerpo (en el caption no se puede tocar);
    - cero o más de un CTA;
    - demasiados emoji.

El corte de 125 caracteres es aproximado: depende del teléfono. Úsalo como
margen, no como meta exacta (--corte para probar otro).

Uso
  python3 tools/caption-lint.py out/<fecha>/<pieza>-<slug>/caption.md --nicho alojamientos
  python3 tools/caption-lint.py caption.md --nicho viajes --venta
  pbpaste | python3 tools/caption-lint.py - --json
"""

import argparse
import json
import re
import sys
import textwrap
import unicodedata

LIMIT = 2200
CUT = 125
TAGS_MIN, TAGS_MAX = 3, 5          # brand.md: 3 a 5; Instagram: máximo 5

HASHTAG_RE = re.compile(r"(?:^|\s)(#[\wÁÉÍÓÚÑáéíóúñ]+)")
MENTION_RE = re.compile(r"(?:^|\s)(@[\w.]+)")
LINK_RE = re.compile(r"https?://\S+|\bwww\.\S+|\b[a-z0-9-]+\.(?:com|co|io|net|org|app)/\S*", re.I)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF☀-➿←-⇿]")
INVISIBLE_RE = re.compile(r"[​-‍⁠﻿]")
DASH_RE = re.compile(r"[—–]")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from home import CONFIG, LANG
BRAND = CONFIG.get("brand_name", "")
class _Brand:
    def findall(self, text):
        return [m for m in re.findall(r"\b" + re.escape(BRAND) + r"\b", text, re.I) if m != BRAND] if BRAND else []


BRAND_RE = _Brand()
GREETING_RE = re.compile(r"(?i)^\s*(?:hola|holi|hey|buen[oa]s (?:días|dias|tardes|noches)|qué tal|que tal)\b")
CONCRETE_RE = re.compile(
    r"\$\s?\d|\d|\b[A-ZÁÉÍÓÚÑ]{2,}\b|(?<=[a-záéíóúñ,;:] )[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]{2,}")
LONE_AGENCY_RE = re.compile(CONFIG.get("vague_audience_regex", r"(?!x)x"), re.I)

NICHES = {k: re.compile(v, re.I) for k, v in CONFIG.get("niches", {}).items()}

ASKS = [
    (re.compile(r"(?i)\b(?:guárda(?:lo|la|te)?|guarda (?:este|esta|el|la))\b"), "guardar"),
    (re.compile(r"(?i)\b(?:mánda(?:selo|sela|lo|la)|envía(?:selo|sela)|compárte(?:lo|la)|pása(?:selo|sela))\b"), "enviar"),
    (re.compile(r"(?i)\bcomenta\b|\bdéjanos (?:en|un) comentario\b|\bescribe (?:la palabra|\")"), "comentar"),
    (re.compile(r"(?i)\bsíguenos\b|\bsigue a @"), "seguir"),
    (re.compile(r"(?i)\bescríbe(?:nos|me)\b|\bmánda(?:nos|me) (?:un )?(?:dm|mensaje)\b|\bpor dm\b"), "dm"),
    (re.compile(r"(?i)\blink (?:en|de) (?:la |nuestra )?bio\b|\benlace (?:en|de) (?:la )?bio\b"), "link en bio"),
    (re.compile(r"(?i)\bcuéntanos\b|\bresponde\b|\b¿(?:cuál|qué) (?:prefieres|harías|usas)\b"), "responder"),
]
TRIAL_RE = re.compile(r"(?i)\bprueba (?:gratis|gratuita)\b|\b\d+ días gratis\b|\bpruébalo gratis\b")
if LANG == "en":
    GREETING_RE = re.compile(r"(?i)^\s*(?:hi|hello|hey|welcome|good (?:morning|afternoon|evening)|what['’]s up)\b")
    ASKS = [
        (re.compile(r"(?i)\bsave (?:this|these|it|for later)\b"), "guardar"),
        (re.compile(r"(?i)\b(?:send|share|forward) (?:this|these|it|with|to)\b|\btag (?:a|someone)\b"), "enviar"),
        (re.compile(r"(?i)\bcomment\b"), "comentar"),
        (re.compile(r"(?i)\bfollow (?:us|me|along|@)"), "seguir"),
        (re.compile(r"(?i)\b(?:dm|message) (?:us|me)\b|\bsend (?:us|me) a (?:dm|message)\b"), "dm"),
        (re.compile(r"(?i)\blink in (?:our |my |the )?bio\b"), "link en bio"),
        (re.compile(r"(?i)\breply\b|\btell us\b|\bwhich (?:one )?(?:do|would) you\b"), "responder"),
    ]
    TRIAL_RE = re.compile(r"(?i)\bfree trial\b|\b\d+[- ]days? (?:free|trial)\b|\btry it (?:for )?free\b")
FILLER_TAGS = {"#viral", "#fyp", "#parati", "#foryou", "#explore", "#explorepage", "#explorar",
               "#trending", "#tendencia", "#instagood", "#love", "#follow", "#reels",
               "#reelsinstagram", "#viralreels", "#instadaily", "#likeforlike"}


def clean(text):
    """Quita los encabezados markdown ("# Caption (...)") que deja la producción."""
    lines = [l for l in text.splitlines() if not re.match(r"^#{1,6}\s", l)]
    return "\n".join(lines).strip()


def first_char_is_emoji(line):
    return bool(line) and (EMOJI_RE.match(line) or unicodedata.category(line[0]) == "So")


def analyse(raw, cut=CUT, niche=None, sale=False):
    text = clean(raw)
    chars = len(text)
    first = text.split("\n")[0].strip() if text else ""
    window = text[:cut]
    tags = HASHTAG_RE.findall(text)
    links = LINK_RE.findall(text)
    emoji = EMOJI_RE.findall(text)
    asks = [name for pattern, name in ASKS if pattern.search(text)]
    checks = []

    def add(name, status, detail):
        checks.append({"check": name, "status": status, "detail": detail})

    add("LARGO", "CORREGIR" if chars > LIMIT else "OK", f"{chars} / {LIMIT} caracteres")

    if not first:
        add("PRIMERA LÍNEA", "CORREGIR", "el caption está vacío")
    elif first[0] in "#@" or first_char_is_emoji(first):
        add("PRIMERA LÍNEA", "CORREGIR", "abre con hashtag, mención o emoji: es la posición que vale una frase")
    elif GREETING_RE.search(first):
        add("PRIMERA LÍNEA", "CORREGIR", "abre con un saludo; nadie entra al feed a que lo saluden")
    elif len(first) > cut:
        add("PRIMERA LÍNEA", "REVISAR", f"{len(first)} caracteres: se corta en {cut} a mitad de idea. "
            "Bien si el corte deja intriga, mal si corta una subordinada")
    else:
        add("PRIMERA LÍNEA", "OK", f"{len(first)} caracteres, se ve completa")

    n_concrete = len(CONCRETE_RE.findall(window))
    add("HOOK CONCRETO", "OK" if n_concrete else "REVISAR",
        f"{n_concrete} cifra(s), nombre(s) o sigla(s) antes del corte"
        + ("" if n_concrete else ": nada verificable antes del toque"))

    if niche:
        pattern = NICHES[niche]
        if not pattern.search(text):
            add("NICHO", "CORREGIR", f"el caption no nombra el nicho ({niche})")
        elif not pattern.search(window):
            add("NICHO", "REVISAR", f"el nicho ({niche}) está, pero no antes del corte")
        else:
            add("NICHO", "OK", f"nicho ({niche}) nombrado antes del corte")
    lone = LONE_AGENCY_RE.findall(text)
    if lone:
        add("\"AGENCIAS\" A SECAS", "REVISAR",
            f"{len(lone)} vez/veces el público a secas (\"{lone[0]}\"): nombra el nicho")

    dashes = DASH_RE.findall(text)
    add("GUION LARGO", "CORREGIR" if dashes else "OK",
        f"{len(dashes)} guion(es) largo(s): usa coma, dos puntos, paréntesis o punto" if dashes
        else "sin guiones largos")
    brand = BRAND_RE.findall(text)
    if brand:
        add("MARCA", "CORREGIR", f"\"{brand[0]}\": la marca se escribe exactamente \"{BRAND}\"")
    invisible = INVISIBLE_RE.findall(text)
    if invisible:
        add("INVISIBLES", "CORREGIR", f"{len(invisible)} carácter(es) invisible(s) (zero-width/BOM): bórralos")

    filler = [t for t in tags if t.lower() in FILLER_TAGS]
    if len(tags) > TAGS_MAX:
        add("HASHTAGS", "CORREGIR", f"{len(tags)}: Instagram cuenta máximo {TAGS_MAX}")
    elif len(tags) < TAGS_MIN:
        add("HASHTAGS", "REVISAR", f"{len(tags)}: la marca pide de {TAGS_MIN} a {TAGS_MAX}, específicos")
    elif filler:
        add("HASHTAGS", "REVISAR", f"genéricos que no describen nada: {', '.join(filler)}")
    else:
        add("HASHTAGS", "OK", " ".join(tags))
    if any(t in window for t in tags):
        add("POSICIÓN TAGS", "REVISAR", "hay un hashtag antes del corte: gasta espacio visible en una etiqueta")

    if links:
        add("LINKS", "REVISAR", f"{len(links)} link(s): en el caption no se pueden tocar. "
            "Van en el sticker de la story o en la bio")

    if len(asks) == 1:
        add("UN CTA", "OK", f"un llamado: {asks[0]}")
    elif not asks:
        add("UN CTA", "REVISAR", "sin llamado a la acción: decide para qué es esta pieza")
    else:
        add("UN CTA", "REVISAR", f"{len(asks)} llamados ({', '.join(asks)}): dos es lo mismo que ninguno")

    if TRIAL_RE.search(text) and not sale:
        add("VENTA", "CORREGIR", "pide la prueba gratis y no es la pieza de venta de la semana "
            "(si lo es, corre con --venta)")

    density = len(emoji) * 100 / max(chars, 1)
    if density > 4:
        add("EMOJI", "REVISAR", f"{len(emoji)} emoji, {density:.1f} por cada 100 caracteres: parece decoración")

    statuses = {c["status"] for c in checks}
    verdict = "CORREGIR" if "CORREGIR" in statuses else ("REVISAR" if "REVISAR" in statuses else "LISTO")
    return {"characters": chars, "visible": window, "truncated": chars > cut, "cut": cut,
            "hashtags": tags, "asks": asks, "checks": checks, "verdict": verdict}


def render(a, out=sys.stdout, width=52):
    head = f"CAPTION · {a['characters']} caracteres · {len(a['hashtags'])} hashtags · {len(a['asks'])} CTA"
    print("\n" + head, file=out)
    print("=" * max(len(head), 62), file=out)
    print("\n  LO QUE SE VE EN EL FEED", file=out)
    print("  +" + "-" * (width + 2) + "+", file=out)
    rows = []
    for line in a["visible"].split("\n"):
        rows.extend(textwrap.wrap(line, width) or [""])
    for line in rows[:8]:
        print(f"  | {line:<{width}} |", file=out)
    tail = "... más" if a["truncated"] else "(cabe completo)"
    print("  +" + "-" * (width - len(tail)) + f" {tail} " + "+\n", file=out)
    for c in a["checks"]:
        print(f"  {c['status']:<8} {c['check']:<20} {c['detail']}", file=out)
    print("-" * max(len(head), 62), file=out)
    print(f"  VEREDICTO  {a['verdict']}\n", file=out)


def main():
    ap = argparse.ArgumentParser(description="Revisa un caption de Instagram.")
    ap.add_argument("input", nargs="?", default="-", help="caption.md, o - para stdin")
    ap.add_argument("--nicho", choices=sorted(NICHES), help="nicho de la pieza")
    ap.add_argument("--venta", action="store_true", help="es la pieza de venta de la semana")
    ap.add_argument("--corte", type=int, default=CUT, help=f"caracteres antes del '... más' (por defecto {CUT})")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    a = analyse(raw, cut=args.corte, niche=args.nicho, sale=args.venta)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit({"LISTO": 0, "REVISAR": 1}.get(a["verdict"], 2))


if __name__ == "__main__":
    main()
