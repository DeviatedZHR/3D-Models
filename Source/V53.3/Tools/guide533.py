"""F171 right-hand silhouette checks against the user's three approximate marks.
The model and the guide share scene-space coordinates; neither is fitted to the other.
"""
import sys,os,base64,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
u=root/'Temp'
os.environ['NUMBA_CACHE_DIR']=str(u/'guideNumba')
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['NUMBA_NUM_THREADS']='2'
import numpy as np
import cv2
import raster533 as r
import guides533 as g

def section(p,faces):
    # Orthographic XZ projection, +X toward the subject's right (image left).
    tri=p[faces][:,:,[0,2]].astype('d')
    tri[:,:,0]*=-1.
    a=tri.reshape(-1,2);b=np.roll(tri,-1,axis=1).reshape(-1,2)
    def clip(axis,t):
        x,y=(a,b) if axis==0 else (a[:,::-1],b[:,::-1])
        m=(x[:,0]<=t)&(t<y[:,0])|(y[:,0]<=t)&(t<x[:,0])
        i,j=x[m],y[m]
        return i[:,1]+(j[:,1]-i[:,1])*(t-i[:,0])/(j[:,0]-i[:,0])
    return clip

def model(k):
    d=r.load(k)
    p=np.load(u/f'natural{k}.npz')['v'][0]
    f=d['f']; lab=d['labels'];part=lab[f[:,0]]
    assert p.shape==d['v'][0].shape and np.isfinite(p).all()
    cfg={
      'white':('Dress',['Dress'],g.w,(1921.-g.white[:,0])/1.11,12,1014,530),
      'blue':('0940',['0940','Dress'],g.b,(1736.-g.blue[:,0])/1.11,12,1014,530),
      'arm':('0939',['0940','Dress','0939'],g.line,1240.-(np.array([396.,496.])-379.)/.544,158,1119,278)}
    colors=np.tile(np.array([224.,228.,235.],'f'),(len(p),1))
    colors[lab=='0940']=[62.,86.,142.]
    colors[lab=='0939']=[75.,107.,166.]
    images={};data={};metrics={}
    for field,(name,subset,fn,bounds,xc,zc,size) in cfg.items():
        ff=f[np.isin(part,subset)]
        im=r.render(p,ff,0,size,740,600,(-xc,0,zc),'wear',colors,aa=3)
        assert im[:,:,3].min()==0 and im[:,:,3].max()==255
        raw=cv2.imencode('.png',cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA))[1]
        images[field]=dict(img=base64.b64encode(raw).decode('ascii'),cx=xc,cz=zc,h=600,w=740,scale=600/size)
        project=section(p,f[part==name]);ext=min if field=='arm' else max
        # At Z834–838 the coat's turned bottom edge replaces its lateral panel in silhouette.
        # The lateral seam starts at 839 mm in both versions. Never extrapolate the red guide.
        low=max(839. if field=='blue' else 0.,np.ceil(min(bounds)))
        z=np.arange(low,np.floor(max(bounds))+1)
        measured=np.array([ext(project(1,t))for t in z])
        assert (measured>0).all()
        target=fn(z);err=np.abs(measured-target)
        metrics[field]=dict(n=len(z),z=[int(z[0]),int(z[-1])],mean=float(err.mean()),max=float(err.max()),
                             peakZ=int(z[np.argmax(err)]))
        data[field]=dict(trace=np.stack([measured,z],axis=1).round(4).tolist(),
                         hand=np.stack([target,z],axis=1).round(4).tolist())
    sha=hashlib.sha256(p.tobytes()).hexdigest()
    print(k,metrics,sha,flush=True)
    return dict(camera=images,data=data,metrics=metrics,sha=sha)

if __name__=='__main__':
    source={k:model(k) for k in ['S0','S1']}
    page=(root/'Tools'/'guide533.html').read_text('utf8')
    (u/'guide533.html').write_text(page.replace('__MODEL__',json.dumps(source,ensure_ascii=False,separators=(',',':'))),'utf8')
    (u/'guide533.json').write_text(json.dumps({k:{n:v[n]for n in ['sha','metrics','data']}for k,v in source.items()},ensure_ascii=False,indent=1),'utf8')
