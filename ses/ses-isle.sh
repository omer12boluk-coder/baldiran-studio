#!/usr/bin/env bash
# Baldıran: Ömer'in ses kaydını müzik/video ile birleştirmeden ÖNCE işler.
# Kullanım: ses-isle.sh <kayit.m4a|.wav|.flac> [cikis.m4a]
# Orijinale dokunmaz; çıkış ayrı dosya (varsayılan: <ad>-islenmis.m4a). iPhone "Kayıpsız" ALAC .m4a dahil ffmpeg'in okuduğu her formatı alır.
set -euo pipefail
IN="$1"; OUT="${2:-${IN%.*}-islenmis.m4a}"
[ "$(realpath -m "$IN")" = "$(realpath -m "$OUT")" ] && { echo "Çıkış orijinalin üzerine yazamaz"; exit 1; }
PRE='highpass=f=80,equalizer=f=300:t=q:w=1:g=-3,equalizer=f=4000:t=q:w=1:g=4,highshelf=f=8000:g=2,acompressor=threshold=-20dB:ratio=3:attack=10:release=150:makeup=2'
# loudnorm iki geçişli: önce ölç, sonra ölçülen değerlerle uygula (hedefi tam tutturur)
J=$(ffmpeg -hide_banner -nostats -i "$IN" -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -hide_banner -loglevel error -y -i "$IN" -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=7:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 -c:a aac -b:a 192k "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):" | tail -3
echo "Çıkış: $OUT"
