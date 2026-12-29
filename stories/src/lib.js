const W=1080,H=1920,INK='#0b0b0b',PAP='#f3f2ef',RED='#e23a2e',GR='#cbc9c4',DK='#141414';
const cv=document.getElementById('c'),g0=cv.getContext('2d',{alpha:false});let g=g0;
let T_=0,BF=0; // time, boil frame
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,P=(t,a,b)=>cl((t-a)/(b-a));
const io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,ou=x=>1-Math.pow(1-cl(x),3),back=(x,c=1.9)=>{x=cl(x);return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const pop=(t,a,d=.3)=>t<a?0:back((t-a)/d);
const hs=n=>{const x=Math.sin(n*127.1+3.7)*43758.5453;return x-Math.floor(x)};
const vn=(s,u)=>{const i=Math.floor(u),f=u-i,q=f*f*(3-2*f);return (hs(s+i*1.37)*(1-q)+hs(s+(i+1)*1.37)*q)*2-1};
function S(f){g.save();f();g.restore()}
function at(x,y,s,r,f){g.save();g.translate(x,y);if(r)g.rotate(r);Array.isArray(s)?g.scale(...s):s!==1&&g.scale(s,s);f();g.restore()}
// ---- hand-inked shapes
function rs(p,close,step=15){const o=[];const n=p.length;for(let i=0;i<(close?n:n-1);i++){const a=p[i],b=p[(i+1)%n],d=Math.hypot(b[0]-a[0],b[1]-a[1]),k=Math.max(1,Math.round(d/step));for(let j=0;j<k;j++)o.push([lerp(a[0],b[0],j/k),lerp(a[1],b[1],j/k)])}if(!close)o.push(p[n-1]);return o}
function rough(p,close,j){const sd=(p[0][0]*.13+p[0][1]*.07+p.length)+BF*31.7;return p.map((q,i)=>[q[0]+vn(sd,i*.33)*j,q[1]+vn(sd+50,i*.33)*j])}
function tr(p,close){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));if(close)g.closePath()}
function br(p,close,w,c){const sd=p[0][0]*.31+p[0][1]*.17+BF*11.3;g.strokeStyle=c;g.lineCap='round';g.lineJoin='round';const n=p.length,m=close?n:n-1,G=3;for(let i=0;i<m;i+=G){g.beginPath();g.moveTo(...p[i]);for(let k=1;k<=G&&i+k<=m;k++)g.lineTo(...p[(i+k)%n]);let q=1+.34*vn(sd,i*.16);if(!close)q*=.55+.45*Math.min(1,Math.min(i,m-i)/5+.15);g.lineWidth=w*q;g.stroke()}}
function sh(p,o={}){const c=o.close!==false,j=o.j??1.5;const q=rough(rs(p,c,o.step),c,j);if(o.f){tr(q,c);g.fillStyle=o.f;g.fill()}if(o.l!==0)br(q,c,o.l||8,o.c||INK);return q}
const ln=(p,w=8,c=INK,j=1.5)=>sh(p,{close:false,l:w,c,j});
function RR(x,y,w,h,r=10){r=Math.min(r,w/2,h/2);const o=[];[[x+w-r,y+r,-1.57],[x+w-r,y+h-r,0],[x+r,y+h-r,1.57],[x+r,y+r,3.14]].forEach(([a,b,s])=>{for(let i=0;i<=5;i++){const t=s+i/5*1.5708;o.push([a+Math.cos(t)*r,b+Math.sin(t)*r])}});return o}
function EL(x,y,a,b=a,n=0){n=n||Math.max(14,Math.round((a+b)/7));return Array.from({length:n},(_,i)=>[x+Math.cos(i/n*6.2832)*a,y+Math.sin(i/n*6.2832)*b])}
const bx=(x,y,w,h,r,f,l=8,c=INK)=>sh(RR(x,y,w,h,r),{f,l,c}),ci=(x,y,r,f,l=8,c=INK)=>sh(EL(x,y,r),{f,l,c,step:12});
function shb(x,y,w,h,r,f,d=14,l=8,c=INK){sh(RR(x+d,y+d,w,h,r),{f:c,l:4,c});bx(x,y,w,h,r,f,l,c)}
const pats={};function dots(c,sz=12,r=3.2){const k=c+sz+r;if(!pats[k]){const q=document.createElement('canvas');q.width=q.height=sz*2;const z=q.getContext('2d');z.fillStyle=c;[[.5,.5],[1.5,1.5]].forEach(([a,b])=>{z.beginPath();z.arc(a*sz,b*sz,r,0,7);z.fill()});pats[k]=g.createPattern(q,'repeat')}return pats[k]}
function tone(p,c=INK,sz=12,r=3){tr(p,true);g.fillStyle=dots(c,sz,r);g.fill()}
function ground(x,y,w,c=INK,a=.9){S(()=>{g.globalAlpha=a;for(let i=0;i<5;i++){const q=w*(1-i*.17)*(.9+.1*hs(i));ln([[x-q/2+vn(i,BF)*6,y+i*7],[x+q/2,y+i*7+2]],5-i*.6,c)}})}
// ---- type
const F={B:'Black',R:'Reg',I:'Ital'};
function T(s,x,y,z,f='B',c=INK,al='center'){g.font=`${z}px ${F[f]}`;g.fillStyle=c;g.textAlign=al;g.fillText(s,x,y)}
function tw(s,z,f='B'){g.font=`${z}px ${F[f]}`;return g.measureText(s).width}
function HL(lead,big,t,a,o={}){const e=o.out?1-P(t,o.out-.1,o.out):1;if(t<a||e<=0)return;const x=o.x??84,mw=o.mw??912,c=o.c||INK,col=o.hi||RED;let y=o.y??330;
 const lz=o.lz||80;S(()=>{g.globalAlpha=e;const w=lead.split(' ');let z=Math.min(lz,lz*mw/tw(lead,lz,'I')),X=x;w.forEach((s,i)=>{const p=cl((t-a-i*.045)/.12);if(p>0)S(()=>{g.globalAlpha=e*p;T(s,X,y+(1-p)*14,z,'I',c,'left')});X+=tw(s+' ',z,'I')});let k=w.length*.045;y+=16;
 big.forEach((L,li)=>{const red=L[0]=='*';const s=L.replace('*','');const zz=Math.min(o.bz||168,(o.bz||168)*mw/tw(s,o.bz||168));y+=zz*.87;let X2=x;s.split(' ').forEach((q)=>{const ww=tw(q,zz);const p=cl((t-a-k)/.13);k+=.09;if(p>0)at(X2+ww/2,y-zz*.35,1.35-.35*ou(p),(1-ou(p))*-.05,()=>{g.globalAlpha=e*cl(p*2);T(q,0,zz*.35,zz,'B',red?col:c)});X2+=ww+zz*.25});y+=zz*.10})});return y}
