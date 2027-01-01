"""V52.11. Single-threaded CPU BVH pass on the 171 evaluated geometry samples.
Run with blender -b --factory-startup --disable-autoexec --offline-mode -t 1 --python-exit-code 1 -P Tools/hits11.py
"""
import os,sys,time
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import json,hashlib,bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
A=P/'Audit';T=P/'Temp'
parts={'skin':'0972','inner':'0973','coat':'0940','self':'Dress'}
def faces(d):
 f=d['f'];name=d['ids'][d['part']];result={}
 for tag,key in parts.items():
  ids=np.flatnonzero(name==key)
  assert np.all(np.diff(ids)==1)
  ts=f[(f[:,0]>=ids[0]) & (f[:,0]<=ids[-1])]-ids[0]
  assert ts.min()>=0 and ts.max()<len(ids)
  result[tag]=(slice(int(ids[0]),int(ids[-1])+1),ts,ts.tolist())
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
 sl,t,l=g['self']
 q=np.asarray(v[sl],dtype='d')*.001
 b=BVHTree.FromPolygons(q.tolist(),l,all_triangles=True)
 result={'self':hits(q,t,b,q,t,b,True)}
 lo=q.min(0)-.000001;hi=q.max(0)+.000001
 for k in ('skin','inner','coat'):
  sl,f,ft=g[k]
  p=np.asarray(v[sl],dtype='d')*.001
  if k=='skin':
   # Only discard triangles strictly separated from the padded dress box on at least one axis.
   relevant=np.ones(len(f),bool)
   for axis in (2,0,1):
    w=p[:,axis]
    relevant &= ~((w<lo[axis])[f].all(1)|(w>hi[axis])[f].all(1))
   f=f[relevant];ft=f.tolist()
  a=BVHTree.FromPolygons(p.tolist(),ft,all_triangles=True)
  result[k]=hits(p,f,a,q,t,b)
 return result
def main():
 start=time.perf_counter()
 audit=json.loads((A/'contacts.json').read_text('utf8'))
 out=dict(blend=audit['source'],source_sha256=audit['sha256'],blender=bpy.app.version_string,frame_first=1,frame_last=170,
   pairs={k:n+'/Dress'for k,n in parts.items()},
   method='CPU BVH of world triangles from film*.npy in mm. Fixed F0 indices for all-triangle parts. Triangle pairs at shared vertices or within 0.002 mm at a vertex ignored. Self pairs counted once. Not visibility, penetration depth or physical contact.',
   checkFrames=audit['frames'],models={},checks={},summary={})
 for k,src in audit['scenes'].items():
  d=np.load(T/(k+'.npz'));v=np.load(T/('film'+k+'.npy'),mmap_mode='r')
  assert v.shape[0]==171 and np.array_equal(v[d['frames']],d['v'])
  g=faces(d);a={tag:[]for tag in parts}
  diffs=[];stats={}
  # The first 11 comparisons include F0, omitted only from the exported playback arrays.
  order=audit['frames']+[i for i in range(171) if i not in audit['frames']]
  values={}
  for i in order:
   frame=sample(v[i],g);values[i]=frame
   if str(i) in src:
    for tag,n in parts.items():
     expected=src[str(i)]['hits'].get(n+'/Dress',0)
     if frame[tag]!=expected:
      diffs.append(dict(frame=i,pair=tag,static=expected,film=frame[tag]))
      print(k,diffs[-1],flush=True)
  for tag in parts:
   counts=[values[i][tag] for i in range(1,171)]
   a[tag]=counts
   nonzero=np.flatnonzero(counts)+1
   stats[tag]=dict(nonzero=len(nonzero),max=max(counts),peakFrame=counts.index(max(counts))+1 if len(nonzero)else None,
      intervals=[[int(x[0]),int(x[-1])] for x in np.split(nonzero,np.flatnonzero(np.diff(nonzero)>1)+1) if len(x)])
  out['models'][k]=a;out['summary'][k]=stats;out['checks'][k]=dict(matched=44-len(diffs),diffs=diffs)
  print(k,round(time.perf_counter()-start,2),stats,flush=True)
 out['exact']=all(not c['diffs'] for c in out['checks'].values())
 print('Sample controls reproduced',out['exact'],flush=True)
 (A/'fullhits.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()

