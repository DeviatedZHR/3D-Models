"""Static V52.11 measurements from evaluated geometry; --test runs on V52.10 without writing."""
import csv,json,sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
REGIONS={
 'upper': ('cloth',0,205,1160,1390),
 'sleeve':('cloth',205,405,970,1340),
 'waist': ('cloth',0,185,1010,1160),
 'skirt': ('cloth',0,235,760,1010),
 'hand':  ('skin',410,550,750,1100),
 'thigh': ('skin',0,170,580,760),
}
CLOTH='0935 0936 0937 0938 0939 0940 0941 0942 0943 0974 Dress Cascade Middle Turn'.split()
PAIRS='shoulder elbow wrist hip knee ankle'.split()
KEYS=[name+side for name in PAIRS for side in 'LR']
CROSS=[1040,1070,1090,1110,1130]
HEM={'front':0,'frontL':45,'left':90,'back':180,'right':270,'frontR':315}

def rnd(x):
 return round(float(x),4)
def load(directory,k):
 ref=k in ('D','X')
 with np.load(directory / (('refs' if ref else '')+k+'.npz')) as raw:
  f=raw['f'].astype(np.int32)
  p=raw['part']
  ix0,ix1=[raw['frames'].tolist().index(n) for n in (0,1)]
  v=raw['v'][[ix0,ix1]].astype('d')
  j=raw['joints'][ix0].astype('d')
  labels=p if ref else raw['ids'][p]
  ids=raw['names'].tolist()
  xyz=j[[ids.index(n) for n in KEYS]]
 assert np.isfinite(v).all() and np.isfinite(xyz).all()
 return dict(labels=labels,f=f,v=v,xyz=xyz,ref=ref)

def region_metrics(s):
 f=s['f'];p=s['v'][0];labels=s['labels']
 typ={'cloth':[10,11,12,13],'skin':[9]} if s['ref'] else {'cloth':CLOTH,'skin':['0972']}
 filt={name:np.isin(labels,parts)[f].all(1) for name,parts in typ.items()}
 tr=p[f]; x,y,z=tr.mean(1).T; x=np.abs(x)
 out={}
 for region,(label,l,r,b,t) in REGIONS.items():
  mask=filt[label]&(x>=l)&(x<r)&(z>=b)&(z<t)
  q=tr[mask]; area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
  keep=area>1e-6
  if not keep.any():
   out[region]=dict(n=0,degenerate=len(q),density=None,slim=None,edge=None,areaCm2=0.)
   continue
  area=area[keep];q=q[keep]
  # For a triangle the shortest side is opposite the smallest angle.
  # Its sine equals twice the area divided by the two longer sides.
  edges=np.sort(np.linalg.norm(q-np.roll(q,1,axis=1),axis=2),axis=1)
  sin=2*area/(edges[:,1]*edges[:,2])
  out[region]=dict(n=int(len(area)),degenerate=int((~keep).sum()),density=rnd(len(area)*10000/area.sum()),
     slim=rnd(100*np.mean(sin<np.sin(np.deg2rad(10)))),edge=rnd(np.median(edges)),areaCm2=rnd(area.sum()/100))
 return out

def joint_metrics(s,mid):
 delta=s['xyz']-mid
 err=np.linalg.norm(delta,axis=1)
 return dict(rms=rnd(np.sqrt(np.mean(err**2))),max=rnd(err.max()),by=dict(zip(KEYS,map(rnd,err))),
             xyzDelta=dict(zip(KEYS,delta.round(4).tolist())))

def section(tr,z):
 a=tr.reshape(-1,3);b=np.roll(tr,1,axis=1).reshape(-1,3)
 take=(a[:,2]<z)!=(b[:,2]<z)
 a=a[take];b=b[take]
 if len(a)==0:return None
 pts=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
 return np.ptp(pts[:,:2],axis=0)