// ---- characters: suit people. ground = 0, about 305 tall
const limb=(a,b,l1,l2,d)=>{let dx=b[0]-a[0],dy=b[1]-a[1],D=Math.hypot(dx,dy)||1;const M=(l1+l2)*.999;if(D>M){b=[a[0]+dx/D*M,a[1]+dy/D*M];dx=b[0]-a[0];dy=b[1]-a[1];D=M}const k=(l1*l1-l2*l2+D*D)/(2*D),h=Math.sqrt(Math.max(0,l1*l1-k*k));return[[a[0]+dx/D*k-dy/D*h*d,a[1]+dy/D*k+dx/D*h*d],b]};
function curve(a,m,b,w0,w1,c,gr){g.strokeStyle=c;g.lineCap='round';const N=9;let q=a;for(let i=1;i<=N;i++){const t=i/N,u=1-t;// bend through m
  const cx=2*m[0]-(a[0]+b[0])/2,cy=2*m[1]-(a[1]+b[1])/2,p=[u*u*a[0]+2*u*t*cx+t*t*b[0],u*u*a[1]+2*u*t*cy+t*t*b[1]];g.lineWidth=lerp(w0,w1,t)+gr*2;g.beginPath();g.moveTo(...q);g.lineTo(...p);g.stroke();q=p}}
