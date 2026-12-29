// The painter: our own tropical pattern, gouache strokes laid along the veins. Units: metres, y up on the wall.
let seed=7; const R=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const rr=(a,b)=>a+(b-a)*R(), pick=a=>a[Math.floor(R()*a.length)], clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), mix=(a,b,t)=>a+(b-a)*t;
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)), css=(c,a=1)=>`rgba(${c.map(v=>clamp(v,0,255)|0).join()},${a})`;
const mixc=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t)), jit=(c,d)=>{const k=rr(-d,d);return c.map(v=>v+k+rr(-d*.3,d*.3))};
const P={navy:'#1d2937',navy2:'#2b3a4b',slate:'#475a6d',steel:'#6b8197',sky:'#9aaebd',taupe:'#847d6f',stone:'#a59c8a',sandc:'#c9baa0',cream:'#e4d9c4',ochre:'#b58f55',gold:'#cda566',olive:'#7f7a55',rust:'#b4522d',coral:'#c4643f',peach:'#d9a07c',ink:'#141d28'};
for(const k in P)P[k]=hex(P[k]);
// smooth 1D noise for coherent colour patches
const N1=()=>{const v=Array.from({length:64},R);return x=>{x=((x%63)+63)%63;const i=x|0,f=x-i,s=f*f*(3-2*f);return mix(v[i],v[(i+1)%64],s)}};
function curve(p0,ang,len,bend,bend2=0){ // spine as a poly-line of a turning heading
  const n=60,pts=[];let x=p0[0],y=p0[1];
  for(let i=0;i<=n;i++){const t=i/n,a=ang+bend*t+bend2*t*t;pts.push([x,y,a]);x+=Math.cos(a)*len/n;y+=Math.sin(a)*len/n}
  return t=>{const k=clamp(t)*n,i=Math.min(n-1,k|0),f=k-i,a=pts[i],b=pts[i+1];return[mix(a[0],b[0],f),mix(a[1],b[1],f),mix(a[2],b[2],f)]}}
