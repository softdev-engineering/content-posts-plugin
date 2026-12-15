#!/bin/bash
# Pone portada-<slug>.jpg en los primeros 0,1 s de historia-<slug>.mp4 (y de su copia sin música) y la incrusta como carátula.
# Sin B-frames (-bf 0) el video empieza en t=0: con ellos arrancaba en 0,033 s y el cuadro 0 se veía negro.
# Deja historia-<slug>-portada.mp4 e historia-<slug>-portada-sin-musica.mp4.
set -e
D="$1"; cd "$D"
S=$(python3 -c "import json;print(json.load(open('meta.json'))['slug'])"); P="portada-$S.jpg"
for V in "historia-$S.mp4" "historia-$S-sin-musica.mp4"; do
  [ -f "$V" ] || continue
  O="${V%.mp4}-portada.mp4"; O="${O/-sin-musica-portada/-portada-sin-musica}"
  ffmpeg -v error -y -i "$V" -i "$P" -filter_complex "[1]scale=1080:1920[c];[0:v]setpts=PTS-STARTPTS[b];[b][c]overlay=0:0:enable='lt(t,0.1)'[v]" -map "[v]" -map 0:a -c:v libx264 -bf 0 -crf 18 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "tmp-$O"
  ffmpeg -v error -y -i "tmp-$O" -i "$P" -map 0 -map 1 -c copy -disposition:v:1 attached_pic "$O"; rm "tmp-$O"
  echo "$O"
done
