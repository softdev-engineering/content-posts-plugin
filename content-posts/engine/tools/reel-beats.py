#!/usr/bin/env python3
"""
reel-beats.py - cronometra el guion de un reel ANTES de grabarlo.

Port al español de beats.py (Jake Schincariol, instagram-agent-skill, MIT),
ajustado al formato de la máquina de contenido: una frase por línea (una por
respiración), en tuteo colombiano, con las cifras muchas veces dichas en letras
("más de doscientos").

Estima cuánto dura cada frase dicha en voz alta, las apila en una línea de
tiempo y marca lo que mata un reel en la edición:

  - el hook (frase 1) dura más de 3 s: el pulgar ya decidió;
  - una frase dura más de 4 s: sin cambio en pantalla, ahí se va la gente;
  - 3 frases seguidas sin nada concreto (cifra, nombre, sigla);
  - la duración se sale del rango que pide la investigación (25 a 40 s);
  - la última frase no repite nada del hook (sugerencia, no error: el loop
    regala segundas vistas).

Los tiempos salen del conteo de palabras a una velocidad dada (170 ppm por
defecto, español conversacional). Son una estimación para planear, no una
medida: cuando haya grabaciones propias, calibra --ppm con
tools/whisper-word-times.py y anótalo en LEARNINGS.md. Las pausas de ~2 s que
que se dejan entre frases al grabar no cuentan: se cortan en la edición.

Uso
  python3 tools/reel-beats.py guion.txt
  python3 tools/reel-beats.py --state state/2026-10-14-reel.json --option 1
  pbpaste | python3 tools/reel-beats.py -
  python3 tools/reel-beats.py guion.txt --json

Salida: 0 = LISTO, 1 = REVISAR (hook o frase larga, duración fuera de rango).
"""

import argparse
import json
import re
import sys
import unicodedata

try:
    from home import LANG
except SystemExit:   # sin .content: español
    LANG = "es"

PPM = 170                 # palabras por minuto, español conversacional
HOOK_MAX = 3.0            # segundos
BEAT_MAX = 4.0            # segundos en una sola frase
ABSTRACT_RUN = 3          # frases seguidas sin nada concreto
TARGET_MIN, TARGET_MAX = 25.0, 40.0   # rango de la skill de investigación

LETTER = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
WORD_RE = re.compile(rf"[{LETTER}0-9$%]+(?:[.,][0-9]+)*(?:['’][{LETTER}]+)*")
NUMBERING_RE = re.compile(r"^\s*(?:\d+[.)]|[-*•])\s+")
DIGIT_RE = re.compile(r"\$\s?\d|\d")
ACRONYM_RE = re.compile(r"\b[A-ZÁÉÍÓÚÑ]{2,}\b")
PROPER_RE = re.compile(rf"(?<=[{LETTER},;:] )[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]{{2,}}")
NUMBER_WORDS = set("""
dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince
dieciséis dieciseis diecisiete dieciocho diecinueve veinte veintiún veintiuno
treinta cuarenta cincuenta sesenta setenta ochenta noventa cien ciento
doscientos trescientos cuatrocientos quinientos seiscientos setecientos
ochocientos novecientos mil millón millon millones mitad doble triple
""".split())
STOPWORDS = set("""
el la los las un una unos unas y o pero si de del al a en con por para que
qué es son fue era ser está están esto esta este eso esa ese lo le les se te
tu tú tus mi mis me nos su sus ya no sí muy más mas hay como cómo cuando
también solo sólo ahí aquí así entonces o sea mira bueno todo toda todos
""".split())

if LANG == "en":
    NUMBER_WORDS = set("""
two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty
seventy eighty ninety hundred hundreds thousand thousands million millions half double triple
""".split())
    STOPWORDS = set("""
the a an and or but if of to in on at for with by from that this these those it
its is are was were be been you your yours we our us they their them he she his
her not no yes so as how when what which who just also only very more most
have has had do does did can will would could then than there here all
you're you'll it's we'll don't can't doesn't
""".split())


def words(text):
    return WORD_RE.findall(text)


