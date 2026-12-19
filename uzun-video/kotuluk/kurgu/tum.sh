#!/bin/bash
# Açılış + Kayıt 1 + Kayıt 2 (ferah tarz) -> kotuluk-k1-k2.mp4
cd "$(dirname "$0")"; mkdir -p parts
[ "$1" = "k2" ] || bash birlestir.sh  # "bash tum.sh k2": sadece Kayıt 2 yeniden
D=$(python3 -c "import k2;print(k2.DUR)")
for i in 0 1 2 3; do
  a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
  python3 k2.py $a $b parts/q$i.mp4 > parts/qlog$i.txt 2>&1 &
done
wait
printf "file 'q0.mp4'\nfile 'q1.mp4'\nfile 'q2.mp4'\nfile 'q3.mp4'\n" > parts/qlist.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/qlist.txt -c copy k2_video.mp4
python3 k2_ses.py
ffmpeg -v error -y -i k2_video.mp4 -i k2_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest k2_tam.mp4
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_tam.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k2.mp4 && echo TAMAM
