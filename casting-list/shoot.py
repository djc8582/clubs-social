"""Films one page of casting-list with Clubs music and small sounds.  python3 shoot.py chat|fake|pair job.json out.mp4 [--stills]
A page has init(job) -> seconds, draw(t), SFX = [[second, kind]] and LOOK = [seconds worth looking at]."""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); FPS = 30; MUS = os.path.join(H, '..', 'music', 'clubs.wav'); R = 48000


def sound(k):
    t = np.arange(int(R * .5)) / R; rng = np.random.default_rng(3)
    if k == 'in': return .5 * np.sin(2 * np.pi * (520 * t + 260 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 38)
    if k == 'out': return .5 * np.sin(2 * np.pi * (760 * t + 700 * (1 - np.exp(-t * 50)) / 50)) * np.exp(-t * 42)
    if k == 'tick': return .35 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 130)
    if k == 'paper': n = rng.standard_normal(len(t)); return .22 * (n - np.convolve(n, np.ones(9) / 9, 'same')) * np.exp(-t * 26)
    return .95 * np.sin(2 * np.pi * (62 * t + 90 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-t * 15) + .3 * rng.standard_normal(len(t)) * np.exp(-t * 75)      # stamp


page, job, o = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]).removesuffix('.mp4')
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or None); g = br.new_page(viewport=dict(width=1080, height=1920)); g.goto('file://%s/%s.html' % (H, page))
    g.evaluate('Promise.all(["600 90px N","700 40px A","500 40px A"].map(f=>document.fonts.load(f)))'); D = g.evaluate('d=>init(d)', json.load(open(job))); g.evaluate('draw(0)'); g.wait_for_timeout(900)
    if '--stills' in sys.argv:
        for i, t in enumerate(g.evaluate('LOOK')): g.evaluate('draw(%f)' % t); g.screenshot(path='%s_%d.jpg' % (o, i), type='jpeg', quality=90)
        print(round(D, 2)); sys.exit()
    fx = np.zeros(int(R * (D + 1)))
    for t, k in g.evaluate('SFX'): y = sound(k); a = int(t * R); fx[a:a + len(y)] += y[:max(0, len(fx) - a)]
    w = tempfile.mktemp('.wav'); f = wave.open(w, 'wb'); f.setparams((1, 2, R, 0, 'NONE', '')); f.writeframes((np.clip(fx, -1, 1) * 32000).astype('<i2').tobytes()); f.close()
    f = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-ss', '6.6873', '-t', '%.3f' % D, '-i', MUS, '-i', w, '-filter_complex',
        '[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]aresample=48000,volume=0.6[m];[2:a]aformat=channel_layouts=stereo[f];[m][f]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.5[a]' % (D - .5), '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-crf', '19', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(int(D * FPS)): g.evaluate('draw(%f)' % (i / FPS)); f.stdin.write(g.screenshot(type='jpeg', quality=92))
    f.stdin.close(); assert f.wait() == 0; os.replace(o + '.tmp.mp4', o + '.mp4'); print(o, round(D, 2))
