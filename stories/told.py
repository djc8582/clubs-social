"""Draws and films a story video from told.json and its voice.  python3 stories/told.py <voice folder> <out folder> <id>... [--sheet]
The voice folder has <id>/line_N.wav and <id>/lines.json (voice.yml makes them from lines.json)."""
import base64, functools, http.server, json, os, subprocess, sys, tempfile, threading, wave
import numpy as np
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H, 'src'); MUS = os.path.join(H, '..', 'music', 'clubs.wav'); R = 48000; BT = 60 / 143.5547; FPS = 30
START = [64, 32, 176]                                                        # where the music comes in, in beats
PAGE = '''<!doctype html><meta charset=utf8><style>@font-face{font-family:Black;src:url(black.ttf)}@font-face{font-family:Reg;src:url(reg.ttf)}@font-face{font-family:Ital;src:url(ital.ttf)}body{margin:0}img{display:none}</style><canvas id=c width=1080 height=1920></canvas><img id=pp src=paper.png><img id=sp src=speck.png><img id=wm src=wmw.png><img id=wmk src=wmk.png>
<script>const VV=%s,TL={[VV]:%s},ST=%s</script><script src=lib.js></script><script src=cap.js></script><script src=kit2.js></script><script>window.ready=0;Promise.all(['Black','Reg','Ital'].map(f=>document.fonts.load('40px '+f)).concat([...document.images].map(i=>i.decode()))).then(()=>{const s=document.createElement('script');s.src='scene.js';document.body.append(s)});window.frame=t=>{T_=t;BF=Math.floor(t*8)%%5;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;window[VV](t);return cv.toDataURL('image/jpeg',.93)}</script>'''


def timeline(d):
    """The lines one after another, each on a beat, with the last thing said before the turn and the ending given more air."""
    ls = json.load(open(os.path.join(d, 'lines.json'))); t = .22; L = []; tr = np.zeros(R * 90, 'f4'); n = len(ls)
    for i, l in enumerate(ls):
        if i: t = np.ceil((t - .02) / BT) * BT
        y = wav16(os.path.join(d, 'line_%d.wav' % i)); a = int(t * R); tr[a:a + len(y)] += y; L.append(dict(t=round(float(t), 3), d=l['dur'], text=l['text'], w=[[w, round(float(t + s), 3), round(float(t + e), 3)] for w, s, e in l['words']])); t += l['dur'] + .12 + (4 if i == n - 1 else 2.5 if i == n - 2 else 1) * BT
    dur = round(float(t), 2); tr = tr[:int(dur * R)]; k = int(dur * 30) + 1; env = [float(np.sqrt((tr[int(q * 1600):int(q * 1600) + 1600] ** 2).mean() + 1e-12)) for q in range(k)]; m = np.percentile([e for e in env if e > .005], 92)
    return dict(dur=dur, L=L, env=np.clip(np.array(env) / m, 0, 1).round(2).tolist(), bt=BT), tr


def wav16(f):
    """line_N.wav is whatever ffmpeg made of a float: read it through ffmpeg again."""
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'], capture_output=True, check=True).stdout, 'f4')


