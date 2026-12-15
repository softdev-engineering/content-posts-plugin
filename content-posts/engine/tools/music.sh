#!/bin/bash
# Música de fondo de la máquina de contenido (pistas libres de Mixkit, uso comercial sin atribución).
#
#   tools/music.sh preview <pista.mp3> <salida.mp3> <inicio_s> [duracion_s=25]
#       Fragmento para escuchar en Slack, con entrada y salida suaves.
#
#   tools/music.sh mix <pieza.mp4|pieza.png> <pista.mp3> <salida.mp4> <inicio_s> [--voz]
#       Pone la pista debajo de un video (dura lo que el video) o convierte una imagen fija en un
#       video de 10 s con la pista. Con --voz la música va baja (el reel con voz); sin
#       --voz va a volumen de fondo normal. Si el video ya tiene audio (voz o SFX), se mezclan.
set -euo pipefail
MODE="$1"; shift
FADE=1.5

case "$MODE" in
  preview)
    IN="$1"; OUT="$2"; START="$3"; DUR="${4:-25}"
    ffmpeg -v error -y -ss "$START" -t "$DUR" -i "$IN" \
      -af "afade=t=in:d=$FADE,afade=t=out:st=$(echo "$DUR - $FADE" | bc):d=$FADE,loudnorm=I=-16:TP=-1.5" \
      -codec:a libmp3lame -b:a 160k "$OUT"
    ;;
  mix)
    PIECE="$1"; TRACK="$2"; OUT="$3"; START="$4"; VOICE="${5:-}"
    VOL=0.55; VZ=1.0; [ "$VOICE" = "--voz" ] && { VOL=0.22; VZ=1.5; }
    case "$PIECE" in
      *.png|*.jpg|*.jpeg)
        DUR=10
        ffmpeg -v error -y -loop 1 -t "$DUR" -i "$PIECE" -ss "$START" -t "$DUR" -i "$TRACK" \
          -filter_complex "[1:a]volume=$VOL,afade=t=in:d=$FADE,afade=t=out:st=$((DUR - 2)):d=$FADE[a]" \
          -map 0:v -map "[a]" -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -shortest "$OUT"
        ;;
      *)
        DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$PIECE")
        END=$(echo "$DUR - $FADE" | bc)
        if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$PIECE" | grep -q .; then
          ffmpeg -v error -y -i "$PIECE" -ss "$START" -i "$TRACK" \
            -filter_complex "[1:a]volume=$VOL,afade=t=in:d=$FADE,afade=t=out:st=$END:d=$FADE[m];[0:a]volume=$VZ[vz];[vz][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
            -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t "$DUR" "$OUT"
        else
          ffmpeg -v error -y -i "$PIECE" -ss "$START" -i "$TRACK" \
            -filter_complex "[1:a]volume=$VOL,afade=t=in:d=$FADE,afade=t=out:st=$END:d=$FADE[a]" \
            -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t "$DUR" "$OUT"
        fi
        ;;
    esac
    ;;
  *) echo "uso: music.sh preview|mix ..." >&2; exit 2 ;;
esac
echo "$OUT"
