"""Writes tomorrow's casting-call carousel from one open project (carousel/drafts/auto-*.json). drafts.py then draws it.
Only facts from the project page: its title, who it asks for, where, and one sentence in the poster's own words."""
import datetime as dt, json, os, random, re, sys, zoneinfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import photos, pick, state
WHEN = {True: '14:30', False: '17:00'}                     # casting call: the usual time of @clubs.create; project post (crew, auditions, open calls): when it posts a second one that day
NY = zoneinfo.ZoneInfo('America/New_York'); OUT = os.path.join(ROOT, 'carousel', 'drafts')
KIND = [('music video', r'music video', ['camera', 'set']), ('web series', r'web ?series|microseries|episod|\bseries\b', ['set', 'camera']), ('comedy project', r'sketch|skit|improv', ['actor', 'stage']), ('musical', r'musical', ['stage']), ('play', r'theat|\bplay\b|monologue', ['stage']), ('audio drama', r'radio drama|voice act|podcast', ['studio', 'desk']),
        ('documentary', r'documentar', ['camera']), ('animation', r'animat', ['desk']), ('feature film', r'feature', ['set', 'camera']), ('comedy short', r'(?=.*comed)(?=.*short)', ['actor', 'set']), ('horror short', r'(?=.*horror)(?=.*short)', ['set', 'actor']), ('short film', r'short|film|movie', ['camera', 'actor', 'set']), ('band', r'\bband\b', ['band', 'studio']), ('project', r'.', ['actor', 'stage'])]


def even(k, n):
    """The words k on n lines, as even as possible."""
    if n == 1: return [' '.join(k)]
    return min(([' '.join(k[:i])] + even(k[i:], n - 1) for i in range(1, len(k) - n + 2)), key=lambda x: (max(map(len, x)), -min(map(len, x))))


def wrap(head, most=21):
    """The cover headline: 'X' and 'Seeks Y' on their own lines when that fits in four, else one even block."""
    a, b = head.split(' Seeks '); a, b = a.split(), ('Seeks ' + b + '.').split(); fit = lambda k: next((x for n in range(1, min(len(k), 4) + 1) for x in [even(k, n)] if max(map(len, x)) <= most), None); x, y = fit(a), fit(b)
    if x and y and len(x) + len(y) <= 4: return '\n'.join(x + y)
    z = fit(a + b); return '\n'.join(z) if z else None


def join(xs): return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def quote(x):
    """The sentence of the post that says what it is, not who it needs."""
    best = []
    for s in re.split(r'(?<=[.!?])\s+|\n+', x['about']):
        s = re.sub(r'\s+', ' ', s).strip(' -–—*•'); ok = 35 <= len(s) <= 150 and s[:1].isupper() and s[-1:] in '.!?' and not re.search(r'[^\w\s.,!?’\'"“”&:;()/$–—-]|\b(dm|email|ig|instagram|contact|link|app|iphone|my name|i am a|i\'m a|i’m a)\b|\(\s*\)|\.\.\.', s, re.I)
        ok = ok and not re.match(r'(i|i.m|i.ve|or|and|but|so|do|are|hi|hey|hello|drums|my|we.re bringing|join me|if)\b', s, re.I) and not re.search(r'\bi (am|specialize|would)\b|only\.$', s, re.I)
        if ok: best.append((bool(re.search(pick.NEED, s, re.I)), len(best), s))
    return min(best)[2] if best else ''


def call(ro):
    """What the project is asking for decides what the post is called."""
    if set(ro) & pick.ACT: return 'Casting call'
    if ro and set(ro) <= pick.MUSIC - {'Producers', 'Composer'} | {'Dancers'}: return 'Auditions'
    return 'Crew call' if ro and set(ro) <= {'Crew', 'DPs', 'Camera operator', 'Videographers', 'Editors', 'Sound', 'Filmmakers', 'Directors', 'Producers', 'Stylist', 'Makeup artist'} else 'Open call'


def asks(x):
    """At most three, in the project's own words: actors first, and 'crew' when it lists four or more crew jobs."""
    ro = pick.roles(x, pick.ACT); act = [r for r in ro if r in pick.ACT]; rest = [r for r in ro if r not in pick.ACT]; jobs = [r for r in rest if r in pick.FILM]
    if 'Crew' in jobs or len(jobs) > 3: rest = ['Crew'] + [r for r in rest if r not in jobs]
    return (act[:2] + rest)[:3]


