from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parents[1]
def cut(p,f,h,axis=2):
 v=p[f];low=v[:,:,axis]<h;v=v[low.any(axis=1)&~low.all(axis=1)]
 a=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3)
 k=(a[:,axis]<h)!=(b[:,axis]<h)
 a=a[k];b=b[k]
 return (a+(b-a)*((h-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]).reshape(-1,2,3)
def sect(n,h,axis=2):return cut(P[n],F[n],h,axis)
def line(L,x,axis=0,target=1):
 a,b=L[:,0],L[:,1];sel=(a[:,axis]<x)!=(b[:,axis]<x);a,b=a[sel],b[sel];return np.sort(a[:,target]+(b[:,target]-a[:,target])*((x-a[:,axis])/(b[:,axis]-a[:,axis])))

P={};F={};data={}
def co(q,r=3):return np.asarray(q,dtype=float).round(r).tolist()
def segs(i,slice_,axis,ax,screen):
 l=sect(i,slice_,axis)
 return co(l[screen(l)][:,:,ax])
def amount(v):return round(float(v),2)
def yplane(i,z,x,back):return float(line(sect(i,z),x)[-1 if back else 0])
for k in ['S2','F1','F2','F3']:
 raw=np.load(D/'Mapping'/(k+'.npz'))
 for key in raw.files:
  if not key.endswith('_p'):continue
  a=key[:-2];i=int(a)if a.isdigit()else 1
  P[i]=raw[key].astype(float)*1000;F[i]=raw[a+'_f']
 Y=18.16638808
 obj={}
 shoulder={str(i):segs(i,Y,1,[0,2],lambda l:(l[:,:,0].max(1)>60)&(l[:,:,0].min(1)<212)&(l[:,:,2].max(1)>1290))for i in [937,938,972,974,943]}
 st=[line(sect(i,Y,1),135,0,2)for i in (972,937)]
 shoulder['m']=co([max(st[0]),min(st[1])]);obj['shoulder']=shoulder
 chest={str(i):segs(i,1260,2,[0,1],lambda l:l[:,:,1].min(1)<-55)for i in [972,1,940]}
 chest['m']=co([yplane(i,1260,35,False) for i in [972,1,940]])
 obj['chest']=chest
 back={str(i):segs(i,1340,2,[0,1],lambda l:(l[:,:,1].max(1)>29)&(l[:,:,0].min(1)<85)&(l[:,:,0].max(1)>-85))for i in [972,1]}
 back['m']=co([yplane(i,1340,40,True)for i in [972,1]]);obj['back']=back
 edge=[]
 for h in np.arange(1316.,1364.1,.15):
  L=sect(1,h).reshape(-1,3)
  q=L[(L[:,0]<0)&(L[:,1]<-18)]
  if len(q):edge.append(co([q[:,0].min(),h]))
 obj['edge']=edge
 def mean_back(x):return np.mean([yplane(972,1340,x*j,True)for j in [-1,1]])
 obj['values']=[amount(shoulder['m'][1]-shoulder['m'][0]),amount(chest['m'][0]-chest['m'][1]),amount(chest['m'][1]-chest['m'][2]),amount(back['m'][1]-back['m'][0]),amount(mean_back(1)-mean_back(40))]
 data[k]=obj
 print(k,obj['values'])
(D/'Audit/sections.json').write_text(json.dumps(data,separators=(',',':')),'utf8')