def blip(k):
    t = np.arange(int(R * .4)) / R; rng = np.random.default_rng(3)
    if k == 'pop': return .45 * np.sin(2 * np.pi * (420 * t + 420 * (1 - np.exp(-t * 50)) / 50)) * np.exp(-t * 34)
    if k == 'whoosh': n = rng.standard_normal(len(t)); return .16 * np.convolve(n, np.ones(12) / 12, 'same') * np.sin(np.clip(t / .3, 0, 1) * np.pi)
    return .8 * np.sin(2 * np.pi * (60 * t + 90 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-t * 15) + .2 * rng.standard_normal(len(t)) * np.exp(-t * 80)      # thud


def cue(tl, i, c):
    if not isinstance(c, str): return tl['L'][i]['t'] + c
    w, k = (c.split('#') + ['0'])[:2]; q = [x for x in tl['L'][i]['w'] if w in x[0].lower()]
    if len(q) <= int(k): raise SystemExit('no word "%s" in line %d: %s' % (c, i, tl['L'][i]['text']))
    return q[int(k)][1]


def events(tl, st):
    """A small sound for everything that appears. Also the check that every cue is a word that is really said."""
    ev = [(.25, 'pop')] + [(l['t'] - .2, 'whoosh') for l in tl['L'][1:]]
    for i, s in enumerate(st['scenes']):
        for p in s.get('prop') or []:
            if p[4] != 0: ev.append((cue(tl, i, p[4]) - .1, 'thud' if 'stamp' in p[0] or p[0] in ('light', 'money') else 'pop'))
            if isinstance(p[-1], dict): cue(tl, i, p[-1]['till'])
        for w in s.get('who') or []:
            o = w[5] if len(w) > 5 else {}
            if o.get('at'): ev.append((cue(tl, i, o['at']) - .1, 'pop'))
            if o.get('then'): cue(tl, i, o['then'][0])
        if s.get('sign') and s['sign'][1] != 0: ev.append((cue(tl, i, s['sign'][1]) - .1, 'pop'))
    n = len(tl['L']) - 1; return ev + [(cue(tl, n, "i'm") - .1, 'pop'), (cue(tl, n, 'go') - .1, 'thud')]


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path.startswith('/page'): b = s.server.page.encode(); s.send_response(200); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(b)
        else: super().do_GET()


def make(voices, out, ids, sheet):
    st = json.load(open(os.path.join(H, 'told.json'))); os.makedirs(out, exist_ok=True); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=SRC)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None); g = b.new_page(viewport=dict(width=1080, height=1920)); bad = []; g.on('pageerror', lambda e: bad.append(str(e)[:300]))
        for v in ids:
            tl, vo = timeline(os.path.join(voices, v)); ev = events(tl, st[v]); srv.page = PAGE % (json.dumps('v_' + v), json.dumps(tl), json.dumps(st[v])); g.goto('http://127.0.0.1:%d/page?%s' % (srv.server_port, v)); g.wait_for_function('window.ready==1', timeout=60000); fr = lambda t: base64.b64decode(g.evaluate('t=>frame(t)', t).split(',')[1])
            if sheet:
                import io; from PIL import Image
                ts = [l['t'] + (l['d'] - .1) * k for l in tl['L'] for k in (.45, 1)]; S = Image.new('RGB', (8 * 270, (len(ts) + 7) // 8 * 480))
                for i, t in enumerate(ts): S.paste(Image.open(io.BytesIO(fr(t))).resize((270, 480)), (i % 8 * 270, i // 8 * 480))
                S.save(os.path.join(out, v + '.jpg'), quality=88); print(v, tl['dur'], bad); assert not bad; continue
            n = int(tl['dur'] * R); fx = np.zeros(n + R, 'f4')
            for t, k in ev: y = blip(k); a = int(max(0, t) * R); fx[a:a + len(y)] += y[:len(fx) - a] * .3
            d = tempfile.mkdtemp(); vo.astype('f4').tofile(d + '/v'); fx[:n].tofile(d + '/f'); D = tl['dur']; o = os.path.join(out, 'told_%s.mp4' % v)
            f = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', d + '/v', '-ss', '%.3f' % (.464 + START[len(v) % 3] * BT), '-t', '%.3f' % D, '-i', MUS, '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', d + '/f', '-filter_complex',
                '[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]highpass=f=85,equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=0.1:ratio=3:attack=5:release=90,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit[a][k];[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-4,aresample=48000[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=15:release=220[mm];[3:a]aformat=channel_layouts=stereo[f];[a][mm][f]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89:level=0,afade=t=out:st=%.3f:d=0.35[o]' % (D - .35),
                '-map', '[v]', '-map', '[o]', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % D, '-movflags', '+faststart', o[:-4] + '.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(int(D * FPS)): f.stdin.write(fr(i / FPS))
            f.stdin.close(); assert f.wait() == 0 and not bad, bad; os.replace(o[:-4] + '.tmp.mp4', o); print(v, round(D, 1), 's', os.path.getsize(o) // 1000, 'KB', flush=True)


if __name__ == '__main__': a = [x for x in sys.argv[1:] if x != '--sheet']; make(a[0], a[1], a[2:] or list(json.load(open(os.path.join(H, 'told.json')))), '--sheet' in sys.argv)
