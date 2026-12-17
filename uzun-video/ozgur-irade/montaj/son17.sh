#!/bin/bash
# 17 Ara: kamera zıplaması düzeltmesi -> noir çekimleri + yazı sönüşleri yeniden çizilir (yeniden başlamaya dayanıklı).
cd "$(dirname "$0")"; export VOICEMAP=voice/voice_map_v2.json; O=out_ses; K=out_kisa; AR=$1; L=$O/son17.log
export YAMA_DIR=$O/yama17
echo "basla $(date +%T)" >> $L
if [ ! -f $O/.y17_ciz ]; then
  for i in 0 1 2 3; do python3 yama_kare.py ciz $AR $i 4 > /dev/null 2>>$L & done; wait
  [ "$(python3 yama_kare.py kalan $AR 2>/dev/null | cut -d' ' -f1)" = "0" ] && touch $O/.y17_ciz
fi
[ -f $O/.y17_ciz ] || exit 1
[ -f $O/.y17_bir ] || { python3 yama_kare.py birlestir $AR $O/goruntu-yeni.mp4 $O/goruntu-17.mp4 >> $L 2>&1 && touch $O/.y17_bir; }
[ -f $O/.y17_bir ] || exit 1
[ -f $O/.y17_ses ] || { ffmpeg -y -v error -i $O/goruntu-17.mp4 -i $O/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ozgur-irade-son-17.mp4 && touch $O/.y17_ses; }
echo "UZUN_TAMAM $(date +%T)" >> $L
mkdir -p $K
if [ ! -f $K/.k17_ciz ]; then
  [ -d $K/kare ] && [ ! -f $K/kare/.k17 ] && mv $K/kare $K/kare_16 ; mkdir -p $K/kare; touch $K/kare/.k17
  for i in 0 1 2 3; do KAPAK=/tmp/claude-0/s/246354299219/scratchpad/kapak-onerilen.jpg python3 kisa.py ciz $i 4 > /dev/null 2>>$L & done; wait
  [ "$(python3 kisa.py kalan 2>/dev/null | head -1 | cut -d' ' -f1)" = "0" ] && touch $K/.k17_ciz
fi
[ -f $K/.k17_ciz ] || exit 1
ffmpeg -y -v error -framerate 24 -i $K/kare/%05d.jpg -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p $K/goruntu.mp4 && \
python3 kisa.py ses $O/ses.wav $K/ses.wav > /dev/null && \
ffmpeg -y -v error -i $K/goruntu.mp4 -i $K/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $K/ozgur-irade-shorts-17.mp4 && echo "KISA_TAMAM $(date +%T)" >> $L