function hand(x,y,a,k,c,gr,fl){at(x,y,[k,k*fl],a,()=>{g.fillStyle=c;g.strokeStyle=c;g.lineCap='round';g.beginPath();g.ellipse(5,0,14+gr,12.5+gr,0,0,7);g.fill();g.lineWidth=8.5+gr*2;[[-.62,23],[-.12,28],[.36,25]].forEach(([q,l])=>{g.beginPath();g.moveTo(8,0);g.lineTo(5+Math.cos(q)*l,Math.sin(q)*l);g.stroke()});g.beginPath();g.moveTo(0,-4);g.lineTo(6,-23);g.stroke()})}
function fist(x,y,a,k,c,gr){at(x,y,k,a,()=>{g.fillStyle=c;g.beginPath();g.ellipse(4,0,16+gr,14+gr,0,0,7);g.fill()})}
const HEAD={
 club(){g.moveTo(52,-248);g.ellipse(0,-248,53,54,0,0,6.2832);g.moveTo(-3,-168);g.ellipse(-57,-168,55,53,-.15,0,6.2832);g.moveTo(112,-170);g.ellipse(57,-170,54,53,.1,0,6.2832);g.rect(-34,-230,68,90)},
 spade(){g.moveTo(0,-312);g.bezierCurveTo(24,-262,112,-222,110,-162);g.bezierCurveTo(106,-104,36,-104,0,-142);g.bezierCurveTo(-36,-104,-106,-104,-110,-162);g.bezierCurveTo(-112,-222,-24,-262,0,-312)},
 heart(){g.moveTo(0,-92);g.bezierCurveTo(-30,-134,-116,-170,-114,-236);g.bezierCurveTo(-108,-302,-26,-308,0,-252);g.bezierCurveTo(26,-308,108,-302,114,-236);g.bezierCurveTo(116,-170,30,-134,0,-92)},
 diamond(){g.moveTo(0,-318);g.quadraticCurveTo(38,-248,98,-200);g.quadraticCurveTo(38,-152,0,-86);g.quadraticCurveTo(-38,-152,-98,-200);g.quadraticCurveTo(-38,-248,0,-318)}};
