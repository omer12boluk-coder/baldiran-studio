# Reponun içinde olmayan büyük dosyaları yeniden getirir.
#   python3 getir.py                 -> tabloları (img/*.jpg) ve Satie kayıtlarını (snd_pd/) Wikimedia Commons'tan indirir
#   python3 getir.py --ses KLASOR    -> Ömer'in kayıtlarını KLASOR'den voice/ içine kopyalar (adları voice_map.json'a uyar)
# Görseller ve müzik kamu malı / CC0 (lisansları img/meta.json ve snd_pd/meta.json içinde).
# Ömer'in ses kayıtları ve Epidemic Sound efektleri repoya KONMAZ (repo herkese açık).
import json, os, re, sys, time, shutil, subprocess, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
UA = {'User-Agent': 'BaldiranStudio/1.0 (educational video; public domain art)'}

def get(url, tries=8):
    # Commons çok istek gelince 429 verir; Retry-After'a uyar, giderek daha uzun bekler.
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except Exception as e:
            ra = getattr(e, 'headers', None) and e.headers.get('Retry-After')
            w = int(ra) if ra and ra.isdigit() else 30 * (k + 1)
            print('  tekrar', k + 1, e, f'{w} sn bekleniyor', flush=True); time.sleep(w)
    raise SystemExit('indirilemedi: ' + url)

def thumb_url(x, width=1920):
    # meta.json'daki adresten 1920 piksellik küçük kopya adresini kurar (Commons'un standart boyutları)
    u = x['u'].split('?')[0]
    m = re.match(r'https://(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/(?:thumb/)?([0-9a-f]/[0-9a-f]{2})/([^/]+)', u)
    h, name = m.group(1), m.group(2)
    if x.get('w', 0) <= width: return f'https://upload.wikimedia.org/wikipedia/commons/{h}/{name}'
    url = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h}/{name}/{width}px-{name}'
    if name.lower().endswith(('.tif', '.tiff')): url += '.jpg'
    return url

def tablolar():
    meta = json.load(open('img/meta.json'))
    for k, x in meta.items():
        p = f'img/{k}.jpg'
        if os.path.exists(p) and os.path.getsize(p) > 10000: continue
        b = get(thumb_url(x)); open(p, 'wb').write(b); print('tablo', k, x['lic'], flush=True); time.sleep(6)

def muzik():
    meta = json.load(open('snd_pd/meta.json'))
    titles = '|'.join(v['title'] for v in meta.values())
    q = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', titles=titles, prop='imageinfo', iiprop='url', format='json'))
    pages = json.loads(get(q))['query']['pages'].values()
    src = {p['title']: p['imageinfo'][0]['url'] for p in pages if 'imageinfo' in p}
    for fn, v in meta.items():
        p = 'snd_pd/' + fn
        if os.path.exists(p) and os.path.getsize(p) > 100000: continue
        t = v['title'].replace('_', ' ')
        u = src.get(t) or src.get(v['title'])
        if not u: print('BULUNAMADI', t); continue
        b = get(u); open(p, 'wb').write(b); print('müzik', fn, v['lic'], flush=True); time.sleep(6)

# Ömer'in kayıtları: proje dosyalarındaki ad -> voice_map.json'daki ad
SES = {'omer-kayit-447.m4a': 'omer447.m4a', 'omer-kayit-448.m4a': 'omer448.m4a',
       'omer-kayit-450eq.flac': 'omer450eq.wav', 'omer-kayit-453eq.flac': 'omer453eq.wav'}
def ses(klasor):
    os.makedirs('voice', exist_ok=True)
    for a, b in SES.items():
        s = os.path.join(klasor, a); d = os.path.join('voice', b)
        if not os.path.exists(s): print('yok:', s); continue
        if b.endswith('.wav'): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', s, d], check=True)
        else: shutil.copy(s, d)
        print('ses', d)
    print('Kelime zamanları (voice/w*.json) yoksa: python3 sesli/kayit_ekle.py ile ya da voice/tr2.py ile yeniden çıkar.')

if __name__ == '__main__':
    if '--ses' in sys.argv: ses(sys.argv[sys.argv.index('--ses') + 1])
    else: tablolar(); muzik(); print('TAMAM')
