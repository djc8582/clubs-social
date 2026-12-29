"""Real, free photos for a post: Pexels first (found through Google search by Gemini), then Wikimedia Commons (public domain, CC0 or CC BY, credited in the caption), then the vetted list in photos.json.
Things, places and ordinary people only, never a famous person or a film character. The judge from cover.py has to recognise the post from the cover. An AI picture is only made when no cover passes.
    python bot/stock.py shadow-boxer culture-russo        new photos for these drafts"""
import concurrent.futures as cf, datetime as dt, io, json, os, re, sys, tempfile, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import cover, find, images, photos, post, state
UA = {'User-Agent': 'clubs-social/1.0 (https://github.com/djc8582/clubs-social)'}
BRIEF = '''You are the photo editor of an Instagram page about creative projects. Plan the search for REAL stock photos for this post.
HEADLINE: %s
FACTS: %s
JSON:
"cover": 3 different searches of 3 to 6 words for the cover photo. A stranger who sees only the photo should guess the headline. Concrete things a photographer really shot: who or what, doing what, what light. For a film or show: its world, a place or an object from it, never its actors or characters.
"inside": 2 searches for two smaller photos further on: the work itself, then the people or the place.
"wiki": 1 search for a real, named place or object in the story that an encyclopedia has a photo of, or "" when there is none
"decoys": 5 headlines in the same style, each clearly about a different subject'''
SEARCH = '''Search Google for photo pages on pexels.com: %s
Use searches like "pexels.com photo %s". Give up to 12 addresses of single photos that you really found, one per line, each like https://www.pexels.com/photo/some-words-1234567/ . No AI pictures, no illustrations, no videos. Nothing else.'''


def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()


def pexels(q):
    try: text, urls = find.gemini(SEARCH % (q, q), find.MODELS[::-1], 75)
    except find.NoFinder as e: print('no search:', str(e)[:200]); return []
    return list(dict.fromkeys(int(n) for n in re.findall(r'pexels\.com/(?:[a-z-]+/)?photo/(?:[\w%-]*?-)?(\d{4,9})', text + ' ' + ' '.join(u for u, _ in urls))))[:12]


def commons(q):
    """Public domain, CC0 and CC BY only."""
    if not q: return []
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', format='json', generator='search', gsrsearch=q + ' filetype:bitmap', gsrnamespace=6, gsrlimit=12, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=1600))
    try: r = json.loads(get(u)).get('query', {}).get('pages', {}).values()
    except (OSError, ValueError) as e: print('no commons', type(e).__name__); return []
    out = []
    for p in sorted(r, key=lambda p: p.get('index', 99)):
        i = (p.get('imageinfo') or [{}])[0]; m = i.get('extmetadata', {}); lic = m.get('LicenseShortName', {}).get('value', ''); by = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.get('Artist', {}).get('value', ''))).strip()[:60]
        if not re.match(r'(CC0|Public domain|CC BY \d)', lic) or min(i.get('width', 0), i.get('height', 0)) < 1100: continue
        out.append(dict(id=p['title'], url=i['thumburl'] if i['width'] > i['height'] * 1.9 or i['width'] < 1600 else i['url'] if i.get('size', 9e9) < 12e6 else i['thumburl'], page=i['descriptionurl'], credit='' if lic.startswith(('CC0', 'Public')) else 'Photo: %s, %s, via Wikimedia Commons' % (by or 'unknown', lic)))
    return out[:8]


def fetch(c, tall, tmp):
    from PIL import Image, ImageOps
    try:
        if isinstance(c, int): b = get('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=1080&h=%d&fit=crop' % (c, c, 1350 if tall else 698))
        else: b = get(c['url'])
        im = ImageOps.fit(Image.open(io.BytesIO(b)).convert('RGB'), (1080, 1350 if tall else 698), Image.LANCZOS, centering=(.5, .4)); p = '%s/%s-%d.jpg' % (tmp, re.sub(r'\W', '', str(c if isinstance(c, int) else c['id']))[-50:], tall); im.save(p, quality=90); return p
    except Exception as e: print('gone', c if isinstance(c, int) else c['id'], type(e).__name__)


key = lambda c: str(c) if isinstance(c, int) else c['id']


