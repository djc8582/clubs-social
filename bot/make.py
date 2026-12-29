"""Makes tomorrow's two casting reels (one PS2 dealer, one list), and puts the day's two story videos in line. tick.py posts them.
    python bot/make.py [--day 2026-12-29]"""
import datetime as dt, json, os, random, re, subprocess, sys, urllib.request, zoneinfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import photos, pick, state, tg
NY = zoneinfo.ZoneInfo('America/New_York'); MEDIA = os.path.join(ROOT, 'media'); RAW = 'https://raw.githubusercontent.com/djc8582/clubs-social/'
SLOTS = {'nickbenakcasting': [(12, 0), (18, 0)], 'clubs.create': [(13, 0), (20, 0)]}
WORD = ['no', 'one', 'two', 'three', 'four', 'five']
ART = [('mic', r'stand-?up|comedian|skit|improv'), ('tv', r'sketch|series|sitcom|episod|web ?series|microseries'), ('mask', r'theat|play\b|drag|musical|stage|acting|actor|mystery|slasher'), ('script', r'script|screenplay|table read|writer'), ('drum', r'\bdrum'), ('guitar', r'band|guitar|rock|folk|country'),
       ('vinyl', r'album|vinyl|r&b|hip ?hop|\brap\b|\bbeat|jazz|classical'), ('wave', r'sound|audio|score|voice|podcast|composer'), ('cam', r'music video|videograph|camera|\bdps?\b|documentary|light'), ('reel', r'editor|experimental|anthology|filmmaker'), ('clap', r'.')]


def log(*a): print(*a, flush=True)


def photo(kinds, s, day):
    """A background nobody has seen yet. When none is left the reel is plain dark, never a repeat."""
    for i in photos.free(s, kinds + ['actor', 'set', 'camera', 'stage', 'city'], day):
        p = os.path.join(ROOT, 'casting-list', 'p%d.jpg' % i)
        try:
            q = urllib.request.Request('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=1080&h=1920&fit=crop' % (i, i), headers={'User-Agent': 'Mozilla/5.0 (clubs-social)'})
            b = urllib.request.urlopen(q, timeout=60).read()
            if len(b) > 20000: open(p, 'wb').write(b); photos.take(s, i, day); return os.path.basename(p)
        except Exception as e: log('photo', i, type(e).__name__)
    return 'none.jpg'


def spot(x): return 'Online' if x['place'] == 'Online' else ', '.join(k for k in (x['place'], x['format'].lower() if x['place'] else x['format']) if k)


def spoken(s): return re.sub(r'\s+', ' ', re.sub(r'\bDPs?\b', 'camera people', s.replace('&', 'and').replace('/', ' ').replace('—', ',').replace('–', ',').replace('R and B', 'R and B'))).strip()


KINDS = [('table read', r'table read'), ('sketch', r'sketch'), ('skit', r'\bskit'), ('improv comedy', r'improv'), ('music video', r'music video'), ('short film', r'short film|\bshort\b'), ('web series', r'web ?series|microseries'), ('play', r'\bplay\b|stage play'), ('documentary', r'documentary'), ('podcast', r'podcast'), ('band', r'\bband\b'), ('album', r'album|\bep\b'), ('film', r'film|movie'), ('zine', r'zine'), ('photo shoot', r'photo|portrait|\bshots?\b|fashion'), ('project', r'.')]
WANTED = ['actor', 'lead', 'performer', 'comedian', 'voice', 'dancer', 'singer', 'musician', 'model', 'writer', 'dp', 'filmmaker']


def role(x): return next((r for w in WANTED for r in x['roles'] if w in r.lower()), x['roles'][0] if x['roles'] else 'people')


def best_first(items):
    """The project most people could say yes to opens the reel: the one looking for actors or performers."""
    return sorted(items, key=lambda x: next((i for i, w in enumerate(WANTED) if any(w in r.lower() for r in x['roles'])), 99))


