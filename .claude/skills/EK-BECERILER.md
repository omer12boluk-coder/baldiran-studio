# Sonradan eklenen beceriler (5 Aralık 2026, skills.sh'tan bulundu, okunup kontrol edildi, hepsi MIT)

| Beceri | Kaynak (commit) | Bu projede nasıl kullanılır |
|---|---|---|
| higgsfield-youtube-thumbnail | higgsfield-ai/skills (2700040) | Kapak resmi. Beceri Higgsfield **CLI** kurulumu ister (`curl … | sh` + `higgsfield auth login`); burada önce **Higgsfield MCP** ile aynı işi yap, CLI kurulumu Ömer onayıyla. KREDİ HARCAR → önce maliyeti söyle. Yazısız kapak varsayılan; yalan vaat yok. |
| vox-explainer | charlie947/motion-graphics-skills (229022e) | Belgesel anlatım dili (yırtık kâğıt kart, kaynaklı bilgi, 3 sn kanca, her bilgiye kaynak). Beceri tek HTML dosyası önerir; BİZDE çizim Remotion'da (`src/kit.tsx`), renkler kanalınki (lacivert #0e1220, altın #deb25c, krem #efe6d4) — becerideki kırmızı/sarı varsayılanı KULLANMA. |
| youtube-seo | kostja94/marketing-skills (ac823a1) | Başlık, açıklama, etiket. Kanal Türkçe; açıklamada kaynak (kanal kuralı). |
| faster-whisper | theplasmak/faster-whisper (1c8d6a6) | Yayın öncesi ses kontrolü (`small`, `language="tr"`). Kurulum `setup.sh` (PyTorch indirir, büyük). Diarize/HuggingFace gerekmez. |
| ffmpeg | digitalsamba/agent-video-toolkit (8938de1) | Parça render'ları birleştirme (concat), sıkıştırma, ses ayırma. |

Kurulmadı (şişirilmiş/kopya): `*/superpowers/ai-video-generation`, `*/superpowers/youtube-thumbnail-design` — asıl Superpowers ile ilgisiz.

## 16 Aralık 2026 eki (Ömer: "AI slop olmasın, gerekirse beceri bul indir kullan")

| Beceri | Kaynak | Bu projede nasıl kullanılır |
|---|---|---|
| frontend-design | anthropics/skills, `skills/frontend-design` (main, 16 Ara 2026) · Apache 2.0 | Web için yazılmış ama "yapay zekâ işi" görsel tasarımın işaretlerini sayıyor; videodaki ekran yazıları ve kartlar için kontrol listesi olarak kullan: krem kâğıt + kiremit vurgu, siyah zemin + tek parlak vurgu, her yerde BÜYÜK HARF etiket, "A · B · C" orta noktalı künye, "KELİME — parça", her öğede ayrı fırlama efekti → hepsi varsayılan, seçim değil. Kural: cesaret tek yerde (bu videoda cinin altın yazısı), gerisi sade; yazı yalnız bilgi katıyorsa (isim, tarih, gerçek alıntı); çıkmadan önce "bir aksesuar çıkar". |

skills.sh arama servisi bu bulut ortamından erişilemiyor (`npx skills find` boş döner); beceriler GitHub'dan (raw.githubusercontent.com) doğrudan alındı.
