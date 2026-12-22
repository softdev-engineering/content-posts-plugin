#!/usr/bin/env bash
# Revisa que la máquina de posts esté sana, sin publicar nada. Desde la raíz del proyecto de la marca:
#   doctor.sh            una línea por revisión: ✅ bien, ⚠️ funciona con límites, ❌ hay que arreglarlo
# Sale con 1 si hay algún ❌. La skill content-doctor lo corre y explica cómo arreglar cada cosa.
set -uo pipefail
ENGINE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONTENT_HOME="${CONTENT_HOME:-$PWD/.content}"
export CONTENT_HOME
BAD=0
ok() { echo "✅ $*"; }
warn() { echo "⚠️  $*"; }
bad() { echo "❌ $*"; BAD=1; }

echo "Proyecto: $(cd "$CONTENT_HOME/.." 2>/dev/null && pwd)   Plugin: $ENGINE"
[ -d "$CONTENT_HOME" ] || { bad "no existe $CONTENT_HOME: corre /content-setup"; exit 1; }

C="$CONTENT_HOME/config.json"
if [ ! -f "$C" ]; then bad "falta config.json: corre /content-setup"; exit 1; fi
python3 - "$C" <<'PY' || BAD=1
import json, re, sys
try:
    c = json.load(open(sys.argv[1]))
except Exception as e:
    print(f"❌ config.json no es JSON válido: {e}"); sys.exit(1)
fail = False
for k in ["brand_name", "language", "timezone", "voice", "calendar", "publish"]:
    if not c.get(k): print(f"❌ config.json: falta {k}"); fail = True
for k in ["auto_choice_hour", "auto_publish_hour", "default_time"]:
    v = (c.get("publish") or {}).get(k)
    if v and not re.fullmatch(r"\d{2}:\d{2}", v): print(f"❌ config.json: publish.{k} = {v!r}, debe ser HH:MM"); fail = True
if c.get("brand_name") in ("mimarca", "marca"): print("⚠️  config.json: brand_name sigue con el valor de ejemplo")
if c.get("slack") and not c.get("channel"): print("⚠️  config.json: usa el formato viejo slack.channel; pasa a \"channel\": {\"type\": \"slack\", \"id\": ...}")
if not fail: print(f"✅ config.json: {c['brand_name']}, {c['timezone']}, calendario {', '.join(c['calendar'])}")
sys.exit(1 if fail else 0)
PY

for f in brand.md strategy.md pains.md demos.md pronunciation.json; do
  [ -s "$CONTENT_HOME/$f" ] || { case $f in brand.md|strategy.md) bad "falta $f";; *) warn "falta $f (las piezas salen más genéricas)";; esac; }
