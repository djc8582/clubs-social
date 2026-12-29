import numpy as np,cv2
rng=np.random.default_rng(5);H,W=1920,1080
G=[cv2.GaussianBlur(rng.normal(size=(H,W)).astype('float32'),(0,0),.9) for _ in range(7)];G=[(g/g.std()*7).astype('int16') for g in G]
yy,xx=np.mgrid[0:H,0:W].astype('float32');d=((np.abs(xx-540)/560)**6+(np.abs(yy-960)/985)**6);V=np.clip(1.12-.75*d-.22*(((xx-540)/700)**2+((yy-960)/1250)**2),0,1);V8=(V*255).astype('uint8')
lut=np.zeros((256,1,3),'uint8');g=np.arange(256)/255.;g=np.clip((g-.03)*1.06,0,1);lut[:,0,0]=(16+g*200).astype('uint8');lut[:,0,1]=(20+g*222).astype('uint8');lut[:,0,2]=(24+g*228).astype('uint8')
def old(i,t):
    k=int(t*24);r=np.random.default_rng(k)
    dx,dy=np.sin(k*.9)*1.6+r.normal()*.7,np.sin(k*.53)*2.2+r.normal()*.9
    i=cv2.warpAffine(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),np.float32([[1.012,0,dx-6.5],[0,1.012,dy-11.5]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(i,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H));i=cv2.addWeighted(i,.86,b,.16,0)
    i=np.clip(i.astype('int16')+np.roll(G[k%7],(k*37%200,k*91%200),(0,1))+int(r.normal()*3.5),0,255).astype('uint8')
    i=cv2.multiply(i,V8,scale=1/255.)
    if r.random()<.35: x=int(r.integers(60,1020));cv2.line(i,(x,0),(x+int(r.integers(-6,6)),H),int(r.integers(170,235)),1,cv2.LINE_AA)
    for _ in range(int(r.integers(0,5))): c=(int(r.integers(0,W)),int(r.integers(0,H)));cv2.ellipse(i,c,(int(r.integers(2,7)),int(r.integers(1,4))),int(r.integers(0,180)),0,360,int(r.choice([25,235])),-1,cv2.LINE_AA)
    return cv2.LUT(cv2.merge([i,i,i]),lut)
FX={'v4':old,'v7':old}
