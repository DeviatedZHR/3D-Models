from pathlib import Path
import sys,os
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'Tools'),str(P.parent/'V53.10/Tools')]
from base5310 import *
U=Path(__file__).resolve().parents[1]/'Temp'

import importlib
skirt5311=importlib.import_module(sys.argv[-1] if sys.argv[-1].startswith('skirt')else 'skirt5311')
s,o,src=begin(p10,'X1')
if 'body'in sys.argv:
 import body5311
 body5311.apply(s,o,src)
if 'orig'not in sys.argv:skirt5311.apply(s,o,src)
fl=[0,37,140,144,146,149,150,152,153,154,155,156,157,158,159,160,161,162,163,164,165,166,167,169,171]
if 'quick'in sys.argv:fl=[154,160]
if 'all'in sys.argv:fl=range(172)
flags=[];stats={};saved={}
for f in fl:
 activate(s,f);dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,std+' Cascade Middle Turn 0953 0952 0972 0958 0954 0000'.split())
 e,tr,log=checks(obj,True)
 for n,j in [('Cascade','Cascade'),('Cascade','Dress'),('Cascade','0940'),('0940','0973'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]:
  a,b=obj[n];z=hits(tr[n],tr[j])if n!=j else selfcheck(tr[n],b)
  if len(z):
   v=a[b[z[:,0]]].mean(1);log.append([n+'_'+j,len(z),v.min(0).round().tolist(),v.max(0).round().tolist()])
 if log:
  for n in ('Dress','0940'):
   p,t=obj[n];z=selfcheck(tr[n],t)
   if len(z):
    l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
    print(f,n,'bad',t[z[:4]].tolist(),np.unique(t[z]).tolist(),flush=True)
 if log:flags.append([f,log]);print(f,log,flush=True)
 if f in [0,140,150,153,155,157,159,160,162,163,171]:
  c=np.array(src.matrix_world@src.pose.bones['左足D'].head)*1000
  meas={}
  for n in ('0972','0973','Dress','0940'):
   p=obj[n][0];back=[tr[n].ray_cast((c[0],500,c[2]+h),(0,-1,0))[0]for h in [33.5,0,-80]]
   reach=[round(t.y-c[1],2)if t else None for t in back]
   forw=[tr[n].ray_cast((c[0],c[1]-y,c[2]+(-250 if n=='Dress'else 210)),(0,0,1 if n=='Dress'else -1))[0]for y in [160,200,240,300,350]]
   h=[round(t.z-c[2],2) if t else None for t in forw]
   meas[n]=[reach,h,round(float(min(p[:,2])),2)]
  stats[f]=meas
  print('f',f,meas,flush=True)
  if f in [150,160,163]:
   for n in ['0972','0973','Dress','0940','Cascade','Middle','Turn','0953']:
    saved[str(f)+n+'v'],saved[str(f)+n+'t']=obj[n]
print('ISSUECOUNT',len(flags))
tag='skirt'+sys.argv[-1]
(U/(tag+'.json')).write_text(json.dumps([flags,stats],default=float),'utf8')
np.savez(U/(tag+'.npz'),**saved)