def best(cands, headline, decoys, tall, used, tmp, need):
    """The highest scoring photo nobody has seen yet, or None."""
    cands = [c for i, c in enumerate(cands) if key(c) not in used and key(c) not in [key(k) for k in cands[:i]]]

    def one(c):
        p = fetch(c, tall, tmp)
        if not p: return None
        try:
            if tall: ok, pts, why = cover.judge(p, headline, decoys); m = re.search(r'subject (\d+), stop (\d+)', why); return (int(m[1]) >= need[0] and int(m[2]) >= need[1] and 'WRONG' not in why and 'wrong:' not in why, pts, why, c)
            v = cover.see(p, cover.SCORE % headline); a, b, w = cover.num(v.get('subject')), cover.num(v.get('stop')), str(v.get('wrong') or '').strip(); return (a >= need[0] and b >= need[1] and not w, a + b, '%d %d %s' % (a, b, w), c)
        except (KeyError, ValueError, OSError, post.NoWriter) as e: print('not judged', key(c), type(e).__name__); return None
    with cf.ThreadPoolExecutor(6) as ex: got = [g for g in ex.map(one, cands) if g]
    for g in sorted(got, key=lambda g: -g[1])[:6]: print('  ', 'PASS' if g[0] else 'no', g[1], key(g[3])[:60], '|', g[2][:170])
    return max((g for g in got if g[0]), key=lambda g: g[1], default=(0, 0, 0, None))[3]


def pictures(headline, facts, used, vetted=(), inside=True):
    """-> [cover, inside, inside]: a Pexels number, a Commons photo, or {'ai': scene} when nothing real fits. None when even that fails. used grows."""
    b = post.ask([{'role': 'user', 'content': BRIEF % (headline, facts)}]); tmp = tempfile.mkdtemp(); print('searches', b.get('cover'), b.get('inside'), b.get('wiki')); two = list(b.get('inside') or [])[:2] if inside else []
    with cf.ThreadPoolExecutor(5) as ex: a = [ex.submit(pexels, q) for q in list(b['cover'])[:3]]; i = [ex.submit(pexels, q) for q in two]; w = ex.submit(commons, b.get('wiki')); a = [x for f in a for x in f.result()]; i = [f.result() for f in i]; w = w.result()
    print('found', len(a), [len(k) for k in i], 'commons', len(w)); out = [best(a + w, headline, b['decoys'], True, used, tmp, (7, 6)) or best(list(vetted)[:12], headline, b['decoys'], True, used, tmp, (7, 6)) or None]; out[0] and used.add(key(out[0]))
    for k in i:
        c = best(k + w, headline, [], False, used, tmp, (5, 5)) or next((v for v in vetted if key(v) not in used), None)
        if c is None: return None
        used.add(key(c)); out.append(c)
    return out


def apply(d, pics):
    """Puts the photos on the slides in order and the credits in the caption."""
    d['caption'] = re.sub(r'\n\nPhoto: [^\n]*via Wikimedia Commons(\nPhoto: [^\n]*)*', '', d['caption']); it = iter(pics); cr = []
    for x in d['slides']:
        if x['type'] not in ('cover', 'photo'): continue
        c = next(it, None)
        if c is None: break
        [x.pop(k, None) for k in ('pexels', 'px', 'photo', 'img', 'ai', 'look', 'commons')]
        if isinstance(c, int): x['pexels'] = c
        elif c.get('ai'): x.update(c)
        else: x['commons'] = c; c['credit'] and cr.append(c['credit'])
    if cr: i = d['caption'].rfind('\n\n['); i = len(d['caption']) if i < 0 else i; d['caption'] = d['caption'][:i] + '\n\n' + '\n'.join(dict.fromkeys(cr)) + d['caption'][i:]
    return d


if __name__ == '__main__':
    s = state.load(); used = set(s.get('photos', {})); day = dt.date.today(); done = {}; bad = []; taken = {}

    def one(n):
        f = os.path.join(ROOT, 'carousel', 'drafts', n + '.json'); d = json.load(open(f)); h = d['slides'][0]['text'].replace('\n', ' ').rstrip('.'); print('=====', h); cult = n.startswith('culture')
        try: p = pictures(h, d['caption'].split('\n\n')[1], used, [] if cult else photos.free(s, ['set', 'camera', 'stage', 'actor', 'band'], day), not cult)
        except (post.NoWriter, KeyError, ValueError) as e: print('stopped', type(e).__name__, str(e)[:200]); p = None
        if not p or p[0] is None: print('NO REAL COVER, kept as it was', n); bad.append(n); return
        if [k for k in p if taken.setdefault(key(k), n) != n]: print('the same photo as another post', n); bad.append(n); return          # never the same photo twice
        json.dump(apply(d, p), open(f, 'w'), indent=1, ensure_ascii=False); print('->', n, [key(k) for k in p], flush=True)
    with cf.ThreadPoolExecutor(5) as ex: list(ex.map(one, sys.argv[1:]))
    print('kept as they were:', bad)
