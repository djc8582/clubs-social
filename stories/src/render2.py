import sys,base64,subprocess,time,os,json,threading,http.server,functools
from playwright.sync_api import sync_playwright
import numpy as np,cv2
mode,v=sys.argv[1],sys.argv[2];TL=json.loads(open('tl.js').read()[10:-1])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
post=__import__('post').FX.get(v)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking']);pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('pageerror',lambda e:print('ERR',str(e)[:400]));pg.on('console',lambda m:m.type=='error' and print('C',m.text[:300]));pg.goto(f'http://127.0.0.1:{srv.server_port}/page2.html?v={v}');pg.wait_for_function('window.ready',timeout=120000)
    def fr(t):
        i=cv2.imdecode(np.frombuffer(base64.b64decode(pg.evaluate('([v,t])=>frame(v,t)',[v,t]).split(',')[1]),'uint8'),1)
        return post(i,t) if post else i
    if mode=='sheet':
        s=time.time();ims=[cv2.resize(fr(float(x)),(432,768),interpolation=cv2.INTER_AREA) for x in sys.argv[3].split(',')];print(v,round((time.time()-s)/len(ims),2),'s/frame')
        while len(ims)%5: ims.append(ims[0]*0)
        cv2.imwrite(f'{v}_sheet.jpg',np.vstack([np.hstack(ims[k:k+5]) for k in range(0,len(ims),5)]))
    else:
        fps=int(sys.argv[3]) if len(sys.argv)>3 else 30;part=sys.argv[4] if len(sys.argv)>4 else '0/1';a,c=map(int,part.split('/'));N=int(TL[v]['dur']*30);lo,hi=N*a//c,N*(a+1)//c;s=time.time()
        f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-threads','1',f'{v}_{a}_tmp.mp4'],stdin=subprocess.PIPE)
        for k in range(lo,hi): f.stdin.write(fr(k/30).tobytes())
        f.stdin.close();assert f.wait()==0;os.rename(f'{v}_{a}_tmp.mp4',f'{v}_{a}.mp4');print(v,part,hi-lo,round(time.time()-s),'s')
    b.close()
