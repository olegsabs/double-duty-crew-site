// The two walls of the corner, unrolled: u<0 is the left wall, u>0 the right one, y is the height. U0..U1 x 0..HH.
const U0=-1.45,U1=1.45,HH=2.45,PAPER='#f4f0e8';
// the five cut-outs: drawn round (0,0), then laid on the wall at (u,y,rot)
const PIECES=[
 {id:'banana',box:[.30,.48],at:[.0,2.06,-.16],seed:11,draw:g=>broad(g,{p:[.03,-.21],ang:1.68,len:.44,w:.2,bend:-.22,pal:PAL.dusk,tears:2})},
 {id:'bird',box:[.46,.44],at:[.0,1.61,.12],seed:31,draw:g=>bird(g,{p:[-.075,-.13],ang:.42,s:.3})},
 {id:'night',box:[.30,.36],at:[.2,1.355,-.95],seed:52,draw:g=>broad(g,{p:[.03,-.155],ang:1.75,len:.33,w:.135,bend:-.4,pal:PAL.blue,tears:2})},
 {id:'cream',box:[.32,.40],at:[.0,1.13,.22],seed:63,draw:g=>broad(g,{p:[.02,-.175],ang:1.7,len:.36,w:.185,bend:-.25,pal:PAL.tan,tears:1})},
 {id:'lens',box:[.44,.24],at:[.84,2.27,.12],seed:74,draw:g=>{strap(g,{p:[-.2,-.05],ang:.25,len:.42,w:.135,bend:-.25,bend2:.1,pal:[P.navy2,P.slate,P.steel,P.sky,P.olive,P.gold],strokes:220,peak:.42,line:P.navy2})}}];
