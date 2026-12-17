import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32)/32768
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(audio, language="en", vad_filter=True)
with open(out, "w") as f:
    for s in segs:
        f.write(f"{int(s.start//60):02d}:{s.start%60:05.2f} {s.text.strip()}\n"); f.flush()