const poly=(g,p)=>{g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath()};
// a dry brush stroke: several bristles side by side, tapered by alpha
function bristle(g,pts,w,c,a,n){for(let k=0;k<n;k++){const o=(k/(n-1||1)-.5)*w+rr(-.1,.1)*w,al=a*rr(.35,1),s=R()*.25*pts.length|0,e=pts.length-(R()*.3*pts.length|0);
  g.strokeStyle=css(jit(c,9),al);g.lineWidth=w/n*rr(.7,1.9);g.beginPath();for(let i=s;i<e;i++){const p=pts[i],q=pts[Math.min(i+1,pts.length-1)],r=pts[Math.max(0,i-1)],dx=q[0]-r[0],dy=q[1]-r[1],l=Math.hypot(dx,dy)||1,x=p[0]-dy/l*o,y=p[1]+dx/l*o;i==s?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}}
// BROAD LEAF. pal: {l:[base,...],r:[...],rib,edge}; tears: notches along the veins
function broad(g,o){const {p,ang,len,w,pal}=o,M=curve(p,ang,len,o.bend??.3,o.bend2??0),sl=o.slant??.75,tip=o.tip??.62;
  const prof=t=>Math.pow(Math.sin(Math.PI*Math.pow(clamp(t),tip+.12)),.62)*(1-.18*t);
  const wob=[N1(),N1()],tears=[-1,1].map(()=>Array.from({length:o.tears??3},()=>[rr(.2,.88),rr(.25,.7),rr(.006,.016)]));
  const wid=(t,s)=>{let k=prof(t)*(1+.3*(wob[s>0?1:0](t*4+1)-.5)+.1*(wob[s>0?0:1](t*13)-.5));for(const[a,d,h]of tears[s>0?1:0]){const e=t-a;if(e>0&&e<h*5)k*=1-d*(1-e/(h*5))*(e<h?e/h:1)}return k*w/2*(s>0?(o.asym??1):1)};
  const at=(t,v)=>{const s=v<0?-1:1,av=Math.abs(v),[x,y,a]=M(clamp(t+0)),d=wid(t,s)*av,sa=a+s*(Math.PI/2-sl*(1-.35*av)*(.5+.5*Math.min(1,(1-t)*3)));return[x+Math.cos(sa)*d,y+Math.sin(sa)*d]};
  const out=[];for(let i=0;i<=160;i++)out.push(at(i/160,-1));for(let i=160;i>=0;i--)out.push(at(i/160,1));
  g.save();g.lineJoin=g.lineCap='round';poly(g,out);g.fillStyle=css(pal.l[0]);g.fill();g.save();g.clip();
  // right half
  const hf=[];for(let i=0;i<=80;i++)hf.push(M(i/80));for(let i=160;i>=0;i--)hf.push(at(i/160,1.05));poly(g,hf);g.fillStyle=css(pal.r[0]);g.fill();
  for(const s of[-1,1]){const cs=s<0?pal.l:pal.r,n=N1(),n2=N1(),cnt=Math.round((o.strokes??420)*len/.45);
    for(let i=0;i<cnt;i++){const t=R(),a=rr(-.05,.75),b=a+rr(.18,.65),f=n(t*13+a*2),ci=clamp(f*cs.length*1.05,0,cs.length-1)|0,pts=[];for(let k=0;k<=9;k++)pts.push(at(t+.004*k*0,s*Math.max(.001,mix(a,b,k/9))));
      bristle(g,pts,w*rr(.022,.07),mixc(cs[ci],cs[(ci+1)%cs.length],R()*.6),rr(.18,.6),5+R()*4|0)}
    for(let i=0;i<cnt*.13;i++){const t=R(),pts=[];for(let k=0;k<=9;k++)pts.push(at(t,s*mix(.02,rr(.8,1),k/9)));bristle(g,pts,w*.008,R()<.5?pal.dark??P.navy:pal.light??P.cream,rr(.25,.6),2)}
    for(let j=0;j<6;j++){const t0=R(),c=j%2?(pal.light??P.cream):(pal.dark??P.navy2),a0=rr(.05,.5),sp=rr(.06,.15);for(let i=0;i<26;i++){const t=clamp(t0+rr(-sp,sp)),a=a0+rr(-.16,.16),b=a+rr(.15,.5),pts=[];for(let k=0;k<=9;k++)pts.push(at(t,s*Math.min(1,mix(a,b,k/9))));bristle(g,pts,w*rr(.02,.05),c,rr(.08,.27)*(o.soft??1),6)}}
    // shade by the rib and on the rim
    for(let i=0;i<90;i++){const t=i/90,pts=[];for(let k=0;k<=5;k++)pts.push(at(t,s*mix(.01,.26,k/5)));bristle(g,pts,w*.05,pal.dark??P.navy,.12*(s<0?1.4:.7),4)}
    const rim=[];for(let i=2;i<=158;i++)rim.push(at(i/160,s*.985));bristle(g,rim,w*.028,s<0?(pal.dark??P.navy):(pal.light??P.cream),.5,5)}
  g.restore();
  const rib=[];for(let i=0;i<=60;i++)rib.push(M(i/60*.985));
  for(const[c,k,of]of[[pal.dark??P.navy,.022,.009],[pal.rib??P.stone,.017,0],[pal.light??P.cream,.005,-.004]]){g.fillStyle=css(c,.95);const a=[],b=[];rib.forEach(([x,y,an],i)=>{const h=w*k*(1.35-1.2*i/60),nx=-Math.sin(an),ny=Math.cos(an),q=w*of;a.push([x+nx*(h+q),y+ny*(h+q)]);b.unshift([x-nx*(h-q),y-ny*(h-q)])});poly(g,a.concat(b));g.fill()}
  if(o.stem){const m=M(0);strap(g,{p:[m[0],m[1]],ang:m[2]+Math.PI,len:o.stem,w:w*.075,bend:o.stemBend??0,pal:[pal.rib??P.taupe,pal.dark??P.navy],blunt:1,strokes:14})}
  g.restore()}
// STRAP / LENS LEAF with two painted sides
function strap(g,o){const M=curve(o.p,o.ang,o.len,o.bend??0,o.bend2??0),pk=o.peak??.45,pr=t=>o.blunt?1-.4*t:Math.pow(Math.sin(Math.PI*Math.pow(t,Math.log(.5)/Math.log(pk))),o.pw??.85);
  const at=(t,v)=>{const[x,y,a]=M(t),h=o.w/2*pr(t)*v;return[x-Math.sin(a)*h,y+Math.cos(a)*h]};const out=[];for(let i=0;i<=80;i++)out.push(at(i/80,-1));for(let i=80;i>=0;i--)out.push(at(i/80,1));
  g.save();g.lineJoin=g.lineCap='round';poly(g,out);g.fillStyle=css(o.pal[0]);g.fill();g.clip();const L=o.pal.length;
  const cnt=o.strokes??90,n=N1();for(let i=0;i<cnt;i++){const v=rr(-1,1),t0=rr(-.1,.85),t1=t0+rr(.12,.45),pts=[];for(let k=0;k<=12;k++)pts.push(at(clamp(mix(t0,t1,k/12)),v));const f=clamp((v*.5+.5)*.8+.25*n(t0*8+v)+rr(-.08,.08));const q=f*(L-1),j=Math.min(L-2,q|0);bristle(g,pts,o.w*rr(.05,.14),L>1?mixc(o.pal[j],o.pal[j+1],q-j):o.pal[0],rr(.25,.7),5)}
  if(o.line){const pts=[];for(let k=0;k<=30;k++)pts.push(at(k/30,.05));bristle(g,pts,o.w*.05,o.line,.8,3)}
  g.restore()}
// PALM FROND
function frond(g,o){const M=curve(o.p,o.ang,o.len,o.bend??.6),n=o.n??14;for(const s of[-1,1])for(let i=0;i<n;i++){const t=.16+.84*i/n,[x,y,a]=M(t),L=o.leaf*Math.pow(Math.sin(Math.PI*(.12+.8*t)),.8)*rr(.85,1.12);
    strap(g,{p:[x,y],ang:a+s*rr(.62,.8)*(1.15-.55*t),len:L,w:(o.lw??.013)*rr(.7,1.2),bend:-s*rr(.25,.75)*(o.droop??1),peak:.35,pal:pick(o.pals),strokes:16})}
  strap(g,{p:[M(0)[0],M(0)[1]],ang:o.ang,len:o.len,w:.011,bend:o.bend??.6,blunt:1,pal:[P.taupe,P.navy2],strokes:20})}
// BIRD OF PARADISE
function bird(g,o){const s=o.s,f=o.flip?-1:1,[x,y]=o.p,A=o.ang,S=(da,l,w,b,pal,of=0,ex={})=>strap(g,{p:[x+Math.cos(A)*of*s,y+Math.sin(A)*of*s],ang:A+f*da,len:l*s,w:w*s,bend:f*b,pal,strokes:110,bend2:f*rr(-.7,.7),...ex});
  if(o.stem)strap(g,{p:[x,y],ang:o.stemAng??-Math.PI/2,len:o.stem,w:.035*s+.006,bend:o.stemBend??0,blunt:1,pal:[P.navy,P.slate,P.olive],strokes:40});
  S(1.42,.62,.15,.35,[P.rust,P.coral,P.gold]);S(1.12,.78,.16,.12,[P.gold,P.coral,P.rust]);S(.82,.86,.17,-.1,[P.rust,P.coral,P.peach,P.gold],.02);
  S(.98,.62,.075,.1,[P.navy,P.slate,P.steel],.02);S(.52,.72,.13,-.25,[P.gold,P.peach,P.coral],.02);S(.3,.5,.1,-.3,[P.rust,P.coral],.02);
  S(-.12,1.02,.2,.28,[P.slate,P.steel,P.sky,P.olive,P.gold],-.12,{peak:.36,line:P.navy2});S(-.02,.5,.1,.2,[P.rust,P.ochre,P.olive],-.09,{peak:.4})}
const PAL={
  dusk:{l:[P.taupe,P.stone,P.slate,P.taupe,P.olive],r:[P.ochre,P.gold,P.stone,P.taupe,P.gold],rib:P.stone,dark:P.navy2,light:P.cream},
  blue:{l:[P.slate,P.steel,P.navy2,P.slate,P.taupe],r:[P.steel,P.slate,P.sky,P.slate,P.stone],rib:P.ochre,dark:P.navy,light:P.sky},
  cream:{l:[P.sandc,P.cream,P.stone,P.cream],r:[P.cream,P.sandc,P.cream,P.peach.map((v,i)=>mix(v,P.cream[i],.6))],rib:P.ochre,dark:P.taupe,light:hex('#f3ecdd')},
  night:{l:[P.navy,P.ink,P.navy2,P.navy],r:[P.navy2,P.navy,P.slate,P.navy],rib:P.taupe,dark:P.ink,light:P.steel},
  tan:{l:[P.ochre,P.gold,P.stone,P.ochre],r:[P.gold,P.sandc,P.ochre,P.gold],rib:P.olive,dark:hex('#6b5636'),light:P.cream}};
const FP={dark:[[P.navy,P.navy2],[P.navy2,P.slate],[P.navy,P.slate]],blue:[[P.slate,P.steel],[P.navy2,P.steel],[P.steel,P.sky]],sand:[[P.taupe,P.stone],[P.stone,P.sandc],[P.ochre,P.stone]]};
const D={broad,strap,frond,bird};
// weave + grain of a textured paper
function weave(g,W,H,k=1){const im=g.getImageData(0,0,W,H),d=im.data;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(!d[i+3])continue;const lum=(d[i]+d[i+1]+d[i+2])/765,n=(Math.sin(x*1.9+Math.sin(y*.7)*.8)*Math.sin(y*1.9+Math.sin(x*.6)*.8)*2.6+(Math.random()-.5)*9)*k*(1.25-.75*lum);d[i]+=n;d[i+1]+=n;d[i+2]+=n}g.putImageData(im,0,0)}
