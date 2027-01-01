"""Draws every carousel in carousel/drafts that has no slides yet, puts them on the `drafts` branch and lines them up for Telegram.
A draft file: id, title (the Telegram line), when (New York time), caption, slides (photos by Pexels number)."""
import datetime as dt, glob, hashlib, json, os, shutil, subprocess, sys, urllib.request, zoneinfo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import cover, images, photos, state, stock
NY = zoneinfo.ZoneInfo('America/New_York'); REPO = 'djc8582/clubs-social'; OUT = '/tmp/drafts'; run = lambda *a, **k: subprocess.run(a, check=True, **k)


def photo(n, w, h):
    try: return urllib.request.urlopen(urllib.request.Request('https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=%d&h=%d&fit=crop&dpr=1' % (n, n, w, h), headers={'User-Agent': 'Mozilla/5.0 (clubs-social)'}), timeout=60).read()
    except OSError: return None


def given(n):
    """What lies in data/covers for this post, so new photos mean a new cover."""
    fs = sorted(glob.glob(os.path.join(ROOT, 'data', 'covers', n + '.jpg')) + glob.glob(os.path.join(ROOT, 'data', 'covers', n, '*'))); return ''.join(os.path.basename(f) + hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in fs)


def main():
    s = state.load(); have = {q['id'] for q in s['queue']}; shutil.rmtree(OUT, True)
    url = 'https://x-access-token:%s@github.com/%s' % (os.environ['GITHUB_TOKEN'], REPO)
    if subprocess.run(['git', 'clone', '-q', '-b', 'drafts', url, OUT], capture_output=True).returncode: run('git', 'init', '-q', '-b', 'drafts', OUT)
    soon = {q['id'] for q in s['queue'] if q['status'] in ('new', 'waiting') and dt.datetime.fromisoformat(q['slot']) > dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)}
    redo = os.environ.get('REDO', '').split(); new = []; given_ = {}; wrong = []; drawn = False
    for f in sorted(glob.glob(os.path.join(ROOT, 'carousel', 'drafts', '*.json'))):
        d = json.load(open(f)); d['id'] = 'car-' + d['id']
        mark = hashlib.sha256((json.dumps(d, sort_keys=True) + open(os.path.join(ROOT, 'carousel', 'render.py')).read() + given(d['id'][4:]) + 'v3').encode()).hexdigest(); mf = os.path.join(OUT, d['id'], 'mark.txt')
        if d['slides'][0].get('photo_given') and not given(d['id'][4:]): print('waiting for its cover photo', d['id']); continue
        if d.get('hold') == 'photos': continue                                # its photos are still being chosen
        if d.get('hold') and os.path.exists(mf) and open(mf).read() == mark: continue
        if d['id'] in have and d['id'] not in redo and (d['id'] not in soon or os.path.exists(mf) and open(mf).read() == mark): continue      # a queued one is redrawn when its look changes, never within an hour of posting
        day = dt.datetime.fromisoformat(d['when']).date() if d.get('when') else dt.date.today()
        real = os.path.join(ROOT, 'data', 'covers', d['id'][4:] + '.jpg')                     # the real photo of the person or film, when somebody has given one
        if os.path.exists(real): [d['slides'][0].pop(k, None) for k in ('ai', 'img', 'pexels', 'commons')]; d['slides'][0]['photo'] = real
        elif os.path.isdir(real[:-4]):                                              # photos put there by a person or by their own finder: the whole photo is the cover
            import collage
            try: d['slides'][0]['photo'] = collage.make(real[:-4], '/tmp/collage-%s.jpg' % d['id']); [d['slides'][0].pop(k, None) for k in ('ai', 'img', 'pexels', 'commons')]
            except Exception as e: print('SKIPPED', d['id'], 'the cover photos do not work:', e); continue
        try:
            for x in d['slides']:
                if x.get('img'): x['photo'] = os.path.join(OUT, 'ai', x['img']); x['ai'] = ''; continue        # a finished picture, picked by hand
                if x.get('ai'):
                    raw = images.make(x['ai'], x['type'], os.path.join(OUT, 'ai'), s, dt.datetime.now(dt.timezone.utc).date().isoformat(), stock.FILM if x.get('look') == 'film' else cover.LOOK if x.get('look') else None)
                    from PIL import Image
                    x['photo'] = raw.replace('.jpg', '-fill.jpg').replace(os.path.join(OUT, 'ai'), '/tmp'); im = Image.open(raw); (im if x['type'] == 'cover' else images.fill(im)).resize(im.size, Image.LANCZOS).save(x['photo'], quality=95)
        except images.NoImage as e: print('SKIPPED', d['id'], e); continue
        for x in d['slides']:
            if x.get('commons'):                                             # a free photo from Wikimedia Commons, credited in the caption
                import tempfile
                x['photo'] = stock.fetch(x['commons'], x['type'] == 'cover', tempfile.mkdtemp()); photos.take(s, x['commons']['id'], day)
            if x.get('pexels'):
                n = x.pop('pexels'); w, h = (1080, 1350) if x['type'] == 'cover' else (1080, 698); p = os.path.join(ROOT, 'carousel', 'drafts', 'px-%d-%d.jpg' % (n, h)); x['photo'] = os.path.basename(p)
                if not os.path.exists(p):
                    b = photo(n, w, h)
                    if b is None:                                        # gone from Pexels: another one nobody has seen
                        print('no photo', n); mine = {k.get('pexels') or k.get('px') for k in d['slides']}; alt, b = next((i, b) for i in photos.free(s, ['set', 'camera', 'stage', 'actor', 'band'], day) if i not in mine for b in [photo(i, w, h)] if b); n = alt; p = os.path.join(ROOT, 'carousel', 'drafts', 'px-%d-%d.jpg' % (n, h)); x['photo'] = os.path.basename(p)
                    open(p, 'wb').write(b)
                x['px'] = n; photos.take(s, n, day)
        t = os.path.join(ROOT, 'carousel', 'drafts', '_job.json'); json.dump(d, open(t, 'w')); o = os.path.join(OUT, d['id']); shutil.rmtree(o, True)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'carousel', 'render.py'), t, o]).returncode; os.remove(t)
        if r:                                                                      # never let a post out that is not like ours
            wrong.append(d['id']); shutil.rmtree(o, True); [q.update(status='held') for q in s['queue'] if q['id'] == d['id'] and q['status'] in ('new', 'waiting')]; continue
        [os.remove(os.path.join(o, k)) for k in os.listdir(o) if not k.endswith('.jpg')]; js = sorted(os.listdir(o))
        open(os.path.join(o, 'README.md'), 'w').write('# %s\n\n%s\n\n## Caption\n\n%s\n' % (d['title'], '\n\n'.join('![%d](%s)' % (i + 1, k) for i, k in enumerate(js)), d['caption'].replace('\n', '\n\n').replace('#', '\\#')))
        [q.update(ai=any(x.get('ai') or x.get('img') for x in d['slides'])) for q in s['queue'] if q['id'] == d['id']]
        drawn = True; open(os.path.join(o, 'mark.txt'), 'w').write(mark)
        if os.path.isdir(real[:-4]): given_[d['id'][4:]] = (os.path.join(o, js[0]), d['when'], d.get('hold'))
        if d.get('hold'): print('drawn for a look only', d['id']); continue
        new.append(dict(ai=any(x.get('ai') or x.get('img') for x in d['slides']), id=d['id'], account='clubs.create', style='carousel', title=d['title'], kick=d.get('kick') or d['slides'][0].get('kicker'), collab='nickbenakcasting' if (d.get('kick') or d['slides'][0].get('kicker')) == 'Casting call' else '', page='https://github.com/%s/blob/drafts/%s/README.md' % (REPO, d['id']), urls=['https://raw.githubusercontent.com/%s/drafts/%s/%s' % (REPO, d['id'], k) for k in js],
                        caption=d['caption'], slot=dt.datetime.fromisoformat(d['when']).replace(tzinfo=NY).astimezone(dt.timezone.utc).isoformat(), status='waiting' if d.get('draft') else 'new')); print('drawn', d['id'], len(js))
    if not drawn and not os.path.isdir(os.path.join(OUT, 'ai')): return
    if not subprocess.run(['git', '-C', OUT, 'status', '--porcelain'], capture_output=True, text=True).stdout.strip(): print('nothing new'); wrong and (state.save(s, True, 'held back'), sys.exit('held back: ' + ', '.join(wrong))); return
    for a in (['config', 'user.name', 'clubs-social'], ['config', 'user.email', 'clubs-social@users.noreply.github.com'], ['add', '-A'], ['commit', '-qm', 'drafts']): run('git', '-C', OUT, *a)
    run('git', '-C', OUT, 'push', '-q', url, 'drafts'); s['queue'] += [q for q in new if q['id'] not in have]; import ask; [ask.shown(s, i, *v) for i, v in given_.items()]; state.save(s, True, 'new drafts')
    if wrong: sys.exit('held back, not like our posts: ' + ', '.join(wrong))


if __name__ == '__main__': main()