// where the pattern does not meet: [centre u, centre y, half u, half y, seam]
const ZONES=[[0,2.06,.13,.2],[0,1.6,.17,.17],[.19,1.355,.17,.1],[0,1.13,.12,.16],[.84,2.27,.19,.09]];
const SEAM={y:1.355,u:[0,.38],v:.84,vy:2.12};           // the short level joint in the narrow strip and the upright one over the door
function base(g){ // the part of the pattern that does meet
  seed=2024;const free=(q,r)=>ZONES.every(z=>{const dx=Math.max(0,Math.abs(q[0]-z[0])-z[2]),dy=Math.max(0,Math.abs(q[1]-z[1])-z[3]);return Math.hypot(dx,dy)>r});
  const ok=(p,a,l,b,r)=>{const M=curve(p,a,l,b);for(let i=0;i<=8;i++)if(!free(M(i/8),r))return false;return true};
  const lay=(n,dmin,f)=>{const done=[];let t=0;while(done.length<n&&t++<9000){const p=[rr(U0-.15,U1+.15),rr(-.1,HH+.05)];if(done.some(q=>Math.hypot(q[0]-p[0],q[1]-p[1])<dmin))continue;const a=Math.PI/2+rr(-1.15,1.15),e=f(p,a);if(e)done.push(p)}};
  const fr=(n,d,pals,L,al)=>lay(n,d,(p,a)=>{const l=rr(...L),b=rr(-.9,.9);if(pals==FP.blue&&!ok(p,a,l,b,.1))return 0;frond(g,{p,ang:a,len:l,leaf:l*.42,bend:b,pals});return 1});
  const st=(n,d,ps,L,W)=>lay(n,d,(p,a)=>{const l=rr(...L),b=rr(-1.1,1.1);if(W[1]>.03&&!ok(p,a,l,b,.03))return 0;strap(g,{p,ang:a,len:l,w:rr(...W),bend:b,pal:pick(ps),strokes:60});return 1});
  const br=(n,d,ks,L)=>lay(n,d,(p,a)=>{const l=rr(...L),b=rr(-.7,.7),w=l*rr(.38,.52);if(!ok(p,a,l,b,w*.5))return 0;broad(g,{p,ang:a,len:l,w,bend:b,pal:PAL[pick(ks)],tears:1+R()*4|0,stem:rr(.08,.22),stemBend:rr(-.5,.5)});return 1});
  const PALE=[[hex('#ddd3bf'),hex('#e6decd')],[hex('#d3cdbf'),hex('#e2dbcb')],[hex('#cfd3d2'),hex('#dfdfd8')]];
  fr(60,.2,PALE,[.35,.55]);fr(40,.21,FP.sand,[.3,.5]);st(80,.13,[[P.navy,P.navy2],[P.navy2,P.slate],[P.taupe,P.stone]],[.3,.6],[.01,.022]);
  br(30,.27,['night','night','blue'],[.34,.48]);fr(44,.22,FP.dark,[.34,.52]);fr(26,.27,FP.blue,[.28,.42]);
  br(34,.27,['cream','tan','dusk','blue'],[.32,.46]);st(60,.17,[[P.slate,P.steel,P.olive],[P.taupe,P.stone,P.gold],[P.steel,P.sky],[P.navy2,P.slate,P.taupe]],[.2,.4],[.028,.055]);
  br(24,.35,['dusk','blue','dusk','cream'],[.42,.56]);
  lay(12,.56,(p,a)=>{const f=R()<.5,A=f?2.7:.42;if(!ok(p,A,.3,0,.1))return 0;bird(g,{p,ang:A+rr(-.2,.2),s:rr(.26,.33),flip:f,stem:.36,stemBend:rr(-.25,.25)});return 1});
}
// what breaks at the joints: the left/lower picture runs into one leaf, the right/upper one into another
function broken(g,side){const go=(s,f)=>{seed=s;f()};
  if(side=='L'){
    go(1,()=>{broad(g,{p:[-.24,1.98],ang:.35,len:.46,w:.2,bend:.15,pal:PAL.night,tears:2,stem:.2})});
    go(2,()=>{broad(g,{p:[-.27,1.6],ang:-.18,len:.44,w:.145,bend:.35,pal:PAL.blue,tears:2,stem:.12})});
    go(3,()=>{broad(g,{p:[-.24,1.04],ang:.4,len:.42,w:.18,bend:-.1,pal:PAL.dusk,tears:2,stem:.14})})}
  if(side=='R'){
    go(4,()=>{broad(g,{p:[.27,2.2],ang:3.4,len:.46,w:.2,bend:-.1,pal:PAL.cream,tears:3,stem:.16})});
    go(5,()=>{bird(g,{p:[.17,1.5],ang:2.5,s:.27,flip:true,stem:.12});});
    go(6,()=>{broad(g,{p:[.27,1.2],ang:3.5,len:.42,w:.17,bend:.2,pal:PAL.night,tears:1,stem:.12})})}
  if(side=='low'){go(7,()=>{broad(g,{p:[.27,1.2],ang:1.75,len:.36,w:.16,bend:.2,pal:PAL.cream,tears:2,stem:.1});})}
  if(side=='high'){go(8,()=>{broad(g,{p:[.13,1.5],ang:-1.1,len:.36,w:.15,bend:.1,pal:PAL.dusk,tears:2});})}
  if(side=='dl'){go(9,()=>{broad(g,{p:[.6,2.21],ang:.2,len:.42,w:.115,bend:.1,pal:PAL.night,tears:2,stem:.12})})}
  if(side=='dr'){go(10,()=>{broad(g,{p:[1.06,2.3],ang:3.3,len:.4,w:.12,bend:.1,pal:PAL.cream,tears:2,stem:.12})})}
}
function wall(g,S){const W=(U1-U0)*S,H=HH*S;g.fillStyle=PAPER;g.fillRect(0,0,W,H);const T=()=>g.setTransform(S,0,0,-S,-U0*S,H);
  const part=(rc,f)=>{g.save();T();g.beginPath();g.rect(rc[0],rc[1],rc[2]-rc[0],rc[3]-rc[1]);g.clip();f();g.restore()};
  part([U0,0,U1,HH],()=>base(g));
  part([U0,0,0,HH],()=>broken(g,'L'));part([0,0,U1,HH],()=>broken(g,'R'));
  part([0,0,.6,SEAM.y],()=>broken(g,'low'));part([0,SEAM.y,.6,HH],()=>broken(g,'high'));
  part([.4,1.9,SEAM.v,HH],()=>broken(g,'dl'));part([SEAM.v,1.9,U1,HH],()=>broken(g,'dr'));
  // the paper's own cut edges
  T();g.strokeStyle='rgba(40,35,28,.35)';g.lineWidth=.0011;g.beginPath();g.moveTo(0,SEAM.y);g.lineTo(.4,SEAM.y);g.moveTo(SEAM.v,2.1);g.lineTo(SEAM.v,HH);g.stroke();
  g.strokeStyle='rgba(255,255,255,.5)';g.beginPath();g.moveTo(0,SEAM.y-.0013);g.lineTo(.4,SEAM.y-.0013);g.moveTo(SEAM.v+.0013,2.1);g.lineTo(SEAM.v+.0013,HH);g.stroke();
  g.setTransform(1,0,0,1,0,0)}
