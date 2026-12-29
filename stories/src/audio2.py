import numpy as np,subprocess,json,re
import soundfile as sf
src=open('/home/claude/clubs2/audio.py').read();exec(src[:src.index('B=60/104.72')])
TL=json.loads(open('tl.js').read()[10:-1]);BT=60/143.5547
mus,_=sf.read('/mnt/user-data/uploads/clubs.wav',dtype='float32') if False else (load('/mnt/user-data/uploads/clubs.wav'),0)
def wd(v,li,w,k=0):
    q=[x for x in TL[v]['L'][li]['w'] if w in x[0].lower()];return q[k][1]
l=lambda v:[x['t'] for x in TL[v]['L']]
def pops(v): return []

L5,L6=l('v5'),l('v6');bt=BT
E={'v5':[(.3,'whoosh'),(.42,'thud'),(wd('v5',0,'stole')-.1,'whoosh'),(L5[1]+.1,'whoosh'),(wd('v5',1,'guitarist')-.3,'pop'),(wd('v5',2,'daft'),'thud'),(wd('v5',2,'punky'),'thud'),(wd('v5',2,'thrash'),'thud'),(L5[3],'thud'),(L5[4]-.2,'whoosh'),(wd('v5',4,'two')-.1,'pop'),(L5[5]-.2,'whoosh'),(wd('v5',5,'insult')-.3,'whoosh'),(wd('v5',5,'name')-.1,'pop'),(L5[6],'ding'),(L5[7]-.2,'whoosh'),(wd('v5',7,'phoenix')-.1,'ding'),(L5[8]-.2,'whoosh'),(wd('v5',8,'worst')-.1,'pop'),(wd('v5',8,"i'm")-.1,'whoosh'),(wd('v5',8,'go')-.1,'ding')],
'v6':[(.25,'whoosh'),(.9,'pop'),(L6[1]-.2,'whoosh'),(wd('v6',1,'math')-.1,'pop'),(L6[2]-.2,'whoosh')]+[(L6[2]+.4+i*.24,'clack') for i in range(8)]+[(wd('v6',2,'dumb')-.1,'pop'),(L6[3]-.2,'whoosh'),(L6[3]+.7,'thud'),(wd('v6',3,'two')-.2,'ding'),(wd('v6',3,'friends')-.3,'pop'),(L6[4]-.2,'whoosh')]+[(L6[4]+i*bt*1.55,'thud') for i in range(1,6)]+[(L6[5]-.2,'whoosh'),(wd('v6',5,'clooney')-.1,'ding'),(L6[6]-.2,'whoosh'),(wd('v6',6,'1997')-.1,'ding'),(L6[7]-.2,'whoosh'),(wd('v6',7,'go')-.1,'ding')],
'v7':[(0,'thud')]+[(bt*k,'door') for k in (14,39,56)]+[(bt*k,'whoosh') for k in (7,21,31,48,66)]+[(bt*(48+i),'clack') for i in range(4)]+[(bt*52,'ding'),(bt*73,'pop')]}
sf.write('v7_vo.wav',np.zeros(100,'f4'),48000)
first=.464;START={'v5':64,'v6':32,'v7':176,'v1':16,'v2':64,'v3':32,'v4':176} # in beats from the first
import sys
for v in sys.argv[1:] or list(E):
    dur=TL[v]['dur'];n=int(dur*SR);s=first+START[v]*BT;m=mus[int(s*SR):int(s*SR)+n].copy();m*=(.23 if v=='v7' else .115)/np.sqrt((m**2).mean())
    vo,_=sf.read(f'{v}_vo.wav',dtype='float32');vo=np.pad(vo,(0,max(0,n-len(vo))))[:n]
    act=np.convolve((np.abs(vo)>.01).astype('f4'),np.ones(int(.18*SR))/int(.18*SR),'same');act=np.clip(act*3,0,1);duck=1-.60*act
    k=int(.12*SR);duck=np.convolve(np.pad(duck,(k//2,k-k//2-1),'edge'),np.ones(k)/k,'valid');m*=duck[:,None]
    m[:150]*=np.linspace(0,1,150)[:,None];f=int(.35*SR);m[-f:]*=np.linspace(1,0,f)[:,None]
    for t,kk in E[v]:
        w=fx(kk)*.22;i=int(max(0,t)*SR)
        if i<n: w=w[:n-i];m[i:i+len(w)]+=w[:,None]
    np.column_stack([vo,vo]).astype('f4').tofile('vo.raw');m.astype('f4').tofile('mu.raw')
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','vo.raw','-f','f32le','-ar','48000','-ac','2','-i','mu.raw','-i',f'{v}_silent.mp4','-filter_complex','[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a]' if v=='v7' else '[0:a]highpass=f=85,equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=0.1:ratio=3:attack=5:release=90,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000[v];[v][1:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=0[a]','-map','2:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'{v}.mp4'],check=True);print(v,'ok')
