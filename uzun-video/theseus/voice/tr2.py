# Kaydı kelime zamanlarıyla yazıya döker (faster-whisper, small, Türkçe).
# Kullanım: python3 voice/tr2.py voice/omer447.m4a voice/w447.json [başka_kayıt çıktı.json ...]
from faster_whisper import WhisperModel
import json, sys, os
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
args = sys.argv[1:]
for src, dst in zip(args[::2], args[1::2]):
    segs, info = m.transcribe(src, language="tr", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=False)
    out = []; txt = []
    for s in segs:
        txt.append(f"[{s.start:.2f}-{s.end:.2f}] {s.text}")
        for w in s.words: out.append((round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)))
        print(txt[-1], flush=True)
    json.dump(out, open(dst, 'w'), ensure_ascii=False)
    open(dst.replace('.json', '.txt'), 'w').write("\n".join(txt))
print("DONE", flush=True)