/* o: k suit, legs 0..1 (stem splits), arms 0..1, L/R hand [x,y,angle,'fist'?], fl/fr foot [x,y,ang], lean, sq (squash), up (body lift), look, halo, smile */
function guy(x,y,s,o={}){const k=o.k||'club',red=k=='heart'||k=='diamond',col=o.col||(red?RED:INK),lc=o.lc||INK,lg=o.legs??1,ar=o.arms??1,up=o.up||0,sq=o.sq||0,ln_=o.lean||0;
 const fl=o.fl||[-24,0,0],fr=o.fr||[24,0,0];
 const boil=vn(7,T_*7+x*.01)*.006;
 const bodyT=()=>{g.translate(0,up);g.rotate(ln_+boil);g.scale((o.flip?-1:1)*(1+sq*.5),1-sq)};
 const pt=(px,py)=>{const a=ln_+boil,X=px*(1+sq*.5),Y=py*(1-sq);return[X*Math.cos(a)-Y*Math.sin(a),X*Math.sin(a)+Y*Math.cos(a)+up]};
 const base=k=='heart'||k=='diamond'?-104:-84,hem=lerp(0,base,ou(lg));
 const draw=(gr,C,Cl)=>{
  // legs
  const w=lerp(40,14,ou(lg)),w1=lerp(44,13,ou(lg));
  [[-15,fl,1],[15,fr,-1]].forEach(([hx,f,d],i)=>{const a=pt(hx*lerp(1.3,1,lg),hem-4),b=[lerp(hx*1.5,f[0],lg),lerp(-18,f[1]-11,lg)];const dir=o.kn?o.kn[i]:(o.face?-o.face:(i?-1:1));const[m,e]=limb(a,b,o.face?44:39,o.face?44:39,dir);if(lg>.02)curve(a,lg<1?[lerp((a[0]+b[0])/2,m[0],lg),lerp((a[1]+b[1])/2,m[1],lg)]:m,e,w,w1,Cl,gr);
   const sc=cl((lg-.25)/.6);if(sc>0)at(e[0],e[1]+2,back(sc),f[2]||0,()=>{const q=o.face?o.face:(i?1:-1);g.fillStyle=Cl;g.beginPath();g.ellipse(q*13,1,27+gr,13+gr,q*-.06,0,7);g.fill();g.beginPath();g.ellipse(q*1,-4,14+gr,12+gr,0,0,7);g.fill()})});
  // body + stem
  S(()=>{bodyT();g.fillStyle=C;g.strokeStyle=C;g.lineJoin='round';g.beginPath();HEAD[k]();g.fill();if(gr){g.lineWidth=gr*2;g.stroke()}
   if(!red){const b=lerp(56,44,lg);g.beginPath();g.moveTo(-17,-150);g.quadraticCurveTo(-15,lerp(-52,-108,lg),-b,hem-3);g.quadraticCurveTo(0,hem+lerp(4,9,lg),b,hem-3);g.quadraticCurveTo(15,lerp(-52,-108,lg),17,-150);g.closePath();g.fill();if(gr)g.stroke();
    if(lg>0&&lg<.35&&!gr){g.fillStyle=o.bg||PAP;const n=lg/.35;g.beginPath();g.moveTo(-9*n,8);g.lineTo(0,-70*n);g.lineTo(9*n,8);g.fill()}}
   else{g.beginPath();g.moveTo(-20,base-14);g.lineTo(-24,base+3);g.lineTo(24,base+3);g.lineTo(20,base-14);g.closePath();g.fill()}
  });
  // arms
  if(ar>0){const A=k=='club'?[86,-138]:k=='spade'?[82,-128]:k=='heart'?[74,-168]:[58,-168];const ac=k=='club'||k=='spade'?C:Cl;
   [[-1,o.L||[-118,-96,2.2]],[1,o.R||[118,-96,.9]]].forEach(([d,h])=>{const a=pt(A[0]*d,A[1]),tx=lerp(a[0],h[0],ar),ty=lerp(a[1],h[1],ar);const bend=h[4]??(h[1]<-190?-d:d);const[m,e]=limb(a,[tx,ty],52,54,bend);curve(a,m,e,14,12,ac,gr);const hk=cl((ar-.35)/.5);if(hk>0)if(o.glove&&!gr){(h[3]=='fist'?fist:hand)(e[0],e[1],h[2]??0,back(hk)*1.25,INK,3.5,d);(h[3]=='fist'?fist:hand)(e[0],e[1],h[2]??0,back(hk)*1.25,PAP,-1,d)}else (h[3]=='fist'?fist:hand)(e[0],e[1],h[2]??0,back(hk),ac,gr,d)})}};
 at(x,y,s,o.rot||0,()=>{if(o.halo)draw(o.halo===true?7:o.halo,o.hc||PAP,o.hc||PAP);if(o.behind)o.behind();draw(0,col,lc);
  S(()=>{bodyT();const m=o.smile??1,ly=(k=='club'?-172:k=='spade'?-172:k=='heart'?-205:-200)+(o.look?.[1]||0),lx=(o.look?.[0]||0);
   g.fillStyle=PAP;g.beginPath();g.moveTo(lx-28,ly-4);g.quadraticCurveTo(lx-2,ly+6,lx+29,ly-6);g.quadraticCurveTo(lx+22,ly+11+11*m,lx,ly+9+11*m);g.quadraticCurveTo(lx-22,ly+7+9*m,lx-28,ly-4);g.fill();if(o.hat)o.hat()});if(o.over)o.over()})}
