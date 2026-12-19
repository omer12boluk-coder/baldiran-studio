#!/bin/bash
# K4 (Death Note klibiyle) ve K5'i render et, K2-K5 sesini kur, açılış+K1..K5'i birleştir -> kotuluk-k1-k5.mp4
cd "$(dirname "$0")"; mkdir -p parts
python3 zaman4.py > parts/zaman4.log; python3 zaman5.py > parts/zaman5.log
for K in k4 k5; do
  D=$(python3 -c "import $K;print($K.DUR)")
  for i in 0 1 2 3; do
    a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
    python3 $K.py $a $b parts/${K}_$i.mp4 > parts/${K}_log$i.txt 2>&1 &
  done
  wait
  printf "file '${K}_0.mp4'\nfile '${K}_1.mp4'\nfile '${K}_2.mp4'\nfile '${K}_3.mp4'\n" > parts/${K}_list.txt
  ffmpeg -v error -y -f concat -safe 0 -i parts/${K}_list.txt -c copy ${K}_video.mp4
done
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -i k5_video.mp4 -i k5_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a][7:v][8:a]concat=n=5:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k5.mp4 && echo TAMAM
