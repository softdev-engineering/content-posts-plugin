#!/usr/bin/env python3
"""Corrige words.json con los silencios reales de la narración.
Whisper adelanta las palabras 0,5-0,9 s. Cada frase se ancla al tramo de voz real entre dos silencios largos,
cada palabra que sigue a una coma o dos puntos se ancla al final del silencio corto, y el resto se interpola.
Uso: anclar.py <carpeta_historia>"""
import bisect, json, pathlib, re, subprocess, sys

D = pathlib.Path(sys.argv[1]).resolve()
WAV = D / "assets/voz/narration.wav"
V = json.loads((D / "assets/voz/voice.json").read_text())
W = json.loads((D / "words.json").read_text())
TEXT = [l["text"].split() for l in V["lines"]]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(WAV)],
                           capture_output=True, text=True).stdout)
log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(WAV), "-af", "silencedetect=n=-35dB:d=0.12", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)] + [dur]
sil = []
for a, b in zip(st, en):
    if sil and a - sil[-1][1] < .05:
        sil[-1] = (sil[-1][0], b)
    else:
        sil.append((a, b))
lead = next((b for a, b in sil if a < .05), 0.0)
tail = next((a for a, b in sil if b >= dur - .01), dur)
inner = [(a, b) for a, b in sil if a > lead + .05 and b < tail - .01]

n = len(W)
est = [(W[i][-1] + W[i + 1][0]) / 2 + .6 for i in range(n - 1)]
cand = [s for s in inner if s[1] - s[0] >= .18]
if len(cand) < n - 1:
    cand = list(inner)
INF = 1e9
best = [[INF] * (len(cand) + 1) for _ in range(n)]
prev = [[None] * (len(cand) + 1) for _ in range(n)]
for j in range(len(cand) + 1):
    best[0][j] = 0
for i in range(1, n):
    for j in range(i, len(cand) + 1):
        a, b = cand[j - 1]
        c = abs((a + b) / 2 - est[i - 1]) - 1.5 * (b - a)
        for k in range(i - 1, j):
            if best[i - 1][k] + c < best[i][j]:
                best[i][j], prev[i][j] = best[i - 1][k] + c, k
j = min(range(n - 1, len(cand) + 1), key=lambda x: best[n - 1][x])
picked = []
for i in range(n - 1, 0, -1):
    picked.append(cand[j - 1])
    j = prev[i][j]
picked.reverse()
spans = [(lead if i == 0 else picked[i - 1][1], tail if i == n - 1 else picked[i][0]) for i in range(n)]


def interp(x, xs, ys):
    k = min(max(bisect.bisect_right(xs, x) - 1, 0), len(xs) - 2)
    return ys[k] + (ys[k + 1] - ys[k]) * (x - xs[k]) / ((xs[k + 1] - xs[k]) or 1)


out = []
for i, (s, e) in enumerate(spans):
    ws, txt = W[i], TEXT[i]
    last = .06 * len(txt[-1]) + .12
    xs, ys = [ws[0], ws[-1]], [s, max(s + .05, e - last)]
    lin = lambda x: interp(x, [ws[0], ws[-1]], [s, max(s + .05, e - last)]) if ws[-1] > ws[0] else s
    gaps = [g for g in inner if s < g[0] and g[1] < e and g not in picked]
    for k, w in enumerate(txt[:-1]):
        if w[-1] in ",:;" and gaps:
            g = min(gaps, key=lambda g: abs(g[1] - lin(ws[k + 1])))
            if abs(g[1] - lin(ws[k + 1])) < .8:
                xs.append(ws[k + 1]); ys.append(g[1])
                xs.append(ws[k]); ys.append(max(s, g[0] - (.06 * len(w) + .1)))
    pts = sorted(set(zip(xs, ys)))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    out.append([round(interp(x, xs, ys) if len(xs) > 1 else s, 3) for x in ws])
    V["lines"][i]["start"] = round(max(0, s - .05), 3)
    V["lines"][i]["end"] = round(e, 3)

(D / "words.json").write_text(json.dumps(out))
(D / "assets/voz/voice.json").write_text(json.dumps(V, ensure_ascii=False, indent=1))
bad = []
for i, (s, e) in enumerate(spans):
    rate = (e - s) / len(TEXT[i])
    flag = "" if .18 <= rate <= .75 else "  <- REVISAR"
    if flag:
        bad.append(i)
    print(f"{i} {s:5.2f}-{e:5.2f} ({rate:.2f} s/palabra, whisper {W[i][0]:5.2f}) {' '.join(TEXT[i])[:40]}{flag}")
if bad:
    sys.exit(f"anclaje dudoso en las frases {bad}: revisa la tabla contra los silencios (ffmpeg silencedetect) antes de seguir")
