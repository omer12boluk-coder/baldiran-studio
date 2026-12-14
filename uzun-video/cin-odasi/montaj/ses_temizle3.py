# Çin Odası v6 ses temizliği (14 Ara, Ömer: "kesimlerde her şey tamamen sessiz, sürekli cut atılmış hissi").
# Fark (ses_temizle2'ye göre): KAPI (gate) YOK. Boşluklar ses_kurgu5'te Ömer'in kendi oda sesiyle dolduruldu;
# burada yalnız hafif gürültü azaltma (afftdn), declick/deesser ve ses-isle.sh uygulanır. Hiçbir yer dijital sessizliğe düşmez.
# Kullanım: python3 ses_temizle3.py <kurgu-dizini>     Çıkış: <dizin>/kurgu-ses-islenmis.m4a
import subprocess, sys
D = sys.argv[1].rstrip('/') + '/'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', D + 'kurgu-ses.wav', '-af',
                'afftdn=nr=10:nf=-58:tn=1,adeclick=w=55:o=75:t=2,deesser=i=0.4:m=0.5:f=0.5,equalizer=f=3200:t=q:w=1.2:g=-1.5',
                '-c:a', 'pcm_s24le', D + 'ses-declick.wav'], check=True)
subprocess.run(['bash', '/mnt/project-files/baldiran/ses-isle.sh', D + 'ses-declick.wav', D + 'kurgu-ses-islenmis.m4a'], check=True)
