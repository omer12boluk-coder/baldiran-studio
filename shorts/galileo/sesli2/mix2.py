# Galileo 2. kayıt: işlenmiş ses + Satie (konuşurken kısılır) + ses efektleri, -14 LUFS.
# kullanım: python3 mix2.py ses.m4a zaman.json cikti.wav   (efekt listesi: SFX)
import sys, json, subprocess
V, Z, O = sys.argv[1:4]
SFXD='/mnt/project-files/baldiran/galileo/sfx/'; M='/mnt/project-files/baldiran/galileo/muzik/satie-gnossienne1.ogg'
z=json.load(open(Z)); zh={s['id']:(s['bas'],s['son']) for s in z['satirlar']}; D=z['toplam']
t=lambda s,o: zh[s][0]+(zh[s][1]-zh[s][0])*o
LUFS={'kalem-1':-27.7,'kalem-2':-23.6,'kalem-3':-23.5,'kalem-4':-22.1,'stamp-gavel-01':-18.3,
      'page-turn-compact-01':-21.9,'whoosh-med-low-01':-16.3,'boom-heavy-drawer-tail-01':-15.3}
# (dosya, zaman, hedef ses yüksekliği LUFS) — galileo_tablo3.py olaylarıyla aynı anlar
SFX=[('stamp-gavel-01',t('L1',.53),-22),          # HİÇ SÖYLEMEDİ damgası
     ('kalem-1',t('L3',.35),-25),                  # 1633 · ROMA yazılırken
     ('whoosh-med-low-01',zh['L4'][0]-.35,-31),    # tablo geçişi
     ('whoosh-med-low-01',zh['L6'][0]-.35,-31),
     ('stamp-gavel-01',t('L6',.47),-22),           # KAYITLARDA YOK
     ('stamp-gavel-01',t('L6',.85),-23),           # BİYOGRAFİDE DE YOK
     ('page-turn-compact-01',zh['L7'][0]-.1,-27),  # kitap sayfası
     ('kalem-2',t('L7',.11),-25),                  # 1757 · LONDRA
     ('kalem-4',t('L7',.45),-29),                  # satır vurgusu
     ('kalem-3',t('L7',.80),-25),                  # 115 YIL SONRA
     ('whoosh-med-low-01',zh['L8'][0]-.35,-31),
     ('kalem-1',t('L8',.62),-26),                  # GIORDANO BRUNO · 1600
     ('boom-heavy-drawer-tail-01',[w['bas'] for w in z['kelimeler'] if w['w']=='yakılmıştı.'][0]-.05,-24),
     ('whoosh-med-low-01',zh['L9'][0]-.35,-31),
     ('whoosh-med-low-01',zh['KART'][0]-.35,-33)]
inp=['-i',V,'-i',M]; fc=[]
fc.append(f"[0:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={D},asplit=2[v1][key];[v1]aformat=channel_layouts=stereo[v]")
fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D},asetpts=N/SR/TB,volume=9.9dB,afade=t=in:d=0.8,afade=t=out:st={D-1.6:.2f}:d=1.58[m]")
fc.append("[key]aformat=channel_layouts=stereo[k];[m][k]sidechaincompress=threshold=0.015:ratio=8:attack=30:release=500[md]")
lab=[]
for i,(f,ts,hedef) in enumerate(SFX):
    inp+=['-i',SFXD+f+'.wav']; g=hedef-LUFS[f]
    fc.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.1f}dB,adelay={int(max(0,ts)*1000)}:all=1,apad=whole_dur={D}[e{i}]")
    lab.append(f"[e{i}]")
fc.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0[sfx]")
fc.append("[v][md][sfx]amix=inputs=3:normalize=0,atrim=0:"+str(D)+"[o]")
subprocess.run(['ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le','/tmp/premix2.wav'],check=True)
out=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/premix2.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I=float([l for l in out.splitlines() if l.strip().startswith('I:')][-1].split()[1])
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/premix2.wav','-af',f"volume={-14-I:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=0,atrim=0:{D}",'-ar','48000','-c:a','pcm_s16le',O],check=True)
print(subprocess.run(['ffmpeg','-hide_banner','-i',O,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.splitlines()[-8:])
for f,ts,h in SFX: print(f'{ts:6.2f} {f}')
