"""Keeps the captions already posted on @clubs.create in data/posted.json, so a project is never used for a second carousel. `show` prints times and numbers."""
import ig, os, sys, zoneinfo, datetime as dt, json, urllib.parse
uid = ig.me('clubs.create')['user_id']; out = []; after = ''
for _ in range(6):
    r = ig.call('clubs.create', uid + '/media?fields=id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink&limit=50' + ('&after=' + after if after else '')); out += r['data']; after = (r.get('paging', {}).get('cursors') or {}).get('after', '')
    if not after or 'next' not in r.get('paging', {}): break
json.dump([(m.get('caption') or '')[:900] for m in out], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'posted.json'), 'w'), indent=0, ensure_ascii=False)
for m in out if 'show' in sys.argv else []:
    t = dt.datetime.strptime(m['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(zoneinfo.ZoneInfo('America/New_York'))
    print('POST', t.strftime('%Y-%m-%d %a %H:%M'), m['media_type'][:8], m.get('like_count'), m.get('comments_count'), json.dumps((m.get('caption') or '')[:700], ensure_ascii=False))
