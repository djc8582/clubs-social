"""Contact sheets of the Pexels numbers in tools/look.txt, so photos are seen before they are used. -> `photo-look` branch"""
import io, os, sys, urllib.request
from PIL import Image, ImageDraw
ids = [int(x) for x in open('tools/look.txt').read().split()]; os.makedirs('/tmp/look', exist_ok=True); ok = []
for i in ids:
    try: ok.append((i, Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=320&h=400&fit=crop' % (i, i), headers={'User-Agent': 'Mozilla/5.0 (clubs-social)'}), timeout=60).read())).convert('RGB').resize((320, 400))))
    except Exception as e: print('gone', i, type(e).__name__)
for n in range(0, len(ok), 24):
    o = Image.new('RGB', (6 * 324, 4 * 424), 'white'); d = ImageDraw.Draw(o)
    for k, (i, im) in enumerate(ok[n:n + 24]): x, y = k % 6 * 324, k // 6 * 424; o.paste(im, (x, y)); d.text((x + 5, y + 405), str(i), fill='black', font_size=17)
    o.save('/tmp/look/%d.jpg' % (n // 24), quality=85)
