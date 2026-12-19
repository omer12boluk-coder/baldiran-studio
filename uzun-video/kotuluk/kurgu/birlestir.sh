#!/bin/bash
# Açılış (Cabanel, kayıt 1A) + kayıt 1 tek video. Müzik açılıştan kesintisiz devam eder.
cd "$(dirname "$0")"
python3 acilis.py parca > parts/acilis_log.txt 2>&1 &
bash render.sh
wait
MUSIC_OFF=27.9 python3 ses.py
python3 - <<'PY'
import numpy as np, subprocess, wave
SR = 48000
r = subprocess.run(['ffmpeg','-v','error','-i','gymnopedie1.mp3','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
mu = np.frombuffer(r, np.int16).astype(float) / 32768
mu /= np.sqrt(np.mean(mu[:SR*60]**2)) + 1e-9
n = int(27.9*SR); x = mu[:n]; t = np.arange(n)/SR
g = np.interp(t, [0, 2.0, 25.0, 27.9], [0, 0.05, 0.05, 0.028])  # ses yokken biraz açık, sonra kayıt 1 seviyesine iner
x = x*g
w = wave.open('acilis_ses.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((x*32767).astype(np.int16), 2).tobytes()); w.close()
PY
ffmpeg -v error -y -i acilis_parca.mp4 -i k1_video.mp4 -i acilis_ses.wav -i k1_mix.wav -filter_complex \
 "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a][3:a]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-acilis-kayit1.mp4 && echo BIRLESTI