def garment(s,original):
 if s['ref']:return None
 v=s['v'][1];a=original['v'][1]
 assert np.array_equal(s['labels'],original['labels'])
 assert a.shape==v.shape
 hemMax=0.;waistMax=0.;deltaMax=0.;layers={}
 for name in ('Dress','0940','Cascade','Middle','Turn'):
  ix=np.flatnonzero(s['labels']==name)
  q=a[ix];w=v[ix]
  alpha=np.degrees(np.arctan2(q[:,0],-q[:,1]))
  pick={'min':np.argmin(q[:,2])}
  for key,degrees in HEM.items():
   # Open front coat panels: use each forward diagonal; the centre edge lies at chest height.
   if name!='Dress' and key=='front':continue
   ids=np.flatnonzero(np.abs((alpha-degrees+180.)%360.-180.)<=17.5)
   if len(ids):pick[key]=ids[np.argmin(q[ids,2])]
  hem={key:dict(vertex=int(ix[j]),z=rnd(w[j,2]),dz=rnd(w[j,2]-q[j,2])) for key,j in pick.items()}
  delta=np.linalg.norm(w-q,axis=1)
  pmax=delta[q[:,2]<=1140].max()
  deltaMax=max(deltaMax,pmax)
  hemMax=max(hemMax,max(abs(item['dz']) for item in hem.values()))
  sec={}
  if name in ('Dress','0940'):
   def tris(m):
    f=m['f'];return m['v'][1][f[(m['labels'][f[:,0]]==name)]]
   tri,src=tris(s),tris(original)
   for z in CROSS:
    pt=section(tri,z);base=section(src,z)
    assert pt is not None and base is not None
    diff=pt-base
    sec[str(z)]=dict(width=rnd(pt[0]),depth=rnd(pt[1]),dw=rnd(diff[0]),dd=rnd(diff[1]))
    waistMax=max(waistMax,np.max(np.abs(diff)))
  layers[name]=dict(sections=sec,hem=hem,maxPoint=rnd(pmax),lowestZ=rnd(w[:,2].min()))
 return dict(waistMax=rnd(waistMax),hemMax=rnd(hemMax),pointMax=rnd(deltaMax),layers=layers)

def rows(data):
 yield ['model','category','zone','sample','key','value','units']
 for k,sc in data['models'].items():
  for region,m in sc['regions'].items():
   for key,units in zip(('n','degenerate','density','slim','edge','areaCm2'),('count','count','tri/100cm2','percent','mm','cm2')):
    yield [k,'region',region,'F0',key,m[key],units]
  for key in ('rms','max'):
   yield [k,'joints','all','F0',key,sc['joints'][key],'mm']
  for key,e in sc['joints']['by'].items():
   for axis,v in zip(('euclidean','dx','dy','dz'),[e]+sc['joints']['xyzDelta'][key]):
    yield [k,'joint',key,'F0',axis,v,'mm']
  if sc['garment'] is None:continue
  for key in ('waistMax','hemMax','pointMax'):
   yield [k,'garment','all','F1',key,sc['garment'][key],'mm']
  for layer,d in sc['garment']['layers'].items():
   for key in ('maxPoint','lowestZ'):
    yield [k,'garment',layer,'F1',key,d[key],'mm']
   for area in ('sections','hem'):
    for sample,m in d[area].items():
     for key,e in m.items():yield [k,area,layer,sample,key,e,'index' if key=='vertex' else 'mm']

def analyze(directory,models):
 inputs={k:load(directory,k) for k in models}
 mid=(inputs['D']['xyz']+inputs['X']['xyz'])/2.
 report=dict(notes=dict(
  regions='F0 triangle centroid windows [material, absX0, absX1, Z0, Z1] mm, half-open. n excludes triangles <= 1e-6 mm². density per 100 cm² of summed triangle area including inner layers. slim = % with min angle below 10 degrees. edge in mm is median of all triangle-side samples. null if absent. Different accessories and missing PMX skin limit direct comparison.',
  parts='PMX cloth slots 10–13 and skin slot 9. Project cloth panels, sleeve and skirt layers only, skin 0972. Hair, faces and mesh visibility are not part of regional tests.',
  joints='F0, matched neck height. RMS of 12 three-dimensional landmark errors relative to the arithmetic mean of both references. No additional rigid alignment or averaging over components.',
  garment='F1 vs A0 in mm. Horizontal ranges of all triangle-plane intersections for Dress and 0940. Hem samples follow original lowest vertex per A0 azimuth sector ±17.5 degrees plus absolute lowest vertex of each layer. 0940 front is open, use diagonals. pointMax tests all matched vertices at A0 Z <=1140 mm across five layers. +X left; -Y front.'),
  regions=REGIONS,midpoint=dict(zip(KEYS,mid.round(4).tolist())),models={})
 for k,s in inputs.items():
  report['models'][k]=dict(joints=joint_metrics(s,mid),regions=region_metrics(s),garment=garment(s,inputs['A0']))
 return report

if __name__=='__main__':
 test='--test' in sys.argv
 path=ROOT.parent/'V52.10' if test else ROOT
 data=analyze(path/'Temp',('A0','A3','D','X') if test else ('A0','A3','B1','B2','B3','D','X'))
 for k,d in data['models'].items():
  print(k,'RMS',d['joints']['rms'],'regions',[(u,m['n'],m['density'],m['slim']) for u,m in d['regions'].items()],
        'waist,hem,point',[] if d['garment'] is None else [d['garment'][x] for x in ['waistMax','hemMax','pointMax']])
 result=json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1)
 if not test:
  (ROOT/'Audit/benchmark.json').write_text(result,encoding='utf8')
  with (ROOT/'Audit/benchmark.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp).writerows(rows(data))

