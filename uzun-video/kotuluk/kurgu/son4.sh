#!/bin/bash
# K4'ü render et, K2+K3+K4 sesini yeniden kur, açılış+K1+K2+K3+K4'ü birleştir -> kotuluk-k1-k4.mp4
cd "$(dirname "$0")"; mkdir -p parts
python3 zaman4.py > parts/zaman4.log
D=$(python3 -c "import k4;print(k4.DUR)")
for i in 0 1 2 3; do
  a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
  python3 k4.py $a $b parts/k4_$i.mp4 > parts/k4_log$i.txt 2>&1 &
done
wait
printf "file 'k4_0.mp4'\nfile 'k4_1.mp4'\nfile 'k4_2.mp4'\nfile 'k4_3.mp4'\n" > parts/k4_list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/k4_list.txt -c copy k4_video.mp4
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a]concat=n=4:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k4.mp4 && echo TAMAM
