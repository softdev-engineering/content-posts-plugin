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
#
#   tools/music.sh carrusel <carpeta> <pista.mp3> <inicio_s> [segundos_por_slide=8]
#       Convierte slide-01.png, slide-02.png… en <carpeta>/con-musica/slide-01.mp4…, cada una con el
#       tramo siguiente de la pista, para publicar el carrusel con música.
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
  carrusel)
    # Instagram no acepta música en un carrusel de fotos publicado por la API: cada lámina sale como video
    # con un tramo seguido de la misma pista, así la música continúa al pasar de una a otra.
    DIR="$1"; TRACK="$2"; START="$3"; DUR="${4:-8}"
    OUT="$DIR/con-musica"; TMP="$DIR/.con-musica.tmp"; rm -rf "$TMP"; mkdir -p "$TMP"
    TLEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TRACK")
    N=0
    while IFS= read -r SLIDE; do
      FROM=$(echo "$START + $N * $DUR" | bc)
      [ "$(echo "$FROM + $DUR <= $TLEN" | bc)" = 1 ] || FROM=$(echo "r = ($FROM) % ($TLEN - $DUR); r" | bc)
      NAME=$(basename "$SLIDE"); NAME="${NAME%.*}.mp4"
      ffmpeg -nostdin -v error -y -loop 1 -framerate 30 -t "$DUR" -i "$SLIDE" -ss "$FROM" -t "$DUR" -i "$TRACK" \
        -filter_complex "[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]volume=0.55,afade=t=in:d=0.3,afade=t=out:st=$(echo "$DUR - 0.5" | bc):d=0.5[a]" \
        -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 14 -tune stillimage -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
        -r 30 -c:a aac -b:a 192k -ar 48000 -t "$DUR" -movflags +faststart "$TMP/$NAME"
      N=$((N + 1))
    done < <(ls "$DIR" | grep -iE '^slide-[0-9]+\.(png|jpe?g)$' | sort -t- -k2 -n | sed "s|^|$DIR/|")
    [ "$N" -ge 2 ] || { rm -rf "$TMP"; echo "el carrusel necesita al menos 2 slides (slide-01.png…) en $DIR" >&2; exit 1; }
    rm -rf "$OUT"; mv "$TMP" "$OUT"
    ;;
  *) echo "uso: music.sh preview|mix|carrusel ..." >&2; exit 2 ;;
esac
echo "$OUT"
