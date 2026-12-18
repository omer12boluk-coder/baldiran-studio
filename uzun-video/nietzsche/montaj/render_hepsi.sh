#!/bin/bash
# Bütün videoyu N parça paralel çizer, birleştirir, orijinal ses anlarını (ve varsa miks.wav'ı) ekler.
set -e
cd "$(dirname "$0")"
N=${N:-4}; OUT=${1:-out/nietzsche_onizleme.mp4}
T=$(python3 -c "import plan;print(plan.TOTAL)" 2>/dev/null)
rm -f out/parca_*.mp4 out/liste.txt
for i in $(seq 0 $((N-1))); do
  A=$(python3 -c "print(round($T*$i/$N*24)/24)"); B=$(python3 -c "print(round($T*($i+1)/$N*24)/24)")
  python3 plan.py render $A $B out/parca_$i.mp4 2>/dev/null &
  echo "file 'parca_$i.mp4'" >> out/liste.txt
done
wait
ffmpeg -v error -y -f concat -safe 0 -i out/liste.txt -c copy out/goruntu.mp4
SES=${SES:-out/miks.wav}
[ -f "$SES" ] || { python3 plan.py ses out/orij.wav; SES=out/orij.wav; }
ffmpeg -v error -y -i out/goruntu.mp4 -i "$SES" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
echo "$OUT"
