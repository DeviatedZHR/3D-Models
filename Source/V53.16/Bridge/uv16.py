"""Protect the existing shaders. Add a single packed bake channel. No mesh edits."""
import sys,bpy,numpy as np,itertools,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atlas16 import key,objects,unwrap,arrays,root
CHANNEL='KS_Bake16'
def det2(v):
 a=v[...,1,:]-v[...,0,:];b=v[...,2,:]-v[...,0,:]
 return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def fixcoat(o):
 m=o.data
 uv=m.uv_layers.get('PMX_UV')
 arr=np.empty((len(m.loops),2),'f');uv.data.foreach_get('uv',arr.ravel())
 if not m.uv_layers.get('C1_PMX_ref'):
  m.uv_layers.new(name='C1_PMX_ref',do_init=False).data.foreach_set('uv',arr.ravel())
 _,idx,n=arrays(m)
 start=np.cumsum(n)-n
 moved=[]
 for f in [280,1755]:
  assert n[f]==5
  ids=start[f]+np.arange(5);a,b,c=arr[ids[1:4]].astype('d')
  e=c-a;e/=np.linalg.norm(e);nor=np.array([e[1],-e[0]])
  if nor@(arr[ids].mean(0)-b)>0:nor*=-1
  mask=(idx==idx[ids[2]]) & (np.linalg.norm(arr-b,axis=1)<1e-7)
  arr[mask]+=2e-6*nor
  moved.append([f,int(ids[2]),int(mask.sum())])
 for size in sorted(np.unique(n[n>3]),reverse=True):
  ids=np.where(n==size)[0];ix=start[ids,None]+np.arange(size)
  for j in range(size):
   sub=arr[ix[:,[(j-1)%size,j,(j+1)%size]]].astype('d')
   for k in np.flatnonzero(abs(det2(sub))<1e-11):
    f=ids[k];a,b,c=sub[k];e=c-a
    if np.linalg.norm(e)<1e-9:continue
    e/=np.linalg.norm(e)
    nor=np.array([e[1],-e[0]])
    if nor@(arr[ix[k]].mean(0)-b)>0:nor*=-1
    mask=(idx==idx[ix[k,j]]) & (np.linalg.norm(arr-b,axis=1)<1e-7)
    arr[mask]+=2e-6*nor
    if mask.any():moved.append([int(f),int(ix[k,j]),int(mask.sum())])
 m.uv_layers['PMX_UV'].data.foreach_set('uv',arr.ravel());m.update()
 print('uv offsets',moved[:16],len(moved),flush=True)
 return moved
def apply(s,o,probe=False):
 objs=objects(s)
 start={key(ob):[ob.data.uv_layers.active_index,next((l.name for l in ob.data.uv_layers if l.active_render),None)]for ob in objs}
 if CHANNEL in o['0940'].data.uv_layers:return
 moves=fixcoat(o['0940'])
 zones=np.load(root/'Temp/uvatlas.npz') if probe else unwrap(objs)
 from collections import Counter
 bad=[];types=Counter();shapes={}
 for ob in objs:
  k=key(ob);me=ob.data;v,vi,n=arrays(me)
  corners=np.cumsum(n)-n
  a=zones[k].copy();shapes[k]=a
  for sz in np.unique(n):
   ids=np.flatnonzero(n==sz);ix=corners[ids,None]+np.arange(sz)
   tri=np.array(list(itertools.combinations(range(sz),3)),int)
   val=det2(a[ix[:,tri]].astype('d'))
   fails=np.any(val<1.e-10,axis=1)
   types[sz]+=int(fails.sum())
   for j in np.where(fails)[0]:bad.append((k,int(ids[j]),ix[j]))
 print('bad',types,len(bad),flush=True)
 if bad:
  size=.0016
  cols=round(1/size);h=(1+len(bad)//cols)*size
  for a in shapes.values():a*=1-h
  for j,(k,fi,ls) in enumerate(bad):
   ang=np.arange(len(ls))*(2*np.pi/len(ls))
   shapes[k][ls]=[size*(.5+j%cols),1-h+size*(.5+j//cols)]+size*.35*np.c_[np.cos(ang),np.sin(ang)]
 from island16 import remove_overlap
 moved=remove_overlap(objs,shapes,key)
 for ob in objs:
  k=key(ob);me=ob.data
  layer=me.uv_layers.new(name=CHANNEL,do_init=False)
  layer.data.foreach_set('uv',shapes[k].ravel())
  orig,render=start[k]
  if render is not None:me.uv_layers[render].active_render=True;me.uv_layers.active_index=orig
  me.update()
 bpy.context.view_layer.update()
 return dict(repacked=moved,count=len(objs),backup=moves,isolated=len(bad),sample=[[k,i] for k,i,ls in bad[:40]])
def verify(s,dump=True):
 objs=objects(s);dg=bpy.context.evaluated_depsgraph_get()
 data=[];stats={}
 for ob in objs:
  k=key(ob);me=ob.evaluated_get(dg).data;me.calc_loop_triangles()
  tri=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',tri.ravel())
  row={}
  for name in [CHANNEL]+(['PMX_UV']if k=='0940'else []):
   uv=np.empty((len(me.loops),2),'f');me.uv_layers[name].data.foreach_get('uv',uv.ravel())
   t=uv[tri].astype('d')
   if name==CHANNEL:data.append(t)
   vals=det2(t)
   row[name]=[len(tri),int(sum(abs(vals)<1e-11)),int(sum(vals<-1e-11)),int(np.any((t<0)|(t>1),axis=(1,2)).sum())]
   if row[name][1] or row[name][3]:print('issue',k,name,row[name])
  stats[k]=row
 if dump:np.save(root/'Temp/uvtri.npy',np.concatenate(data))
 print('total',np.array([r[CHANNEL] for r in stats.values()]).sum(0),stats['0940'],flush=True)
 return stats
if __name__=='__main__':
 p=next((root.parent/'V53.15/Blender').glob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=next(s for s in bpy.data.scenes if s.get('trial')=='C1')
 print(apply(s,{key(o):o for o in objects(s)},'probe' in sys.argv),flush=True)
 verify(s)
