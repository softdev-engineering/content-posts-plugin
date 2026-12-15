#!/usr/bin/env python3
"""Narration with Azure AI Speech, with exact per-word timings from the service itself.

Voices : four Mexican-neutral voices in a cheerful style, 12% faster,
and brand words are SPOKEN as $CONTENT_HOME/pronunciation.json says (captions keep the written form). Rotation by prod_date unless the state
or the caller names one.

Usage (always with $CONTENT_HOME/.venv/bin/python):
  azure-tts.py --state <state.json> <out_dir> [voice]
      Voice the chosen script (final.script) of a reel/story state. Writes in out_dir:
      line-NN.wav (one per phrase), narration.wav + narration.mp3 (phrases joined with a short
      pause) and voice.json {voice, duration_s, lines:[{n, text, start, end, words:[...]}]}.
  azure-tts.py <project_dir> [voice]
      HyperFrames project: reads SCRIPT.md, writes assets/voice/NN-azure.wav and fills
      audio_meta.json voices[] (path, duration_s, words). Drop-in for chunked-tts.py.
  azure-tts.py --sample <out.wav> <voice> "text"
voice = valeria | jorge | dalia | alejo | auto (default: rotate by date).
Credentials: $CONTENT_HOME/.env (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION).
Word timings: Jorge and Dalia return Azure WordBoundary events; the MAI voices (Valeria, Alejo)
return none, so their words are spread over the phrase's measured length by characters (the
chunked-tts approach). Phrases are synthesized one by one, so the error stays inside a phrase.
Each phrase is synthesized in its own subprocess: the Speech SDK segfaults when a second
synthesizer is created (or torn down) in the same Python 3.15 process.
"""
import datetime, json, os, pathlib, re, subprocess, sys, wave
from xml.sax.saxutils import escape

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from home import HOME, ENGINE, CONFIG, env as _env
PY = str(HOME / ".venv" / "bin" / "python")
TICKS_PER_S = 10_000_000
RATE = "+12%"
RATE_BY_VOICE = {"valeria": "+5%"}
PAUSE_S = 0.25
VOICES = {
    "valeria": ("es-MX-Valeria:MAI-Voice-2.1", "happy", None),
    "jorge": ("es-MX-JorgeNeural", "cheerful", "1.3"),
    "dalia": ("es-MX-DaliaNeural", "cheerful", "1.3"),
    "alejo": ("es-MX-Alejo:MAI-Voice-2.1", "happy", None),
}
ROTATION = ["valeria", "jorge", "dalia", "alejo"]
LEXICON = HOME / "pronunciation.json"


def load_entries():
    entries = json.loads(LEXICON.read_text())["entries"] if LEXICON.exists() else []
    return entries


ENTRIES = load_entries()
WRITTEN_BY_SPOKEN = {said.lower(): e["written"] for e in ENTRIES
                     for said in [e["spoken"], *e.get("by_voice", {}).values()]}


def pick_voice(name, date_str=None):
    if name and name != "auto":
        return name.lower()
    day = datetime.date.fromisoformat(date_str) if date_str else datetime.date.today()
    return ROTATION[day.toordinal() % len(ROTATION)]


def spoken_text(text, voice=None):
    for e in ENTRIES:
        said = e.get("by_voice", {}).get(voice, e["spoken"])
        text = re.sub(rf"(?<![\w@/]){re.escape(e['written'])}(?!\w)", said, text, flags=re.I)
    return text.replace("...", ",").replace("…", ",")


def written_word(word):
    core = word.strip("¡!¿?.,;:\"'")
    written = WRITTEN_BY_SPOKEN.get(core.lower())
    return word.replace(core, written) if written else word


def proportional_words(text, total_s):
    toks = text.split()
    chars = sum(len(t) for t in toks) + len(toks) - 1
    words, pos = [], 0
    for tok in toks:
        words.append({"text": tok.strip("¡!¿?.,;:…\"'").replace("...", "") or tok,
                      "start": round(total_s * pos / chars, 3),
                      "end": round(total_s * (pos + len(tok)) / chars, 3)})
        pos += len(tok) + 1
    return words


