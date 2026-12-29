const{chromium}=require('playwright'),fs=require('fs');fs.mkdirSync(__dirname+'/out',{recursive:true});(async()=>{const b=await chromium.launch();const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/export.html');
const save=async(n,f)=>{const u=await p.evaluate(f);fs.writeFileSync(__dirname+'/out/'+n,Buffer.from(u,'base64'));console.log(n)};
await p.evaluate(()=>{window.b64=async c=>{const b=await c.convertToBlob({type:'image/png'});const a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(s)}});
await save('wall.png',async()=>{const S=4096/(U1-U0),c=new OffscreenCanvas(4096,Math.round(HH*S)),g=c.getContext('2d',{willReadFrequently:true});wall(g,S);weave(g,c.width,c.height);return b64(c)});
await save('sheet.png',async()=>{const S=2000,c=new OffscreenCanvas(SHEET.w*S,SHEET.h*S),g=c.getContext('2d',{willReadFrequently:true});sheet(g,S);return b64(c)});
const meta={};for(const id of['banana','bird','night','cream','lens']){await save(id+'.png','(async()=>b64(window.C=sprite(PIECES.find(p=>p.id=="'+id+'"),2000)))()');meta[id]=await p.evaluate(id=>{const q=PIECES.find(p=>p.id==id);return{box:q.box,at:q.at,lie:LIE[id],line:outline(C,2000)}},id)}
fs.writeFileSync(__dirname+'/out/meta.json',JSON.stringify(meta));await b.close()})()
