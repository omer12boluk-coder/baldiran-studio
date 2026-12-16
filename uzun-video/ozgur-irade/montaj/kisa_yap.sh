#!/bin/bash
# Libet Shorts'u: 4 parçada çizer, uzun videonun miksinden (out_ses/ses.wav) sesi keser, birleştirir.
# KAPAK ortam değişkeni: kapanış kartındaki kapak resmi (isteğe bağlı).
set -e; cd "$(dirname "$0")"; O=out_kisa; mkdir -p $O
export VOICEMAP=${VOICEMAP:-voice/voice_map_v2.json}
for i in 0 1 2 3; do python3 kisa.py render $i 4 $O/k$i.mp4 > /dev/null & done; wait
for i in 0 1 2 3; do echo "file 'k$i.mp4'"; done > $O/liste.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/liste.txt -c copy $O/goruntu.mp4
python3 kisa.py ses out_ses/ses.wav $O/ses.wav > /dev/null
ffmpeg -y -v error -i $O/goruntu.mp4 -i $O/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ozgur-irade-shorts.mp4
echo TAMAM $O/ozgur-irade-shorts.mp4
