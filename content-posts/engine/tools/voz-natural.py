#!/usr/bin/env python3
"""Voz MAI natural para videos, sin editar el audio.

Toda la escena se sintetiza de una vez (la entonacion sigue de corrido) con
es-MX-Valeria:MAI-Voice-2 sin estilo y las pausas fijadas por SSML (mstts:silence
Sentenceboundary-exact y Comma-exact). Se generan varias tomas y gana la que tiene menos
pausas fuera de la puntuacion y, despues, la mas corta. El audio nunca se corta ni se empalma.

Uso: voz-natural.py <state.json con final.script> <carpeta_salida> [voz] [rate] [tomas]
Deja narration.wav, narration.mp3, voice.json y tomas/ (todas las tomas).
"""
import importlib.util, json, os, pathlib, re, shutil, subprocess, sys, wave
from xml.sax.saxutils import escape

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from home import HOME, ENGINE, CONFIG, env as _env
PY = str(HOME / ".venv/bin/python")
MODELS = {"valeria": "es-MX-Valeria:MAI-Voice-2", "alejo": "es-MX-Alejo:MAI-Voice-2"}
SENTENCE_MS, COMMA_MS = int(os.environ.get("VOZ_SENTENCE_MS", 650)), int(os.environ.get("VOZ_COMMA_MS", 250))
PAUSE_DB, PAUSE_MIN = -45, 0.2

spec = importlib.util.spec_from_file_location("azure_tts", ENGINE / "tools/azure-tts.py")


def lexicon(text, voice):
    mod = importlib.util.module_from_spec(spec)
    sys.argv, argv = [sys.argv[0]], sys.argv
    try:
        spec.loader.exec_module(mod)
    except SystemExit:
        pass
    sys.argv = argv
    return mod.spoken_text(text, voice)


def synth_child(out, name, rate, text):
    import azure.cognitiveservices.speech as sdk
    env = _env()
    cfg = sdk.SpeechConfig(subscription=env["AZURE_SPEECH_KEY"], region=env["AZURE_SPEECH_REGION"])
    cfg.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm)
    syn = sdk.SpeechSynthesizer(speech_config=cfg, audio_config=sdk.audio.AudioOutputConfig(filename=out))
    ssml = ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' "
            "xmlns:mstts='https://www.w3.org/2001/mstts' xml:lang='es-MX'>"
            f"<voice name='{name}'>"
            f"<mstts:silence type='Sentenceboundary-exact' value='{SENTENCE_MS}ms'/>"
            f"<mstts:silence type='Comma-exact' value='{COMMA_MS}ms'/>"
            f"<prosody rate='{rate}'>{escape(text)}</prosody></voice></speak>")
    r = syn.speak_ssml_async(ssml).get()
    print("ok" if r.reason == sdk.ResultReason.SynthesizingAudioCompleted else "fail", flush=True)
    os._exit(0)


def synth(out, name, rate, text):
    for _ in range(6):
        r = subprocess.run([PY, __file__, "--child", str(out), name, rate, text], capture_output=True, text=True)
        if "ok" in r.stdout and out.exists() and out.stat().st_size > 1000:
            return True
    return False


def duration(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def pauses(p):
    err = subprocess.run(["ffmpeg", "-i", str(p), "-af", f"silencedetect=noise={PAUSE_DB}dB:d={PAUSE_MIN}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    total = duration(p)
    return [(s, e) for s, e in zip(st, en) if s > 0.05 and e < total - 0.05]


def main():
    state, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    voice = sys.argv[3] if len(sys.argv) > 3 else "valeria"
    rate = sys.argv[4] if len(sys.argv) > 4 else "+8%"
    takes = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    script = [t.strip() for t in json.loads(state.read_text())["final"]["script"]]
    full = " ".join(script)
    spoken = lexicon(full, voice)
    allowed = len(re.findall(r"[.,:;?!](\s|$)", full.rstrip(".?! ")))
    tdir = out / "tomas"
    tdir.mkdir(parents=True, exist_ok=True)
    scored = []
    for k in range(1, takes + 1):
        wav = tdir / f"toma-{k}.wav"
        if synth(wav, MODELS[voice], rate, spoken):
            ps = pauses(wav)
            scored.append((max(0, len(ps) - allowed), duration(wav), wav, ps))
    if not scored:
        sys.exit("azure tts failed")
    scored.sort(key=lambda x: (x[0], x[1]))
    extra, total, best, ps = scored[0]
    shutil.copy(best, out / "narration.wav")
    gaps = [(s + e) / 2 for s, e in ps]
    chars = [len(t) + 1 for t in script]
    cuts, acc = [0.0], 0
    for c in chars[:-1]:
        acc += c
        guess = total * acc / sum(chars)
        near = min(gaps, key=lambda g: abs(g - guess)) if gaps else guess
        cuts.append(near if abs(near - guess) < 1.0 and near > cuts[-1] else guess)
    cuts.append(total)
    lines = []
    for n, text in enumerate(script, 1):
        a, b = cuts[n - 1], cuts[n]
        words, pos = [], 0
        for tok in text.split():
            words.append({"text": tok.strip(",.?¿!¡:;"), "start": round(a + (b - a) * pos / len(text), 3),
                          "end": round(a + (b - a) * (pos + len(tok)) / len(text), 3)})
            pos += len(tok) + 1
        lines.append({"n": n, "text": text, "start": round(a, 3), "end": round(b, 3), "words": words})
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "narration.wav"), "-b:a", "128k",
                    str(out / "narration.mp3")], check=True)
    meta = {"voice": voice, "azure_voice": MODELS[voice], "rate": rate, "joined": True, "pauses": "ssml",
            "take": best.name, "extra_pauses": extra, "duration_s": round(total, 3), "lines": lines,
            "takes": [{"take": w.name, "extra_pauses": x, "duration_s": round(d, 3)} for x, d, w, _ in scored]}
    (out / "voice.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(json.dumps({"voice": voice, "take": best.name, "extra_pauses": extra, "duration_s": meta["duration_s"]}))


if len(sys.argv) > 1 and sys.argv[1] == "--child":
    synth_child(*sys.argv[2:6])
else:
    main()
