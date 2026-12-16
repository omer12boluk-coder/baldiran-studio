#!/bin/bash
# 3D klipleri sırayla çizer (k3d/<ad>/0001.png...). Var olan kareler atlanır.
cd "$(dirname "$0")"
while read ad sahne sure ev; do
  [ -z "$ad" ] && continue
  echo "== $ad $(date +%T)"; python3 oda3d.py $sahne $sure k3d/$ad "$ev" 1280 8 2>&1 | grep -E "bitti|rror" | tail -2
done <<'L'
bilardo_a bilardo 9 {"rota":0.6,"vur":3.4}
gezegen_a gezegen 11 {}
evren_a evren 12 {"iz":1.0}
tas_a tas 11 {"rota":0.6,"at":3.0,"ucus":4.2}
zar_a zar 9 {"at":0.8,"kalis":2.6}
bilardo_dur bilardo 7 {"mod":"dur","rota":0.4,"vur":1.4}
evren_b evren 9 {"iz":0.5,"bulanik":1}
gezegen_son gezegen 10 {"sondur":5.0,"yakin":1}
paralar_a paralar 10.5 {"dus":0.4}
paralar_b paralar 16 {"cevir":1.0}
libet_c libet_cetvel 9.5 {"ciz":0.2,"ciz_sure":3.0,"hazir":1.2,"karar":2.2,"hareket":3.2,"fark":4.7}
dugme_a dugmeler 20 {"tahmin":6.0,"bas":10.5}
duvar_a duvarlar 16.5 {"sikis":9.5}
yigin_a yigin 9.5 {"ciz":1.0}
L
echo HEPSI_BITTI $(date +%T)