// the offcut on the glass: where each piece sits in it (metres from its lower left corner)
const SHEET={w:.9,h:.56,from:[-1.3,.12]};
const LIE={banana:[.115,.285,.03],bird:[.365,.385,-.12],lens:[.42,.095,-.06],cream:[.66,.335,-.05],night:[.81,.29,.12]};
function mask(p,S,grow){const w=p.box[0]*S|0,h=p.box[1]*S|0,c=new OffscreenCanvas(w,h),g=c.getContext('2d',{willReadFrequently:true});g.setTransform(S,0,0,-S,w/2,h/2);seed=p.seed;p.draw(g);
  // a hair of white paper round the cut
  const o=new OffscreenCanvas(w,h),q=o.getContext('2d',{willReadFrequently:true});const r=grow*S;for(let i=0;i<24;i++)q.drawImage(c,Math.cos(i/24*6.2832)*r,Math.sin(i/24*6.2832)*r);q.globalCompositeOperation='source-in';q.fillStyle='#fbf8f1';q.fillRect(0,0,w,h);q.globalCompositeOperation='source-over';return{line:c,back:o,w,h}}
function sprite(p,S){const m=mask(p,S,.0007),c=new OffscreenCanvas(m.w,m.h),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(m.back,0,0);g.drawImage(m.line,0,0);weave(g,m.w,m.h);return c}
function sheet(g,S){const W=SHEET.w*S,H=SHEET.h*S;g.fillStyle=PAPER;g.fillRect(0,0,W,H);g.save();g.setTransform(S,0,0,-S,-SHEET.from[0]*S,H+SHEET.from[1]*S);base(g);g.restore();
  // calmer ground right round the pieces, then the holes
  weave(g,W,H);for(const p of PIECES){const m=mask(p,S,.0009),[x,y,r]=LIE[p.id];g.save();g.translate(x*S,H-y*S);g.rotate(-r);g.globalCompositeOperation='destination-out';for(let i=0;i<4;i++)g.drawImage(m.back,-m.w/2,-m.h/2);g.restore()}}
// the outline of a sprite, clockwise, in metres from its middle
function outline(c,S){const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,a=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&d[(y*w+x)*4+3]>110;let sx=-1,sy=0;for(let y=0;y<h&&sx<0;y++)for(let x=0;x<w;x++)if(a(x,y)){sx=x;sy=y;break}
  const N=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]],out=[];let x=sx,y=sy,dir=0,n=0;do{out.push([x,y]);let k=0;for(;k<8;k++){const j=(dir+6+k)%8;if(a(x+N[j][0],y+N[j][1])){x+=N[j][0];y+=N[j][1];dir=j;break}}if(k==8)break}while((x!=sx||y!=sy)&&++n<60000);
  // even steps, lightly smoothed
  let L=[0];for(let i=1;i<out.length;i++)L.push(L[i-1]+Math.hypot(out[i][0]-out[i-1][0],out[i][1]-out[i-1][1]));const M=220,r=[];let j=0;for(let i=0;i<M;i++){const t=L[L.length-1]*i/M;while(L[j+1]<t)j++;r.push(out[j])}
  return r.map((_,i)=>{let X=0,Y=0;for(let k=-1;k<=1;k++){const q=r[(i+k+M)%M];X+=q[0]/3;Y+=q[1]/3}return[+((X-w/2)/S).toFixed(4),+((h/2-Y)/S).toFixed(4)]})}
