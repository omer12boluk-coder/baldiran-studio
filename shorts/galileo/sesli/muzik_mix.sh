#!/bin/bash
# Galileo: işlenmiş ses + Satie Gnossienne 1 (kamu malı), ses konuşurken müzik kısılır
# kullanım: muzik_mix.sh ses.m4a muzik.ogg muzik_kazanc_dB cikti.wav
set -e
V="$1"; M="$2"; G="$3"; O="$4"; D=59.48
FC="[0:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur=$D,asplit=2[v1][key];[v1]aformat=channel_layouts=stereo[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:$D,asetpts=N/SR/TB,volume=${G}dB,afade=t=in:d=0.8,afade=t=out:st=57.9:d=1.58[m];[key]aformat=channel_layouts=stereo[k];[m][k]sidechaincompress=threshold=0.015:ratio=8:attack=30:release=500[md];[v][md]amix=inputs=2:normalize=0"
ffmpeg -loglevel error -y -i "$V" -i "$M" -filter_complex "$FC[o]" -map "[o]" -c:a pcm_s24le /tmp/premix.wav
I=$(ffmpeg -hide_banner -i /tmp/premix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
GAIN=$(python3 -c "print(-14.0-($I))")
ffmpeg -loglevel error -y -i /tmp/premix.wav -af "volume=${GAIN}dB,alimiter=limit=0.84:attack=5:release=50:level=0,atrim=0:$D" -ar 48000 -c:a pcm_s16le "$O"
ffmpeg -hide_banner -i "$O" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
