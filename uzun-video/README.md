# Uzun videolar

Yöntemin tamamı: `.claude/skills/baldiran-uzun-video/SKILL.md` (önce onu oku).

| Klasör | Ne |
|---|---|
| `theseus/` | Theseus'un Gemisi (YouTube AvhcztHQWzM, 11 Aralık 2026). Çalışan kodun tamamı: çekim planı, render, ses hizalama, miks, kapak, Shorts. Yeni video için bu klasörü kopyala. |
| `theseus/metin/` | Okuma metni, kayıt blokları, YouTube başlık/açıklama/etiketleri. |
| `cin-odasi/` | Sıradaki video: "Yapay zekâ seni anlıyor mu?" (Searle'ün Çin Odası). Senaryo, kayıt blokları, notlar ve noir sahneler (`anim/`). Ömer'in kaydı bekleniyor. |
| `ozgur-irade/` | Sıradaki video: özgür irade, Laplace'ın cini (14 Aralık 2026). Kayıt blokları, prompter, başlık/kapak fikirleri. Ömer'in kaydı bekleniyor. |
| `ortak/noir/` | Noir silüet animasyon motoru ve figürler (beceri: `.claude/skills/baldiran-noir/`). |
| `cin-odasi/anim/` | Çin Odası'nın noir sahneleri: `python3 ciz.py C22 out.mp4`. |
| `cin-odasi/montaj/` | Çin Odası v3 kurgusu (`plan.py`, `miks.py`, `sfx.json`). Kayıt günü: `cin-odasi/kayit-gunu.md`. |
| `cin-odasi/kapak/` | Kapak betikleri; güncel olan `make9.py` (N1/N2/N3). |
| `cin-odasi/eski-metinler/` | Metnin eski sürümleri (kameralı, v2, hamburgerli). |
| `ses-kurallari.md` | Müzik ve efekt kuralları (güncel tam hâli: `../ses/ses-kurallari.md`). |

Güncel durum ve Ömer'in kuralları: `../HANDOFF.md`.

## Hızlı başlangıç (Theseus'u yeniden üretmek)
```bash
cd uzun-video/theseus
pip install pillow numpy faster-whisper      # ffmpeg de kurulu olmalı
python3 getir.py                             # tablolar + Satie (Wikimedia Commons, kamu malı). Commons çok istekte 10 dk bekletebilir; betik bekler, sonra devam eder.
python3 getir.py --ses <kayıt klasörü>       # Ömer'in kayıtları (repoda yok, claude.ai proje dosyaları: baldiran/theseus/ses/)
python3 voice/tr2.py voice/omer447.m4a voice/w447.json   # her kayıt için kelime zamanları (w448, w450, w453 de)
# Epidemic Sound efektlerini indir -> snd_v7/ (adlar SKILL.md'de)
python3 sesli/vplan.py info
SFXDIR=snd_v7/ bash sesli/build.sh           # -> sesli/theseus_sesli.mp4
```

## Repoda olmayanlar (repo herkese açık)
- Ömer'in ses kayıtları ve kelime zamanları (`voice/`).
- Epidemic Sound efektleri (her video için yeniden indirilir, lisans video başına).
- İndirilen tablolar ve müzik (`getir.py` geri getirir).
- Render çıktıları (`*.mp4`, `parts/`, `seg/`).

## Doğrulandı (12 Aralık 2026)
Temiz bir kopyadan (bulut ortam): tablolar indi, `plan2.py` kareleri doğru çiziyor, kayıtlar + `voice/tr2.py` ile `sesli/vplan.py info` 471 sn (7:51) verdi ve altyazılar sese oturdu. Tam render için yalnız efektlerin yeniden indirilmesi gerekiyor.
