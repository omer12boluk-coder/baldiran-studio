#!/bin/bash
# Açılış + K1 + K2 + K3 (Ömer'in sesiyle) -> kotuluk-k1-k3.mp4
# SADECE_SES=1 ise açılış/K1 görüntüsü yeniden çizilmez.
cd "$(dirname "$0")"; mkdir -p parts
python3 zaman2.py > parts/zaman2.log
bash birlestir.sh
for P in k2 k3; do
  D=$(python3 -c "import $P;print($P.DUR)")
  for i in 0 1 2 3; do
    a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)")
    python3 $P.py $a $b parts/${P}_$i.mp4 > parts/${P}_log$i.txt 2>&1 &
  done
  wait
  printf "file '${P}_0.mp4'\nfile '${P}_1.mp4'\nfile '${P}_2.mp4'\nfile '${P}_3.mp4'\n" > parts/${P}_list.txt
  ffmpeg -v error -y -f concat -safe 0 -i parts/${P}_list.txt -c copy ${P}_video.mp4
done
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k3.mp4 && echo TAMAM
