from pathlib import Path
import numpy as np,sys,os
R=Path(__file__).resolve().parents[1];U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
from ctx538 import *
ns=['0940','0938','0939','0943','0937']
ang=np.deg2rad(39.)
T=np.array([[np.cos(ang),np.sin(ang),0.],[0.,0.,-1.],[np.sin(ang),-np.cos(ang),0]])
def proj(p):return (p-[0,-60,1270])@T.T*848/770+[424,327,0]
def openedge(b):
 E=np.vstack([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);u,idx,l=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
 return E[idx[l==1]]

sys.path.insert(0,str(Path(__file__).parent))
import seamtest as seam539,json
R9=seam539.R9;U9=R9/'Temp';sc,oo,src=begin(p8,'W1')
def test(f,angle,roi):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 D=np.deg2rad(angle);rad=np.array([np.sin(D),-np.cos(D),0.]);right=np.array([np.cos(D),np.sin(D),0]);down=np.array([0.,0.,-1.])
 x0,x1,y0,y1=roi
 X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
 xyz=(np.outer(X.ravel()-424,right)+np.outer(Y.ravel()-327,down))*770/848+np.array([0,-60,1270])+rad*1000.
 skin=tree(*geom(oo['0972'],dg))
 p=[];t=[];offset=0
 for n in ['Dress','0958','0938','0939','0937','0940','0943','0953']:
  a,b=geom(oo[n],dg);p.append(a);t.append(b+offset);offset+=len(a)
 shell=tree(np.vstack(p),np.vstack(t))
 hit=[]
 direction=(-rad).tolist()
 for origin in xyz.tolist():
  s=skin.ray_cast(origin,direction)[3];h=shell.ray_cast(origin,direction)[3]
  hit.append(s is not None and (h is None or h>s))
 return [f,angle,roi,sum(hit)]
rows=[]
for apply in [False,True]:
 if apply:seam539.apply(sc,oo,src)
 results=[]
 for f in (35,37):
  for theta,bounds in [(39,[602,666,206,270]),(-39,[182,246,206,270]),(-72,[228,259,79,145]),(72,[589,620,79,145])]:
   row=test(f,theta,bounds)
   results.append(row);print(apply,row,flush=True)
 rows.append(results)
(R9/'Audit/seam539rays.json').write_text(json.dumps(dict(fields=['frame','azimuth','bounds_xyxy_as_xxyy','uncovered_skin_samples'],size=[848,654],length=770,center=[0,-60,1270],W1=rows[0],after=rows[1])))
from studio535 import engine,shot
engine()
sc.render.image_settings.file_format='WEBP'
shot(sc,U9/'seam35last.webp',35,-72,(0,-60,1270),770,(848,654),5)

