import numpy as np,sys
ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None
from PIL import Image,ImageFilter
R=1.6; O=sys.argv[1]
enc=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-9,None)**(1/2.4)-.055)
def blur(a,s):
    r=int(s*3)+1;k=np.exp(-np.arange(-r,r+1)**2/2/s/s);k/=k.sum()
    for ax in(0,1): a=np.apply_along_axis(lambda m:np.convolve(np.pad(m,r,mode='edge'),k,'valid'),ax,a)
    return a
def save(n,a,q=88): Image.fromarray((np.clip(enc(a),0,1)*255+.5).astype(np.uint8)).save(f'{O}/{n}.webp',quality=q,method=6)
def load(n): return np.load(f'out/{n}.npy')[...,:3]
def light():
    w=load('walls'); h=w.shape[1]//2; w=np.concatenate([blur(w[:,:h],1.2),blur(w[:,h:],1.2)],1); save('walls-light',w/R,92)
    save('sheet-light',blur(load('sheetl'),1.5)/R,92)
    g,g0=blur(load('ground'),1.2).mean(-1),blur(load('ground0'),3).mean(-1); a=np.clip(1-g/g0,0,1)
    H=a.shape[0];yy,xx=np.mgrid[0:H,0:H]/(H-1)*2-1; a*=np.clip((1-np.maximum(abs(xx),abs(yy)))*4,0,1)
    Image.fromarray((a*255).astype(np.uint8)).save(f'{O}/ground.webp',quality=90)
if not ONLY: light()
import os
for n in('floor','table','room'):
    if (not ONLY or n in ONLY) and os.path.exists(f'out/{n}.npy'): save(n,load(n)*1.0)
for n,q,s in() if ONLY else(('wall',84,1),('sheet',88,1),('banana',90,1),('bird',90,1),('night',90,1),('cream',90,1),('lens',90,1)):
    im=Image.open(f'out/{n}.png'); im=im.convert('RGB') if n=='wall' else im
    im.save(f'{O}/{n}.webp',quality=q,method=6,exact=True)
    if n=='wall': im.resize((2048,im.height//2),3).save(f'{O}/wall-2k.webp',quality=86,method=6)
