"""Makes tomorrow's two casting reels (one PS2 dealer, one list), puts the day's two story videos in line, and sends everything to Telegram.
    python bot/make.py [--day 2026-12-29]"""
import datetime as dt, json, os, random, re, subprocess, sys, urllib.request, zoneinfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import pick, state, tg
NY = zoneinfo.ZoneInfo('America/New_York'); MEDIA = os.path.join(ROOT, 'media'); RAW = 'https://raw.githubusercontent.com/djc8582/clubs-social/'
SLOTS = {'nickbenakcasting': [(12, 0), (18, 0)], 'clubs.create': [(13, 0), (20, 0)]}
WORD = ['no', 'one', 'two', 'three', 'four', 'five']
ART = [('mic', r'stand-?up|comedian|skit|improv'), ('tv', r'sketch|series|sitcom|episod|web ?series|microseries'), ('mask', r'theat|play\b|drag|musical|stage|acting|actor|mystery|slasher'), ('script', r'script|screenplay|table read|writer'), ('drum', r'\bdrum'), ('guitar', r'band|guitar|rock|folk|country'),
       ('vinyl', r'album|vinyl|r&b|hip ?hop|\brap\b|\bbeat|jazz|classical'), ('wave', r'sound|audio|score|voice|podcast|composer'), ('cam', r'music video|videograph|camera|\bdps?\b|documentary|light'), ('reel', r'editor|experimental|anthology|filmmaker'), ('clap', r'.')]


def log(*a): print(*a, flush=True)


def photo(kinds, seed):
    ids = json.load(open(os.path.join(HERE, 'photos.json'))); pool = [i for k in kinds for i in ids.get(k, [])]; r = random.Random(seed); r.shuffle(pool)
    for i in pool:
        p = os.path.join(ROOT, 'casting-list', 'p%d.jpg' % i)
        if os.path.exists(p): return os.path.basename(p)
        try:
            q = urllib.request.Request('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=1080&h=1920&fit=crop' % (i, i), headers={'User-Agent': 'Mozilla/5.0 (clubs-social)'})
            b = urllib.request.urlopen(q, timeout=60).read()
            if len(b) > 20000: open(p, 'wb').write(b); return os.path.basename(p)
        except Exception as e: log('photo', i, type(e).__name__)
    return 'desk.jpg' if 'desk' in kinds else 'actor.jpg'


def spot(x): return 'Online' if x['place'] == 'Online' else ', '.join(k for k in (x['place'], x['format'].lower() if x['place'] else x['format']) if k)


def spoken(s): return re.sub(r'\s+', ' ', re.sub(r'\bDPs?\b', 'camera people', s.replace('&', 'and').replace('/', ' ').replace('—', ',').replace('–', ',').replace('R and B', 'R and B'))).strip()


def lines(t, items, seed):
    """The dealer's words. Only what the project page says: its title and who it asks for."""
    r = random.Random(seed); n = len(items); say = t['say'].replace('{N}', WORD[n]); hello = r.choice(['Sit down. I got %s tonight.', 'You made it. I got %s tonight.', 'Take a seat. %s, fresh deck.', 'Pull up a chair. I got %s.']) % say; hello = hello[:1].upper() + hello[1:]
    hello = re.sub(r'(?<=\. )([a-z])', lambda m: m[1].upper(), hello); tpl = ['%s. They need %s.', "%s. That one's for %s.", '%s. Looking for %s.', '%s. Calling %s.']; r.shuffle(tpl); out = [hello]
    for i, x in enumerate(items):
        ro = [spoken(k) for k in x['roles'][:2]]; ro = [k if k.startswith('R and') else k.lower() for k in ro]; sing = {'lead actor': 'a lead', 'camera operator': 'a camera operator', 'composer': 'a composer', 'drummer': 'a drummer', 'bassist': 'a bassist', 'guitarist': 'a guitarist', 'stylist': 'a stylist', 'makeup artist': 'a makeup artist'}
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
    return '%s open on Clubs right now:\n\n%s\n\nSearch the title on Clubs to apply. It’s free.\n\n%s' % (head, b, t['tags'])


