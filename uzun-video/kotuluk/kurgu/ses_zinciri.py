# Ömer'in sesi için ortak işleme zinciri (bütün bölümler).
# 19 Ara, Ömer: "sesim çok yüksek ve kalın, bariton gibi, kulağı tırmalıyor" -> bas/alt-orta kısıldı, s'ler yumuşatıldı, 1 dB kısık.
CH = ('highpass=f=110,equalizer=f=180:t=q:w=0.9:g=-5,equalizer=f=320:t=q:w=1.2:g=-2.5,equalizer=f=4200:t=q:w=1.5:g=1.5,'
      'deesser=i=0.3,lowpass=f=13000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=1,loudnorm=I=-17:TP=-2:LRA=11')
