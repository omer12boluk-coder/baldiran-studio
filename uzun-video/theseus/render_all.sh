#!/bin/bash
cd "$(dirname "$0")"; mkdir -p parts
for i in 0 1 2 3 4 5 6 7 8; do
  a=$((i*60)); b=$(((i+1)*60)); [ $b -gt 503 ] && b=503
  f=parts/p$i.mp4
  [ -s $f.done ] && continue
  python3 -u plan2.py render $a $b $f >> parts/log.txt 2>&1 && echo ok > $f.done
  echo "chunk $i done $(date +%T)" >> parts/log.txt
done
echo ALLDONE >> parts/log.txt
