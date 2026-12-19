cd "$(dirname "$0")/.."
python3 k3.py 86 90.6 parts/k3t_0.mp4 > parts/k3t_log0.txt 2>&1 &
python3 k3.py 90.6 95.2 parts/k3t_1.mp4 > parts/k3t_log1.txt 2>&1 &
ffmpeg -v error -y -i k3_video.mp4 -t 86 -an -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p parts/k3t_bas.mp4
wait
printf "file 'k3t_bas.mp4'\nfile 'k3t_0.mp4'\nfile 'k3t_1.mp4'\n" > parts/k3t_list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/k3t_list.txt -c copy k3_video_yeni.mp4 && mv k3_video_yeni.mp4 k3_video.mp4
python3 k23_ses.py
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -i k2_video.mp4 -i k2_mix.wav -i k3_video.mp4 -i k3_mix.wav -i k4_video.mp4 -i k4_mix.wav -i k5_video.mp4 -i k5_mix.wav -filter_complex \
 "[0:v][0:a][1:v][2:a][3:v][4:a][5:v][6:a][7:v][8:a]concat=n=5:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-k1-k5.mp4 && echo TAMAM
