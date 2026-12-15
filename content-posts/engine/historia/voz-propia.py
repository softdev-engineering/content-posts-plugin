#!/usr/bin/env python3
"""Voz que no sale del TTS. Deja assets/voz/narration.wav, narracion.mp3 y voice.json como el paso voz.
  voz-propia.py <carpeta> grabada <audio>   la grabación de la persona: se limpia (silencios de punta, volumen)
                                            y luego hacer.sh corre alinear.py + anclar.py para los tiempos.
  voz-propia.py <carpeta> muda              sin voz y sin TTS: silencio y tiempos estimados por palabra
                                            (2,7 palabras/s, 650 ms entre frases, 250 ms en comas) y words.json.
"""
import json, pathlib, subprocess, sys

D = pathlib.Path(sys.argv[1]).resolve()
MODE = sys.argv[2]
VOZ = D / "assets/voz"
VOZ.mkdir(parents=True, exist_ok=True)
G = json.loads((D / "guion.json").read_text())
LINES = (G.get("final") or G)["script"]
WPS, SENT, COMMA = 2.7, .65, .25


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout)


if MODE == "grabada":
    src = pathlib.Path(sys.argv[3]).resolve()
    trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
    ff("-i", str(src), "-af", f"{trim},areverse,{trim},areverse,loudnorm=I=-16:TP=-1.5:LRA=11",
       "-ar", "48000", "-ac", "1", str(VOZ / "narration.wav"))
    total = dur(VOZ / "narration.wav")
    n = sum(len(l.split()) for l in LINES)
    t, lines = 0.0, []
    for k, l in enumerate(LINES):
        d = total * len(l.split()) / n
        lines.append({"n": k + 1, "text": l, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    meta = {"voice": "recording", "source": src.name}
elif MODE == "muda":
    t, lines, words = 0.0, [], []
    for k, l in enumerate(LINES):
        ws, start = [], t
        for w in l.split():
            ws.append(round(t, 3))
            t += 1 / WPS + (COMMA if w[-1] in ",:;" else 0)
        lines.append({"n": k + 1, "text": l, "start": round(start, 3), "end": round(t, 3)})
        words.append(ws)
        t += SENT
    total = round(t, 3)
    ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{total}", str(VOZ / "narration.wav"))
    (D / "words.json").write_text(json.dumps(words))
    meta = {"voice": "none"}
else:
    sys.exit("modo: grabada <audio> | muda")
ff("-i", str(VOZ / "narration.wav"), "-c:a", "libmp3lame", "-b:a", "160k", str(VOZ / "narration.mp3"))
(VOZ / "narracion.mp3").write_bytes((VOZ / "narration.mp3").read_bytes())
(VOZ / "voice.json").write_text(json.dumps({**meta, "duration_s": round(total, 3), "lines": lines}, ensure_ascii=False, indent=1))
print(f"{MODE}: {len(lines)} frases, {total:.1f} s")
