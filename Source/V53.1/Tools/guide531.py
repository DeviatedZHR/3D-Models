"""View-space contours of the actual F171 model, without tracing screenshots.
Run the PowerShell entrypoint from Windows. No blend, project cache or source images are modified.
"""
from pathlib import Path
import os,sys,json,base64,hashlib
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
u=root/'Temp'
os.environ['NUMBA_CACHE_DIR']=str(u/'guideNumba')
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['NUMBA_NUM_THREADS']='2'
import numpy as np
import cv2
import raster531 as r
def section(p,faces):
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
    do=r.load(k);nat=dict(np.load(u/f'natural{k}.npz'));p=nat['v'][0]
    image={};f=do['f'];lab=do['labels'];idx=lab[f[:,0]]
    assert p.shape==do['v'][0].shape and np.isfinite(p).all()
    pics=[('neck',-91,1379,98,380),('arm',-163,1247,268,512),('side',-106,1188,194,490)]
    for field,xc,zc,mm,height in pics:
        if field=='side':
            ff=f[np.isin(idx,['0940','Dress'])]
            c=np.tile(np.array([224,225,233],'f'),(len(p),1))
            c[lab=='0940']=[68.,91.,144.]
            im=r.render(p,ff,0,mm,740,height,(xc,0,zc),'wear',c,aa=3)
        else:
            ff=f[idx=='0972']
            im=r.render(p,ff,0,mm,740,height,(xc,0,zc),'clay',aa=3)
        assert im[:,:,3].min()==0 and im[:,:,3].max()==255
        raw=cv2.imencode('.png',cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA))[1]
        image[field]=dict(img=base64.b64encode(raw).decode('ascii'),cx=-xc,cz=zc,h=height,w=740,scale=height/mm)
    skin=section(p,f[idx=='0972']);coat=section(p,f[idx=='0940']);dress=section(p,f[idx=='Dress'])
    top=np.array([[x,skin(0,x).max()]for x in np.arange(39.,151.,.5)])
    shoulder=float(np.max(np.abs(np.rad2deg(np.diff(np.arctan(np.diff(top[2::10,1])/5.))))))
    sh,el=[nat['joints'][0,nat['names'].tolist().index(n+'R')]for n in ['shoulder','elbow']]
    left=[];right=[];axis=[];mid=[]
    for z in range(1160,1281):
        c=skin(1,z);c=c[c>111]
        a,b=c.max(),c.min();x=-sh[0]-(el[0]-sh[0])*(z-sh[2])/(el[2]-sh[2])
        left.append([a,z]);right.append([b,z]);axis.append([x,z]);mid.append([(a+b)*.5,z])
    arms=np.array(mid)[::5,0]-np.array(axis)[::5,0]
    panel=[];body=[];inner=[]
    for z in range(1120,1251):
        pts=skin(1,z)
        body.append([pts[(pts<115)&(pts>0)].max(),z]);inner.append([dress(1,z).max(),z]);panel.append([coat(1,z).max(),z])
    coords={key:np.array(val).round(3).tolist()for key,val in dict(top=top,outer=left,inner=right,axis=axis,mid=mid,coat=panel,dress=inner,body=body).items()}
    info=dict(shoulder=round(shoulder,2),arm_offset=round(float(abs(arms).mean()),3))
    for lab in ('coat','dress','body'):
        info[lab+'1180']=round(float(coords[lab][60][0]),2)
    info['sha']=hashlib.sha256(p.tobytes()).hexdigest()
    print(k,info,flush=True)
    return dict(camera=image,data=coords,metrics=info,axis_z=[float(el[2]),float(sh[2])])
if __name__=='__main__':
    source={k:model(k)for k in ['Q0','Q1']}
    page=(root/'Tools'/'guide531.html').read_text('utf8')
    (u/'guide531.html').write_text(page.replace('__MODEL__',json.dumps(source,ensure_ascii=False,separators=(',',':'))),'utf8')
    (u/'guide531.json').write_text(json.dumps({k:dict(data=v['data'],metrics=v['metrics']) for k,v in source.items()},ensure_ascii=False,indent=1),'utf8')
