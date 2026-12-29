"""Real, free photos for a post: Pexels first (found through Google search by Gemini), then Wikimedia Commons (public domain, CC0 or CC BY, credited in the caption), then the vetted list in photos.json.
Things, places and ordinary people only, never a famous person or a film character. The judge from cover.py has to recognise the post from the cover. An AI picture is only made when no cover passes.
    python bot/stock.py shadow-boxer culture-russo        new photos for these drafts"""
import base64, concurrent.futures as cf, datetime as dt, io, json, os, re, sys, tempfile, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import cover, find, images, photos, post, state
UA = {'User-Agent': 'clubs-social/1.0 (https://github.com/djc8582/clubs-social)'}
BRIEF = '''You are the photo editor of an Instagram page about creative projects. Plan the search for REAL stock photos for this post.
HEADLINE: %s
FACTS: %s
JSON:
"cover": 6 different searches of 3 to 6 words for the cover photo. Our covers look like stills from a good film: a PLACE with atmosphere (the Empire State Building at sunset, palm trees on a Palm Beach street, a neon street in the rain, an empty school corridor), or ONE striking shape (a singer's silhouette in smoke, a man in front of a fire). One strong colour, strong light, depth, emptiness around the subject. Never literal: no people posing with instruments or scripts, no rehearsals, meetings, studios, cameras, clapperboards or microphone close-ups.
  At least 3 of the 6 are about the city, state or place in the headline at its most cinematic (time of day, weather, light, neon). The others are one bold image for the mood or genre: for music a silhouette, a crowd in coloured light, a neon club street; for comedy something slightly absurd in a beautiful place. For a film or show: a place from its world, never its actors or characters.
"inside": 2 searches for two smaller photos further on: the work itself, then the people or the place.
"wiki": 1 search for a real, named place or object in the story that an encyclopedia has a photo of, or "" when there is none
"decoys": []'''
SEARCH = '''Search Google for photo pages on pexels.com: %s
Use searches like "pexels.com photo %s". Give up to 12 addresses of single photos that you really found, one per line, each like https://www.pexels.com/photo/some-words-1234567/ . No AI pictures, no illustrations, no videos. Nothing else.'''


BAR = '''Picture 1 is a grid of covers from our Instagram page: the standard. Picture 2 is a new photo that may become the cover of: "%s"
The headline goes over its lower 40%% later. Judge like a tough art director who protects the look of this page. Most stock photos fail.
JSON:
"level": 0-10, would it sit in that grid as one of the BEST covers (9: yes, better than most of them; 7: fits without being noticed as weaker; 5: ordinary stock photo; 3: dull, cluttered or posed)
"fit": 0-10, does the place, mood or subject suit the headline (8: right place or clearly the right mood; 5: neutral; 2: wrong place or wrong mood)
"direct": 0-10, does the photo itself show what the headline is about: its subject, its activity or the exact place it names (9: a subway train for a subway film, Radio City at night for a New York band; 4: only the mood or the state fits, like a flamingo for a Florida comedy group or a man on stairs for a boxing film)
"upper": 0-10, is there something strong in the upper 60%% of the picture
"wrong": a real problem only: a famous face, a film character, a wrong city that people would recognise, big readable words or a brand that take over, a watermark, looks AI-made, blurry. Else ""
"sees": the photo in one sentence'''


FILM = ('A still from a real independent film, shot on 35mm film with available light. Natural film grain, soft contrast, slightly underexposed, deep shadows, one dominant colour, a lot of empty space around one clear subject in the upper half, the lower third plain and dark. '
        'Real skin, real worn clothes, real imperfect places. Not glossy, not sharpened, not HDR, no perfect faces, nobody looks at the camera. Ordinary unknown people. No text, letters, logos, watermarks, famous people or existing film characters.')


def bar(path, headline):
    """-> (passed, points, note): held against our own covers (bar.jpg)."""
    from PIL import Image
    pic = lambda p, side: (lambda im, b: (im.thumbnail((side, side)), im.save(b, 'JPEG', quality=88), {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()}})[2])(Image.open(p).convert('RGB'), io.BytesIO())
    v = post.ask([{'role': 'user', 'content': [{'type': 'text', 'text': BAR % headline}, pic(os.path.join(HERE, 'bar.jpg'), 1500), pic(path, 900)]}]); l, f, u, w = cover.num(v.get('level')), cover.num(v.get('fit')), cover.num(v.get('upper')), str(v.get('wrong') or '').strip()
    dr = cover.num(v.get('direct')); return l >= 7 and f >= 7 and dr >= 8 and 2 * l + f + u >= 29 and not w, 2 * l + f + u + dr - 6 * bool(w), 'level %d, fit %d, direct %d, upper %d%s | %s' % (l, f, dr, u, ', wrong: ' + w if w else '', v.get('sees', ''))