def draft(x, day, s):
    kind, _, pool = next((k for k in KIND[:-1] if re.search(k[1], x['title'].lower())), None) or next(k for k in KIND if re.search(k[1], ' '.join(x['tags']).lower())); t = pick.title(x['title']); pl = pick.place(x); ro = asks(x); kick = call(ro); low = [r if r == 'DPs' else r.lower() if r.endswith('s') or r in ('Crew', 'Sound', 'Keys') else 'a ' + r.lower() for r in ro]
    city = {'New York': 'NYC', 'Los Angeles': 'LA', 'Online': 'Online'}.get(pl, pl); named = (not pick.has(r'\b(?:' + pick.CRAFT + r')', t) or pick.has(r'^(the|let.?s|a|an)\b', t)) and kind.split()[-1] not in t.lower(); cap = ' '.join(w if w.isupper() else w[:1].upper() + w[1:] for w in kind.split())
    head = ('%s %s ‘%s’' % (city, cap, t) if named else t if city and city.lower() in t.lower() else '%s %s' % (city, t)).strip() + ' Seeks ' + join([r if r in ('DPs',) else r.title() for r in ro[:2]]); q = quote(x)
    if not named and (len(t.split()) < 2 or re.search(r'(?<!s)s$', t) and not re.search(r'series$', t, re.I)): return None          # 'Bandmates Seeks' is not English
    if not ro or not pl or not wrap(head) or len(head) > 84 or not q or (named and len(t) > 30) or any(re.sub(r's$', '', r.lower()) in t.lower() for r in ro): return None
    where = 'online, from anywhere' if pl == 'Online' else ', '.join(k for k in (pl, x['format'].lower()) if k); a = 'An' if (kind if pl == 'Online' else kind)[0] in 'aeiou' else 'A'
    intro = ('%s %s%s is looking for %s. ' % (a, kind, ' you can join from anywhere' if pl == 'Online' else ' in ' + pl if pl else '', join(low))) + '_It’s open right now._'
    ph = []; music = kick == 'Auditions' or not set(ro) - pick.MUSIC
    for i in photos.free(s, (['band', 'studio'] if music else pool) + ['set', 'camera', 'actor', 'stage'], day):          # three different shoots, never used before
        if photos.shoot(i) not in {photos.shoot(k) for k in ph}: ph.append(i)
    if len(ph) < 3: return None
    find = ['On your phone: download Clubs, search “%s” and tap Apply.' % t, 'On the web: go to clubsapp.org and search the same name.', 'Have your own project? You can post it on Clubs for free too.', '*Comment CREATE and we’ll DM you the link.*']
    slides = [dict(type='cover', kicker=kick, pexels=ph[0], text=wrap(head)), dict(type='intro', kicker=kick, text=intro), dict(type='photo', kicker='In their words', pexels=ph[1], text='“%s”' % q),
              dict(type='body', paras=['The project: %s\nLooking for: %s\nWhere: %s' % (t, join(low), where), '*Read the full post on Clubs before you apply.*']), dict(type='photo', kicker='How to apply', pexels=ph[2], text='The project is live on Clubs. _It’s free to apply, on your phone or on the web._'), dict(type='body', paras=find), dict(type='fixed', file='fixed-follow.jpg'), dict(type='fixed', file='fixed-download.jpg')]
    return dict(id='auto-' + x['id'], title=head, kick=kick, when=day.isoformat() + 'T' + WHEN[kick == 'Casting call'], caption=caption(head, a, kind, pl, low, where, q, t, city, kick), slides=slides)


def caption(head, a, kind, pl, low, where, q, t, city, kick):
    """The page's own way of writing a casting call."""
    thing = {'band': 'band', 'musical': 'musical', 'play': 'play', 'web series': 'series', 'music video': 'music video', 'audio drama': 'audio drama', 'documentary': 'documentary'}.get(kind, 'short film'); others = [o for o in ('film', 'series', 'album', 'play') if o != thing and not (o == 'film' and thing == 'short film')][:3]
    tag = {'NYC': '#nyccasting #nycactors', 'LA': '#lacasting #laactors'}.get(city, '#actors #auditions')
    end = {'Casting call': '#castingcall %s #indiefilm #shortfilm' % tag, 'Auditions': '#auditions #musicians %s #newband' % {'NYC': '#nycmusicians', 'LA': '#lamusicians'}.get(city, '#singers'), 'Crew call': '#crewcall %s #filmcrew #indiefilm' % {'NYC': '#nycfilm', 'LA': '#lafilm'}.get(city, '#filmmakers')}.get(kick, '#collaboration %s #creatives #artists' % {'NYC': '#nyccreatives', 'LA': '#lacreatives'}.get(city, '#collab'))
    return '%s. Here’s how to apply.\n\nIn their words: “%s” The team is looking for %s, and it’s %s. Full details are on the project page.\n\nTo apply, search “%s” on Clubs. It’s free in the app or on the web at clubsapp.org.\n\nClubs is a creative collaboration app where you post your %s, %s or %s, review everyone who swipes in, and build your team in one place. Posting your own project is free too.\n\nComment CREATE and we’ll DM you the link to the project.\nSave this if you know someone who’d be perfect for it.\n\n%s' % (
        head.split(' Seeks ')[0] + ' seeks ' + ' and '.join(low[:2]), q, join(low), 'fully remote' if pl == 'Online' else 'based in ' + city + (', part of it online' if 'hybrid' in where else '') if pl else 'open now', t, thing, ', '.join(others[:2]), others[2], end)


