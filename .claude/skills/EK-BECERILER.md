# Sonradan eklenen beceriler (5 Aralık 2026, skills.sh'tan bulundu, okunup kontrol edildi, hepsi MIT)

| Beceri | Kaynak (commit) | Bu projede nasıl kullanılır |
|---|---|---|
| higgsfield-youtube-thumbnail | higgsfield-ai/skills (2700040) | Kapak resmi. Beceri Higgsfield **CLI** kurulumu ister (`curl … | sh` + `higgsfield auth login`); burada önce **Higgsfield MCP** ile aynı işi yap, CLI kurulumu Ömer onayıyla. KREDİ HARCAR → önce maliyeti söyle. Yazısız kapak varsayılan; yalan vaat yok. |
| vox-explainer | charlie947/motion-graphics-skills (229022e) | Belgesel anlatım dili (yırtık kâğıt kart, kaynaklı bilgi, 3 sn kanca, her bilgiye kaynak). Beceri tek HTML dosyası önerir; BİZDE çizim Remotion'da (`src/kit.tsx`), renkler kanalınki (lacivert #0e1220, altın #deb25c, krem #efe6d4) — becerideki kırmızı/sarı varsayılanı KULLANMA. |
| youtube-seo | kostja94/marketing-skills (ac823a1) | Başlık, açıklama, etiket. Kanal Türkçe; açıklamada kaynak (kanal kuralı). |
| faster-whisper | theplasmak/faster-whisper (1c8d6a6) | Yayın öncesi ses kontrolü (`small`, `language="tr"`). Kurulum `setup.sh` (PyTorch indirir, büyük). Diarize/HuggingFace gerekmez. |
| ffmpeg | digitalsamba/agent-video-toolkit (8938de1) | Parça render'ları birleştirme (concat), sıkıştırma, ses ayırma. |

Kurulmadı (şişirilmiş/kopya): `*/superpowers/ai-video-generation`, `*/superpowers/youtube-thumbnail-design` — asıl Superpowers ile ilgisiz.
