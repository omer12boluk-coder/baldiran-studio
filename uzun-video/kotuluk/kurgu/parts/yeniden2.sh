cd "$(dirname "$0")/.."
while ! grep -q "TAMAM\|Error\|Traceback" parts/k6_render.log; do sleep 10; done
python3 zaman5.py > parts/zaman5.log
bash birlestir.sh > parts/birlestir.log 2>&1 &
for K in k2 k5; do
  D=$(python3 -c "import $K;print($K.DUR)")
  for i in 0 1 2 3; do a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)"); python3 $K.py $a $b parts/${K}_$i.mp4 > parts/${K}_log$i.txt 2>&1 & done; wait
  printf "file '${K}_0.mp4'\nfile '${K}_1.mp4'\nfile '${K}_2.mp4'\nfile '${K}_3.mp4'\n" > parts/${K}_list.txt
  ffmpeg -v error -y -f concat -safe 0 -i parts/${K}_list.txt -c copy ${K}_video.mp4
done
wait
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -i k5_video.mp4 -i k5_mix.wav -i k6_video.mp4 -i k6_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a][7:v][8:a][9:v][10:a]concat=n=6:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k6.mp4 && echo TAMAM