def start(x, day, s):
    """What the writer needs to begin: the project, what kind of post it is and three photos to fall back on. Whether it is worth posting was already judged (worth.py)."""
    ph = []
    for i in photos.free(s, ['set', 'camera', 'actor', 'stage'], day):
        if photos.shoot(i) not in {photos.shoot(k) for k in ph}: ph.append(i)
    for i in [i for v in photos.pool().values() for i in v]:                 # only stand-ins: written() always puts three new ones in their place, so a used one does no harm here
        if len(ph) < 3 and i not in ph: ph.append(i)
    kick = call(asks(x)); return dict(id='auto-' + x['id'], title=pick.title(x['title']), kick=kick, when=day.isoformat() + 'T' + WHEN[True], caption='', slides=[dict(type=t, kicker=kick, pexels=n) for t, n in zip(('cover', 'photo', 'photo'), ph)])


READY = 'https://nqcwbvjwqrgfnjdtyixe.supabase.co/functions/v1/send-feature-heads-up'      # public, no key: the codes of recent projects whose owner has been in the app lately
_ready = 0


def ready():
    """Codes of projects somebody is there to answer in, or None when the site doesn't say. Never kept in this repo."""
    global _ready
    if _ready == 0:
        import urllib.request
        try:
            with urllib.request.urlopen(urllib.request.Request(READY, headers={'User-Agent': 'clubs-social'}), timeout=30) as r: _ready = set(json.loads(r.read())['ready']) or None
        except Exception as e: print('active owners not known', type(e).__name__); _ready = None
        print('projects with an active owner', len(_ready or ()))
    return _ready


def options(s, day, limit=14):
    done = {re.sub(r'^(car-)?(auto-)?', '', q['id']) for q in s['queue'] if q['style'] == 'carousel'} | {'0ftwc51x'}; last = next((q.get('kick') or 'Casting call' for q in reversed(s['queue']) if q['style'] == 'carousel' and q['status'] != 'dropped'), ''); heads = ' '.join(q['title'].lower() for q in s['queue'] if q['style'] == 'carousel'); rows = json.load(open(os.path.join(ROOT, 'data', 'projects.json')))['rows']; out = []
    f = os.path.join(ROOT, 'data', 'posted.json'); past = ' '.join(json.load(open(f))).lower().replace('’', "'") if os.path.exists(f) else ''
    import glob
    past += ' '.join(json.load(open(k))['caption'] for k in glob.glob(os.path.join(OUT, '*.json')) if 'auto-' not in k).lower().replace('’', "'")          # and the ones written by hand
    for x in rows:
        if pick.title(x['title']).lower().replace('’', "'") in past or x['title'].lower().replace('’', "'") in past: continue                    # already on the page
        if not pick.worth.many(x) or x['id'] in done or len(x['title'].split()) < 2 or pick.blocked(x, day) not in ('', 'title is a name' if pick.has(r'\b(?:' + pick.CRAFT + r')', x['title']) else '') or pick.has(pick.SELF, x['title'] + ' . ' + x['about']) or not pick.place(x) or pick.title(x['title']).lower() in heads: continue
        if (day - dt.date.fromisoformat(x['posted'])).days > limit: continue
        d = start(x, day, s)
        if d: out.append(((d['slides'][0]['kicker'] == last) * 8 + (pick.where(x) != 'nyc') * 4 + (day - dt.date.fromisoformat(x['posted'])).days * 1.2 - pick.worth.score(x) * 8 - min(len(x['about']), 500) / 40, d))
    return [d for _, d in sorted(out, key=lambda k: k[0])]


AI = {}


def safe(d):
    import images, post
    try: return written(d)
    except (images.NoImage, post.NoWriter, KeyError, ValueError) as e: print('stopped', type(e).__name__, str(e)[:200])


