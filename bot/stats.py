"""How the posts on both accounts are doing and what people wrote under them -> clubs.json on the `stats` branch, which the dashboard reads.
Only reads, never answers. The file is public, so no names or handles of the people who commented are in it."""
import datetime as dt, io, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import ig, state
REEL = 'views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time'; POST = 'views,reach,likes,comments,shares,saved,follows'
KEYS = {'saved': 'saves', 'ig_reels_avg_watch_time': 'watch'}


def numbers(a, m):
    for want in (REEL if m.get('media_product_type') == 'REELS' else POST, 'views,reach,likes,comments,shares,saved'):
        try: r = ig.call(a, m['id'] + '/insights?metric=' + want)['data']
        except ig.IG as e: err = str(e); continue
        out = {KEYS.get(x['name'], x['name']): (x.get('values') or [{}])[0].get('value') for x in r}
        if out.get('watch') is not None: out['watch'] = round(out['watch'] / 1000, 1)
        return out
    print(a, m['id'], 'no numbers:', err[:160]); return {k: v for k, v in (('likes', m.get('like_count')), ('comments', m.get('comments_count'))) if v is not None}


def clean(t): return re.sub(r'\s*@[\w.]+\s*', ' ', re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d ().-]{7,}\d', '…', t or '')).strip()[:400]


def thumb(m, folder):
    """A small copy: Instagram's own picture links stop working and may not be shown on other sites."""
    from PIL import Image, ImageOps
    u = m.get('thumbnail_url') or (m.get('media_url') if m['media_type'] != 'VIDEO' else '')
    try: ImageOps.fit(Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())).convert('RGB'), (128, 160)).save(os.path.join(folder, m['id'] + '.jpg'), quality=80); return True
    except Exception as e: print('no picture', m['id'], type(e).__name__); return False


def name(x): return x.get('title') or (x.get('caption') or '').strip().split('\n')[0][:110] or x['id']


def main(out):
    folder = os.path.dirname(os.path.abspath(out))
    s = state.load(); q = {str(x.get('media')): x for x in s['queue'] if x.get('media')}; acc = []; posts = []; said = []
    for a in ig.ACCOUNTS:
        try: me = ig.call(a, 'me?fields=user_id,username,followers_count,media_count'); med = ig.call(a, me['user_id'] + '/media?fields=id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink,thumbnail_url,media_url&limit=30')['data']
        except ig.IG as e: print(a, e); acc.append(dict(handle=a, error='Instagram did not answer')); continue
        acc.append(dict(handle=a, followers=me.get('followers_count'), posts=me.get('media_count'))); have = {m['id'] for m in med}
        for k, x in q.items():                                               # trial reels may be missing from the normal list
            if x['account'] == a and k not in have:
                try: med.append(ig.call(a, k + '?fields=id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink,thumbnail_url'))
                except ig.IG as e: print('not read', x['id'], str(e)[:100])
        for m in med:
            mine = q.get(m['id'], {}); title = mine.get('title') or (m.get('caption') or '').split('\n')[0][:110]
            posts.append(dict(id=m['id'], a=a, t=m['timestamp'], title=title, kind='trial reel' if mine and mine.get('style') != 'carousel' else 'reel' if m.get('media_product_type') == 'REELS' else 'carousel' if m['media_type'] == 'CAROUSEL_ALBUM' else 'photo', auto=bool(mine), link=m.get('permalink'), pic=thumb(m, folder), m=numbers(a, m)))
            if m.get('comments_count'):
                c, after = [], ''
                try:
                    for _ in range(8):
                        g = ig.call(a, m['id'] + '/comments?fields=text,timestamp,like_count,from,replies{from}&limit=50' + ('&after=' + after if after else '')); c += g.get('data', []); after = ((g.get('paging') or {}).get('cursors') or {}).get('after', '')
                        if not after or 'next' not in g['paging']: break
                except ig.IG as e: print('comments', m['id'], str(e)[:160])
                asks = 0
                for x in c:
                    if (x.get('from') or {}).get('username', '').lower() in ig.ACCOUNTS: continue
                    txt = clean(x.get('text'))
                    if not txt: continue
                    if re.fullmatch(r'\W*(please )?(cr[eé]ate?[sd]?|crest|link)( please| pls)?\W*', txt, re.I): asks += 1; continue          # 'comment CREATE' for the link
                    said.append(dict(id=x['id'], a=a, t=x['timestamp'], text=txt, likes=x.get('like_count') or 0, answered=any((r.get('from') or {}).get('username', '').lower() == a for r in (x.get('replies') or {}).get('data', [])), post=title, link=m.get('permalink')))
                posts[-1]['asks'] = asks
    nxt = [dict(id=x['id'], a=x['account'], t=x['slot'], title=name(x), kind='carousel' if x.get('style') == 'carousel' else 'trial reel') for x in s['queue'] if x['status'] in ('new', 'approved', 'waiting', 'posting')]
    bad = [dict(id=x['id'], a=x['account'], t=x['slot'], title=name(x)) for x in s['queue'] if x['status'] in ('failed', 'unsure', 'held')]
    d = dict(generated=dt.datetime.now(dt.timezone.utc).isoformat()[:19] + 'Z', accounts=acc, posts=sorted(posts, key=lambda p: p['t'], reverse=True), comments=sorted(said, key=lambda c: c['t'], reverse=True)[:150], next=sorted(nxt, key=lambda p: p['t']), failed=bad)
    json.dump(d, open(out, 'w'), ensure_ascii=False, separators=(',', ':')); print('posts', len(posts), 'with views', sum('views' in p['m'] for p in posts), 'comments', len(said), 'next', len(nxt))


if __name__ == '__main__': main(sys.argv[1])
