#!/bin/bash
# Ömer'in kamera çekimini videoya hazırlar: noir sahnelerle uyumlu renk (koyu gölgeler, soğuk gölge / sıcak ışık,
# düşük doygunluk, vinyet, hafif gren), 1920x1080 / 24 fps kareler + ayrı 48 kHz mono ses.
#   bash kamera_hazirla.sh girdi.mov cikti_klasoru
# Çıktı: cikti_klasoru/kare/00001.jpg... (plan2.py K() çekimi bunu okur) ve cikti_klasoru/ses.wav (eqmatch/qa ile işlenir).
# Dikey çekim gelirse ortadan 16:9 kırpılır; yatay çekilmesi istenir.
set -e
IN="$1"; OUT="$2"; mkdir -p "$OUT/kare"
VF="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24,\
eq=contrast=1.12:brightness=-0.035:saturation=0.78:gamma=0.95,\
colorbalance=rs=-0.03:gs=-0.01:bs=0.05:rh=0.05:gh=0.02:bh=-0.04,\
vignette=angle=PI/4.2,noise=alls=5:allf=t"
ffmpeg -y -loglevel error -i "$IN" -vf "$VF" -q:v 3 "$OUT/kare/%05d.jpg"
ffmpeg -y -loglevel error -i "$IN" -vn -ac 1 -ar 48000 "$OUT/ses.wav"
echo "$(ls "$OUT/kare" | wc -l) kare, ses: $OUT/ses.wav"