SCENES = '''You are the director of photography of a good independent film. Write 3 different single images for the cover of this post, best first.
HEADLINE: %s
FACTS: %s
Each is 35 to 55 words, literal and specific: who, doing what, where, what light and colour. It shows the subject of the headline directly (the boxer, the band, the city), in one real place, with ONE clear idea you understand in a second. A comedy has a quiet visual joke played completely straight. A named city or state is recognisable.
Good ones we used: "A skinny boxer in a robe too big for him throws a clumsy jab on an empty New York rooftop at night; one lamp throws his shadow on the brick wall behind him, gigantic, like a champion." / "A person in a cheap baggy alligator costume, holding a briefcase, waits alone at a bus stop on a palm-lined Florida road at sunset." / "A man in a rumpled suit sits at a small kitchen table with a coffee in the middle of an empty New York avenue at dawn." / "A singer with a guitar as a black silhouette against blazing red light and smoke in a tiny packed basement club."
Do not copy these. No cameras, film crews, scripts or rehearsals unless the post is about them. Never famous people, film characters, logos or readable text.
JSON: "scenes": [3 strings]'''


def made(headline, facts, s, day):
    """-> the scene of an AI cover that passed, or None. One picture at a time, three at most (about 5 cents each)."""
    for sc in post.ask([{'role': 'user', 'content': SCENES % (headline, facts)}])['scenes'][:3]:
        p = images.make(sc, 'cover', images.NEW, s, day, FILM); ok, pts, why = bar(p, headline); print('AI cover', 'PASS' if ok else 'no', why, '|', sc[:140], flush=True)
        if ok: return dict(ai=sc, look='film')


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
            if tall: ok, pts, why = bar(p, headline); return ok, pts, why, c, p
            v = cover.see(p, cover.SCORE % headline); a, b, w = cover.num(v.get('subject')), cover.num(v.get('stop')), str(v.get('wrong') or '').strip(); return (a >= need[0] and b >= need[1] and not w, a + b, '%d %d %s' % (a, b, w), c)
        except (KeyError, ValueError, OSError, post.NoWriter) as e: print('not judged', key(c), type(e).__name__); return None
    with cf.ThreadPoolExecutor(6) as ex: got = [g for g in ex.map(one, cands) if g]
    for g in sorted(got, key=lambda g: -g[1])[:6]: print('  ', 'PASS' if g[0] else 'no', g[1], key(g[3])[:60], '|', g[2][:170])
    if tall and os.environ.get('SHEETS'):                                    # the ten best, to look at
        from PIL import Image, ImageDraw
        g10 = sorted(got, key=lambda g: -g[1])[:10]; o = Image.new('RGB', (5 * 330, 2 * 440), 'white'); d = ImageDraw.Draw(o)
        for j, g in enumerate(g10): o.paste(Image.open(g[4]).resize((324, 405)), (j % 5 * 330, j // 5 * 440)); d.text((j % 5 * 330 + 4, j // 5 * 440 + 408), '%s %d' % (key(g[3])[:28], g[1]), fill='black', font_size=18)
        os.makedirs(os.environ['SHEETS'], exist_ok=True); o.save('%s/sheet-%s.jpg' % (os.environ['SHEETS'], re.sub(r'\W+', '-', headline)[:50]), quality=88)
    return max((g for g in got if g[0]), key=lambda g: g[1], default=(0, 0, 0, None))[3]


def pictures(headline, facts, used, vetted=(), inside=True):
    """-> [cover, inside, inside]: a Pexels number, a Commons photo, or {'ai': scene} when nothing real fits. None when even that fails. used grows."""
    b = post.ask([{'role': 'user', 'content': BRIEF % (headline, facts)}]); tmp = tempfile.mkdtemp(); print('searches', b.get('cover'), b.get('inside'), b.get('wiki')); two = list(b.get('inside') or [])[:2] if inside else []
    with cf.ThreadPoolExecutor(9) as ex: a = [ex.submit(pexels, q) for q in list(b['cover'])[:6]]; i = [ex.submit(pexels, q) for q in two]; w = ex.submit(commons, b.get('wiki')); a = [x for f in a for x in f.result()]; i = [f.result() for f in i]; w = w.result()
    print('found', len(a), [len(k) for k in i], 'commons', len(w)); out = [best(a + w + list(vetted)[:12], headline, b.get('decoys'), True, used, tmp, (7, 6))]; out[0] and used.add(key(out[0]))
    for k in i:
        c = best(k + list(vetted)[:8], headline, [], False, used, tmp, (6, 5)) or next((v for v in vetted if key(v) not in used), None)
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
