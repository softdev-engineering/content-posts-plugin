#!/usr/bin/env bash
# Pipeline del estilo realista (skill content-reel, estilo realista). Uso: realista.sh <carpeta> <paso>
#   texturas            corre <carpeta>/texturas.cjs -> tex/*.png
#   previa [desde] [hasta] [paso] [escala]   hoja de contacto de la animación en unos 30 s -> previa/hoja.png
#   cuadros [minutos]   render final por tandas (8 min por defecto, cabe en el tope de 10 de un comando). Repetir hasta que
#                       diga COMPLETO; cada tanda sigue donde quedó la anterior. Sale con 3 si faltan cuadros.
#   rehacer <desde> <hasta>   guarda aparte esos cuadros para que "cuadros" los vuelva a hacer
#   armar               cuadros -> assets/3d.mp4, capas (subtítulos y cierre), lint, hoja de contacto y check
#   render              historia-<slug>.mp4 con MUSICA=<mp3> y historia-<slug>-sin-musica.mp4
#   portada             portada.json -> portada-<slug>.jpg y los historia-<slug>-portada*.mp4
# La voz va antes, con ../historia/hacer.sh <carpeta> voz
set -euo pipefail
export REALISTA="$(cd "$(dirname "$0")" && pwd)" CARPETA="$(cd "$1" && pwd)"; H="$REALISTA/../historia"; D="$CARPETA"
source "$REALISTA/../tools/home.sh"
export REALISTA_ASSETS="${REALISTA_ASSETS:-$(cd "$CONTENT_HOME" && pwd)/3d-assets}"
BL="${BLENDER:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"
[ -x "$BL" ] || { echo "falta Blender 5 o más nuevo: bájalo de blender.org o define BLENDER=<ruta>" >&2; exit 2; }
"$H/hacer.sh" "$D" preparar   # fuente, logos y colores de la marca
blender() { $(command -v caffeinate >/dev/null && echo caffeinate -i) "$BL" -b --factory-startup --python-exit-code 9 --python "$D/escena3d.py" -- "$@" 2>&1 | grep -E 'CUADROS|HECHOS|Error|Traceback|line [0-9]' ; }
case "$2" in
  texturas) node "$D/texturas.cjs" ;;
  previa)
    P=${5:-9}; T="$D/previa/$(date +%H%M%S)"; mkdir -p "$T"
    blender "$T" "${6:-28}" 8 "${3:-0}" "${4:-9999}" "$P" 0
    ffmpeg -v error -y -pattern_type glob -i "$T/f*.png" -vf "scale=230:-1,tile=11x$(( ($(ls "$T" | wc -l) + 10) / 11 )):padding=4" -frames:v 1 "$D/previa/hoja.png"; echo "$D/previa/hoja.png" ;;
  cuadros)
    R=$(blender "$D/cuadros" 100 16 0 9999 1 "${3:-8}"); echo "$R"
    grep -q 'FALTAN 0 ' <<<"$R" && echo COMPLETO || { echo "FALTAN: repite este paso"; exit 3; } ;;
  rehacer)
    mkdir -p "$D/cuadros-viejos"; for i in $(seq "$3" "$4"); do f=$(printf 'f%04d.png' "$i"); [ -f "$D/cuadros/$f" ] && mv "$D/cuadros/$f" "$D/cuadros-viejos/$f"; done; echo "listo: corre cuadros" ;;
  armar)
    N=$(python3 -c "import json;print(round((json.load(open('$D/assets/voz/voice.json'))['duration_s']+3)*24))"); C=$(ls "$D/cuadros" | grep -c '^f[0-9]*\.png$')
    [ "$C" = "$N" ] || { echo "hay $C cuadros de $N: corre cuadros"; exit 3; }
    ffmpeg -v error -y -framerate 24 -i "$D/cuadros/f%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset fast -crf 14 -g 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$D/assets/3d.mp4"
    python3 "$REALISTA/capas.py" "$D"; "$H/hacer.sh" "$D" armar | { grep -v AVISO || true; } ;;
  render)
    FPS=24 "$H/hacer.sh" "$D" render ;;   # MUSICA=<mp3> (o SIN_MUSICA=1), como en los demás videos
  portada) python3 "$REALISTA/portada.py" "$D"; "$H/con-portada.sh" "$D" ;;
  *) sed -n 2,13p "$0"; exit 1 ;;
esac
