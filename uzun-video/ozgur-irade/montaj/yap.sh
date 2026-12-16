#!/bin/bash
# Bütün videoyu 4 parçada çizer, müziği mikslerek out/ozgur-irade-sessiz.mp4 yapar. (3D klipler önce k3d_yap.sh ile çizilmeli.)
set -e; cd "$(dirname "$0")"; mkdir -p out
T=$(python3 -c "import plan; print(plan.TOTAL)"); P=4
for i in $(seq 0 $((P-1))); do
  a=$(python3 -c "print(round($T*$i/$P*24)/24)"); b=$(python3 -c "print(round($T*($i+1)/$P*24)/24)")
  python3 plan.py render $a $b out/p$i.mp4 &
done; wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'"; done > out/liste.txt
ffmpeg -y -v error -f concat -safe 0 -i out/liste.txt -c copy out/goruntu.mp4
python3 miks.py out/muzik.wav
ffmpeg -y -v error -i out/goruntu.mp4 -i out/muzik.wav -c:v copy -c:a aac -b:a 192k -shortest out/ozgur-irade-sessiz.mp4
echo TAMAM out/ozgur-irade-sessiz.mp4