def synth_one(text, voice_key, out_path):
    """Runs in a child process: one synthesizer, then hard exit (see module docstring)."""
    import azure.cognitiveservices.speech as speechsdk
    env = _env()
    cfg = speechsdk.SpeechConfig(subscription=env["AZURE_SPEECH_KEY"], region=env["AZURE_SPEECH_REGION"])
    cfg.set_speech_synthesis_output_format(speechsdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm)
    cfg.set_property(speechsdk.PropertyId.SpeechServiceResponse_RequestWordBoundary, "true")
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=cfg, audio_config=speechsdk.audio.AudioOutputConfig(filename=str(out_path)))
    words = []

    def on_boundary(evt):
        if evt.boundary_type == speechsdk.SpeechSynthesisBoundaryType.Word:
            start = evt.audio_offset / TICKS_PER_S
            words.append({"text": written_word(evt.text), "start": round(start, 3),
                          "end": round(start + evt.duration.total_seconds(), 3)})

    synthesizer.synthesis_word_boundary.connect(on_boundary)
    name, style, degree = VOICES[voice_key]
    deg = f" styledegree='{degree}'" if degree else ""
    rate = os.environ.get("TTS_RATE") or RATE_BY_VOICE.get(voice_key, RATE)
    ssml = ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' "
            "xmlns:mstts='https://www.w3.org/2001/mstts' xml:lang='es-MX'>"
            f"<voice name='{name}'><mstts:express-as style='{style}'{deg}>"
            f"<prosody rate='{rate}'>{escape(spoken_text(text, voice_key))}</prosody>"
            "</mstts:express-as></voice></speak>")
    result = synthesizer.speak_ssml_async(ssml).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        details = result.cancellation_details
        print(json.dumps({"error": f"{result.reason} {details.error_details if details else ''}"}), flush=True)
        os._exit(1)
    print(json.dumps({"words": words}, ensure_ascii=False), flush=True)
    os._exit(0)


def synth(text, voice_key, out_path):
    run = subprocess.run([PY, __file__, "--one", voice_key, str(out_path), text],
                         capture_output=True, text=True)
    lines = [l for l in run.stdout.splitlines() if l.startswith("{")]
    data = json.loads(lines[-1]) if lines else {"error": run.stderr[-500:]}
    if "error" in data or not pathlib.Path(out_path).exists():
        sys.exit(f"azure tts failed for '{text[:40]}': {data.get('error')}")
    return data["words"] or proportional_words(text, duration(out_path))


def duration(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def concat(inputs, out_wav, pause):
    filt = "".join(f"[{i}:a]" + (f"apad=pad_dur={pause}[a{i}];" if i < len(inputs) - 1 else f"anull[a{i}];")
                   for i in range(len(inputs)))
    filt += "".join(f"[a{i}]" for i in range(len(inputs))) + f"concat=n={len(inputs)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + sum([["-i", str(p)] for p in inputs], [])
                   + ["-filter_complex", filt, "-map", "[out]", str(out_wav)], check=True)


JOINED_VOICES = {"valeria", "alejo"}
MAX_PAUSE_S = 0.55
SPLICE_FADE_S = 0.04


