cd "$(dirname "$0")/.."
python3 k5.py 4.5 9.25 parts/k5c_0.mp4 > parts/k5c_log0.txt 2>&1 &
python3 k5.py 9.25 14 parts/k5c_1.mp4 > parts/k5c_log1.txt 2>&1 &
ffmpeg -v error -y -i k5_video.mp4 -t 4.5 -an -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p parts/k5c_bas.mp4 &
ffmpeg -v error -y -ss 14 -i k5_video.mp4 -an -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p parts/k5c_son.mp4 &
wait
printf "file 'k5c_bas.mp4'\nfile 'k5c_0.mp4'\nfile 'k5c_1.mp4'\nfile 'k5c_son.mp4'\n" > parts/k5c_list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/k5c_list.txt -c copy k5_video_yeni.mp4 && mv k5_video_yeni.mp4 k5_video.mp4
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -i k5_video.mp4 -i k5_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a][7:v][8:a]concat=n=5:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k5.mp4 && echo TAMAM
