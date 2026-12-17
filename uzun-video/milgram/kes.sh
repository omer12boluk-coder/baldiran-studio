#!/bin/bash
# kaynak baslangic sure ses(on/off) etiket
set -e
S=/tmp/claude-0/s/357041788777/scratchpad/milgram
F=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
i=0
while IFS='|' read -r src ss dur snd lab; do
  [ -z "$src" ] && continue
  i=$((i+1)); o=$S/test/parts/p$(printf %02d $i).mp4
  vf="scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1,drawtext=fontfile=$F:text='$lab':x=20:y=20:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8"
  if [ "$snd" = on ]; then
    ffmpeg -nostdin -v error -y -ss $ss -t $dur -i $S/src/$src -vf "$vf" -af "aresample=48000,aformat=channel_layouts=stereo" -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 160k $o
  else
    ffmpeg -nostdin -v error -y -ss $ss -t $dur -i $S/src/$src -f lavfi -t $dur -i anullsrc=r=48000:cl=stereo -map 0:v -map 1:a -vf "$vf" -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 160k -shortest $o
  fi
  echo "file '$o'" >> $S/test/list.txt
done < $S/kod/kesitler.txt
