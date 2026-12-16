#!/bin/bash
# Yalnızca değişen aralıkları yeniden çizer: ./yama_yap.sh <araliklar.json>  (eski: out_ses/goruntu.mp4)
set -e; cd "$(dirname "$0")"; O=out_ses; AR=$1
export VOICEMAP=${VOICEMAP:-voice/voice_map_v2.json}
cp $O/goruntu.mp4 $O/goruntu-eski.mp4
for i in 0 1 2 3; do python3 yama.py $O/goruntu-eski.mp4 $AR $i 4 $O/y$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file 'y$i.mp4'"; done > $O/yliste.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/yliste.txt -c copy $O/goruntu.mp4
SES=1 python3 miks.py $O/ses.wav
ffmpeg -y -v error -i $O/goruntu.mp4 -i $O/ses.wav -c:v copy -c:a aac -b:a 192k -shortest $O/ozgur-irade-sesli.mp4
echo TAMAM