function walk(ph,st=46,lift=26){const f=p=>{p=((p%1)+1)%1;return p<.5?[lerp(st,-st,p*2),0,0]:[lerp(-st,st,(p-.5)*2),-Math.sin((p-.5)*2*Math.PI)*lift,Math.sin((p-.5)*2*Math.PI)*.35]};const sw=Math.sin(ph*6.2832);return{fl:f(ph),fr:f(ph+.5),up:-Math.abs(Math.sin(ph*6.2832))*9,L:[-96+sw*34,-84-Math.abs(sw)*10,1.9-sw*.4],R:[96+sw*34,-84-Math.abs(sw)*10,1.2-sw*.4],face:1,lean:.05}}
// ---- people: same ink + rubber limbs, human heads. ground=0, about 345 tall
const SK={a:'#f1d3b8',b:'#e2b48c',c:'#a9744d',d:'#7c4f34'};
function person(x,y,s,o={}){const sk=SK[o.sk||'a'],st=o.st||INK,pt=o.pt||INK,hc=o.hair||INK,up=o.up||0,ln_=(o.lean||0)+vn(9,T_*6+x*.01)*.008,nod=o.nod||0,tilt=o.tilt||0;const fl=o.fl||[-26,0,0],fr=o.fr||[26,0,0];
 const pt_=(px,py)=>[px*Math.cos(ln_)-py*Math.sin(ln_),px*Math.sin(ln_)+py*Math.cos(ln_)+up];
 const L=(a,m,b,w,c)=>{curve(a,m,b,w+9,w+8,INK,0);curve(a,m,b,w,w-1,c,0)};
 at(x,y,s,o.rot||0,()=>{if(o.halo){S(()=>{g.shadowColor='#f3f2ef';})}
  if(!o.sit)[[-17,fl],[17,fr]].forEach(([hx,f],i)=>{const a=pt_(hx,-108),d=o.face?-o.face:(i?-1:1);const[m,e]=limb(a,[f[0],f[1]-13],o.face?54:49,o.face?54:49,d);L(a,m,e,19,pt);at(e[0],e[1]+3,1,f[2]||0,()=>{const q=o.face||(i?1:-1);g.fillStyle=INK;g.beginPath();g.ellipse(q*12,0,29,14,0,0,7);g.fill();g.fillStyle=o.shoe||PAP;g.beginPath();g.ellipse(q*12,-2,22,7,0,0,7);g.fill()})});
  if(o.behind)o.behind();
  // long hair behind
  S(()=>{g.translate(0,up);g.rotate(ln_);g.save();g.translate(0,nod);g.rotate(tilt);if(o.h=='long'){g.fillStyle=INK;g.beginPath();g.moveTo(-58,-290);g.quadraticCurveTo(-78,-220,-66,-176);g.lineTo(66,-176);g.quadraticCurveTo(78,-220,58,-290);g.fill();g.fillStyle=hc;g.beginPath();g.moveTo(-53,-290);g.quadraticCurveTo(-72,-220,-60,-181);g.lineTo(60,-181);g.quadraticCurveTo(72,-220,53,-290);g.fill()}g.restore();
   // torso
   g.beginPath();g.moveTo(-34,-214);g.quadraticCurveTo(-60,-206,-56,-160);g.lineTo(-46,-98);g.quadraticCurveTo(0,-90,46,-98);g.lineTo(56,-160);g.quadraticCurveTo(60,-206,34,-214);g.closePath();g.fillStyle=st;g.fill();g.lineWidth=8;g.strokeStyle=o.ol||INK;g.lineJoin='round';g.stroke();
   if(o.stripe){g.save();g.clip();g.strokeStyle=o.stripe;g.lineWidth=11;for(let i=0;i<5;i++){g.beginPath();g.moveTo(-70,-196+i*25);g.lineTo(70,-194+i*25);g.stroke()}g.restore()}
   if(o.jk){g.beginPath();g.moveTo(-17,-216);g.lineTo(0,-150);g.lineTo(17,-216);g.closePath();g.fillStyle=o.jk;g.fill();g.lineWidth=5;g.stroke();g.beginPath();g.moveTo(0,-150);g.lineTo(0,-98);g.strokeStyle=o.zip||GR;g.lineWidth=4;g.stroke()}
   // neck + head
   g.fillStyle=INK;g.fillRect(-19,-232,38,24);g.fillStyle=sk;g.fillRect(-14,-234,28,24);
   g.translate(0,nod);g.rotate(tilt);
   if(o.h=='afro'){g.fillStyle=INK;for(let i=0;i<14;i++){const a=Math.PI*.95+i/13*Math.PI*1.1;g.beginPath();g.arc(Math.cos(a)*48,-276+Math.sin(a)*42,23,0,7);g.fill()}g.fillStyle=hc;for(let i=0;i<14;i++){const a=Math.PI*.95+i/13*Math.PI*1.1;g.beginPath();g.arc(Math.cos(a)*48,-276+Math.sin(a)*42,18,0,7);g.fill()}}
   [-1,1].forEach(d=>{g.beginPath();g.ellipse(d*51,-262,10,14,0,0,7);g.fillStyle=sk;g.fill();g.lineWidth=7;g.strokeStyle=INK;g.stroke()});
   g.beginPath();g.moveTo(-50,-284);g.bezierCurveTo(-52,-342,52,-342,50,-284);g.bezierCurveTo(52,-236,30,-214,0,-214);g.bezierCurveTo(-30,-214,-52,-236,-50,-284);g.closePath();g.fillStyle=sk;g.fill();g.lineWidth=8;g.strokeStyle=INK;g.stroke();
   if(o.beard){g.save();g.clip();g.fillStyle=o.bc||hc;g.beginPath();g.moveTo(-60,-268);g.quadraticCurveTo(-34,-244,-24,-249);g.quadraticCurveTo(0,-262,24,-249);g.quadraticCurveTo(34,-244,60,-268);g.lineTo(60,-190);g.lineTo(-60,-190);g.fill();g.restore();if(o.beard>1){g.fillStyle=o.bc||hc;g.beginPath();g.moveTo(-40,-240);g.quadraticCurveTo(-32,-184,0,-178);g.quadraticCurveTo(32,-184,40,-240);g.fill();g.stroke()}}
   // hair top
   g.fillStyle=hc;g.strokeStyle=INK;g.lineWidth=7;g.beginPath();
   if(o.h=='crop'){g.moveTo(-52,-280);g.bezierCurveTo(-58,-348,58,-348,52,-280);g.quadraticCurveTo(40,-306,0,-306);g.quadraticCurveTo(-40,-306,-52,-280)}
   else if(o.h=='mop'){g.moveTo(-58,-258);g.bezierCurveTo(-78,-362,78,-362,58,-258);g.quadraticCurveTo(50,-286,34,-292);g.quadraticCurveTo(10,-280,-14,-294);g.quadraticCurveTo(-40,-290,-58,-258)}
   else if(o.h=='side'){g.moveTo(-54,-270);g.bezierCurveTo(-72,-356,60,-372,58,-274);g.quadraticCurveTo(46,-306,18,-312);g.quadraticCurveTo(-22,-290,-54,-270)}
   else if(o.h=='long'){g.moveTo(-54,-262);g.bezierCurveTo(-66,-352,66,-352,54,-262);g.quadraticCurveTo(44,-304,0,-314);g.quadraticCurveTo(-44,-304,-54,-262)}
   else if(o.h=='afro'){g.moveTo(-50,-282);g.quadraticCurveTo(0,-318,50,-282);g.quadraticCurveTo(40,-326,0,-328);g.quadraticCurveTo(-40,-326,-50,-282)}
   g.closePath();g.fill();if(hc!=INK&&o.h!='afro')g.stroke();
   if(o.cap){g.beginPath();g.moveTo(-55,-288);g.bezierCurveTo(-56,-352,56,-352,55,-288);g.closePath();g.fillStyle=o.cap;g.fill();g.stroke();g.beginPath();g.roundRect(10,-297,78,15,7);g.fill();g.stroke()}
   // face
   const lk=o.look||0;if(o.shade){g.fillStyle=INK;[-23,23].forEach(e=>{g.beginPath();g.roundRect(e-19,-283,38,25,9);g.fill()});g.fillRect(-10,-279,20,6);g.strokeStyle=PAP;g.lineWidth=4;g.beginPath();g.moveTo(-31,-276);g.lineTo(-24,-266);g.moveTo(16,-276);g.lineTo(23,-266);g.stroke()}
   else{g.fillStyle=INK;const bl=((T_+x*.013)%3.1)<.12;if(window.PIE)[-19,19].forEach(e=>{g.fillStyle=PAP;g.beginPath();g.ellipse(e+lk*4,-272,13,20,0,0,7);g.fill();g.lineWidth=4;g.strokeStyle=INK;g.stroke();g.fillStyle=INK;g.beginPath();if(bl)g.ellipse(e+lk*4,-272,13,3,0,0,7);else{const X=e+lk*8,Y=-268;g.moveTo(X,Y);g.ellipse(X,Y,8,14,0,-.35,5.25)}g.fill()});else [-19,19].forEach(e=>{g.beginPath();g.ellipse(e+lk*6,-270,5.5,bl?1.5:8,0,0,7);g.fill()});if(o.spec){g.strokeStyle=INK;g.lineWidth=5;[-20,20].forEach(e=>{g.beginPath();g.ellipse(e,-270,17,16,0,0,7);g.stroke()});g.beginPath();g.moveTo(-4,-272);g.lineTo(4,-272);g.stroke()}
    g.strokeStyle=INK;g.lineWidth=5;g.lineCap='round';const br_=o.brow||0;[-1,1].forEach(d=>{g.beginPath();g.moveTo(d*28,-290+br_*-4);g.lineTo(d*12,-291+br_*8);g.stroke()})}
   g.strokeStyle=INK;g.lineCap='round';g.lineWidth=4.5;g.beginPath();g.moveTo(1+lk*5,-264);g.quadraticCurveTo(9+lk*6,-252,-1+lk*5,-252);g.stroke();
   const my=-238,m=o.mouth??1;if(o.beard){g.fillStyle=INK;g.strokeStyle=PAP}if(m=='o'){g.fillStyle=INK;g.beginPath();g.ellipse(0,my+2,9,11,0,0,7);g.fill()}else{g.lineWidth=5.5;g.beginPath();g.moveTo(-15,my-m*2);g.quadraticCurveTo(0,my+m*13,15,my-m*2);g.stroke()}
   if(o.hat)o.hat()});
  if(o.mid)o.mid();
  [[-1,o.L||[-86,-104,1.7]],[1,o.R||[86,-104,1.4]]].forEach(([d,h])=>{const a=pt_(46*d,-192);const bend=h[4]??(h[1]<-200?-d:d);const[m,e]=limb(a,[h[0],h[1]],58,58,bend);if(o.short){L(a,m,e,14,sk);curve(a,[(a[0]*2+m[0])/3,(a[1]*2+m[1])/3],[(a[0]+m[0])/2,(a[1]+m[1])/2],31,31,INK,0);curve(a,[(a[0]*2+m[0])/3,(a[1]*2+m[1])/3],[(a[0]+m[0])/2,(a[1]+m[1])/2],22,22,st,0)}else L(a,m,e,20,st);
   const H=h[3]=='fist'?fist:hand;H(e[0],e[1],h[2]||0,1,INK,4,d);H(e[0],e[1],h[2]||0,1,sk,-1,d)});
  if(o.over)o.over()})}
