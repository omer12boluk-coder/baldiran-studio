#!/bin/bash
# Açılış (Cabanel, kayıt 1A) + kayıt 1 tek video. Müzik açılıştan kesintisiz devam eder.
cd "$(dirname "$0")"
if [ -z "$SADECE_SES" ]; then  # SADECE_SES=1: görüntü hazır, yalnız ses yeniden
  python3 acilis.py parca > parts/acilis_log.txt 2>&1 &
  bash render.sh
  wait
fi
A=$(python3 -c "import k1;print(k1.A_NEW if k1.ZM else 27.9)")
MUSIC_OFF=$A python3 ses.py
A=$A python3 - <<'PY'
# açılış sesi: Ömer'in Kayıt 1A'sı + Gymnopédie (sesin altında kısılır)
import numpy as np, subprocess, wave, os
SR = 48000; A = float(os.environ['A'])
def load(p, *x):
    r = subprocess.run(['ffmpeg','-v','error',*x,'-i',p,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
mu = load('gymnopedie1.mp3'); mu /= np.sqrt(np.mean(mu[:SR*60]**2)) + 1e-9
n = int(A*SR); x = mu[:n]; t = np.arange(n)/SR
vo = load('voice_ak.wav') if os.path.exists('voice_ak.wav') else np.zeros(n); vo = np.pad(vo, (0, max(0, n-len(vo))))[:n]
K = int(0.3*SR); c = np.concatenate([[0], np.cumsum(vo**2)]); ve = np.sqrt(np.maximum(0, (c[K:]-c[:-K])/K)); ve = np.pad(ve, (K//2, n-len(ve)-K//2))
g = np.interp(t, [0, 2.0, A-3, A], [0, 0.026, 0.026, 0.018]) * (1 - 0.5*np.clip(ve/0.05, 0, 1))
y = np.clip(x*g + vo, -1, 1)
w = wave.open('acilis_ses.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((y*32767).astype(np.int16), 2).tobytes()); w.close()
PY
ffmpeg -v error -y -i acilis_parca.mp4 -i k1_video.mp4 -i acilis_ses.wav -i k1_mix.wav -filter_complex \
 "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a][3:a]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" \
 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k kotuluk-acilis-kayit1.mp4 && echo BIRLESTI
