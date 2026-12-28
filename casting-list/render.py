"""python3 render.py list.json [--stills]  ->  <slug>.mp4 and <slug>-cover.jpg"""
import sys,json,subprocess,os
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));FPS=30;MUS=os.environ.get('MUSIC',os.path.join(H,'..','music','clubs.wav'))
d=json.load(open(sys.argv[1]));st='--stills' in sys.argv;o=os.path.abspath(sys.argv[2]).removesuffix('.mp4') if len(sys.argv)>2 and not sys.argv[2].startswith('--') else os.path.join(H,d['slug']);assert 3<=len(d['items'])<=5
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=os.environ.get('CHROME') or None);g=br.new_page(viewport=dict(width=1080,height=1920));g.goto('file://'+H+'/page.html')
    g.evaluate('Promise.all(["600 90px N","500 58px F","500 34px A","400 60px P"].map(f=>document.fonts.load(f)))');D=g.evaluate('d=>init(d)',d);g.evaluate('draw(0)');g.wait_for_timeout(500);g.evaluate('document.fonts.ready')
    if st:
        for i,t in enumerate((0,6.3,D-.1)): g.evaluate(f'draw({t})');g.screenshot(path=f'{o}_{i}.png')
        print(D);sys.exit()
    g.screenshot(path=o+'-cover.jpg',type='jpeg',quality=95)
    f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-ss','6.6873','-t',f'{D:.3f}','-i',MUS,'-filter_complex',f'[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={D-.5:.3f}:d=0.5[a]','-map','[v]','-map','[a]','-c:v','libx264','-crf','19','-maxrate','6M','-bufsize','12M','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',o+'.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(int(D*FPS)): g.evaluate(f'draw({i/FPS})');f.stdin.write(g.screenshot(type='jpeg',quality=92))
    f.stdin.close();assert f.wait()==0;os.replace(o+'.tmp.mp4',o+'.mp4');print(o,round(D,2))