const strum=(t,b,c,s=.95)=>{const h=Math.sin(t/b*Math.PI)*12;return{mid(){gtr(-4,-138,s,-.32,c)},R:[118,-182,-.6,'fist'],L:[-34,-128+h,.3,'fist',1]}};
// props
function phones(){g.strokeStyle=RED;g.lineWidth=13;g.lineCap='round';g.beginPath();g.arc(0,-196,112,Math.PI*1.08,Math.PI*1.92);g.stroke();[-1,1].forEach(d=>{g.fillStyle=RED;g.beginPath();g.ellipse(d*110,-172,20,32,d*.1,0,7);g.fill();g.strokeStyle=INK;g.lineWidth=5;g.stroke()})}
function gtr(x,y,s,r,c=PAP){at(x,y,s,r,()=>{sh(RR(50,-11,190,22,5),{f:INK,l:4});sh(RR(232,-20,50,40,8),{f:c,l:6});[[INK,7],[c,0]].forEach(([f,q])=>{g.fillStyle=f;[[-34,58,64],[34,42,46]].forEach(([cx,rx,ry])=>{g.beginPath();g.ellipse(cx,0,rx+q,ry+q,0,0,7);g.fill()})});ci(0,0,18,INK,2);ln([[-48,-20],[-48,20]],7);ln([[-44,-3],[236,-3]],2.5,GR)})}
function logo(x,y,s,c=INK,m=PAP){guy(x,y,s,{legs:0,arms:0,lean:.12,col:c,lc:c})}
function cta(t,a,s,y=1700,dark){const p=pop(t,a,.34);if(p<=0)return;at(540,y,p,-.012,()=>{const w=tw(s,58)+190;shb(-w/2,-62,w,124,62,dark?PAP:INK,dark?0:0,8,dark?PAP:INK);logo(-w/2+78,34,.25,dark?INK:PAP);if(!dark){}T(s,50,20,58,'B',dark?INK:PAP)})}
const paperI=document.getElementById('pp'),speck=document.getElementById('sp');
const bgP=()=>g.drawImage(paperI,0,0),bgK=(c=DK)=>{g.fillStyle=c;g.fillRect(0,0,W,H)};
const fin=()=>g.drawImage(speck,0,0);
const RICK={sk:'a',h:'long',beard:1,shade:1,st:INK,jk:PAP};
function phones2(){g.strokeStyle=INK;g.lineWidth=17;g.beginPath();g.arc(0,-272,62,Math.PI*1.03,Math.PI*1.97);g.stroke();g.strokeStyle=RED;g.lineWidth=8;g.stroke();[-1,1].forEach(d=>{g.fillStyle=RED;g.beginPath();g.ellipse(d*60,-262,14,24,0,0,7);g.fill();g.strokeStyle=INK;g.lineWidth=6;g.stroke()})}
// Clubs' entrance: logo lands, stem splits into legs, arms grow
function born(t,a){const u=t-a,l=cl((u-.3)/.38),r=cl((u-.62)/.34);const hop=u>.3&&u<.75?-Math.sin((u-.3)/.45*Math.PI)*46:0;const land=u>.75?Math.exp(-(u-.75)*9)*Math.cos((u-.75)*22)*.16:u<.3?-.03*Math.sin(u*20):0;return{legs:l,arms:r<1?back(r):1,up:hop,sq:land,fl:[-26,hop*.9,0],fr:[26,hop*.9,0],lean:.12*(1-l),smile:1+l*.3}}
function thump(x,y,h,c=INK){if(h<.15)return;[[-1,0],[-.8,-.7],[-.8,.7]].forEach(([a,b])=>ln([[x+a*30,y+b*70],[x+a*(30+70*h),y+b*(70+60*h)]],9,c))}
function drums(x,y,s,t,b,o,sh_=RED){const h=Math.sin(t/b*Math.PI*2)*18;at(x,y,s,0,()=>{person(0,-40,1,{...o,sit:1,nod:Math.abs(h)*.25,L:[-92,-140+h,.4,'fist'],R:[92,-140-h,2.6,'fist'],over(){ln([[-92,-140+h],[-30,-118+h*1.2]],8);ln([[92,-140-h],[30,-118-h*1.2]],8)}});ln([[-172,-190],[-172,10]],7);ln([[172,-200],[172,10]],7);at(-172,-190,1,h*.012,()=>sh(EL(0,0,66,11),{f:PAP,l:7}));at(172,-200,1,-h*.012,()=>sh(EL(0,0,66,11),{f:PAP,l:7}));bx(-150,-110,92,62,8,sh_,7);bx(58,-110,92,62,8,sh_,7);ci(0,-62,78,PAP,9);logo(0,-26,.24)})}
function keys(x,y,s,t){at(x,y,s,0,()=>{ln([[-70,0],[70,-130]],10);ln([[70,0],[-70,-130]],10);bx(-130,-172,260,48,6,PAP,8);for(let i=0;i<9;i++){g.fillStyle=INK;g.fillRect(-114+i*26,-168,12,24)}})}
function crowd(t,b,y,w0=0,w1=1080,c=INK){for(let i=0;i*78+w0<w1;i++){const j=Math.abs(Math.sin(t/b*Math.PI+(i%2)*.7))*20,x=w0+30+i*78,q=(i%3)*14;g.fillStyle=c;g.beginPath();g.arc(x,y-j-q,38,0,7);g.fill();g.beginPath();g.ellipse(x,y+80-j-q,54,70,0,0,7);g.fill();if(i%3==1)curve([x+36,y+40-j],[x+60,y-30-j],[x+48,y-110-j],15,13,c,0)}}
function beams(t,cols,y0=0,h=1300){cols.forEach((c,i)=>{const x=(i+.5)*1080/cols.length,a=Math.sin(t*1.7+i*1.9)*.42;g.save();g.globalAlpha=.92;tr([[x-14,y0],[x+14,y0],[x+Math.tan(a)*h+130,y0+h],[x+Math.tan(a)*h-130,y0+h]],1);g.fillStyle=dots(c,14,4.2);g.fill();g.restore()})}
