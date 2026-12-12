#!/bin/bash
# Theseus sesli sürüm: değişen bölümleri yeniden çizer, sesi karıştırır, tek videoda birleştirir.
# Kullanım: bash sesli/build.sh   (hangi klasörden çalıştırılırsa çalıştırılsın)
set -e
cd "$(dirname "$0")/.."
mkdir -p sesli/parts
python3 sesli/vplan.py segs > sesli/segs.txt
: > sesli/todo.txt; : > sesli/list.txt
while read i a b k; do
  f=sesli/parts/$k.mp4; echo "file 'parts/$k.mp4'" >> sesli/list.txt
  [ -s "$f" ] || echo "$a $b $f" >> sesli/todo.txt
done < sesli/segs.txt
echo "çizilecek bölüm: $(wc -l < sesli/todo.txt)  $(date +%T)"
xargs -P 4 -L 1 sh -c 'python3 sesli/vplan.py render "$0" "$1" "$2.tmp.mp4" && mv "$2.tmp.mp4" "$2" && echo "bitti $2 $(date +%T)"' < sesli/todo.txt
ffmpeg -y -v error -f concat -safe 0 -i sesli/list.txt -c copy sesli/video.mp4
python3 sesli/vmix.py
I=$(ffmpeg -hide_banner -i sesli/mix.wav -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-15-($I),2))"); echo "mix $I LUFS, kazanç $G dB"
ffmpeg -y -v error -i sesli/video.mp4 -i sesli/mix.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,alimiter=limit=0.89:level=false" -c:a aac -b:a 192k -shortest sesli/theseus_sesli.mp4
ls -la sesli/theseus_sesli.mp4; echo HAZIR $(date +%T)
