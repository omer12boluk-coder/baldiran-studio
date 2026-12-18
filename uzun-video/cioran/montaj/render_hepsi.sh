#!/bin/bash
# Bütün videoyu NP parçaya böler, aynı anda J tanesini çizer; bitmiş (okunabilir) parçaları atlar, böylece kesilirse kaldığı yerden sürer.
set -e
cd "$(dirname "$0")"
NP=${NP:-16}; J=${J:-3}; OUT=${1:-out/cioran.mp4}
T=$(python3 -c "import plan;print(plan.TOTAL)" 2>/dev/null)
: > out/liste.txt
for i in $(seq 0 $((NP-1))); do
  A=$(python3 -c "print(round($T*$i/$NP*24)/24)"); B=$(python3 -c "print(round($T*($i+1)/$NP*24)/24)")
  P=out/parca_$i.mp4; echo "file 'parca_$i.mp4'" >> out/liste.txt
  if ffprobe -v error -show_entries format=duration -of csv=p=0 $P >/dev/null 2>&1 && [ -s $P ]; then continue; fi
  while [ $(jobs -rp | wc -l) -ge $J ]; do sleep 2; done
  (python3 plan.py render $A $B $P.tmp.mp4 2>/dev/null && mv $P.tmp.mp4 $P) &
done
wait
ffmpeg -v error -y -f concat -safe 0 -i out/liste.txt -c copy out/goruntu.mp4
ffmpeg -v error -y -i out/goruntu.mp4 -i out/miks.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
echo "$OUT"
