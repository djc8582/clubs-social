"""Five projects, one full-screen photo and one line each.  python3 five.py job.json out.mp4 [--stills]
job: {"label": "5 strange projects that need people", "end": ["All five", "are open now"], "items": [{"hook": [lines], "need", "where", "title", "photo", "pos"}]}"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); FPS = 30; MUS = os.environ.get('MUSIC', os.path.join(H, '..', 'music', 'clubs.wav'))
d = json.load(open(sys.argv[1])); o = os.path.abspath(sys.argv[2]).removesuffix('.mp4'); assert len(d['items']) == 5
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or None); g = br.new_page(viewport=dict(width=1080, height=1920)); g.goto('file://' + H + '/five.html')
    g.evaluate('Promise.all(["600 90px N","700 40px A","500 40px A"].map(f=>document.fonts.load(f)))'); D = g.evaluate('d=>init(d)', d); g.evaluate('draw(0)'); g.wait_for_timeout(900); g.evaluate('document.fonts.ready')
    if '--stills' in sys.argv:
        S = g.evaluate('S.concat([end])')
        for i, t in enumerate([0] + [x + 1.4 for x in S[1:]]): g.evaluate('draw(%f)' % t); g.screenshot(path='%s_%d.jpg' % (o, i), type='jpeg', quality=90)
        print(D); sys.exit()
    f = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-ss', '6.6873', '-t', '%.3f' % D, '-i', MUS, '-filter_complex',
        '[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.5[a]' % (D - .5), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-maxrate', '8M', '-bufsize', '16M',
        '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(int(D * FPS)): g.evaluate('draw(%f)' % (i / FPS)); f.stdin.write(g.screenshot(type='jpeg', quality=92))
    f.stdin.close(); assert f.wait() == 0; os.replace(o + '.tmp.mp4', o + '.mp4'); print(o, round(D, 2))
