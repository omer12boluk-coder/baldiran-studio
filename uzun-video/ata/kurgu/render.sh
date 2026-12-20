#!/bin/bash
# Ata videosunu 4 parçada paralel render eder, sesi ekler -> ata.mp4
set -e
cd "$(dirname "$0")"
DUR=$(python3 -c "import satir;print(satir.zaman()['END'])")
P=${P:-4}
mkdir -p parts
python3 mix.py
for i in $(seq 0 $((P-1))); do
  A=$(python3 -c "print(round($DUR*$i/$P*24)/24)"); Bn=$(python3 -c "print(round($DUR*($i+1)/$P*24)/24)")
  python3 ata.py $A $Bn parts/p$i.mp4 > parts/p$i.log 2>&1 &
done
wait
: > parts/list.txt; for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'" >> parts/list.txt; done
ffmpeg -v error -y -f concat -safe 0 -i parts/list.txt -i ata_mix.wav -c:v copy -c:a aac -b:a 192k -shortest ata.mp4
echo bitti; ffprobe -v error -show_entries format=duration -of csv=p=0 ata.mp4
