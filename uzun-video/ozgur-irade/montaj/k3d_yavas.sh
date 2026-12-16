#!/bin/bash
# Ömer (16 Ara): yavaşlatılan 3D klipler takılıyordu (düşük fps). Gereken sürede, olay zamanları orantılı uzatılarak yeniden çizilir.
cd "$(dirname "$0")"
python3 oda3d.py evren 16.5 k3d/evren_b '{"iz":1.375}' 960 6 2>&1 | grep -E "bitti|rror" | tail -2
python3 oda3d.py zar 16.0 k3d/zar_b '{"at":1.42,"kalis":4.62}' 960 6 2>&1 | grep -E "bitti|rror" | tail -2
echo YAVAS_BITTI $(date +%T)
