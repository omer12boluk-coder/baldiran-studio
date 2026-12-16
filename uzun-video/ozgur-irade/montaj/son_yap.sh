#!/bin/bash
# Yeniden başlamaya dayanıklı son çizim: her adım bitince işaret dosyası bırakır; tekrar çalıştırılınca kaldığı yerden sürer.
# Kullanım: ./son_yap.sh <araliklar.json>   (taban: out_ses/goruntu.mp4 değişmeden kalır)
cd "$(dirname "$0")"; export VOICEMAP=${VOICEMAP:-voice/voice_map_v2.json}; O=out_ses; K=out_kisa; AR=$1; L=$O/son_yap.log
echo "basla $(date +%T)" >> $L
if [ ! -f $O/.ciz_tamam ]; then
  for i in 0 1 2 3; do python3 yama_kare.py ciz $AR $i 4 >> $L 2>&1 & done; wait
  [ "$(python3 yama_kare.py kalan $AR 2>/dev/null | cut -d' ' -f1)" = "0" ] && touch $O/.ciz_tamam
fi
[ -f $O/.ciz_tamam ] || exit 1
[ -f $O/.birlesti ] || { python3 yama_kare.py birlestir $AR $O/goruntu.mp4 $O/goruntu-yeni.mp4 >> $L 2>&1 && touch $O/.birlesti; }
[ -f $O/.birlesti ] || exit 1
if [ ! -f $O/.sesli ]; then
  SES=1 python3 miks.py $O/ses.wav >> $L 2>&1 && \
  ffmpeg -y -v error -i $O/goruntu-yeni.mp4 -i $O/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ozgur-irade-son.mp4 && \
  ffmpeg -v error -y -i $O/ozgur-irade-son.mp4 -vf scale=1280:-2 -c:v libx264 -preset veryfast -crf 27 -c:a aac -b:a 160k -movflags +faststart /tmp/claude-0/s/246354299219/scratchpad/ozgur-irade-onizleme5.mp4 && touch $O/.sesli
fi
[ -f $O/.sesli ] || exit 1
echo "UZUN_TAMAM $(date +%T)" >> $L
mkdir -p $K
if [ ! -f $K/.ciz_tamam ]; then
  for i in 0 1 2 3; do KAPAK=/tmp/claude-0/s/246354299219/scratchpad/kapak-onerilen.jpg python3 kisa.py ciz $i 4 > /dev/null 2>>$L & done; wait
  [ "$(python3 kisa.py kalan 2>/dev/null | head -1 | cut -d' ' -f1)" = "0" ] && touch $K/.ciz_tamam
fi
[ -f $K/.ciz_tamam ] || exit 1
if [ ! -f $K/.tamam ]; then
  ffmpeg -y -v error -framerate 24 -i $K/kare/%05d.jpg -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p $K/goruntu.mp4 && \
  python3 kisa.py ses $O/ses.wav $K/ses.wav > /dev/null && \
  ffmpeg -y -v error -i $K/goruntu.mp4 -i $K/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $K/ozgur-irade-shorts.mp4 && touch $K/.tamam
fi
echo "KISA_TAMAM $(date +%T)" >> $L
