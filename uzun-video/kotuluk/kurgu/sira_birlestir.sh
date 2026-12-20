# Voided Thoughts sırasıyla tam video (sira.py sesi). Çıktı: kotuluk-sira.mp4
set -e; cd "$(dirname "$0")"
python3 sira.py
X="-c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -r 24 -an"
ffmpeg -v error -y -i k8_video.mp4 -t 83.916667 $X parts/k8a.mp4
ffmpeg -v error -y -ss 83.916667 -i k8_video.mp4 $X parts/k8b.mp4
ffmpeg -v error -y -i kotuluk-acilis-kayit1.mp4 -vn -ar 48000 -ac 2 parts/a1.wav
ffmpeg -v error -y -i parts/a1.wav -i parts/sira_a.wav -filter_complex "concat=n=2:v=0:a=1" parts/sira_tam_a.wav
printf "file '../kotuluk-acilis-kayit1.mp4'\nfile '../k2_video.mp4'\nfile '../k3_video.mp4'\nfile '../k4_video.mp4'\nfile '../k5_video.mp4'\nfile '../k7_video.mp4'\nfile 'k8a.mp4'\nfile '../k6_video.mp4'\nfile 'k8b.mp4'\n" > parts/sira_v.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/sira_v.txt -i parts/sira_tam_a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k kotuluk-sira.mp4 && echo TAMAM
