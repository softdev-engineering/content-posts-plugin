#!/usr/bin/env bash
# Programa la máquina de posts con crontab (Mac y Linux). Uso, desde la raíz del proyecto de la marca:
#   schedule.sh print     muestra las líneas sin instalar nada
#   schedule.sh install   las instala (reemplaza las de este proyecto)
#   schedule.sh remove    las quita
# Horas de config.json: schedule.research (investigación), publish.auto_choice_hour (producción), las dos todos los
# días pero solo abren Claude si el calendario acordado trae trabajo (content-calendar.py), y schedule.watch_every_minutes (vigía de respaldo y plazos). Si el canal es
# Slack o Telegram, también deja vivo el oyente en vivo (listen.mjs). Corre en la zona horaria del equipo.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/home.sh"
PROJECT="$(cd "$CONTENT_HOME/.." && pwd)"
TAG="# content-posts $PROJECT"
CLAUDE="$(command -v claude || true)"; NODE="$(command -v node || true)"
[ -n "$CLAUDE" ] && [ -n "$NODE" ] || { echo "No encuentro claude o node en el PATH" >&2; exit 2; }
mkdir -p "$CONTENT_HOME/logs" "$CONTENT_HOME/bin"

cat > "$CONTENT_HOME/bin/engine.sh" <<EOS
#!/usr/bin/env bash
E=\$(ls -d "\$HOME"/.claude/plugins/cache/*/content-posts/*/engine 2>/dev/null | sort -V | tail -1)
echo "\${E:-$ENGINE}"
EOS
chmod +x "$CONTENT_HOME/bin/engine.sh"

lines() {
  python3 - "$CONTENT_HOME/config.json" <<'PY'
import json, sys
c = json.load(open(sys.argv[1]))
hm = lambda s: tuple(int(x) for x in s.split(":"))
rh, rm = hm(c.get("schedule", {}).get("research", "16:00"))
ph, pm = hm(c.get("publish", {}).get("auto_choice_hour", "04:00"))
every = int(c.get("schedule", {}).get("watch_every_minutes", 30))
tools = c.get("agent", {}).get("allowed_tools", "Bash,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch")
print(f"{rm} {rh} * * *\tresearch\tCorre la skill content-research\t{tools}")
print(f"{pm} {ph} * * *\tproduction\tCorre la skill content-production\t{tools}")
print(f"*/{every} * * * *\twatch\tCorre la skill content-watch\t{tools}")
print(c.get("channel", {}).get("type", "slack" if c.get("slack", {}).get("channel") else "local"))
PY
}

render() {
  local all; all="$(lines)"; local type; type="$(echo "$all" | tail -1)"
  local P="PATH=$(dirname "$CLAUDE"):$(dirname "$NODE"):/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin"
  local GO="cd '$PROJECT' && export $P CONTENT_HOME='$CONTENT_HOME' &&"
  echo "$all" | sed '$d' | while IFS=$'\t' read -r when name prompt tools; do
    local E="\$('$CONTENT_HOME/bin/engine.sh')" gate=""
    case "$name" in
      watch) gate="node \"$E/channel/due.mjs\" >> '$CONTENT_HOME/logs/watch.log' &&" ;;
      research) gate="python3 \"$E/tools/content-calendar.py\" due --gate 2>> '$CONTENT_HOME/logs/research.log' &&" ;;
      production) gate="python3 \"$E/tools/content-calendar.py\" todo --gate 2>> '$CONTENT_HOME/logs/production.log' &&" ;;
    esac
    echo "$when $GO $gate claude -p '$prompt' --allowedTools '$tools' < /dev/null >> '$CONTENT_HOME/logs/$name.log' 2>&1 $TAG"
  done
  if [ "$type" != local ]; then
    local L="pgrep -f 'listen.mjs --home $CONTENT_HOME' >/dev/null || ($GO nohup node \"\$('$CONTENT_HOME/bin/engine.sh')/channel/listen.mjs\" --home '$CONTENT_HOME' >> '$CONTENT_HOME/logs/listen.log' 2>&1 &)"
    echo "@reboot $L $TAG"
    echo "*/10 * * * * $L $TAG"
  fi
}

current() { crontab -l 2>/dev/null | grep -vF "$TAG" || true; }
case "${1:-print}" in
  print) render ;;
  install) { current; render; } | crontab - && echo "Instalado. Revisa con: crontab -l | grep content-posts" ;;
  remove) current | crontab - && echo "Quitado." ;;
  *) echo "uso: schedule.sh print|install|remove" >&2; exit 2 ;;
esac
