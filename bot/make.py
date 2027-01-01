"""Makes tomorrow's two casting reels in two of the STYLES (each style gets both times of day in turn, so they can be compared), and puts the day's two story videos in line. tick.py posts them.
    python bot/make.py [--day 2026-12-29]"""
import datetime as dt, json, os, random, re, subprocess, sys, urllib.request, zoneinfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import five, formats, photos, pick, post, state, tg
STYLES = ['five', 'fake', 'dealer', 'chat', 'wanted', 'search', 'list', 'pair']                             # a new style joins the turn by being added here and in main()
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


WANTED = ['actor', 'lead', 'performer', 'comedian', 'voice', 'dancer', 'singer', 'musician', 'model', 'writer', 'dp', 'filmmaker']


def role(x): return next((r for w in WANTED for r in x['roles'] if w in r.lower()), x['roles'][0] if x['roles'] else 'people')


def best_first(items):
    """The project most people could say yes to opens the reel: the one looking for actors or performers."""
    return sorted(items, key=lambda x: next((i for i, w in enumerate(WANTED) if any(w in r.lower() for r in x['roles'])), 99) + (0 if x['place'] in ('Online', 'New York', 'Brooklyn') else .5))


NUM = {3: 'Three', 4: 'Four', 5: 'Five'}
OPEN = [("These are some creative opportunities you won't want to pass on.", ["YOU WON'T WANT", 'TO PASS ON THESE']), ('%s creative projects are looking for people right now.', ['%d PROJECTS', 'LOOKING FOR PEOPLE']), ('If you make anything at all, look at these.', ['IF YOU MAKE', 'ANYTHING AT ALL']),
        ("Don't scroll yet. One of these might need you.", ['ONE OF THESE', 'MIGHT NEED YOU']), ('You keep saying you want to make something. Pick one.', ['WANT TO MAKE', 'SOMETHING?']), ('These people need somebody creative.', ['THEY NEED', 'SOMEBODY CREATIVE'])]


def opener(items, day):
    """The first line is for everybody who makes things, never one city or one job. A new one each time. -> (what he says, what the screen says)"""
    say, big = OPEN[(day.toordinal() + 0) % len(OPEN)]; n = len(items); return say % NUM[n] if '%' in say else say, [b % n if '%' in b else b for b in big]


def lines(t, items, seed, say):
    """The dealer's words. Only what the project page says: its title and who it asks for. say: the opener."""
    r = random.Random(seed); n = len(items); tpl = ['%s. They need %s.', "%s. That one's for %s.", '%s. Looking for %s.', '%s. Calling %s.']; r.shuffle(tpl); out = [say]; sing = {'lead actor': 'a lead', 'camera operator': 'a camera operator', 'composer': 'a composer', 'drummer': 'a drummer', 'bassist': 'a bassist', 'guitarist': 'a guitarist', 'stylist': 'a stylist', 'makeup artist': 'a makeup artist'}
    for i, x in enumerate(items):
        ro = [spoken(k) for k in x['roles'][:2]]; ro = [k if k.startswith('R and') else k.lower() for k in ro]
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
        items = best_first(items); say, big = opener(items, day); a, b = t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[:2], t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[2]; its = []; seen = []
        for i, x in enumerate(items):
            low = (x['title'] + ' ' + x['needs']).lower(); c = [k for k, rx in ART if re.search(rx, low)] + ['clap', 'reel', 'script', 'cam', 'mask', 'tv', 'wave', 'vinyl', 'drum', 'guitar', 'mic']; art = next(k for k in c if k not in seen); seen.append(art)
            its.append(dict(title=x['title'], needs=x['needs'], place='From anywhere' if x['place'] == 'Online' else x['place'] or 'Open now', format=x['format'], art=art, pal=i + day.toordinal() % 6))
        json.dump(dict(title=[' '.join(a), b], tag=t['short'].format(n='').strip().upper(), hook=big, items=its), open(tmp, 'w')); vd = os.path.join(ROOT, 'media', 'voice'); voice(lines(t, items, '%s%s' % (day, topic), say), vd)
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-ps2', 'render.py'), tmp, vd, out], check=True)
    else:
        json.dump(dict(slug='x', headline=t['head'], short=t['short'], date=day.strftime('%b ') + str(day.day), photo=photo(t['photo'], s, day), items=[dict(id=x['id'], title=x['title'], needs=x['needs'], where=spot(x)) for x in items]), open(tmp, 'w'))
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-list', 'render.py'), tmp, out], check=True)
    assert os.path.getsize(out) > 400000


def slot(acct, i, day): h, m = SLOTS[acct][i]; return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=NY).astimezone(dt.timezone.utc).isoformat()


