#!/usr/bin/env bash
# Junta escenas renderizadas en un solo video con una cama de música y volumen normalizado.
# Uso: tools/montar-video.sh <salida.mp4> <musica.mp3> <escena1.mp4> [escena2.mp4 ...]
# Música a 0.14 debajo de la voz, con fade de 1,5 s al final, y loudnorm I=-16 (YouTube/IG).
set -euo pipefail
out="$1"; music="$2"; shift 2
tmp=$(mktemp -d); list="$tmp/list.txt"
for f in "$@"; do printf "file '%s'\n" "$(cd "$(dirname "$f")" && pwd)/$(basename "$f")" >> "$list"; done
ffmpeg -v error -y -f concat -safe 0 -i "$list" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -ar 48000 "$tmp/joined.mp4"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$tmp/joined.mp4")
fade=$(python3 -c "print(max(0, $dur - 1.5))")
ffmpeg -v error -y -i "$tmp/joined.mp4" -stream_loop -1 -i "$music" -filter_complex \
  "[1:a]volume=0.14,atrim=0:$dur,afade=t=out:st=$fade:d=1.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$out"
rm -rf "$tmp"
echo "$out $(printf '%.1f' "$dur") s"
