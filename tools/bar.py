"""The covers of the project posts already on @clubs.create: the standard new covers are held against. Reads only. -> `bar-look` branch"""
import io, os, re, sys, urllib.request
from PIL import Image, ImageDraw
sys.path.insert(0, 'bot'); import ig
uid = ig.me('clubs.create')['user_id']; r = []; after = ''
for _ in range(4):
    g = ig.call('clubs.create', uid + '/media?fields=id,caption,media_type,like_count,media_url&limit=50' + ('&after=' + after if after else '')); r += g['data']; after = g['paging']['cursors']['after'] if 'next' in g.get('paging', {}) else ''
    if not after: break
os.makedirs('/tmp/bar', exist_ok=True); ok = []
for m in r:
    c = m.get('caption') or ''
    if m['media_type'] == 'CAROUSEL_ALBUM' and re.search(r'\bseeks?\b|casting|casts\b|audition|crew call|open call|assembling|looking for', c[:160], re.I) and len(ok) < 40:
        im = Image.open(io.BytesIO(urllib.request.urlopen(m['media_url'], timeout=60).read())).convert('RGB').resize((540, 675), 3); im.save('/tmp/bar/%s.jpg' % m['id'], quality=88); ok.append((m['id'], im))
for n in range(0, len(ok), 20):
    o = Image.new('RGB', (5 * 400, 4 * 520), 'white'); d = ImageDraw.Draw(o)
    for j, (k, im) in enumerate(ok[n:n + 20]): o.paste(im.resize((392, 490), 3), (j % 5 * 400, j // 5 * 520)); d.text((j % 5 * 400 + 4, j // 5 * 520 + 494), k, fill='black', font_size=18)
    o.save('/tmp/bar/sheet-%d.jpg' % (n // 20), quality=85)
