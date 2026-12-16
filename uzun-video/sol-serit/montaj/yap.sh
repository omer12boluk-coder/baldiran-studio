#!/bin/bash
# Tüm videoyu 4 parça paralel çizer, birleştirir, müzikle birleştirir.
#   bash yap.sh out/sol-serit.mp4 [olcek]      (SES=1 ile rehber ses de girer)
set -e
cd "$(dirname "$0")"
OUT=${1:-out/sol-serit.mp4}; OLC=${2:-1.0}; mkdir -p out/parca
T=$(python3 plan.py info 2>/dev/null | head -1 | awk '{print $3}')
N=4; P=$(python3 -c "print(round($T/$N/ (1/24))*(1/24))")
for i in $(seq 0 $((N-1))); do
  A=$(python3 -c "print($i*$P)"); B=$(python3 -c "print($T+1 if $i==$N-1 else ($i+1)*$P)")
  python3 plan.py render $A $B out/parca/p$i.mp4 $OLC 2>/dev/null &
done
wait
for i in $(seq 0 $((N-1))); do echo "file 'parca/p$i.mp4'"; done > out/liste.txt
ffmpeg -v error -y -f concat -safe 0 -i out/liste.txt -c copy out/goruntu.mp4
python3 miks.py out/miks.wav 2>/dev/null
ffmpeg -v error -y -i out/goruntu.mp4 -i out/miks.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "bitti: $OUT"
