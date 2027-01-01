"""Evaluate recorded (rest pose, material-only) Cycles passes by matching light and view incidence."""
import cv2 as cv, numpy as np, json
from pathlib import Path
here=Path(__file__).resolve().parent
def load(f):
    data=(here/'Compare'/(f+'.png')).read_bytes()
    return cv.imdecode(np.frombuffer(data,np.uint8),cv.IMREAD_COLOR)[:,:,::-1].astype(float)
def calc(view,upper=True):
    rays=load('Incidence-'+view)
    ref=load('V49-Albedo-'+view)
    images=[load('V'+v+'-'+stage+'-'+view) for stage in ('Albedo','Lit') for v in ('49','50')]
    valid=(ref[:,:,2]-ref[:,:,0]>42)&(ref[:,:,2]>75)
    tags=rays[:,:,0]
    col=np.arange(tags.shape[1])[None,:]
    bins=(rays[:,:,1]//13)*20+(rays[:,:,2]//13)
    def fabric(code):return valid & (cv.erode((tags==code).astype(np.uint8),np.ones((3,3),np.uint8))>0)
    coat=fabric(30)
    if upper:coat &= ((1.132+(tags.shape[0]/2-np.arange(tags.shape[0])[:,None]-.5)*1.04/tags.shape[1])>1.05)
    result={}
    for side,left in (('actorLeft',True),('actorRight',False)):
        sleeve=fabric(85)&((col>tags.shape[1]/2)==(left==(view=='Front')))
        result[side]={'sleevePixels':int(sleeve.sum()),'coatPixels':int(coat.sum())}
        groups={b:(np.flatnonzero(sleeve&(bins==b)),np.flatnonzero(coat&(bins==b))) for b in np.unique(bins[sleeve])}
        for stage,im in zip(('flat49','flat50','light49','light50'),images):
            count=0;avg=np.zeros(3);avgc=np.zeros(3);dist=0
            for b in np.unique(bins[sleeve]):
                s=groups[b][0];c=groups[b][1]
                if min(len(s),len(c))<15:continue
                a=im.reshape(-1,3)[s].mean(0);d=im.reshape(-1,3)[c].mean(0)
                avg+=a*len(s);avgc+=d*len(s);count+=len(s)
                dist+=np.linalg.norm(a-d)*len(s)
            result[side][stage]={'n':int(count),'sleeve':(avg/count).round(2).tolist(),'coat':(avgc/count).round(2).tolist(),'RGBdistance':round(float(dist/count),2),'sleeve_p50_p90_all':np.percentile(im[sleeve],[50,90],axis=0).round(2).tolist()}
    return result
result={view:calc(view) for view in ['Front','Back']}
(here/'incidence.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
for view,d in result.items():
    for side,t in d.items():
        print(view,side,t['sleevePixels'],t['coatPixels'])
        for k in ('flat49','flat50','light49','light50'): print(k,t[k])


allparts={view:calc(view,False) for view in ["Front","Back"]}
(here/"incidence-all.json").write_text(json.dumps(allparts,indent=2),encoding="utf-8")
