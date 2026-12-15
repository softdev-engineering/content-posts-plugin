#!/usr/bin/env python3
"""Tiempos por palabra: transcribe la narración con Whisper large-v3 (hyperframes transcribe), alinea con el guion
de assets/voz/voice.json, escribe words.json y corrige el inicio y fin de cada línea en voice.json.
Uso: alinear.py <carpeta_historia>"""
import difflib, json, pathlib, re, subprocess, sys, tempfile, unicodedata

D = pathlib.Path(sys.argv[1]).resolve()
BJ = D / "brand.json"
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "n.wav").write_bytes((D / "assets/voz/narration.wav").read_bytes())
out = subprocess.run(["npx", "hyperframes", "transcribe", "n.wav", "-m", "large-v3", "-l", (json.loads(BJ.read_text()).get("language") or "es") if BJ.exists() else "es", "--json"],
                     cwd=tmp, capture_output=True, text=True).stdout
tp = json.loads(out.strip().splitlines()[-1])["transcriptPath"]
ws = json.loads(pathlib.Path(tp).read_text())
ws = ws if isinstance(ws, list) else ws["words"]
_n = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
OIDO = {_n(k): v for k, v in ((json.loads(BJ.read_text()).get("heard_as") or {}).items() if BJ.exists() else [])}
n = lambda s: OIDO.get(_n(s), _n(s))
V = json.loads((D / "assets/voz/voice.json").read_text())
script = [l["text"].split() for l in V["lines"]]
flat = [(i, n(w)) for i, l in enumerate(script) for w in l]
sm = difflib.SequenceMatcher(None, [f[1] for f in flat], [n(w["text"]) for w in ws], autojunk=False)
t = [None] * len(flat)
for a, b, size in sm.get_matching_blocks():
    for j in range(size):
        t[a + j] = ws[b + j]["start"]
hit = sum(x is not None for x in t)
for k in range(len(t)):
    if t[k] is None:
        p = max([j for j in range(k) if t[j] is not None], default=None)
        q = min([j for j in range(k + 1, len(t)) if t[j] is not None], default=None)
        t[k] = (t[p] + (t[q] - t[p]) * (k - p) / (q - p)) if p is not None and q is not None else ((t[p] + .25) if p is not None else 0)
words = [[] for _ in script]
for (i, _), x in zip(flat, t):
    words[i].append(round(x, 3))
(D / "words.json").write_text(json.dumps(words))
for i in range(len(words)):
    V["lines"][i]["start"] = max(0, words[i][0] - .05)
    V["lines"][i]["end"] = (words[i + 1][0] - .05) if i + 1 < len(words) else ws[-1]["end"]
(D / "assets/voz/voice.json").write_text(json.dumps(V, ensure_ascii=False, indent=1))
print(f"alineadas {hit}/{len(t)} palabras")
for i, l in enumerate(V["lines"]):
    print(f"{i} {l['start']:.2f}-{l['end']:.2f} {l['text']}")
