cd "$(dirname "$0")/.."
D=$(python3 -c "import k2;print(k2.DUR)")
for i in 0 1 2 3; do a=$(python3 -c "print($D*$i/4)"); b=$(python3 -c "print($D*($i+1)/4)"); python3 k2.py $a $b parts/k2_$i.mp4 > parts/k2_log$i.txt 2>&1 & done; wait
printf "file 'k2_0.mp4'\nfile 'k2_1.mp4'\nfile 'k2_2.mp4'\nfile 'k2_3.mp4'\n" > parts/k2_list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/k2_list.txt -c copy k2_video.mp4
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -i k5_video.mp4 -i k5_mix.wav -i k6_video.mp4 -i k6_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a][7:v][8:a][9:v][10:a]concat=n=6:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k6.mp4 && echo TAMAM
