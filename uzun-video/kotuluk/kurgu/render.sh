#!/bin/bash
# k1 videosunu 4 parçada paralel render eder, birleştirir
cd "$(dirname "$0")"; mkdir -p parts
D=$(python3 -c "import k1;print(k1.DUR)")
for i in 0 1 2 3; do
  a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
  python3 k1.py $a $b parts/p$i.mp4 > parts/log$i.txt 2>&1 &
done
wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > parts/list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/list.txt -c copy k1_video.mp4 && echo RENDER_OK
