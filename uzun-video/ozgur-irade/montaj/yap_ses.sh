#!/bin/bash
# Ömer'in sesiyle tam sürüm: voice/voice_map_v2.json (ses_kurgu.py çıktısı + kelime zamanları) zamanlamasıyla 4 parçada çizer,
# ses + müzik miksiyle out_ses/ozgur-irade-sesli.mp4 yapar. (3D klipler önce k3d_yap.sh ile çizilmeli.)
set -e; cd "$(dirname "$0")"; O=out_ses; mkdir -p $O
export VOICEMAP=${VOICEMAP:-voice/voice_map_v2.json}
[ -f "$VOICEMAP" ] || { echo "$VOICEMAP yok"; exit 1; }
T=$(python3 -c "import plan; print(plan.TOTAL)"); P=4
for i in $(seq 0 $((P-1))); do
  a=$(python3 -c "print(round($T*$i/$P*24)/24)"); b=$(python3 -c "print(round($T*($i+1)/$P*24)/24)")
  python3 plan.py render $a $b $O/p$i.mp4 &
done; wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'"; done > $O/liste.txt
ffmpeg -y -v error -f concat -safe 0 -i $O/liste.txt -c copy $O/goruntu.mp4
SES=1 python3 miks.py $O/ses.wav
ffmpeg -y -v error -i $O/goruntu.mp4 -i $O/ses.wav -c:v copy -c:a aac -b:a 192k -shortest $O/ozgur-irade-sesli.mp4
echo TAMAM $O/ozgur-irade-sesli.mp4
