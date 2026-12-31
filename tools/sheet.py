"""Finds stock photos for an idea and puts them on one sheet per item, to choose by eye.
    python tools/sheet.py casting-list/five.request out/      the request: {"items": [{"id": "x", "q": ["search", ...]}]}"""
import concurrent.futures as cf, io, json, os, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'bot'))
import stock
from PIL import Image, ImageDraw
d = json.load(open(sys.argv[1])); O = sys.argv[2]; os.makedirs(O, exist_ok=True)


def get(n, w=1080, h=1920):
    try:
        b = stock.get('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=%d&h=%d&fit=crop' % (n, n, w, h)); return Image.open(io.BytesIO(b)).convert('RGB')
    except Exception as e: print('gone', n, type(e).__name__)


for it in d['items']:
    if it.get('photo'): im = get(it['photo']); im and im.save('%s/%s.jpg' % (O, it['id']), quality=92); continue
    with cf.ThreadPoolExecutor(6) as ex: ids = list(dict.fromkeys(n for r in ex.map(stock.pexels, it['q']) for n in r))[:24]
    with cf.ThreadPoolExecutor(8) as ex: got = [(n, im) for n, im in zip(ids, ex.map(lambda n: get(n, 270, 480), ids)) if im]
    s = Image.new('RGB', (8 * 275, (len(got) + 7) // 8 * 510 or 10), 'white'); g = ImageDraw.Draw(s)
    for j, (n, im) in enumerate(got): s.paste(im.resize((270, 480)), (j % 8 * 275, j // 8 * 510)); g.text((j % 8 * 275 + 4, j // 8 * 510 + 484), str(n), fill='black', font_size=20)
    s.save('%s/sheet-%s.jpg' % (O, it['id']), quality=85); print(it['id'], len(got), flush=True)
