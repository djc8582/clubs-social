// bits shared by the second batch
const Hh=(s,x,y,z,c,o={})=>{g.save();g.translate(x,y);if(o.r)g.rotate(o.r);if(o.s!=null)g.scale(o.s,o.s);g.font=`${z}px ${F[o.f||'B']}`;g.textAlign='center';g.lineJoin='round';if(o.st!==0){g.lineWidth=o.st||z*.17;g.strokeStyle=o.sc||INK;if(o.dr){g.strokeText(s,0,o.dr);g.fillStyle=o.sc||INK;g.fillText(s,0,o.dr)}g.strokeText(s,0,0)}g.fillStyle=c;g.fillText(s,0,0);g.restore()};
const fillC=(c,d,sz=26,r=6)=>{g.fillStyle=c;g.fillRect(0,0,W,H);if(d){g.fillStyle=dots(d,sz,r);g.fillRect(0,0,W,H)}};
const rays=(c,t,x=540,y=900,n=14)=>at(x,y,1,t,()=>{for(let i=0;i<n;i++){g.rotate(Math.PI*2/n);tr([[0,0],[-150,1900],[150,1900]],1);g.fillStyle=c;g.fill()}});
const star5=(x,y,r,f,l=8,rot=0)=>sh(Array.from({length:10},(_,i)=>{const a=i*.6283-1.5708+rot,q=i%2?r*.45:r;return[x+Math.cos(a)*q,y+Math.sin(a)*q]}),{f,l});
const hop=(t,b,ph=0,h=26)=>-Math.abs(Math.sin(t/b*Math.PI+ph))*h;
const laugh=(t,ph=0)=>({nod:Math.sin(t*22+ph)*7,tilt:Math.sin(t*5+ph)*.14,up:-Math.abs(Math.sin(t*11+ph))*14,mouth:2.1,L:[-34,-118,.6],R:[40,-128,2.4]});
const haha=(t,x,y,n=4,c=PAP)=>{for(let i=0;i<n;i++){const q=(t*.9+i/n)%1;S(()=>{g.globalAlpha=Math.sin(q*3.14);Hh('ha',x+Math.sin(i*2.4)*150+q*40,y-q*260,84+i*8,c,{r:Math.sin(i*3)*.3})})}};
const crowdUp=(t,b,y)=>crowd(t,b,y);
const seg=(L,t,n)=>{let s=n-1;for(let i=0;i<n;i++)if(t<(L[i+1]??999)-.06){s=i;break}return s};
const wipe=(t,a,c)=>{const p=(t-a)/.34;if(p<0||p>1)return;S(()=>{g.translate(540,960);g.rotate(-.18);const w=1700;g.fillStyle=c;g.fillRect(-w/2,lerp(-2600,1500,p),w,1100)})};
