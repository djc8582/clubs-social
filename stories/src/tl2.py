import json,numpy as np,soundfile as sf
V='/tmp/sv/';BT=60/143.5547
AIR={'v5':[1,.5,1,1,1,.5,3.5,1,3.5],'v6':[1,1,1,.5,1,1,2,4]};LEAD={'v5':.2,'v6':.25}
out={}
for v in AIR:
    d=json.load(open(V+v+'/lines.json'));t=LEAD[v];L=[];track=np.zeros(int(70*48000),'f4')
    for i,l in enumerate(d):
        if i: t=np.ceil((t-.02)/BT)*BT
        y,_=sf.read(V+f'{v}/line_{i}.wav',dtype='float32');a=int(t*48000);track[a:a+len(y)]+=y
        L.append(dict(t=round(float(t),3),d=l['dur'],text=l['text'],w=[[w,round(float(t+s),3),round(float(t+e),3)] for w,s,e in l['words']]));t+=l['dur']+.12+AIR[v][i]*BT
    dur=round(float(t),2);track=track[:int(dur*48000)];sf.write(f'{v}_vo.wav',track,48000)
    n=int(dur*30)+1;env=[float(np.sqrt((track[int(k*1600):int(k*1600)+1600]**2).mean()+1e-12)) for k in range(n)];m=np.percentile([e for e in env if e>.005],92)
    out[v]=dict(dur=dur,L=L,env=np.clip(np.array(env)/m,0,1).round(2).tolist(),bt=BT);print(v,dur,[l['t'] for l in L])
b=lambda k:round(k*BT,3)
out['v7']=dict(dur=b(80),L=[],env=[.3]*2000,bt=BT);print('v7',b(80))
old=json.loads(open('tl.js').read()[10:-1]);old.update(out);open('tl.js','w').write('window.TL='+json.dumps(old)+';')