def written(d):
    """The project picked above, written and laid out like the past posts, or None. Drawn once here with a grey photo, so a post that breaks the form never gets a place."""
    import subprocess, tempfile, post, stock
    from PIL import Image
    x = next(k for k in json.load(open(os.path.join(ROOT, 'data', 'projects.json')))['rows'] if 'auto-' + k['id'] == d['id']); t = pick.title(x['title']); ph = [k['pexels'] for k in d['slides'] if k.get('pexels')]; tmp = tempfile.mkdtemp(); Image.new('RGB', (1080, 1350), '#333').save(tmp + '/g.jpg')
    for _ in range(2):
        f = post.write(x, t, pick.place(x), asks(x))
        if not f: return None
        slides, cap = post.build(f, t, ph); json.dump(dict(slides=[dict(k, photo='g.jpg') if 'pexels' in k else k for k in slides]), open(tmp + '/d.json', 'w'))
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'carousel', 'render.py'), tmp + '/d.json', tmp + '/o'], capture_output=True, text=True)
        if r.returncode == 0:                                                      # then pictures of its own, judged; without good ones the next project gets its turn
            s = state.load(); used = AI.setdefault('used', set(s.get('photos', {}))); mine = set(used); music = f['kicker'] == 'Musicians'      # real photos first, AI only when no real cover fits
            p = stock.pictures(f['headline'], f['about'], mine, photos.free(s, ['band', 'studio'] if music else ['actor', 'set', 'stage', 'camera'], dt.date.today()))
            if p and p[0] is None and AI.get('real'): print('no real photo shows it directly, next project'); return None
            if p and p[0] is None: print('no real photo shows it directly, making the cover'); p[0] = stock.made(f['headline'], f['about'], AI, dt.datetime.now(dt.timezone.utc).date().isoformat())
            if p and p[0]: used |= mine; return stock.apply(dict(d, title=f['headline'], caption=cap, slides=slides, kick='Casting call' if f['kicker'] == 'Casting' else 'Crew call' if f['kicker'] == 'Crew' else 'Auditions' if f['kicker'] == 'Musicians' else 'Open call'), p)
            return None
        print('does not fit', f['headline'], r.stdout[-200:])
    return None


def main():
    """One casting call for tomorrow (or for the day given), unless that day already has a carousel."""
    s = state.load(); AI['ai'] = dict(s.get('ai', {})); day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (dt.datetime.now(NY) + dt.timedelta(days=1)).date()
    got = [dt.datetime.fromisoformat(q['slot']).astimezone(NY).strftime('%H:%M') for q in s['queue'] if q['style'] == 'carousel' and q['status'] != 'dropped' and dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() == day]
    missing = []
    if got: print('one carousel a day: %s already has its post' % day); return        # casting and culture take turns (Jan 2027). A culture post waiting for that day takes it, a day without one gets a casting call
    for casting in (True,):                                                 # one call a day; 5 PM belongs to the culture post
        name = 'casting call' if casting else 'project post'
        if WHEN[casting] in got: print(name, 'is already there'); continue
        o = []                                                               # recent projects only: two weeks, three at the very most; without a fresh casting call the slot gets a project post
        here = ready()
        for limit, active in ((14, True), (30, True), (14, False), (21, False)):       # recent with an active owner first; a somewhat older one with an active owner beats a new one nobody answers in
            if active and not here: continue
            a = [d for d in options(s, day, limit) if d['id'][5:] not in {q['id'][9:] for q in s['queue']} and (not active or d['id'][5:] in here)]; o += [d for k in ([casting] if casting is False else [True, False]) for d in a if (d['kick'] == 'Casting call') == k and d['id'] not in [e['id'] for e in o]]
            if o: break
        if not o: print('no project is good enough for a %s, unseen photos left: %d' % (name, photos.left(s))); continue
        AI['real'] = True; d = next((k for k in (safe(k) for k in o[:6]) if k), None)          # real photos, so no AI label; an AI cover only when none of them has one
        if not d: AI['real'] = False; d = next((k for k in (safe(k) for k in o[:3]) if k), None)
        if not d: print('none of the projects could be written like our posts for a', name); missing.append(name); continue
        d['when'] = '%sT%s' % (day.isoformat(), WHEN[casting]); json.dump(d, open(os.path.join(OUT, d['id'] + '.json'), 'w'), indent=1, ensure_ascii=False); print(name, '|', d['title'])
        s['queue'].append(dict(id='car-' + d['id'], style='carousel', status='new', title=d['title'], kick=d['kick'], slot=dt.datetime.fromisoformat(d['when']).replace(tzinfo=NY).isoformat()))

    fresh = state.load(); fresh['ai'] = dict(AI['ai']); state.save(fresh, True, 'pictures made')
    if missing: open('/tmp/missing', 'w').write(', '.join(missing))


if __name__ == '__main__': main()
