# Kayıt 1 görsel kaynakları (açıklamaya girecek)

Deprem klipleri Wikimedia Commons'tan; üst etiketler ve logolar kırpıldı. Dosyalar `klip/` (git'e girmez), künye `klip/kaynak.tsv`.

| Klip | Commons dosyası | Lisans |
|---|---|---|
| A_uydu | Earthquakes Cause Power Outages in Türkiye (CIRA 2023-02-07 - nolabels).webm | Kamu malı (NOAA/NESDIS, CSU/CIRA) |
| D_genis, E_kepce, F_araba (v3'te kullanılanlar) | İskenderun'da Deprem Nedeniyle Yıkım.webm | Kamu malı (VOA Türkçe) |

- `G_insanlar` KULLANILMAZ: 1-7. saniyede enkaz altında bir ölünün eli görünüyor.
- Açılış: Alexandre Cabanel, Düşmüş Melek (L'Ange déchu), 1847, Musée Fabre. Commons: Alexandre_Cabanel_-_Fallen_Angel.jpg, kamu malı.
- Müzik: Erik Satie, Gnossienne 1 (Commons: Satie_-_Gnossienne_1.ogg), kamu malı. Yedek: Gymnopédie 1.
- Ortam sesi: Gaziantep VOA klibinin (kamu malı) sesi; görüntüsü dikey olduğu için v3'te kullanılmıyor.
- Kapaktaki iblis minyatürü: kaynağı henüz doğrulanmadı (README), videoda yok.
- Türkiye sınırı: johan/world.geo.json (Natural Earth türevi, kamu malı).
- Efektler kodla üretildi (`ses.py`); gerçek ortam sesi B, C ve E kliplerinden.

## Ses efektleri (Epidemic Sound, Higgsfield üzerinden, 19 Aralık 2026 — video başına yeniden indirilir, `sfx/` repoya konmaz)
- whoosh: Swooshes, Whoosh, Softs · hit: Swooshes, Whoosh, Soft Hit, Short · clock: Clocks, Tick, Old Alarm Clock Ticking
- quake: Natural Disaster, Earthquake, Tremor, Rumble · crack: Ice, Break, Ice Crack Medium · marker: Marker Pen, Scribble On Cardboard Sheet, Short
- pencil: Pencil, Draw, Rub On Paper 02 · riser: Designed, Riser, Transition, Reverse, Eerie, Fast, Short · heart: Human, Heartbeat, Cinematic, 58 BPM
- paper: Document, Thick, Many Pages, Slide On Table 02 · type: Typewriter, Old, Hermes, Typing 03 · hall: Ambience, Room Tone, Empty Hall, Deep 02

## Koyu tarz denemesi (18 Aralık 2026) — gerçek uydu görselleri
- "Dark Nights in Antakya" (4 ve 8 Şubat 2023 gece ışıkları), NASA Earth Observatory / NASA SVS 31224, Black Marble — kamu malı. Wikimedia Commons: File:Dark Nights in Antakya (SVS31224).tiff → `gorsel/antakya_gece.jpg`
- Türkiye gece ışıkları, NASA Black Marble (VIIRS, 2016), NASA GIBS üzerinden — kamu malı → `gorsel/bm_turkiye.jpg`, `gorsel/bm_zoom.jpg`