def hook(x):
    """On screen from the first frame: what it is, and who it needs."""
    k = next(k for k, rx in KINDS if re.search(rx, (x['title'] + ' ' + x.get('about', '')[:200]).lower())); p = {'New York': 'NYC', 'Los Angeles': 'LA'}.get(x['place'], x['place'] or ''); return [('%s %s' % (p, k)).strip().upper(), 'NEEDS ' + role(x).upper() if x['roles'] else 'IS OPEN RIGHT NOW']


def lines(t, items, seed):
    """The dealer's words. Only what the project page says: its title and who it asks for. No hello: the first line is already the first project."""
    r = random.Random(seed); n = len(items); tpl = ['%s. They need %s.', "%s. That one's for %s.", '%s. Looking for %s.', '%s. Calling %s.']; r.shuffle(tpl); out = []; sing = {'lead actor': 'a lead', 'camera operator': 'a camera operator', 'composer': 'a composer', 'drummer': 'a drummer', 'bassist': 'a bassist', 'guitarist': 'a guitarist', 'stylist': 'a stylist', 'makeup artist': 'a makeup artist'}
    for i, x in enumerate(items):
        ro = [spoken(k) for k in x['roles'][:2]]; ro = [k if k.startswith('R and') else k.lower() for k in ro]
        if not i and not x['roles']: out.append('%s. %s.' % ('You can do this one from home' if x['place'] == 'Online' else 'This one’s in %s, and it’s open' % (x['place'] or 'your city'), spoken(x['title']))); continue
        if not i:
            w = spoken(role(x)).lower(); w = sing.get(w, w); out.append('%s %s. %s.' % ('You can do this from home. They need' if x['place'] == 'Online' else 'Somebody in %s needs' % (x['place'] or 'your city'), w, spoken(x['title']))); continue
        if any(k.rstrip('s') in x['title'].lower() for k in ro) or not ro: out.append(('And ' if i == n - 1 else '') + spoken(x['title']) + '. Could be you.'); continue
        who = ' and '.join(sing.get(k, k) for k in ro); out.append(('And ' if i == n - 1 else '') + ('%s. They still need %s.' if i == n - 1 else tpl[i % 4]) % (spoken(x['title']), who))
    return out + ['All on Clubs. Free to apply. So, you in?']


def voice(ls, d):
    import cast, eleven
    got = eleven.read_lines(ls, cast.SAWYER, 'plain', 'dealer', 48000, 'eleven_v4'); os.makedirs(d, exist_ok=True); rec = []
    for i, (y, ws) in enumerate(got):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', '-', os.path.join(d, 'line_%d.wav' % i)], input=np.asarray(y, 'f4').tobytes(), check=True); rec.append(dict(text=ls[i], dur=round(len(y) / 48000, 3), words=[list(w) for w in ws]))
    json.dump(rec, open(os.path.join(d, 'lines.json'), 'w'))


def caption(t, items):
    n = len(items); head = t['short'].format(n=n); b = '\n'.join('%d. %s: %s (%s)' % (i + 1, x['title'], x['needs'][:1].lower() + x['needs'][1:] if not x['needs'].startswith('DP') else x['needs'], spot(x)) for i, x in enumerate(items))
    return '%s open on Clubs right now:\n\n%s\n\nSearch the title on Clubs to apply. It’s free.\nMore on @clubs.create\n\n%s' % (head, b, t['tags'])