def turn(day):
    """The two styles of a day, noon first. Each comes round every few days and swaps between noon and 6 PM. data/styles.json can name them for one day."""
    f = os.path.join(ROOT, 'data', 'styles.json'); own = json.load(open(f)) if os.path.exists(f) else {}; n = len(STYLES); o = 2 * day.toordinal(); two = [STYLES[(o + i) % n] for i in (0, 1)]
    return own.get(day.isoformat()) or (two[::-1] if o // n % 2 else two)


def main():
    os.makedirs(MEDIA, exist_ok=True); s = state.load(); now = dt.datetime.now(NY); a = sys.argv; day = dt.date.fromisoformat(a[a.index('--day') + 1]) if '--day' in a else (now + dt.timedelta(days=1)).date(); ds = day.isoformat()
    have = {(q['account'], q['slot']) for q in s['queue'] if q['status'] != 'dropped'}; notes = []
    styles = turn(day); taken = {i for q in s['queue'] if q['status'] != 'dropped' and dt.datetime.fromisoformat(q['slot']).astimezone(NY).date() == day for i in q.get('ids', [])}; done = []
    for i, style in enumerate(styles):
        if ('nickbenakcasting', slot('nickbenakcasting', i, day)) in have: continue
        if style in formats.STYLES:
            try:
                qid = next(k for k in ('%s-%s-%d%s' % (ds, style, i, z) for z in [''] + list('bcdefghijk')) if k not in {q['id'] for q in s['queue']}); r = formats.make(style, s, day, taken, os.path.join(MEDIA, qid + '.mp4')); taken |= set(r['ids']); s['used'].update({k: ds for k in r['ids']}); log('made', qid, style, r['title'])
                s['queue'].append(dict(id=qid, account='nickbenakcasting', style=style, topic=style, title=r['title'], ids=r['ids'], slot=slot('nickbenakcasting', i, day), url=RAW + 'media/%s.mp4' % qid, caption=r['caption'], status='new')); continue
            except (five.NoFive, post.NoWriter, subprocess.CalledProcessError, KeyError, TypeError, ValueError, AttributeError) as e: log('no', style, type(e).__name__, str(e)[:200]); style = 'list'
        if style == 'five':
            try:
                qid = next(k for k in ('%s-five-%d%s' % (ds, i, z) for z in [''] + list('bcdefghijk')) if k not in {q['id'] for q in s['queue']}); its, la = five.make(s, day, taken, os.path.join(MEDIA, qid + '.mp4')); ids = sorted(x['id'] for x in its); five.note(s, its, la, day); taken |= set(ids); s['used'].update({k: ds for k in ids}); log('made', qid, style, la)
                s['queue'].append(dict(id=qid, account='nickbenakcasting', style=style, topic='five', title=la, ids=ids, slot=slot('nickbenakcasting', i, day), url=RAW + 'media/%s.mp4' % qid, caption=five.caption(its, la), status='new')); continue
            except (five.NoFive, post.NoWriter, subprocess.CalledProcessError, KeyError, TypeError, ValueError) as e: log('no five:', type(e).__name__, str(e)[:200]); style = 'list'
        c = pick.choose(s['used'], s['topics'], day, taken, style == 'dealer', done)
        if not c: notes.append('There weren’t enough good open projects for another casting reel on %s.' % ds); continue
        topic, items = c; ids = sorted(x['id'] for x in items); done.append(topic)
        qid = next(k for k in ('%s-%s-%d%s' % (ds, topic, i, z) for z in [''] + list('bcdefghijk')) if k not in {q['id'] for q in s['queue']}); out = os.path.join(MEDIA, qid + '.mp4')
        try: render(style, topic, items, out, day, s)
        except Exception as e:
            if style != 'dealer': raise
            import eleven
            if not isinstance(e, eleven.Unavailable): raise
            log('no voice:', e); notes.append('The dealer’s voice was over its limit, so %s gets a list instead.' % ds); style = 'list'; render(style, topic, items, out, day, s)
        taken |= set(ids); s['topics'][topic] = ds; s['used'].update({k: ds for k in ids}); log('made', qid, style, [x['title'] for x in items])
        s['queue'].append(dict(id=qid, account='nickbenakcasting', style=style, topic=topic, ids=ids, slot=slot('nickbenakcasting', i, day), url=RAW + 'media/%s.mp4' % qid, caption=caption(pick.TOPICS[topic], items), status='new'))
    st = json.load(open(os.path.join(HERE, 'stories.json'))); done = {q['id'] for q in s['queue']} | set(s.get('stories_done', [])); left = [x for x in st if x['id'] not in done]
    for i in ((0, 1) if len(left) > 8 else (1,)):                          # two a day while there are plenty, else one, at 8 PM
        if ('clubs.create', slot('clubs.create', i, day)) in have or not left: continue
        x = left.pop(0); s['queue'].append(dict(id=x['id'], account='clubs.create', style='story', slot=slot('clubs.create', i, day), url=RAW + 'story-videos/' + x['file'], caption=x['caption'], status='new')); s.setdefault('stories_done', []).append(x['id'])
    if len(left) <= 4: notes.append('%s story videos left after these for @clubs.create.' % (len(left) or 'No'))
    state.save(s, True, 'made the reels'); log(notes)


if __name__ == '__main__': main()
