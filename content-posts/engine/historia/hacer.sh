#!/usr/bin/env bash
# Pipeline del formato historia (skill content-reel). Uso: hacer.sh <carpeta> <paso>
#   voz      guion.json -> assets/voz (Valeria -8 %, pausas 650/250 ms, 3 tomas) y words.json (Whisper + anclaje a silencios)
#   grabada <audio>  la grabación de la persona en vez del TTS (limpia, alinea y ancla)
#   muda     sin voz y sin TTS: tiempos estimados; el render sale solo con música y subtítulos
#   preparar solo copia fuente, logos y marca a la carpeta (los demás pasos también lo hacen)
#   armar    (personas.js + escenas.js -> animacion.js) + generar.py + lint + snapshot (snaps/contact-sheet*.jpg) + check
#   render   (FPS=24 cambia los cuadros por segundo) render.mp4 + música -> historia-<slug>.mp4 y la misma sin música en historia-<slug>-sin-musica.mp4
#            (MUSICA=<mp3> para otra pista; SIN_VOZ=1 quita la voz; SIN_MUSICA=1 deja solo la voz)
#   portada  portada.json -> portada-<slug>.jpg + historia-<slug>-portada.mp4
set -euo pipefail
D="$(cd "$1" && pwd)"; B="$(cd "$(dirname "$0")" && pwd)"
source "$B/../tools/home.sh"
python3 -c "import json,sys;c=json.load(open(sys.argv[1]));json.dump({k:c.get(k) for k in ['brand_name','brand_url','colors','serie','spoken_display','heard_as','language','instagram_handle']},open(sys.argv[2],'w'),ensure_ascii=False)" "$CONTENT_HOME/config.json" "$D/brand.json"
mkdir -p "$D/assets/logos"
cp -n "$B/assets/jakarta.ttf" "$D/assets/" 2>/dev/null || true
[ -f "$CONTENT_HOME/brand/font.ttf" ] && cp "$CONTENT_HOME/brand/font.ttf" "$D/assets/jakarta.ttf"
for f in "$CONTENT_HOME"/brand/logo.*; do [ -f "$f" ] && cp "$f" "$D/assets/logos/brand.${f##*.}"; done
cp -n "$B"/assets/logos/* "$D/assets/logos/" 2>/dev/null || true
[ -f "$D/generar.py" ] || cp "$B/generar.py" "$D/"
[ -f "$D/estilo.css" ] || cp "$B/estilo.css" "$D/"
case "$2" in
  preparar) ;;
  voz)
    mkdir -p "$D/assets/voz"
    VOZ_SENTENCE_MS=${VOZ_SENTENCE_MS:-650} VOZ_COMMA_MS=${VOZ_COMMA_MS:-250} "$CONTENT_HOME/.venv/bin/python" "$ENGINE/tools/voz-natural.py" "$D/guion.json" "$D/assets/voz" ${VOZ:-$(python3 -c "import json;print(json.load(open('$CONTENT_HOME/config.json')).get('voice','valeria'))")} ${RATE:--8%} 3 | tail -1
    cp "$D/assets/voz/narration.mp3" "$D/assets/voz/narracion.mp3"
    python3 "$B/alinear.py" "$D" && python3 "$B/anclar.py" "$D" ;;
  grabada)
    python3 "$B/voz-propia.py" "$D" grabada "${3:?falta el audio: hacer.sh <carpeta> grabada <audio>}"
    python3 "$B/alinear.py" "$D" && python3 "$B/anclar.py" "$D" || { echo "La grabación no coincide con el guion (frases cambiadas o saltadas): ajusta guion.json a lo que se dijo y repite grabada" >&2; exit 1; } ;;
  muda)
    python3 "$B/voz-propia.py" "$D" muda ;;
  armar)
    cd "$D"; [ -f escenas.js ] && cat "$B/personas.js" escenas.js > animacion.js   # estilo personas: librería + escenas del video
    python3 generar.py
    python3 -c "
import json
m=json.load(open('meta.json')); V=json.load(open('assets/voz/voice.json')); t=m.get('tipo','reel'); n=len(V['lines']); d=V['duration_s']
r={'story':(4,4,12,20)}.get(t,(9,9,30,40))
ok=r[0]<=n<=r[1] and r[2]<=d<=r[3]
print(f'tipo {t}: {n} frases, {d:.1f} s de voz', '(ok)' if ok else f'AVISO: un {t} lleva {r[0]} frases y {r[2]}-{r[3]} s')
cierre=V['lines'][-1]['text'].lower()
if t=='story' and ('guarda' in cierre or 'comenta' in cierre): print('AVISO: una story no se guarda ni se comenta; cierra con Respóndeme PALABRA')
if t!='story' and 'respónde' in cierre: print('AVISO: el cierre Respóndeme es de story; en reel va Comenta PALABRA')
"
    npx hyperframes lint 2>&1 | grep -E "error|✗" | head -20
    T=$(python3 -c "import json;V=json.load(open('assets/voz/voice.json'));print(','.join('%.2f,%.2f' % ((l['start']+l['end'])/2, l['end']-.15) for l in V['lines'])+',%.2f' % (V['duration_s']+2.5))")
    npx hyperframes snapshot --at "$T" --no-end -o snaps 2>&1 | grep contact-sheet
    npx hyperframes check --samples 16 --safe-zone=off --no-craft --json 2>/dev/null | python3 -c "import json,sys;d=json.load(sys.stdin);f=d.get('findings',d.get('issues',[]));print('check:',len(f),'hallazgos');[print(' ',x.get('rule',x.get('type')),x.get('selector',''),x.get('time',''),str(x.get('message',''))[:100]) for x in f[:20]]" ;;
  render)
    cd "$D"; slug=$(python3 -c "import json;print(json.load(open('meta.json'))['slug'])")
    npx hyperframes render -w 4 ${FPS:+--fps "$FPS"} -o render.mp4 2>&1 | tail -1
    [ "$(python3 -c "import json;print(json.load(open('assets/voz/voice.json')).get('voice',''))")" = none ] && SIN_VOZ=1
    M="${MUSICA:-}"; [ -n "$M" ] || [ "${SIN_MUSICA:-0}" = 1 ] || { echo "falta MUSICA=<mp3> (o SIN_MUSICA=1)" >&2; exit 2; }
    if [ "${SIN_VOZ:-0}" = 1 ]; then ffmpeg -v error -y -i render.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -c:v copy -shortest render-sin-voz.mp4; mv render-sin-voz.mp4 render.mp4; fi
    if [ "${SIN_MUSICA:-0}" = 1 ]; then ffmpeg -v error -y -i render.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 192k "historia-$slug.mp4"
    else "$ENGINE/tools/montar-video.sh" "historia-$slug.mp4" "$M" render.mp4
         ffmpeg -v error -y -i render.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 192k "historia-$slug-sin-musica.mp4"; fi ;;
  portada)
    python3 "$B/portada.py" "$D" && "$B/con-portada.sh" "$D" ;;
esac
