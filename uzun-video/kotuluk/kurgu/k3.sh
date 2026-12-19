#!/bin/bash
# Kayıt 3'ü render et, kotuluk-k1-k2.mp4'ün sonuna ekle -> kotuluk-k1-k3.mp4
cd "$(dirname "$0")"; mkdir -p parts
D=$(python3 -c "import k3;print(k3.DUR)")
for i in 0 1 2 3; do
  a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
  python3 k3.py $a $b parts/r$i.mp4 > parts/rlog$i.txt 2>&1 &
done
wait
printf "file 'r0.mp4'\nfile 'r1.mp4'\nfile 'r2.mp4'\nfile 'r3.mp4'\n" > parts/rlist.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/rlist.txt -c copy k3_video.mp4
python3 k3_ses.py
ffmpeg -v error -y -i k3_video.mp4 -i k3_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest k3_tam.mp4
ffmpeg -v error -y -i kotuluk-k1-k2.mp4 -i k3_tam.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k3.mp4 && echo TAMAM
