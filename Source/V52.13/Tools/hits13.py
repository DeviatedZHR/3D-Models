"""V52.13. Single-threaded CPU BVH pass on the 171 evaluated geometry samples.
Run with blender -b --factory-startup --disable-autoexec --offline-mode -t 1 --python-exit-code 1 -P Tools/hits13.py
"""
import os,sys,time
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import json,hashlib,bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
A=P/'Audit';T=P/'Temp'
parts={'skin':'0972/Dress','inner':'0973/Dress','coat':'0940/Dress','self':'Dress/Dress','sideSelf':'Cascade/Cascade','sideWhite':'Cascade/Dress','midWhite':'Dress/Middle','turnWhite':'Dress/Turn','skinSelf':'0972/0972','skinInner':'0972/0973','skinCoat':'0940/0972','skinL':'0938/0972','skinR':'0939/0972','skinCollar':'0937/0972','skinHook':'0958/0972','hookRibbon':'0937/0958','hookArm':'0939/0958','cuff':'0940/0941','armL':'0938/0938','armR':'0939/0939','waist':'0940/0953','belt':'0953/Dress','medal':'0952/Dress','coatSelf':'0940/0940','coatMiddle':'0940/Middle','coatSide':'0940/Cascade','collar':'0937/0937'}
parts.update(middleSelf='Middle/Middle',turnSelf='Turn/Turn',sideMid='Cascade/Middle',sideTurn='Cascade/Turn',midTurn='Middle/Turn',coatTurn='0940/Turn',skinSide='0972/Cascade',skinMid='0972/Middle',skinTurn='0972/Turn',innerSide='0973/Cascade',innerMid='0973/Middle',innerTurn='0973/Turn',collarMetal='0937/Metal',collarSeat='0937/Seat',seamClip='0937/0940',sleeveB='0940/0942',skinCuff='0941/0972',skinCuffR='0942/0972',pin='0948/Metal',pin2='0949/Metal',pin3='0950/Metal')
parts.update(badge='0954/0937',ribbonChain='0949/0953',bodyCuffL='0935/0972',bodyCuffR='0936/0972',seal='0974/0974',seal2='0937/0943',seal3='0940/0943',seal4='0943/0974',armcoatL='0938/0940',armcoatR='0939/0940',metalSleeve='0939/0956',hookCuffL='0935/0938',hookCuffR='0936/0939',badgeSleeve='0954/0939')
parts={k:'/'.join(sorted(v.split('/')))for k,v in parts.items()}
def faces(d,f):
 name=d['ids'][d['part']];result={}
 for key in set('/'.join(parts.values()).split('/')):
  ids=np.flatnonzero(name==key)
  assert np.all(np.diff(ids)==1)
  ts=f[(f[:,0]>=ids[0]) & (f[:,0]<=ids[-1])]-ids[0]
  assert ts.min()>=0 and ts.max()<len(ids)
  result[key]=(slice(int(ids[0]),int(ids[-1])+1),ts,ts.tolist())
 return result
def hits(p,f,b,q,g,c,unique=False):
 pairs=b.overlap(c)
 if not pairs:return 0
 j=np.asarray(pairs,dtype='i')
 if unique:
  j=j[j[:,0]<j[:,1]]
  x=f[j[:,0]];y=g[j[:,1]]
  j=j[~(x[:,:,None]==y[:,None,:]).any((1,2))]
 if not len(j):return 0
 u=p[f[j[:,0]]];v=q[g[j[:,1]]]
 d=u[:,:,None,:]-v[:,None,:,:]
 return int(np.count_nonzero((d*d).sum(3).min((1,2))>4e-12))
def sample(v,g):
 cache={}
 def tree(a):
  if a not in cache:
   sl,f,t=g[a];q=np.asarray(v[sl],dtype='d')*.001
   cache[a]=(q,f,BVHTree.FromPolygons(q.tolist(),t,all_triangles=True))
  return cache[a]
 out={}
 for k,n in parts.items():
  a,b=n.split('/')
  out[k]=hits(*tree(a),*tree(b),unique=a==b)
 return out
def main():
 start=time.perf_counter()
 audit=json.loads((A/'contacts.json').read_text('utf8'))
 out=dict(blend=audit['source'],source_sha256=audit['sha256'],blender=bpy.app.version_string,frame_first=1,frame_last=170,
   pairs=parts,
   method='CPU BVH of world triangles from film*.npy in mm. Per-frame triangulation of evaluated Blender faces. Triangle pairs at shared vertices or within 0.002 mm at a vertex ignored. Self pairs counted once. Not visibility, penetration depth or physical contact.',
   checkFrames=audit['frames'],models={},checks={},summary={})
 for k,src in audit['scenes'].items():
  d=dict(np.load(T/(k+'.npz')));v=np.load(T/('film'+k+'.npy'),mmap_mode='r')
  assert v.shape[0]==171 and np.array_equal(v[d['frames']],d['v'])
  t=np.load(T/('tris'+k+'.npy'),mmap_mode='r');a={tag:[]for tag in parts}
  diffs=[];stats={}
  # The first 11 comparisons include F0, omitted only from the exported playback arrays.
  order=audit['frames']+[i for i in range(171) if i not in audit['frames']]
  values={}
  for i in order:
   frame=sample(v[i],faces(d,t[i]));values[i]=frame
   if str(i) in src:
    for tag,n in parts.items():
     expected=src[str(i)]['hits'].get(n,0)
     if frame[tag]!=expected:
      diffs.append(dict(frame=i,pair=tag,static=expected,film=frame[tag]))
      print(k,diffs[-1],flush=True)
  for tag in parts:
   counts=[values[i][tag] for i in range(1,171)]
   a[tag]=counts
   nonzero=np.flatnonzero(counts)+1
   stats[tag]=dict(nonzero=len(nonzero),max=max(counts),peakFrame=counts.index(max(counts))+1 if len(nonzero)else None,
      intervals=[[int(x[0]),int(x[-1])] for x in np.split(nonzero,np.flatnonzero(np.diff(nonzero)>1)+1) if len(x)])
  out['models'][k]=a;out['summary'][k]=stats;out['checks'][k]=dict(matched=len(parts)*len(audit['frames'])-len(diffs),diffs=diffs)
  print(k,round(time.perf_counter()-start,2),{i:j['nonzero']for i,j in stats.items()},flush=True)
 out['exact']=all(not c['diffs'] for c in out['checks'].values())
 print('Sample controls reproduced',out['exact'],flush=True)
 (A/'fullhits.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()
