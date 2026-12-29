"""Contact sheets of the last posts of @clubs.create that ask for people, to compare ours with. Reads only. -> `past-look` branch"""
import io, os, re, sys, urllib.request, json
from PIL import Image
sys.path.insert(0, 'bot'); import ig
uid = ig.me('clubs.create')['user_id']; r = ig.call('clubs.create', uid + '/media?fields=id,caption,media_type,timestamp,permalink&limit=60')['data']; os.makedirs('/tmp/look', exist_ok=True); n = 0; info = []
for m in r:
    c = m.get('caption') or ''
    if m['media_type'] != 'CAROUSEL_ALBUM' or not re.search(r'\bseeks?\b|casting|audition|crew call|open call', c[:160], re.I): continue
    k = ig.call('clubs.create', m['id'] + '/children?fields=media_url,media_type')['data']; ims = [Image.open(io.BytesIO(urllib.request.urlopen(x['media_url'], timeout=60).read())).convert('RGB') for x in k if x['media_type'] == 'IMAGE']
    info.append(dict(at=m['timestamp'], link=m['permalink'], size=[i.size for i in ims], caption=c)); w = min(6, len(ims)); o = Image.new('RGB', (w * 545, -(-len(ims) // w) * 680), '#999')
    for i, im in enumerate(ims): o.paste(im.resize((540, 675), 3), (i % w * 545, i // w * 680))
    o.save('/tmp/look/past_%d.jpg' % n, quality=88); n += 1
    for i, im in enumerate(ims[:8]): n == 1 and im.save('/tmp/look/full_%d.jpg' % i, quality=95)
    if n == 6: break
json.dump(info, open('/tmp/look/info.json', 'w'), indent=1, ensure_ascii=False)
