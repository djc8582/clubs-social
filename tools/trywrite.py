"""Writes and draws a few posts to look at. Nothing is queued. -> `try-look` branch"""
import datetime as dt, json, os, shutil, subprocess, sys
sys.path.insert(0, 'bot'); import autodraft as a, state, photos
s = state.load(); os.makedirs('/tmp/look', exist_ok=True); n = 0
for d in a.options(s, dt.date(2027, 1, 3)):
    w = a.written(d); print('RESULT', d['id'], w and w['title'])
    if not w: continue
    for k in w['slides']:
        if k.get('pexels'): k['photo'] = '/tmp/g.jpg'
    from PIL import Image; Image.new('RGB', (1080, 1350), '#345').save('/tmp/g.jpg'); json.dump(w, open('/tmp/w.json', 'w')); subprocess.run([sys.executable, 'carousel/render.py', '/tmp/w.json', '/tmp/look/%d' % n], check=True); json.dump(w, open('/tmp/look/%d/w.json' % n, 'w'), indent=1, ensure_ascii=False); n += 1
    if n == 6: break