def fold(word):
    """minúsculas y sin tildes, para comparar el hook con el cierre."""
    nfkd = unicodedata.normalize("NFKD", word.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def concrete_count(text):
    n = len(DIGIT_RE.findall(text)) + len(ACRONYM_RE.findall(text))
    n += len(PROPER_RE.findall(text))
    n += sum(1 for w in words(text) if fold(w) in NUMBER_WORDS)
    return n


def tc(seconds):
    m, s = divmod(seconds, 60)
    return f"{int(m)}:{s:04.1f}"


def read_script(args):
    if args.state:
        state = json.load(open(args.state, encoding="utf-8"))
        options = state.get("options", [])
        pick = next((o for o in options if o.get("n") == args.option), None)
        if pick is None and 0 < args.option <= len(options):
            pick = options[args.option - 1]
        if pick is None or not pick.get("script"):
            sys.exit(f"la opción {args.option} no tiene guion en {args.state}")
        script = pick["script"]
        return "\n".join(script) if isinstance(script, list) else script
    if args.input == "-":
        return sys.stdin.read()
    return open(args.input, encoding="utf-8").read()


def analyse(raw, ppm=PPM, tmin=TARGET_MIN, tmax=TARGET_MAX):
    wps = ppm / 60.0
    lines = [NUMBERING_RE.sub("", l).strip() for l in raw.splitlines()]
    lines = [l for l in lines if l and not l.startswith("#")]
    if not lines:
        return None

    rows, clock = [], 0.0
    for i, text in enumerate(lines):
        n = len(words(text))
        dur = n / wps
        rows.append({"n": i + 1, "start": round(clock, 2), "dur": round(dur, 2),
                     "words": n, "text": text, "concrete": concrete_count(text),
                     "label": "", "flags": []})
        clock += dur
    total = clock
    rows[0]["label"] = "HOOK"
    rows[-1]["label"] = "CTA" if len(rows) > 1 else "HOOK/CTA"

    issues, tips = [], []
    hook = rows[0]
    if hook["dur"] > HOOK_MAX:
        hook["flags"].append(f"el hook dura {hook['dur']:.1f}s (máx. {HOOK_MAX:.0f}s)")
        issues.append(f"La frase 1 tarda {hook['dur']:.1f}s en decirse. Déjala en "
                      f"{int(HOOK_MAX * wps)} palabras o menos, o el hook llega cuando "
                      "ya decidieron seguir de largo.")
    if hook["concrete"] == 0:
        tips.append("El hook no tiene cifra, nombre ni sigla. Los hooks sin algo "
                    "concreto son los que se pasan de largo.")

    long_beats = [r for r in rows if r["dur"] > BEAT_MAX]
    for r in long_beats:
        r["flags"].append(f"{r['dur']:.1f}s en una sola frase")
    if long_beats:
        issues.append(f"Frase(s) {', '.join(str(r['n']) for r in long_beats)} pasan de "
                      f"{BEAT_MAX:.0f}s. Pártela(s) en dos respiraciones o asegúrate de "
                      "que la pantalla cambie dentro de ella.")

    run, start = 0, None
    for r in rows:
        if r["concrete"] == 0:
            run += 1
            start = start if start is not None else r["n"]
            if run == ABSTRACT_RUN:
                tips.append(f"Frases {start} a {r['n']} no tienen nada concreto. "
                            "Mete una cifra, un nombre o un ejemplo en alguna.")
        else:
            run, start = 0, None

    def content(row):
        return {fold(w) for w in words(row["text"])
                if fold(w) not in STOPWORDS and len(w) > 2}
    loop = sorted(content(rows[0]) & content(rows[-1]))
    if loop:
        tips.append(f"Loop: el cierre repite \"{', '.join(loop[:3])}\" del hook. "
                    "Las segundas vistas salen gratis.")
    else:
        tips.append("Sin loop: el cierre no repite ninguna palabra del hook. Retomar "
                    "una palabra de la frase 1 al final es la segunda vista más barata.")

    if total < tmin:
        issues.append(f"Dura ~{total:.0f}s, por debajo de {tmin:.0f}s. Agrega unas "
                      f"{int((tmin - total) * wps)} palabras o acepta un reel corto.")
    elif total > tmax:
        issues.append(f"Dura ~{total:.0f}s, por encima de {tmax:.0f}s. Quita unas "
                      f"{int((total - tmax) * wps)} palabras.")

    return {"ppm": ppm, "total_seconds": round(total, 1),
            "total_words": sum(r["words"] for r in rows), "beats": rows,
            "issues": issues, "tips": tips,
            "verdict": "REVISAR" if issues else "LISTO"}


def render(a, out=sys.stdout):
    head = (f"GUION · {a['total_words']} palabras · ~{a['total_seconds']:.1f}s a "
            f"{a['ppm']:.0f} ppm · rango {TARGET_MIN:.0f}-{TARGET_MAX:.0f}s")
    print("\n" + head, file=out)
    print("=" * max(len(head), 72), file=out)
    for r in a["beats"]:
        label = f"{r['label']:<5}" if r["label"] else " " * 5
        print(f"  {tc(r['start'])}  {r['dur']:4.1f}s  {label}  {r['text']}", file=out)
        for f in r["flags"]:
            print(f"  {'':>6}  {'':>5}  {'':<5}  ^ {f}", file=out)
    print("-" * max(len(head), 72), file=out)
    for n in a["issues"]:
        print(f"  ! {n}", file=out)
    for n in a["tips"]:
        print(f"  - {n}", file=out)
    print(f"  VEREDICTO  {a['verdict']}\n", file=out)


def main():
    ap = argparse.ArgumentParser(description="Cronometra el guion de un reel.")
    ap.add_argument("input", nargs="?", default="-", help="archivo del guion, o - para stdin")
    ap.add_argument("--state", help="state/<fecha>-reel.json en vez de un archivo")
    ap.add_argument("--option", type=int, default=1, help="número de opción en el estado")
    ap.add_argument("--ppm", type=float, default=PPM, help=f"palabras por minuto (por defecto {PPM})")
    ap.add_argument("--min", type=float, default=TARGET_MIN, dest="tmin")
    ap.add_argument("--max", type=float, default=TARGET_MAX, dest="tmax")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    a = analyse(read_script(args), ppm=args.ppm, tmin=args.tmin, tmax=args.tmax)
    if not a:
        sys.exit("guion vacío")
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a)
    sys.exit(0 if a["verdict"] == "LISTO" else 1)


if __name__ == "__main__":
    main()
