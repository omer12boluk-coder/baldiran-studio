# Görselleri img/meta.json'daki Commons sayfalarından yeniden indirir (görseller repoda tutulmuyor).
# Müzik: muzik.json'daki sayfalardan elle ya da aynı yolla muz/ klasörüne.
import json, os, urllib.request, urllib.parse, time, subprocess
KOK = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(KOK, 'img')
UA = {'User-Agent': 'BaldiranStudio/1.0 (educational video; free-licensed images)'}
M = json.load(open(os.path.join(IMG, 'meta.json')))
for k, v in M.items():
    fn = os.path.join(IMG, k + '.jpg')
    if os.path.exists(fn): continue
    ad = urllib.parse.unquote(v['sayfa'].split('/wiki/')[1])
    w = 3840 if v['w'] > 3840 else 1920 if v['w'] > 1920 else 960
    u = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(ad[5:]) + f'?width={w}'
    for t in range(5):
        try: open(fn + '.dl', 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()); break
        except Exception as e: print('tekrar', k, e); time.sleep(20 * (t + 1))
    subprocess.run(['convert', fn + '.dl[0]', '-resize', '3000x3000>', '-quality', '90', fn]); os.remove(fn + '.dl'); print('ok', k); time.sleep(5)
