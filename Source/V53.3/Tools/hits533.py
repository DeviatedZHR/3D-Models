"""V53.3. Single-threaded CPU BVH pass on the 171 evaluated geometry samples.
Run with blender -b --factory-startup --disable-autoexec --offline-mode -t 1 --python-exit-code 1 -P Tools/hits533.py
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
parts.update(panelL='0938/0974',panelR='0939/0974',stitchL='0938/0943',stitchR='0939/0943',clipL='0937/0938',clipR='0937/0939',cuffL='0938/0941',cuffR='0939/0942',sleeveLbody='0935/0972',sleeveRbody='0936/0972',sleeveDressL='0938/Dress',sleeveDressR='0939/Dress',nearL='0938/0937',nearR='0939/0937',trimL='0938/0955',stitchSelf='0943/0943')
for z in ('nearL','nearR','sleeveLbody','sleeveRbody'):del parts[z]
parts.update(metalSelf='0956/0956',metalSelfL='0955/0955',metalCuff='0942/0956',metalCuffL='0941/0955',neckHead='0010/Dress',neckHair='0538/Dress',trimRightBody='0956/0972',trimLeftBody='0955/0972',trimLeftDress='0955/Dress',trimRightDress='0956/Dress')
parts.update(hookOuter='0958/0940')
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

def run(k):
 d=dict(np.load(T/f'{k}.npz'));v=np.load(T/f'film{k}.npy',mmap_mode='r');fs=np.load(T/f'tris{k}.npy',mmap_mode='r')
 assert np.array_equal(d['v'],v[d['frames']])
 values=[sample(v[t],faces(d,fs[t])) for t in range(171)]
 natural=sample(np.load(T/f'natural{k}.npz')['v'][0],faces(d,d['f']))
 s={n:[a[n]for a in values[1:]]for n in parts}
 summary={n:[int(np.count_nonzero(a)),max(a),int(np.argmax(a))+1 if max(a)else None]for n,a in s.items()}
 info=dict(pairs=parts,frames=s,summary=summary,zero=values[0],f171=natural)
 print(k,len(parts),{n:x[:2]for n,x in summary.items()if x[0]},flush=True)
 (A/f'hits{k}.json').write_text(json.dumps(info),'utf8')
if __name__=='__main__':
 for k in sys.argv[sys.argv.index('--')+1:]:run(k)
