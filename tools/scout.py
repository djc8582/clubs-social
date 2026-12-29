"""Contact sheets of free photos of things and places (no famous people): Unsplash pages by id, and Openverse searches limited to CC0 / public domain. tools/scout.json -> `scout` branch"""
import io, json, os, urllib.parse, urllib.request
from PIL import Image, ImageDraw
UA = {'User-Agent': 'clubs-social/1.0 (contact sheets)'}; get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read(); os.makedirs('/tmp/scout', exist_ok=True); keep = {}; want = json.load(open('tools/scout.json'))
for k, u in want.pop('take', {}).items(): im = Image.open(io.BytesIO(get(u))).convert('RGB'); im.thumbnail((3000, 3000)); im.save('/tmp/scout/take-%s.jpg' % k, quality=93)          # the chosen ones, full size
for name, w in want.items():
    c = [('u:' + i, 'https://unsplash.com/photos/%s/download?force=true&w=1600' % i, 'https://unsplash.com/photos/' + i) for i in w.get('unsplash', [])]
    for q in w.get('search', []):
        try: r = json.loads(get('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=q, license='cc0,pdm', page_size=20))))['results']
        except Exception as e: print('search failed', q, e); continue
        print(q, len(r)); c += [('o:' + x['id'][:8], x['url'], x['foreign_landing_url']) for x in r if min(x.get('width') or 0, x.get('height') or 0) >= 1000]
    for q in w.get('pexels', []): import sys; sys.path.insert(0, 'bot'); import stock; c += [('%d' % i, 'https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=900' % (i, i), 'https://www.pexels.com/photo/%d/' % i) for i in stock.pexels(q)]
    ok = []
    for k, u, page in c:
        try: ok.append((k, Image.open(io.BytesIO(get(u))).convert('RGB'))); keep[k] = [u, page, ok[-1][1].size]
        except Exception as e: print('no', k, u[:90], type(e).__name__, e)
    for n in range(0, len(ok), 18):
        o = Image.new('RGB', (6 * 324, 3 * 344), 'white'); d = ImageDraw.Draw(o)
        for j, (k, im) in enumerate(ok[n:n + 18]): x, y = j % 6 * 324, j // 6 * 344; im = im.copy(); im.thumbnail((318, 318)); o.paste(im, (x, y)); d.text((x + 4, y + 320), k, fill='black', font_size=17)
        o.save('/tmp/scout/%s-%d.jpg' % (name, n // 18), quality=85)
json.dump(keep, open('/tmp/scout/list.json', 'w'), indent=1)
