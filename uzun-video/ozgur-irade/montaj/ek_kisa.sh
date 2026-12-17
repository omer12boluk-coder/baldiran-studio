#!/bin/bash
# Ek Shorts'lar (laplace, zar): yeniden başlamaya dayanıklı. Kullanım: ./ek_kisa.sh
cd "$(dirname "$0")"; export VOICEMAP=voice/voice_map_v2.json
export KAPAK=$(pwd)/../test-kapak/B-bilardo-secen-kim.jpg; K=out_kisa; L=$K/ek.log
for k in laplace zar; do
  export KISA=$k
  [ -f $K/ozgur-irade-shorts-$k.mp4 ] && continue
  for i in 0 1 2 3; do python3 kisa.py ciz $i 4 > /dev/null 2>>$L & done; wait
  [ "$(python3 kisa.py kalan 2>/dev/null | head -1 | cut -d' ' -f1)" = "0" ] || exit 1
  ffmpeg -y -v error -framerate 24 -i $K/kare_$k/%05d.jpg -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p $K/goruntu_$k.mp4 && \
  python3 kisa.py ses out_ses/ses.wav $K/ses_$k.wav > /dev/null && \
  ffmpeg -y -v error -i $K/goruntu_$k.mp4 -i $K/ses_$k.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $K/ozgur-irade-shorts-$k.mp4 && \
  echo "TAMAM $k $(date +%T)" >> $L
done