def silences(path, min_s=0.12):
    err = subprocess.run(["ffmpeg", "-i", str(path), "-af", f"silencedetect=noise=-40dB:d={min_s}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    return list(zip(st, en))


def cap_pauses(src, dst, max_s, thr_db=-50, frame_s=0.01):
    import array, math
    with wave.open(str(src)) as w:
        params, rate, width = w.getparams(), w.getframerate(), w.getsampwidth()
        data = array.array("h", w.readframes(w.getnframes()))
    step = int(rate * frame_s)
    quiet = []
    for i in range(0, len(data), step):
        chunk = data[i:i + step]
        rms = math.sqrt(sum(x * x for x in chunk) / max(len(chunk), 1)) or 1
        quiet.append(20 * math.log10(rms / 32768) < thr_db)
    keep, i, n, maxf = [], 0, len(quiet), int(max_s / frame_s)
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]:
            j += 1
        if quiet[i] and j - i > maxf and i > 0:
            lead = maxf // 2
            keep.append((i, i + lead)); keep.append((j - (maxf - lead), j))
        else:
            keep.append((i, j))
        i = j
    out = array.array("h")
    fade = int(rate * SPLICE_FADE_S)
    for k, (a, b) in enumerate(keep):
        seg = data[a * step:b * step]
        cut_before = k > 0 and keep[k - 1][1] != a
        cut_after = k + 1 < len(keep) and keep[k + 1][0] != b
        f = min(fade, len(seg) // 2)
        for x in range(f):
            if cut_after:
                seg[len(seg) - 1 - x] = int(seg[len(seg) - 1 - x] * x / f)
            if cut_before:
                seg[x] = int(seg[x] * x / f)
        out.extend(seg)
    with wave.open(str(dst), "wb") as w:
        w.setparams(params); w.writeframes(out.tobytes())


def voice_joined(script, voice, out):
    raw = out / "raw.wav"
    synth(" ".join(t.strip() for t in script), voice, raw)
    cap_pauses(raw, out / "narration.wav", MAX_PAUSE_S)
    raw.unlink()
    total = duration(out / "narration.wav")
    gaps = [(a + b) / 2 for a, b in silences(out / "narration.wav")]
    chars = [len(t.strip()) + 1 for t in script]
    cuts, acc = [0.0], 0
    for c in chars[:-1]:
        acc += c
        guess = total * acc / sum(chars)
        near = min(gaps, key=lambda g: abs(g - guess)) if gaps else guess
        cuts.append(near if abs(near - guess) < 0.8 and near > cuts[-1] else guess)
    cuts.append(total)
    lines = []
    for n, text in enumerate(script, 1):
        a, b = cuts[n - 1], cuts[n]
        words = proportional_words(text, b - a)
        lines.append({"n": n, "text": text, "start": round(a, 3), "end": round(b, 3),
                      "words": [{**w, "start": round(a + w["start"], 3), "end": round(a + w["end"], 3)} for w in words]})
    return lines


def from_state(args):
    state = json.loads(pathlib.Path(args[0]).read_text())
    out = pathlib.Path(args[1]); out.mkdir(parents=True, exist_ok=True)
    voice = pick_voice(args[2] if len(args) > 2 else state.get("voice_name"), state.get("prod_date"))
    script = (state.get("final") or {}).get("script") or []
    if not script:
        sys.exit("state has no final.script to voice")
    if voice in JOINED_VOICES:
        lines = voice_joined(script, voice, out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "narration.wav"), "-b:a", "128k",
                        str(out / "narration.mp3")], check=True)
        meta = {"voice": voice, "azure_voice": VOICES[voice][0], "rate": RATE_BY_VOICE.get(voice, RATE), "joined": True,
                "duration_s": round(duration(out / "narration.wav"), 3), "lines": lines}
        (out / "voice.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
        print(json.dumps({"voice": voice, "duration_s": meta["duration_s"], "mp3": str(out / "narration.mp3")}))
        return
    lines, inputs, t = [], [], 0.0
    for n, text in enumerate(script, 1):
        wav = out / f"line-{n:02d}.wav"
        words = synth(text, voice, wav)
        d = duration(wav)
        lines.append({"n": n, "text": text, "start": round(t, 3), "end": round(t + d, 3),
                      "words": [{**w, "start": round(t + w["start"], 3), "end": round(t + w["end"], 3)} for w in words]})
        inputs.append(wav)
        t += d + (PAUSE_S if n < len(script) else 0)
    concat(inputs, out / "narration.wav", PAUSE_S)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "narration.wav"), "-b:a", "128k",
                    str(out / "narration.mp3")], check=True)
    meta = {"voice": voice, "azure_voice": VOICES[voice][0], "rate": RATE,
            "duration_s": round(duration(out / "narration.wav"), 3), "lines": lines}
    (out / "voice.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(json.dumps({"voice": voice, "duration_s": meta["duration_s"], "mp3": str(out / "narration.mp3")}))


def project(args):
    root = pathlib.Path(args[0]).resolve()
    voice = pick_voice(args[1] if len(args) > 1 else None)
    script = (root / "SCRIPT.md").read_text()
    texts = {}
    for m in re.finditer(r"## Line (\d+).*?\(Frame (\d+)\)(.*?)(?=\n## Line|\Z)", script, re.S):
        texts[int(m.group(2))] = " ".join(l.strip() for l in m.group(3).splitlines() if l.startswith("    "))
    meta_path = root / "audio_meta.json"
    meta = json.loads(meta_path.read_text())
    voice_dir = root / "assets" / "voice"; voice_dir.mkdir(parents=True, exist_ok=True)
    for v in meta["voices"]:
        if not texts.get(v["frame"]):
            continue
        out = voice_dir / f"{v['frame']:02d}-azure.wav"
        v["words"] = [{"id": f"w{i}", **w} for i, w in enumerate(synth(texts[v["frame"]], voice, out))]
        v["path"] = str(out.relative_to(root))
        v["duration_s"] = round(duration(out), 3)
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print("azure tts:", voice, {v["frame"]: v.get("duration_s") for v in meta["voices"]})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--one":
        synth_one(a[3], a[1], a[2])
    elif a and a[0] == "--state":
        from_state(a[1:])
    elif a and a[0] == "--sample":
        print(json.dumps({"words": synth(a[3], pick_voice(a[2]), a[1])}, ensure_ascii=False))
    elif a:
        project(a)
    else:
        sys.exit(__doc__)