def render(style, topic, items, out, day, s):
    t = pick.TOPICS[topic]; n = len(items); os.makedirs(MEDIA, exist_ok=True); tmp = os.path.join(ROOT, 'casting-list' if style == 'list' else 'casting-ps2', 'job.json')
    if style == 'dealer':
        items = best_first(items); a, b = t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[:2], t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[2]; its = []; seen = []
        for i, x in enumerate(items):
            low = (x['title'] + ' ' + x['needs']).lower(); c = [k for k, rx in ART if re.search(rx, low)] + ['clap', 'reel', 'script', 'cam', 'mask', 'tv', 'wave', 'vinyl', 'drum', 'guitar', 'mic']; art = next(k for k in c if k not in seen); seen.append(art)
            its.append(dict(title=x['title'], needs=x['needs'], place='From anywhere' if x['place'] == 'Online' else x['place'] or 'Clubs', format=x['format'], art=art, pal=i + day.toordinal() % 6))
        json.dump(dict(title=[' '.join(a), b], tag=t['short'].format(n='').strip().upper(), hook=hook(items[0]), items=its), open(tmp, 'w')); vd = os.path.join(ROOT, 'media', 'voice'); voice(lines(t, items, '%s%s' % (day, topic)), vd)
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-ps2', 'render.py'), tmp, vd, out], check=True)
    else:
        json.dump(dict(slug='x', headline=t['head'], short=t['short'], date=day.strftime('%b ') + str(day.day), photo=photo(t['photo'], s, day), items=[dict(id=x['id'], title=x['title'], needs=x['needs'], where=spot(x)) for x in items]), open(tmp, 'w'))
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-list', 'render.py'), tmp, out], check=True)
    assert os.path.getsize(out) > 400000


def slot(acct, i, day): h, m = SLOTS[acct][i]; return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=NY).astimezone(dt.timezone.utc).isoformat()


def main():
    os.makedirs(MEDIA, exist_ok=True); s = state.load(); now = dt.datetime.now(NY); a = sys.argv; day = dt.date.fromisoformat(a[a.index('--day') + 1]) if '--day' in a else (now + dt.timedelta(days=1)).date(); ds = day.isoformat()
    have = {(q['account'], q['slot']) for q in s['queue'] if q['status'] != 'dropped'}; notes = []
    styles = ['dealer', 'list'] if day.toordinal() % 2 else ['list', 'dealer']; taken = {i for q in s['queue'] if q['status'] != 'dropped' and dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() == day for i in q.get('ids', [])}; done = []
    for i, style in enumerate(styles):
        if ('nickbenakcasting', slot('nickbenakcasting', i, day)) in have: continue
        c = pick.choose(s['used'], s['topics'], day, taken, style == 'dealer', done)
        if not c: notes.append('There weren’t enough good open projects for another casting reel on %s.' % ds); continue
        topic, items = c; ids = sorted(x['id'] for x in items); done.append(topic)
        qid = '%s-%s-%d%s' % (ds, topic, i, 'b' if any(q['id'] == '%s-%s-%d' % (ds, topic, i) for q in s['queue']) else ''); out = os.path.join(MEDIA, qid + '.mp4')
        try: render(style, topic, items, out, day, s)
        except Exception as e:
            if style != 'dealer': raise
            import eleven
            if not isinstance(e, eleven.Unavailable): raise
            log('no voice:', e); notes.append('The dealer’s voice was over its limit, so %s gets a list instead.' % ds); style = 'list'; render(style, topic, items, out, day, s)
        taken |= set(ids); s['topics'][topic] = ds; s['used'].update({k: ds for k in ids}); log('made', qid, style, [x['title'] for x in items])
        s['queue'].append(dict(id=qid, account='nickbenakcasting', style=style, topic=topic, ids=ids, slot=slot('nickbenakcasting', i, day), url=RAW + 'media/%s.mp4' % qid, caption=caption(pick.TOPICS[topic], items), status='new'))
    st = json.load(open(os.path.join(HERE, 'stories.json'))); done = {q['id'] for q in s['queue']} | set(s.get('stories_done', [])); left = [x for x in st if x['id'] not in done]
    for i in range(2):
        if ('clubs.create', slot('clubs.create', i, day)) in have or not left: continue
        x = left.pop(0); s['queue'].append(dict(id=x['id'], account='clubs.create', style='story', slot=slot('clubs.create', i, day), url=RAW + 'story-videos/' + x['file'], caption=x['caption'], status='new')); s.setdefault('stories_done', []).append(x['id'])
    if len(left) <= 4: notes.append('%s story videos left after these for @clubs.create.' % (len(left) or 'No'))
    state.save(s, True, 'made the reels'); log(notes)


if __name__ == '__main__': main()
