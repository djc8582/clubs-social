"""The nightly writer for the next casting call and the next project post, drawn but NOT queued. -> `try-look` branch"""
import datetime as dt, json, os, shutil, subprocess, sys
sys.path.insert(0, 'bot'); import autodraft as a, images, state, stock
s = state.load(); a.AI['ai'] = dict(s.get('ai', {})); day = dt.date.today() + dt.timedelta(days=5); os.makedirs('/tmp/look', exist_ok=True)
for casting in (True, False):
    d = next((k for k in (a.safe(k) for k in [d for d in a.options(s, day) if (d['kick'] == 'Casting call') == casting][:3]) if k), None)
    if not d: print('RESULT none', casting); continue
    n = 'casting' if casting else 'project'
    for i, x in enumerate(d['slides']):
        c = x.get('pexels') or x.get('commons')
        if c: p = stock.fetch(c, x['type'] == 'cover', '/tmp'); x['photo'] = p
        elif x.get('ai'): x['photo'] = images.make(x['ai'], x['type'], images.NEW, s, '', stock.FILM)
    json.dump(d, open('/tmp/look/%s.json' % n, 'w'), indent=1, ensure_ascii=False); r = subprocess.run([sys.executable, 'carousel/render.py', '/tmp/look/%s.json' % n, '/tmp/look/' + n]).returncode; print('RESULT', n, r, d['title'], [k.get('pexels') or (k.get('ai') or '')[:90] for k in d['slides'] if k['type'] in ('cover', 'photo')])
