// The leaf wall: a corner where the pattern does not meet, a knife, and leaves to lay over the joints.
// mount(box, {base, text, meta}) builds the scene inside `box`. three.js, MIT.
import {WebGLRenderer,Scene,PerspectiveCamera,Vector2,Vector3,Matrix4,Quaternion,Raycaster,Plane,BufferGeometry,BufferAttribute,PlaneGeometry,Mesh,LineLoop,LineDashedMaterial,MeshBasicMaterial,MeshStandardMaterial,ShaderMaterial,ShadowMaterial,MeshDepthMaterial,RGBADepthPacking,DirectionalLight,TextureLoader,SRGBColorSpace,NoColorSpace,DoubleSide,FrontSide,AdditiveBlending,PMREMGenerator,Group,PCFShadowMap,Color} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const U=1.45,HH=2.45,Q=Math.SQRT1_2,RANGE=1.6,TY=.766;                    // half width of the two walls, height, corner at 45 degrees, light range, top of the glass
const SHEET={x:-.53,z0:.84,z1:1.40,w:.9,h:.56},ORDER=['banana','bird','cream','night','lens'];
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,ease=t=>t*t*(3-2*t),V=(x,y,z)=>new Vector3(x,y,z);
const wallAt=(u,y,o,v)=>u>=0?v.set(u*Q-o*Q,y,u*Q+o*Q):v.set(u*Q+o*Q,y,-u*Q+o*Q);
const NL=V(Q,0,Q),NR=V(-Q,0,Q),KEY=V(-2,2.4,3).normalize();

