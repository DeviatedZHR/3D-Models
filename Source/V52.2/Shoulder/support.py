from pathlib import Path
import numpy as np, hashlib,json,sys
D=Path(__file__).resolve().parent; R=D.parents[1]
src=R/'V52.1/Shoulder/S2.npz';faces=R/'V51.1/Temp/tri.npz';bridge=R/'V50.1/Blender/bridge.npz'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='4bd1bbf1d80baa6b67d20aae36bf1806085365881fb68430787021e2c5e27f98'
with np.load(src) as a: P={int(k[-4:]):a[k].astype(float)*1000 for k in a.files}
if faces.is_file() and bridge.is_file() and (R/'V51.2/Body/body-E2.npz').is_file() and '--fallback' not in sys.argv:
 with np.load(faces)as a:F={int(k):a[k] for k in a.files if k.isnumeric()}
 with np.load(bridge)as a:B={k:a[k] for k in ['joined','anchors974','anchors975']}
 assert set(F)==set(P) and len(F)==128
 with np.load(R/'V51.2/Body/body-E2.npz')as a:G=a['guide_mm']
else:
 import bpy
 from collections import defaultdict
 bpy.ops.wm.open_mainfile(filepath=str(R/'V52.1/Blender/V52.1-基石少女.blend'),load_ui=False,use_scripts=False)
 ctrl=next(s for s in bpy.data.scenes if s.name.startswith('07'))
 F={}
 for o in ctrl.objects:
  if o.type!='MESH' or 'Game_' not in o.name:continue
  idx=int(o.name[-4:])
  assert idx in P and len(P[idx])==len(o.data.vertices)
  o.data.calc_loop_triangles()
  f=np.empty(len(o.data.loop_triangles)*3,'i');o.data.loop_triangles.foreach_get('vertices',f)
  F[idx]=f.reshape(-1,3)
 assert set(F)==set(P)
 G=np.zeros((67,3));G[[37,39,64,66]]=[[108.78110030747341,18.166388084097623,1340.5732138240346],[278.72525416967545,30.946483094271972,1157.4164097776804],[-108.78108479886313,18.166400257972697,1340.5732132652806],[-278.72541791240246,30.9449287685553,1157.4165422075382]]
 idx=defaultdict(list)
 for i in [937,938,939,940]:
  for k,p in enumerate(P[i]):idx[tuple(p)].append((i,k))
 B={'joined':[[i,k,943,j]for j,p in enumerate(P[943]) for i,k in idx[tuple(p)]],'anchors974':[[j,i,k]for j,p in enumerate(P[974])for i,k in idx[tuple(p)]]}
with np.load(R/'V52.1/Tailor/outer.npz')as a:P[940]=a['coat'].astype(float)*1000
with np.load(R/'V52.1/White/white.npz')as a:P[1_001]=a['Dress_p'].astype(float)*1000;F[1_001]=a['Dress_f']
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def cut(p,f,h,axis=2):
 v=p[f];low=v[:,:,axis]<h;v=v[low.any(axis=1)&~low.all(axis=1)]
 a=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3)
 k=(a[:,axis]<h)!=(b[:,axis]<h)
 a=a[k];b=b[k]
 return (a+(b-a)*((h-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]).reshape(-1,2,3)
def line(L,x,axis=0,target=2):
 a,b=L[:,0],L[:,1];sel=(a[:,axis]<x)!=(b[:,axis]<x);a,b=a[sel],b[sel];return np.sort(a[:,target]+(b[:,target]-a[:,target])*((x-a[:,axis])/(b[:,axis]-a[:,axis])))
def rigid(source,goal):
 # Best-fitting rotation and translation preserve the original badge and clasp shapes.
 a=source-source.mean(0);b=goal-goal.mean(0);u,s,v=np.linalg.svd(a.T@b)
 assert np.linalg.det(u@v)>0
 return a@u@v+goal.mean(0)
alter=(0,937,938,939,940,943,954,958,974)
def warp(p,j,a=17.5,b=6.0,x0=90,x1=168):
 x,y,z=p.T;r=np.abs(x)
 # Vertical variation shared by every fabric piece. Do not change x/y or the sleeve cuffs.
 top=a*sm(r,x0,x1)*(1.-sm(r,159,236))*sm(z,1235,1358)
 front=b*sm(r,63,97)*(1.-sm(r,100,147))*sm(-y,4,49)*sm(y,-107,-82)*sm(z,1280,1360)
 dz=top+front
 q=p-np.stack([x*0,y*0,dz],1)
 if a and j in (0,954,958):
  sh={0:(.06,-.18,0),954:(-1.60,0,1.20),958:(-.75,-.30,-1.20)}
  q=rigid(p,q)+sh[j]
 return q
def make(*args):
 return {i:((warp(p,i,*args)if i in alter else p)*.001).astype('<f4')for i,p in P.items()if i not in (944,945,946,947,951,975)}
def save(key,*args):
 q=make(*args)
 for i,j,m,n in B['joined']:assert np.array_equal(q[i][j],q[m][n])
 for j,m,n in B['anchors974']:assert np.array_equal(q[974][j],q[m][n])
 assert not (D/(key+'.npz')).exists()
 np.savez_compressed(D/(key+'.npz'),**{f'Game_{i:04d}':q[i]for i in alter})

