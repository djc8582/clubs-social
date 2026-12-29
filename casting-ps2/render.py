"""python render.py list.json voice_dir out.mp4   (add: sheet "0,1.2,it[0]+1,out+1,pick"  for test frames in sheet.jpg)
voice_dir: line_0..N-1.wav (one per project, the first is the hook and its card is in the air on frame one), line_N.wav (goodbye; one of its words must be "So")
and lines.json = [{"text", "dur", "words": [[word, start, end], ...]}] in the same order."""
import json,sys,subprocess,base64,threading,http.server,time,os
import numpy as np,cv2
from playwright.sync_api import sync_playwright
LIST,VD,OUT=[os.path.abspath(x) for x in sys.argv[1:4]];MODE=sys.argv[4] if len(sys.argv)>4 else 'full';HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE);MUS=os.environ.get('MUSIC') or os.path.join(HERE,'..','music','clubs.wav');SR=48000;BT=60/143.5547;q=lambda x:np.ceil(x/BT-1e-6)*BT
X=json.load(open(LIST));L=json.load(open(VD+'/lines.json'));N=len(X['items']);SP=1.16
def rd(i): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{VD}/line_{i}.wav','-af',f'atempo={SP}','-ar','48000','-ac','1','-f','f32le','-'],capture_output=True).stdout,'f4')
y=[rd(i) for i in range(len(L))]
for l in L: l['words']=[[w[0],w[1]/SP,w[2]/SP] for w in l['words']]
def ends(l): return l['words'][-1][2]
at=[];it=[];t=0
for i in range(N):
    s=float(q(t)) if i else -.2;it.append(s);at.append(s+.24 if i else .08);t=max(at[-1]+ends(L[i])+.22,s+BT*5)
out=float(q(t));at.append(out+.15);W=L[-1]['words'];k=next(i for i,w in enumerate(W) if w[0].lower().startswith('so'));look=at[-1]+W[k][1]-.1;pick=at[-1]+ends(L[-1])+.8;D=round(pick+.8,2)
TL=dict(items=it,out=out,look=look,pick=pick);lines=[]
for l,a in zip(L,at):
    pg=[];c=[];n=0
    for w in l['words']:
        c.append(w);n+=len(w[0])+1
        if (w[0][-1] in '.?!' and n>12 and w is not l['words'][-1]) and (len(' '.join(z[0] for z in l['words']))>56): pg.append(c);c=[];n=0
    if c: pg.append(c)
    lines.append(dict(t=a,words=l['words'],pages=[dict(t=p[0][1],w=p) for p in pg]))
vo=np.zeros(int(D*SR),'f4')
for a,z in zip(at,y): i=int(a*SR);z=z[:len(vo)-i];vo[i:i+len(z)]+=z
h=SR//60;e=np.array([np.sqrt((vo[i*h:(i+1)*h]**2).mean()) for i in range(len(vo)//h)]);e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e[e>.01],88),0,1)
X.update(tl=TL,env=[round(float(v),3) for v in e],lines=lines);print({k:np.round(v,2).tolist() for k,v in TL.items()},'D',D)
B8=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]);dm=np.tile((B8/16*8).astype('u1'),(240,135))[...,None].repeat(3,2);scan=np.ones((1920,1,1),'f4');scan[1::4]=.93;scan[2::4]=.93;scan8=(scan*255).round().astype('u1').repeat(1080,1).repeat(3,2)
def look_(i):
    i=cv2.add(i,dm)&0xF8;i=cv2.resize(i,(1080,1920),interpolation=cv2.INTER_LINEAR);return cv2.multiply(i,scan8,scale=1/255)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
if __name__=='__main__' and MODE!='audio':
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking']);g=b.new_page(viewport=dict(width=540,height=960));g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.on('console',lambda m:m.type in('error','warning') and print('C',m.text[:300]))
        g.goto(f'http://127.0.0.1:{srv.server_port}/page.html');g.wait_for_function('!!window.init');g.evaluate('x=>init(x)',X)
        fr=lambda t:look_(cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate('t=>frame(t)',float(t)).split(',')[1]),'u1'),1))
        fr(0)
        if MODE=='sheet':
            ts=[eval(a,dict(TL=TL,it=it,out=out,look=look,pick=pick,D=D)) for a in sys.argv[5].split(',')];s=time.time();ims=[cv2.resize(fr(t),(480,853),interpolation=3) for t in ts];print((time.time()-s)/len(ts),'s/f')
            c=4
            while len(ims)%c: ims.append(ims[0]*0)
            cv2.imwrite('sheet.jpg',np.vstack([np.hstack(ims[k:k+c]) for k in range(0,len(ims),c)]),[1,90])
        else:
            f=subprocess.Popen('ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 21 -maxrate 6M -bufsize 12M -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 silent.tmp.mp4'.split(),stdin=subprocess.PIPE);s=time.time()
            for k in range(int(D*30)): f.stdin.write(fr(k/30).tobytes())
            f.stdin.close();assert f.wait()==0;os.replace('silent.tmp.mp4','silent.mp4');print('rendered',round(time.time()-s),'s')
        b.close()
from scipy.signal import butter,sosfilt
rng=np.random.default_rng(3);n=int(D*SR);fx=np.zeros(n,'f4')
def add(t,z,g=1):
    i=max(0,int(t*SR));z=z[:max(0,n-i)];fx[i:i+len(z)]+=np.float32(z*g)
def bp(z,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),z)
def tt(d): return np.arange(int(d*SR))/SR
u=tt(.3);wh=bp(rng.standard_normal(len(u)),900,5200)*np.sin(np.pi*np.clip(u/.3,0,1))**2;u=tt(.05);sn=bp(rng.standard_normal(len(u)),1800,9000)*np.exp(-u*110);u=tt(.12);th=np.sin(2*np.pi*150*u*np.exp(-u*3))*np.exp(-u*40)+.4*bp(rng.standard_normal(len(u)),500,3000)*np.exp(-u*70)
bl=lambda f,d=.09:(np.sign(np.sin(2*np.pi*f*tt(d)))*.4+np.sin(2*np.pi*f*tt(d)))*np.exp(-tt(d)*32)
for k in np.arange(.02,it[0]-.55,1/(1.55*9)): add(k,sn,.16+.05*rng.random())
for i,s in enumerate(it): add(s-.03,wh,.5);add(s,sn,.8);add(s+.4,sn,.3);add((it[i+1] if i<N-1 else out-.05)+.24,th,.55)
add(look+.55,bl(620),.16);add(pick-.85,bl(780,.06),.13);add(pick-.45,bl(780,.06),.13)
for j,f in enumerate((784,1047,1568)): add(pick+j*.075,bl(f,.3),.17)
vo.astype('f4').tofile('vo.raw');fx.tofile('fx.raw')
if MODE!='sheet':
    # music starts on a downbeat of the track so card one lands on a bar
    st=8*4*BT-0
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','1','-i','vo.raw','-ss',f'{st:.4f}','-t',str(D),'-i',MUS,'-f','f32le','-ar','48000','-ac','1','-i','fx.raw','-i','silent.mp4','-filter_complex',f'[0:a]highpass=f=80,acompressor=threshold=0.1:ratio=3:attack=5:release=90,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit[v][k];[1:a]loudnorm=I=-22:TP=-4,aresample=48000[m];[m][k]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[md];[2:a]aformat=channel_layouts=stereo,volume=0.55[f];[v][md][f]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.89:level=0,afade=t=out:st={D-.35:.2f}:d=0.35[a]','-map','3:v','-map','[a]','-t',str(D),'-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT],check=True)