export async function mount(box,{base,text,meta,v='',still}){
  const calm=matchMedia('(prefers-reduced-motion: reduce)').matches,small=Math.min(screen.width,screen.height)<700;
  const canvas=box.querySelector('canvas'),R=new WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'});
  R.shadowMap.enabled=true;R.shadowMap.type=PCFShadowMap;R.setClearColor(0,0);
  const S=new Scene(),cam=new PerspectiveCamera(32,1,.5,14),tl=new TextureLoader(),aniso=Math.min(8,R.capabilities.getMaxAnisotropy());
  let got=0;const files=14,tick=()=>box.style.setProperty('--load',++got/files);
  const tex=async(n,srgb=true)=>{const t=await tl.loadAsync(base+n+v);t.colorSpace=srgb?SRGBColorSpace:NoColorSpace;t.anisotropy=aniso;tick();return t};
  const gl=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),glb=n=>gl.loadAsync(base+n+v).then(g=>(tick(),g));
  const big=!small&&R.capabilities.maxTextureSize>=4096;
  const [wallT,wallL,sheetT,sheetL,ground,floorT,tableT,roomT,room,knifeG,...leafT]=await Promise.all([tex(big?'wall.webp':'wall-2k.webp'),tex('walls-light.webp'),tex('sheet.webp'),tex('sheet-light.webp'),tex('ground.webp',false),tex('floor.webp'),tex('table.webp'),tex('room.webp'),glb('room.glb'),glb('knife.glb'),...ORDER.map(n=>tex(n+'.webp'))]);

  // ---- paper: a picture times the baked light of the room
  const paper=(map,{cut,...over}={})=>new ShaderMaterial({side:FrontSide,...over,uniforms:{map:{value:map},wl:{value:wallL},tl:{value:sheetL},free:{value:0},glow:{value:0},key:{value:KEY},...over.uniforms},
    vertexShader:`attribute vec2 wuv;attribute vec2 suv;attribute float on;varying vec2 vUv,vW,vS;varying float vOn;varying vec3 vN;void main(){vUv=uv;vW=wuv;vS=suv;vOn=on;vN=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform sampler2D map,wl,tl;uniform float free,glow;uniform vec3 key;varying vec2 vUv,vW,vS;varying float vOn;varying vec3 vN;
    void main(){vec4 c=texture2D(map,vUv);${cut?`float a=clamp((c.a-.5)/max(fwidth(c.a),.001)+.5,0.,1.);if(a<.02)discard;`:'float a=1.;'}
      vec3 n=normalize(vN);if(!gl_FrontFacing){n=-n;c.rgb=mix(vec3(.80,.78,.73),c.rgb,.08);}
      vec3 air=vec3(.47,.465,.45)+vec3(.62,.575,.5)*max(dot(n,key),0.);
      vec3 rest=mix(texture2D(tl,vS).rgb*${RANGE.toFixed(1)},air,free);
      vec3 L=mix(rest,texture2D(wl,vW).rgb*${RANGE.toFixed(1)},vOn);
      gl_FragColor=vec4(c.rgb*L*(1.+glow),a);
      #include <colorspace_fragment>
    }`});
  const attrs=(g,n)=>{for(const[k,s]of[['wuv',2],['suv',2],['on',1]])if(!g.attributes[k])g.setAttribute(k,new BufferAttribute(new Float32Array(n*s),s))};

  // walls
  const D={x0:.43,x1:1.22,y:2.09},vs=[],uv=[],on=[],ix=[];
  [[-U,0,0,HH],[0,0,D.x0,HH],[D.x1,0,U,HH],[D.x0,D.y,D.x1,HH]].forEach(([a,b,c,d],i)=>{for(const[u,y]of[[a,b],[c,b],[c,d],[a,d]]){const e=1e-4*(i?1:-1),p=wallAt(u||e,y,0,V());vs.push(p.x,p.y,p.z);uv.push((u+U)/2/U,y/HH);on.push(1)}ix.push(i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3)});
  const wg=new BufferGeometry();wg.setAttribute('position',new BufferAttribute(new Float32Array(vs),3));wg.setAttribute('uv',new BufferAttribute(new Float32Array(uv),2));wg.setAttribute('wuv',new BufferAttribute(new Float32Array(uv),2));wg.setAttribute('on',new BufferAttribute(new Float32Array(on),1));wg.setIndex(ix);wg.computeVertexNormals();attrs(wg,16);
  S.add(new Mesh(wg,paper(wallT)));
  const sm=new ShadowMaterial({opacity:.34,color:0x1b120a,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2});
  const shade=new Mesh(wg,sm);shade.receiveShadow=true;shade.renderOrder=1;S.add(shade);
  // the baked room
  const lit={room:roomT,floor:floorT,table:tableT};for(const t of Object.values(lit))t.flipY=false;
  room.scene.traverse(o=>{if(o.isMesh){let n=o;while(n&&!lit[n.name])n=n.parent;o.material=new MeshBasicMaterial({map:lit[n?n.name:o.material.name]})}});S.add(room.scene);
  room.scene.updateMatrixWorld(true);room.scene.traverse(o=>{if(o.isMesh&&o.material.map!==floorT){const m=new Mesh(o.geometry,sm);m.receiveShadow=true;m.renderOrder=1;m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld);S.add(m)}});
  const gr=new Mesh(new PlaneGeometry(12,12),new MeshBasicMaterial({color:0x2a2015,alphaMap:ground,transparent:true,depthWrite:false}));gr.rotation.x=-Math.PI/2;gr.position.set(0,-.1,2);gr.renderOrder=-1;S.add(gr);
  // glass on the table: only its shine
  const pm=new PMREMGenerator(R);S.environment=pm.fromScene(new RoomEnvironment(),.03).texture;S.environmentIntensity=.75;
  const glass=new Mesh(new PlaneGeometry(1.137,.577),new MeshStandardMaterial({color:0,roughness:.06,envMapIntensity:.22,transparent:true,blending:AdditiveBlending,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1}));glass.rotation.x=-Math.PI/2;glass.position.set(0,TY+.0004,1.12);S.add(glass);
  // the offcut
  const sg=new PlaneGeometry(SHEET.w,SHEET.h);sg.rotateX(-Math.PI/2);attrs(sg,4);sg.attributes.suv.array.set(sg.attributes.uv.array);
  const sheet=new Mesh(sg,paper(sheetT,{cut:1,transparent:true,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}));sheet.position.set(SHEET.x+SHEET.w/2,TY+.0012,1.12);sheet.renderOrder=2;S.add(sheet);
  const ss=new Mesh(sg,sm);ss.position.copy(sheet.position);ss.position.y+=.0003;ss.receiveShadow=true;ss.renderOrder=3;S.add(ss);

  // light that only throws the moving shadows
  const sun=new DirectionalLight(0xfff1dc,1.5);sun.position.set(.1,1.1,.7).addScaledVector(KEY,3);sun.target.position.set(.1,1.1,.7);S.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(small?1024:2048,small?1024:2048);
  Object.assign(sun.shadow.camera,{left:-1.5,right:1.5,top:1.5,bottom:-1.5,near:1,far:5.5});sun.shadow.radius=5;sun.shadow.bias=-.0012;sun.shadow.normalBias=.004;

  // ---- the knife
  const knife=knifeG.scene;knife.scale.setScalar(1.2);knife.traverse(o=>{if(o.isMesh){o.castShadow=true}});S.add(knife);
  const REST={p:V(.44,TY+.0004,1.335),q:new Quaternion().setFromAxisAngle(V(0,1,0),1.36)};
  const kq=(d,down)=>{const x=d.clone().normalize(),z=down.clone().addScaledVector(x,-down.dot(x)).normalize(),y=z.clone().cross(x);return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(x,y,z))};
  knife.position.copy(REST.p);knife.quaternion.copy(REST.q);

  // ---- the leaves
  const NX=26,NY=30,tmp=V(),tm2=V(),proj=V();
  const leaves=ORDER.map((id,i)=>{const m=meta[id],[bw,bh]=m.box,g=new PlaneGeometry(bw,bh,NX,NY),n=g.attributes.position.count;attrs(g,n);g.attributes.position.usage=35048;g.attributes.on.usage=35048;
    const local=g.attributes.position.array.slice(),[u0,y0,r0]=m.at,[sx,sy,sr]=m.lie,w=g.attributes.wuv,s=g.attributes.suv,far=Math.hypot(bw,bh)/2,wp=new Float32Array(n*3);
    for(let k=0;k<n;k++){const a=local[k*3],b=local[k*3+1],u=u0+a*Math.cos(r0)-b*Math.sin(r0),y=y0+a*Math.sin(r0)+b*Math.cos(r0),e=.0016+i*.0002;w.setXY(k,(u+U)/2/U,y/HH);wallAt(u,y,e,tmp);if(Math.abs(u)<.012){tmp.z=Math.max(tmp.z,.012*Q+e/Q*.8)}wp.set([tmp.x,tmp.y,tmp.z],k*3);
      s.setXY(k,(sx+a*Math.cos(sr)-b*Math.sin(sr))/SHEET.w,(sy+a*Math.sin(sr)+b*Math.cos(sr))/SHEET.h)}
    const mat=paper(leafT[i],{cut:1,side:DoubleSide,transparent:true,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4}),mesh=new Mesh(g,mat);mat.map=leafT[i];mat.alphaTest=.5;mesh.frustumCulled=false;mesh.renderOrder=5+i;mesh.castShadow=true;
    mesh.customDepthMaterial=new MeshDepthMaterial({depthPacking:RGBADepthPacking,map:leafT[i],alphaTest:.5,side:DoubleSide});S.add(mesh);
    // where it lies on the glass
    const lie={p:V(SHEET.x+sx,TY+.0022,SHEET.z1-sy),q:new Quaternion().setFromAxisAngle(V(0,1,0),sr).multiply(new Quaternion().setFromAxisAngle(V(1,0,0),-Math.PI/2))};
    // the pose in front of its joint, just before it is pressed on
    const hn=NL.clone().lerp(NR,clamp(u0/.24*.5+.5)).normalize(),hq=new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(V(0,1,0).cross(hn),V(0,1,0),hn)).multiply(new Quaternion().setFromAxisAngle(V(0,0,1),r0));
    const hov=o=>({p:wallAt(u0,y0,0,V()).addScaledVector(hn,o),q:hq.clone()});
    // dashed outline on the wall
    const lp=new Float32Array(m.line.length*3);m.line.forEach(([a,b],k)=>{wallAt(u0+a*Math.cos(r0)-b*Math.sin(r0),y0+a*Math.sin(r0)+b*Math.cos(r0),.004,tmp);lp.set([tmp.x,tmp.y,tmp.z],k*3)});
    const lg=new BufferGeometry();lg.setAttribute('position',new BufferAttribute(lp,3));const ring=new LineLoop(lg,new LineDashedMaterial({color:0xc8553d,dashSize:.016,gapSize:.011,transparent:true,opacity:0,depthTest:true}));ring.computeLineDistances();ring.renderOrder=4;ring.visible=false;S.add(ring);
    return{id,i,m,mesh,g,mat,local,wp,far,lie,hov,ring,u0,y0,p:lie.p.clone(),q:lie.q.clone(),curl:0,s:0,free:0,state:'lie',cut:i<2,dirty:1,bob:0}});
  const pose=l=>{ // free paper, bent as it is carried, and the part of it that already sticks to the wall
    const P=l.g.attributes.position,O=l.g.attributes.on,n=P.count,r=V(1,0,0).applyQuaternion(l.q),u=V(0,1,0).applyQuaternion(l.q),nn=V(0,0,1).applyQuaternion(l.q),k=l.curl;
    for(let i=0;i<n;i++){const a=l.local[i*3],b=l.local[i*3+1],d=Math.hypot(a,b)/l.far,t=l.s<=0?0:l.s>=1?1:ease(clamp((l.s*1.75-d*.95)/.75));
      const c=b*.86+a*.5,h=Math.abs(k)<1e-3?0:(1-Math.cos(k*c))/k+k*.10*a*a,sh=Math.abs(k)<1e-3?1:Math.sin(k*c)/(k*c||1e-6);
      let x=l.p.x+r.x*a*sh+u.x*b*sh+nn.x*h,y=l.p.y+r.y*a*sh+u.y*b*sh+nn.y*h,z=l.p.z+r.z*a*sh+u.z*b*sh+nn.z*h;
      if(t>0){x=mix(x,l.wp[i*3],t);y=mix(y,l.wp[i*3+1],t);z=mix(z,l.wp[i*3+2],t)}P.setXYZ(i,x,y,z);O.setX(i,t)}
    P.needsUpdate=O.needsUpdate=true;l.g.computeVertexNormals();l.mat.uniforms.free.value=l.free;l.mesh.castShadow=l.s<1&&(l.free>.02)};
  // the first two are cut already and lie a little askew
  leaves.forEach(l=>{if(l.cut){l.lie.p.add(V(l.i?.012:-.006,.0008,l.i?.014:.012));l.lie.q.premultiply(new Quaternion().setFromAxisAngle(V(0,1,0),l.i?.07:-.06));l.p.copy(l.lie.p);l.q.copy(l.lie.q);l.loose=1}});

  // ---- little timeline
  const jobs=new Set();let need=2,last=0,run=0;
  const wake=()=>{need=Math.max(need,2);if(!run){run=1;last=performance.now();requestAnimationFrame(frame)}};
  const anim=(ms,f)=>new Promise(ok=>{const j={t:0,ms:calm?Math.min(ms,120):ms,f,ok};jobs.add(j);wake()});
  const go=(l,p,q,ms,o={})=>{const a=l.p.clone(),b=l.q.clone(),c=l.curl,fr=l.free,mid=o.arc??0;return anim(ms,t=>{const e=ease(t);l.p.lerpVectors(a,p,e);l.p.y+=Math.sin(Math.PI*e)*mid;l.p.z+=Math.sin(Math.PI*e)*(o.out??0);l.q.slerpQuaternions(b,q,e);l.curl=mix(c,o.curl??0,e)+Math.sin(Math.PI*e)*(o.wave??0);l.free=mix(fr,o.free??1,e);l.dirty=1})};
  const buzz=ms=>{try{navigator.vibrate?.(ms)}catch{}};
  let busy=0,held=null,done=0,apart=false;

  async function cut(l){ // the knife goes round the leaf
    const line=l.m.line,n=line.length,pt=t=>{const i=((t%1)+1)%1*n,k=i|0,f=i-k,a=line[k],b=line[(k+1)%n];tmp.set(mix(a[0],b[0],f),mix(a[1],b[1],f),0).applyQuaternion(l.lie.q).add(l.lie.p);return tmp};
    const hand=V(.62,.95,.62),p0=knife.position.clone(),q0=knife.quaternion.clone(),st=.0;
    const tilt=t=>{const a=pt(t).clone(),b=pt(t+.02).clone().sub(a).normalize();return kq(hand.clone().addScaledVector(b,-.35),V(0,-1,0).addScaledVector(b,.5))};
    const s=pt(st).clone(),qs=tilt(st);lean(l.lie.p,1);
    await anim(420,t=>{const e=ease(t);knife.position.lerpVectors(p0,s,e);knife.position.y+=Math.sin(Math.PI*e)*.16;knife.quaternion.slerpQuaternions(q0,qs,e)});
    const kqn=qs.clone();
    await anim(1500,t=>{const e=t<.08?t*t/.16:t>.92?1-(1-t)*(1-t)/.16:(t-.04)/.92;knife.position.copy(pt(st+e));kqn.slerp(tilt(st+e),.18);knife.quaternion.copy(kqn);l.mat.uniforms.glow.value=.10*Math.sin(Math.PI*t)});
    l.cut=true;buzz(12);if(!held||held.moved||!held.up)lean(null,0);const p1=knife.position.clone(),q1=knife.quaternion.clone();
    anim(620,t=>{const e=ease(t);knife.position.lerpVectors(p1,REST.p,e);knife.position.y+=Math.sin(Math.PI*e)*.2;knife.quaternion.slerpQuaternions(q1,REST.q,e)});
  }
  async function stick(l,show){l.state='stick';if(show)lean(wallAt(l.u0,l.y0,.1,V()),.62,900);const h=l.hov(.07);ring(l,1);await go(l,h.p,h.q,l.p.distanceTo(h.p)>.5?820:300,{curl:1.5,wave:1.1,arc:.1,out:.16});
    buzz(8);await anim(780,t=>{l.s=t;l.curl=1.5*(1-t*.6);l.dirty=1});l.s=1;l.dirty=1;ring(l,0);buzz([10,40,16]);l.state='on';done++;if(show)lean(null,0,900);tell()}
  async function home(l){l.state='back';ring(l,0);await go(l,l.lie.p,l.lie.q,520,{arc:.12,free:0});l.state='lie';l.dirty=1;tell()}
  const ring=(l,on)=>{l.ring.visible=true;const a=l.ring.material.opacity;anim(220,t=>{l.ring.material.opacity=mix(a,on?1:0,t);if(t==1&&!on)l.ring.visible=false})};
  const lift=l=>{l.state='air';ring(l,1);const p=l.lie.p.clone();p.y+=.13;return go(l,p,l.q.clone().slerp(l.hov(0).q,.25),260,{curl:1.3})};
  async function auto(l){if(!l||l.state!='lie'||busy)return;busy=1;tell();try{if(!l.cut)await cut(l);await lift(l);await stick(l,1)}finally{busy=0;tell()}}
  async function peel(yes){apart=yes;tell();await Promise.all(leaves.map((l,i)=>new Promise(r=>setTimeout(r,calm?0:i*90)).then(async()=>{if(yes){await anim(520,t=>{l.s=1-t;l.free=1;l.curl=1.4*t;const h=l.hov(.07);l.p.copy(h.p);l.q.copy(h.q);l.dirty=1});const h=l.hov(.36);await go(l,h.p,h.q,420,{curl:1})}else{const h=l.hov(.07);await go(l,h.p,h.q,380,{curl:1.4});await anim(620,t=>{l.s=t;l.dirty=1})}})));tell()}
  async function reset(){busy=1;apart=false;done=0;tell();if(eye.near)look(0);await Promise.all(leaves.map((l,i)=>new Promise(r=>setTimeout(r,calm?0:i*70)).then(async()=>{const h=l.hov(.1);if(l.s>0){await anim(360,t=>{l.s=1-t;l.free=1;l.curl=1.2*t;l.p.copy(h.p);l.q.copy(h.q);l.dirty=1})}await home(l)})));busy=0;tell()}

  // ---- the eye
  const eye={az:.05,el:.37,taz:.05,tel:.37,near:0,f:0,at:V(0,1,0)};let W=1,H=1;
  const lean=(p,to,ms=700)=>{const a=eye.f,b=eye.at.clone(),q=p&&(a>.01?p.clone():(b.copy(p),p.clone()));return anim(ms,t=>{const e=ease(t);eye.f=mix(a,to,e);if(q)eye.at.lerpVectors(b,q,e)})};
  const look=to=>{const a=eye.near;anim(1500,t=>{eye.near=mix(a,to,ease(t));need=2})};
  const size=()=>{W=box.clientWidth;H=box.clientHeight;R.setPixelRatio(Math.min(devicePixelRatio||1,small?2.5:2));R.setSize(W,H,false);cam.aspect=W/H;wake()};
  const view=()=>{const n=eye.near,t=Math.tan(cam.fov/2*Math.PI/180),tall=clamp((1.15-cam.aspect)*2.6),wide=clamp((cam.aspect-1.3)*3),d=Math.max(mix(mix(2.72,2.3,tall),1.4,n)/2/t,mix(1.66,.94,n)/2/t/cam.aspect)*(1-.4*eye.f);
    tm2.set(mix(.0,.1,n),mix(mix(1.2,1.2,tall),1.62,n),mix(.62,.1,n));tm2.lerp(eye.at,.72*eye.f);const el=eye.el*(1-.72*n);cam.position.set(tm2.x+Math.sin(eye.az)*Math.cos(el)*d,tm2.y+Math.sin(el)*d,tm2.z+Math.cos(eye.az)*Math.cos(el)*d);cam.lookAt(tm2);
    if(wide&&box.dataset.side)cam.setViewOffset(W,H,-W*.13*wide,0,W,H);else cam.clearViewOffset();cam.updateMatrixWorld()};

  // ---- words over the picture: a white tag, a stem, a dot, as everywhere on the site
  const el=k=>box.querySelector(`[data-lw=${k}]`),tagA=el('leaf'),tagB=el('joint'),say=el('say'),next=el('next'),flip=el('flip'),again=el('again');
  const put=(t,p,show)=>{t.classList.toggle('on',!!show);if(!show)return;proj.copy(p).project(cam);const X=(proj.x+1)/2*W,bw=(t.w??=t.firstElementChild.offsetWidth/2)+10;t.firstElementChild.style.marginLeft=(clamp(X,bw,W-bw)-X).toFixed(1)+'px';t.style.transform=`translate(${((proj.x+1)/2*W).toFixed(1)}px,${((1-proj.y)/2*H).toFixed(1)}px)`};
  const first=()=>leaves.find(l=>l.state=='lie');
  function tell(){const all=done==leaves.length;say.textContent=all?(apart?text.apart:text.all):text.count.replace('{n}',done).replace('{m}',leaves.length);next.hidden=all;flip.hidden=!all;flip.textContent=apart?text.close:text.open;again.hidden=!done;next.disabled=!!busy;box.classList.toggle('done',all);if(all&&!eye.near&&!apart)look(1);wake()}
  next.textContent=text.next;again.textContent=text.again;tagA.querySelector('b').textContent=text.leaf;tagB.querySelector('b').textContent=text.joint;
  next.onclick=()=>auto(first());flip.onclick=()=>{if(!busy){busy=1;peel(!apart).then(()=>{busy=0;tell()})}};again.onclick=()=>{if(!busy)reset()};

  // ---- the hand
  const ray=new Raycaster(),m2=new Vector2(),top=new Plane(V(0,1,0),-TY),hit=V();
  const aim=e=>{const b=canvas.getBoundingClientRect();m2.set((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2);ray.setFromCamera(m2,cam)};
  const spot=()=>{ // where the hand points: a place on the walls or over the table
    const o=ray.ray.origin,d=ray.ray.direction;ray.ray.intersectPlane(top,hit);const onT=hit&&Math.abs(hit.x)<.62&&hit.z>.8&&hit.z<1.46;if(onT)return{t:1,p:hit.clone()};
    let best=null;for(const[n,s]of[[NL,-1],[NR,1]]){const k=-o.dot(n)/d.dot(n);if(k>0){const p=o.clone().addScaledVector(d,k),u=s*(s<0?(-p.x*Q+p.z*Q):(p.x*Q+p.z*Q));if((s<0?u<=0:u>=0)&&(!best||k<best.k))best={k,p,u,y:p.y}}}
    return best};
  const pickLeaf=()=>{let hitL=null,bd=1e9;for(const l of leaves){if(l.state!='lie')continue;const inv=l.lie.q.clone().invert();ray.ray.intersectPlane(top,hit);if(!hit)continue;tmp.copy(hit).sub(l.lie.p).applyQuaternion(inv);const pad=.03,[w,h]=l.m.box;if(Math.abs(tmp.x)<w/2+pad&&Math.abs(tmp.y)<h/2+pad){let d=1e9,ins=false,L=l.m.line;for(let i=0,j=L.length-1;i<L.length;j=i++){d=Math.min(d,Math.hypot(L[i][0]-tmp.x,L[i][1]-tmp.y));if((L[i][1]>tmp.y)!=(L[j][1]>tmp.y)&&tmp.x<(L[j][0]-L[i][0])*(tmp.y-L[i][1])/(L[j][1]-L[i][1])+L[i][0])ins=!ins}d=ins?-1:d;if(d<.035&&d<bd){bd=d;hitL=l}}}return hitL};
  let turn=null;
  const down=e=>{if(e.button)return;aim(e);const l=pickLeaf();if(l&&busy)return;if(l){busy=1;held={l,x:e.clientX,y:e.clientY,t:performance.now(),moved:false,up:false,id:e.pointerId};canvas.setPointerCapture(e.pointerId);canvas.style.cursor='grabbing';
      (async h=>{if(!l.cut)await cut(l);if(h.up&&!h.moved){await lift(l);await stick(l,1);busy=0;held=null;tell();return}
        await lift(l);h.live=true;if(h.up)drop(h);wake()})(held)}
    else turn={x:e.clientX,y:e.clientY,id:e.pointerId,touch:e.pointerType!='mouse'};tell()};
  const move=e=>{if(held&&!held.up){if(Math.hypot(e.clientX-held.x,e.clientY-held.y)>9)held.moved=true;aim(e);held.at=spot();wake()}
    else if(turn){const dx=e.clientX-turn.x,dy=e.clientY-turn.y;turn.x=e.clientX;turn.y=e.clientY;eye.taz=clamp(eye.taz-dx*.0042,-.5,.5);if(!turn.touch)eye.tel=clamp(eye.tel+dy*.003,.14,.75);wake()}
    else if(e.pointerType=='mouse'&&!busy){aim(e);canvas.style.cursor=pickLeaf()?'grab':'default'}};
  async function drop(h){const l=h.l,a=h.at;h.live=false;canvas.style.cursor='';const near=a&&!a.t&&Math.hypot(a.u-l.u0,a.y-l.y0)<.34;if(!h.moved||near)await stick(l);else await home(l);busy=0;held=null;tell()}
  const up=()=>{turn=null;if(held&&!held.up){held.up=true;if(held.live)drop(held)}};
  canvas.addEventListener('pointerdown',down);canvas.addEventListener('pointermove',move);canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);
  canvas.addEventListener('touchstart',e=>{const t=e.touches[0];aim(t);if((held&&!held.up)||pickLeaf())e.preventDefault()},{passive:false});

  const qa=new Quaternion(),qb=new Quaternion(),flat=new Quaternion().setFromAxisAngle(V(1,0,0),-1.05);
  function follow(dt){const l=held.l,a=held.at,k=1-Math.exp(-dt*13);if(!a)return;if(a.t){tmp.copy(a.p);tmp.y+=.14;qa.copy(l.lie.q).slerp(flat,.35)}
    else{const n=clamp(a.u/.24*.5+.5),y=clamp(a.y,.86,2.4);tm2.copy(NL).lerp(NR,n).normalize();wallAt(clamp(a.u,-1.3,1.35),y,0,tmp).addScaledVector(tm2,.13);qa.setFromRotationMatrix(new Matrix4().makeBasis(V(0,1,0).cross(tm2),V(0,1,0),tm2));qb.setFromAxisAngle(V(0,0,1),l.m.at[2]);qa.multiply(qb)}
    const vx=tmp.distanceTo(l.p);l.p.lerp(tmp,k);l.q.slerp(qa,k*.8);l.curl=mix(l.curl,1+Math.min(2.6,vx*9),k*.6);l.free=1;l.dirty=1;if(vx>.002)need=2;
    const ok=!a.t&&Math.hypot(a.u-l.u0,a.y-l.y0)<.34;l.ring.material.color.set(ok?0x2f6f6a:0xc8553d)}
  function frame(now){const dt=Math.min(.05,(now-last)/1000);last=now;need--;
    for(const j of[...jobs]){j.t+=dt*1000;const t=clamp(j.t/j.ms);j.f(t);need=2;if(t>=1){jobs.delete(j);j.ok()}}
    if(held?.live&&!held.up)follow(dt);
    for(const k of['az','el']){const d=eye['t'+k]-eye[k];if(Math.abs(d)>2e-4){eye[k]+=d*(1-Math.exp(-dt*9));need=2}}
    for(const l of leaves)if(l.dirty){l.dirty=0;pose(l);need=Math.max(need,1)}
    view();box.classList.toggle('close',eye.f>.12||eye.near>.12);R.render(S,cam);
    const f=first(),idle=!busy&&!apart&&f;put(tagA,f?tmp.copy(f.lie.p):tmp,idle);if(f||held){const l=held?held.l:f;wallAt(l.u0,l.y0,.01,tmp);put(tagB,tmp,!apart&&(idle||held?.live));tagB.classList.toggle('dot',!!held)}else put(tagB,tmp,false);
    if(need>0||jobs.size)requestAnimationFrame(frame);else run=0}
  leaves.forEach(pose);leaves.forEach(l=>{if(l.loose)l.mesh.castShadow=true});
  new ResizeObserver(size).observe(box);size();tell();box.classList.add('ready');
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();box.classList.remove('ready');box.classList.add('lost')});
  if(still)Object.assign(window,{LW:{leaves,eye,auto,cut,stick,lift,knife,cam,wake,look,peel,reset,S,R,spot,busy:()=>busy,done:n=>{done=n;tell()},screen:p=>{const v=p.clone().project(cam);return[(v.x+1)/2*W,(1-v.y)/2*H]},wallPt:(u,y)=>wallAt(u,y,0,V()),LINE:meta}});
  return{next:()=>auto(first())};
}