def render(style, topic, items, out, day):
    t = pick.TOPICS[topic]; n = len(items); os.makedirs(MEDIA, exist_ok=True); tmp = os.path.join(ROOT, 'casting-list' if style == 'list' else 'casting-ps2', 'job.json')
    if style == 'dealer':
        a, b = t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[:2], t.get('short3', t['short']).format(n=n).upper().split(' ', 2)[2]; its = []; seen = []
        for i, x in enumerate(items):
            s = (x['title'] + ' ' + x['needs']).lower(); c = [k for k, rx in ART if re.search(rx, s)] + ['clap', 'reel', 'script', 'cam', 'mask', 'tv', 'wave', 'vinyl', 'drum', 'guitar', 'mic']; art = next(k for k in c if k not in seen); seen.append(art)
            its.append(dict(title=x['title'], needs=x['needs'], place='From anywhere' if x['place'] == 'Online' else x['place'] or 'Clubs', format=x['format'], art=art, pal=i + day.toordinal() % 6))
        json.dump(dict(title=[' '.join(a), b], tag=t['short'].format(n='').strip().upper(), items=its), open(tmp, 'w')); vd = os.path.join(ROOT, 'media', 'voice'); voice(lines(t, items, '%s%s' % (day, topic)), vd)
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-ps2', 'render.py'), tmp, vd, out], check=True)
    else:
        json.dump(dict(slug='x', headline=t['head'], short=t['short'], date=day.strftime('%b ') + str(day.day), photo=photo(t['photo'], '%s%s' % (day, topic)), items=[dict(id=x['id'], title=x['title'], needs=x['needs'], where=spot(x)) for x in items]), open(tmp, 'w'))
        subprocess.run([sys.executable, os.path.join(ROOT, 'casting-list', 'render.py'), tmp, out], check=True)
    assert os.path.getsize(out) > 400000


def slot(acct, i, day): h, m = SLOTS[acct][i]; return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=NY).astimezone(dt.timezone.utc).isoformat()


def send(s, q, path=None):
    """The reel, its caption and the two buttons."""
    when = dt.datetime.fromisoformat(q['slot']).astimezone(NY); head = '@%s, %s at %s New York time' % (q['account'], when.strftime('%a %b ') + str(when.day), when.strftime('%I:%M %p').lstrip('0'))
    kb = {'inline_keyboard': [[{'text': 'Approve', 'callback_data': 'ap:' + q['id']}, {'text': 'Skip', 'callback_data': 'sk:' + q['id']}]]}; txt = (head + '\n\n' + q['caption'])[:1020]
    m = tg.call('sendVideo', ('video', path), chat_id=str(s['chat']), caption=txt, reply_markup=kb, supports_streaming='true', width='1080', height='1920')
    q['msg'] = m['message_id']; q['head'] = head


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
        try: render(style, topic, items, out, day)
        except Exception as e:
            if style != 'dealer': raise
            import eleven
            if not isinstance(e, eleven.Unavailable): raise
            log('no voice:', e); notes.append('The dealer’s voice was over its limit, so %s gets a list instead.' % ds); style = 'list'; render(style, topic, items, out, day)
        taken |= set(ids); s['topics'][topic] = ds; s['used'].update({k: ds for k in ids}); log('made', qid, style, [x['title'] for x in items])
        s['queue'].append(dict(id=qid, account='nickbenakcasting', style=style, topic=topic, ids=ids, slot=slot('nickbenakcasting', i, day), url=RAW + 'media/%s.mp4' % qid, caption=caption(pick.TOPICS[topic], items), status='new'))
    st = json.load(open(os.path.join(HERE, 'stories.json'))); done = {q['id'] for q in s['queue']} | set(s.get('stories_done', [])); left = [x for x in st if x['id'] not in done]
    for i in range(2):
        if ('clubs.create', slot('clubs.create', i, day)) in have or not left: continue
        x = left.pop(0); s['queue'].append(dict(id=x['id'], account='clubs.create', style='story', slot=slot('clubs.create', i, day), url=RAW + 'story-videos/' + x['file'], caption=x['caption'], status='new')); s.setdefault('stories_done', []).append(x['id'])
    if len(left) <= 4: notes.append('%s story videos left after these for @clubs.create.' % (len(left) or 'No'))
    state.save(s); json.dump(notes, open(os.path.join(ROOT, 'media', 'notes.json'), 'w')); log(notes)


def deliver():
    """After the videos are on the media branch: send what the group has not seen."""
    s = state.load()
    os.makedirs(MEDIA, exist_ok=True)
    for q in list(s['queue']):
        if q['status'] == 'dropped' and q.get('msg'):
            try: tg.call('deleteMessage', chat_id=s['chat'], message_id=q['msg'])
            except RuntimeError as e: print(e)
            q['msg'] = None
        if q['status'] != 'new' or q.get('msg'): continue
        p = os.path.join(MEDIA, os.path.basename(q['url']))
        if not os.path.exists(p): urllib.request.urlretrieve(q['url'], p)
        send(s, q, p); state.save(s, True, 'sent ' + q['id'])
    f = os.path.join(MEDIA, 'notes.json')
    if os.path.exists(f) and json.load(open(f)): tg.say(s, '\n'.join(json.load(open(f))))


if __name__ == '__main__': deliver() if 'deliver' in sys.argv else main()
