# img/meta.json'daki Commons dosyalarını indirir (görseller repoya girmez).
import json, os, sys, time, urllib.request, urllib.parse, subprocess
KOK = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(KOK, 'img')
UA = {'User-Agent': 'BaldiranStudio/1.0 (educational video)'}
M = json.load(open(os.path.join(IMG, 'meta.json')))
for k, v in M.items():
    fn = os.path.join(IMG, k + '.jpg')
    if os.path.exists(fn): continue
    u = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(v['dosya'])
    for t in range(4):
        try:
            open(fn + '.dl', 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()); break
        except Exception as e:
            print('tekrar', k, e); time.sleep(30 * (t + 1))
    if os.path.exists(fn + '.dl') and os.path.getsize(fn + '.dl') > 5000:
        subprocess.run(['convert', fn + '.dl[0]', '-resize', '3000x3000>', '-quality', '90', fn]); os.remove(fn + '.dl'); print('ok', k)
    time.sleep(12)
