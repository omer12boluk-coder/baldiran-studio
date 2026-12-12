set -e
cd "$(dirname "$0")"
TOT=$(python3 -c "import json;print(json.load(open('meta.json'))['TOT'])")
BODY=$(python3 -c "import json;print(json.load(open('meta.json'))['body'])")
ffmpeg -y -v error -i cut.mp4 -loop 1 -t $TOT -i end.png -i mix.wav -filter_complex "
[0:v]tpad=stop_mode=clone:stop_duration=4,trim=duration=$TOT,setpts=PTS-STARTPTS,crop=1920:860:0:0,split[a][b];
[a]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.20:saturation=0.75[bg];
[b]scale=1240:-2,crop=1080:ih[fg];
[bg][fg]overlay=0:640,drawbox=x=0:y=640:w=1080:h=3:color=0xDEB25C@0.9:t=fill,drawbox=x=0:y=1194:w=1080:h=3:color=0xDEB25C@0.9:t=fill,ass=caps.ass:fontsdir=../fonts[m];
[1:v]format=rgba,fade=t=in:st=$BODY:d=0.45:alpha=1[e];
[m][e]overlay=0:0:enable='gte(t,$BODY)'[m2];
color=c=0xDEB25C:s=1080x12:r=30,trim=duration=$TOT[pb];
[m2][pb]overlay=x='-W+W*t/$TOT':y=0,format=yuv420p[v]" -map "[v]" -map 2:a -r 30 -c:v libx264 -preset medium -crf 19 -c:a aac -b:a 192k -t $TOT -movflags +faststart short1.mp4
ls -la short1.mp4; echo BITTI
