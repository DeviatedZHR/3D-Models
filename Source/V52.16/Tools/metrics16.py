"""Static V52.16 measurements from evaluated geometry; --test runs on V52.10 without writing."""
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
 if s['ref']:return
 layers={};waistMax=0;hemMax=0;deltaMax=0
 for name in ('Dress','0940','Cascade','Middle','Turn'):
  def take(u):
   v=u['v'][1];f=u['f'];keep=(u['labels']==name)
   return v[keep],v[f[keep[f[:,0]]]]
  q,aq=take(original);w,aw=take(s);hem={};sec={}
  def low(x,d):
   if d is None:return x[:,2].min()
   a=np.degrees(np.arctan2(x[:,0],-x[:,1]));sample=x[np.abs((a-d+180)%360-180)<=17.5]
   if len(sample):return sample[:,2].min()
  for key,d in dict(HEM,min=None).items():
   if key=='front' and name!='Dress':continue
   z0,z=low(q,d),low(w,d)
   if z0 is None or z is None:continue
   hem[key]=dict(z=rnd(z),dz=rnd(z-z0))
   if key=='min':hemMax=max(hemMax,abs(z-z0))
  for z in CROSS:
   base,pt=section(aq,z),section(aw,z)
   if base is None or pt is None:continue
   sec[str(z)]=dict(width=rnd(pt[0]),depth=rnd(pt[1]),dw=rnd(pt[0]-base[0]),dd=rnd(pt[1]-base[1]))
   waistMax=max(waistMax,np.abs(pt-base).max())
  a=np.arange(32)*np.pi/16;axis=np.array([np.cos(a),np.sin(a)])
  pmax=np.max(abs((w[:,:2]@axis).max(0)-(q[:,:2]@axis).max(0)))
  deltaMax=max(deltaMax,pmax)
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
  garment='F1 vs C0. Waist max width/depth delta at five Z levels, hemMax absolute lowest vertex Z delta across layers, pointMax difference in 32 directional horizontal support distances. Sector lows measured independently.'),
  regions=REGIONS,midpoint=dict(zip(KEYS,mid.round(4).tolist())),models={})
 for k,s in inputs.items():
  report['models'][k]=dict(joints=joint_metrics(s,mid),regions=region_metrics(s),garment=garment(s,inputs['C0']))
 return report

if __name__=='__main__':
 test='--test' in sys.argv
 path=ROOT.parent/'V52.10' if test else ROOT
 data=analyze(path/'Temp',('C0','C3','D','X') if test else ('C0','C1','C2','C3','D','X'))
 for k,d in data['models'].items():
  print(k,'RMS',d['joints']['rms'],'regions',[(u,m['n'],m['density'],m['slim']) for u,m in d['regions'].items()],
        'waist,hem,point',[] if d['garment'] is None else [d['garment'][x] for x in ['waistMax','hemMax','pointMax']])
 result=json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1)
 if not test:
  (ROOT/'Audit/benchmark.json').write_text(result,encoding='utf8')
  with (ROOT/'Audit/benchmark.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp).writerows(rows(data))