done
grep -qiE "<pendiente>|TODO" "$CONTENT_HOME"/*.md 2>/dev/null && warn "hay <pendiente> en: $(grep -liE '<pendiente>|TODO' "$CONTENT_HOME"/*.md | xargs -n1 basename | tr '\n' ' ')"
ls "$CONTENT_HOME"/brand/logo.* >/dev/null 2>&1 || warn "falta el logo en .content/brand/logo.svg o .png"

ENV="$CONTENT_HOME/.env"
if [ -f "$ENV" ]; then
  PERM=$(stat -f %Lp "$ENV" 2>/dev/null || stat -c %a "$ENV")
  [ "${PERM: -1}" = 0 ] && [ "${PERM: -2:1}" = 0 ] || warn ".env lo pueden leer otros usuarios del equipo (permisos $PERM): chmod 600 .content/.env"
  ROOT="$(cd "$CONTENT_HOME/.." && pwd)"
  if git -C "$ROOT" rev-parse >/dev/null 2>&1; then
    git -C "$ROOT" check-ignore -q "$ENV" && ok ".env fuera de git" || bad ".env NO está en .gitignore: agrega .content/.env antes de hacer commit"
  fi
fi

CH=$(node "$ENGINE/channel/channel.mjs" check 2>&1)
TYPE=$(echo "$CH" | python3 -c "import json,sys
try: print(json.loads(sys.stdin.read()).get('type',''))
except Exception: print('')")
if [ -z "$TYPE" ]; then bad "canal: $CH (corre /content-connect)"
else
  echo "$CH" | python3 -c "import json,sys;d=json.load(sys.stdin);print(('✅ ' if d['ok'] else '❌ ')+'canal '+d['type']+': '+d['detail'])"
  echo "$CH" | grep -q '"ok":false' && BAD=1
  if [ "$TYPE" != local ]; then
    LIVE=$(echo "$CH" | python3 -c "import json,sys;print(json.load(sys.stdin).get('live'))")
    [ "$LIVE" = True ] || warn "sin respuesta en vivo: falta SLACK_APP_TOKEN (Socket Mode); el vigía solo reacciona en las corridas programadas"
    pgrep -f "listen.mjs --home $CONTENT_HOME" >/dev/null && ok "oyente en vivo corriendo" || warn "el oyente en vivo no está corriendo (schedule.sh install lo deja vivo)"
  fi
fi

TAG="# content-posts $(cd "$CONTENT_HOME/.." && pwd)"
N=$(crontab -l 2>/dev/null | grep -cF "$TAG" || true)
if [ "$TYPE" = local ]; then [ "$N" -gt 0 ] && ok "programación: $N corridas" || ok "programación: no hace falta en local"
else [ "$N" -gt 0 ] && ok "programación: $N corridas en crontab" || warn "sin programación: corre schedule.sh install o nadie investiga ni produce solo"; fi

if [ "$N" -gt 0 ] && ! crontab -l 2>/dev/null | grep -F "$TAG" | grep -q content-calendar; then warn "la programación es de una versión anterior y no sigue el calendario acordado: corre schedule.sh install"; fi
SHOW=$(python3 "$ENGINE/tools/content-calendar.py" show 2>&1) && ok "calendario: $(echo "$SHOW" | grep -c '(acordado)') día(s) acordados en las próximas 2 semanas, el resto sigue la semana normal" || bad "calendario: $(echo "$SHOW" | tail -1)"

NODEV=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)
[ "$NODEV" -ge 20 ] && ok "node $(node -v)" || bad "node ≥ 20 (tienes $(node -v 2>/dev/null || echo ninguno))"
command -v ffmpeg >/dev/null && ok "ffmpeg" || bad "falta ffmpeg (brew install ffmpeg / apt install ffmpeg)"
if python3 -c "import json,sys;sys.exit('realista' not in (json.load(open('$CONTENT_HOME/config.json')).get('video_styles') or []))" 2>/dev/null; then
  BL="${BLENDER:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"
  [ -x "$BL" ] && ok "Blender (estilo realista)" || bad "video_styles pide realista y falta Blender: bájalo de blender.org o deja solo animado"
  [ -d "${REALISTA_ASSETS:-$CONTENT_HOME/3d-assets}" ] && ok "modelos 3D" || bad "faltan los modelos 3D: CONTENT_HOME=$CONTENT_HOME python3 $ENGINE/realista/bajar.py todo"
fi
command -v python3 >/dev/null && ok "python3" || bad "falta python3"
command -v claude >/dev/null && ok "claude en el PATH" || warn "claude no está en el PATH: las corridas programadas no van a arrancar"

if grep -qE "^AZURE_SPEECH_KEY=.+" "$ENV" 2>/dev/null && [ -x "$CONTENT_HOME/.venv/bin/python" ] && "$CONTENT_HOME/.venv/bin/python" -c "import azure.cognitiveservices.speech" 2>/dev/null; then ok "voz (Azure) lista"
else warn "voz sin configurar (llaves de Azure o .content/.venv): los videos salen solo con música"; fi

if [ -d "$CONTENT_HOME/logs" ]; then
  for L in "$CONTENT_HOME"/logs/*.log; do
    [ -f "$L" ] || continue
    E=$(tail -200 "$L" | grep -iE "error|falló|fail|denied|not found" | tail -1)
    [ -n "$E" ] && warn "$(basename "$L"): $E"
  done
fi
for S in "$CONTENT_HOME"/state/*.json; do
  [ -f "$S" ] || continue
  python3 - "$S" <<'PY'
import json, sys, os, datetime
s = json.load(open(sys.argv[1])); n = os.path.basename(sys.argv[1])
if s.get("status") == "producing" and s.get("producing_since"):
    print(f"⚠️  {n}: en producción desde {s['producing_since']}; si no avanza, revisa logs/production.log")
if s.get("status") in ("awaiting_choice", "chosen") and s.get("thread_ts") is None:
    print(f"❌ {n}: sin hilo (el canal falló al publicar las opciones)"); sys.exit(1)
PY
  [ $? -eq 0 ] || BAD=1
done
exit $BAD
