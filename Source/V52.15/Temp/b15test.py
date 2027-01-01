import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../V52.15/Tools').resolve()))
import body15
C=bpy.context;sc=next(s for s in bpy.data.scenes if s['trial']=='A2');C.window.scene=sc
ob={o.name.split(' / ')[-1]:o for o in sc.objects if o.type=='MESH'}
o=ob['0972'];a=next(t for t in sc.objects if t.type=='ARMATURE')
def get(pid):
 m=ob[pid].evaluated_get(C.evaluated_depsgraph_get()).data
 p=body15._read(m.vertices);m.calc_loop_triangles()
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 c=p[f].mean(1);good=(abs(c[:,0])>86)&(c[:,2]>1090)&(c[:,2]<1360)
 return p,f[good],c[good],BVHTree.FromPolygons(p,f[good],all_triangles=True)
def widths(p):
 e=np.empty((len(o.data.edges),2),'i');o.data.edges.foreach_get('vertices',e.ravel());ans=[]
 for s in 'LR':
  an,el=[np.array(a.pose.bones['DEF-'+b+'.'+s].head)*1000. for b in ('UpperArm_1','Forearm_1')]
  d=el-an;d/=np.linalg.norm(d);x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x);y=np.cross(x,d);q=(p-an)@np.stack([x,y,d],axis=1)
  for h in list(range(55,181,5)):
   ab=e[(q[e[:,0],2]<h)!=(q[e[:,1],2]<h)];u,v=q[ab].transpose(1,0,2);t=(h-u[:,2])/(v[:,2]-u[:,2]);xy=(u+(v-u)*t[:,None])[:,:2];xy=xy[np.linalg.norm(xy,axis=1)<49.];xy=xy[xy[:,0]*(1 if s=="L"else -1)>-29.]
   if s=='L':print(h,np.round([xy[:,0].min(),xy[:,0].max(),np.ptp(xy[:,0]),np.ptp(xy[:,1])],2))
 return ans
def test(ff,extra=False):
 bad={}
 for fr in ff:
  sc.frame_set(fr);C.view_layer.update()
  data={pid:get(pid)for pid in ['0972','0938','0939','0940','Dress']}
  if fr in [1,171,85]:print('WIDTH',fr,widths(data['0972'][0]),flush=True)
  combos=[('0972',pid)for pid in ['0938','0939','0940','Dress']]
  if extra: combos.extend([(pid,'0940') for pid in ['0938','0939']])
  for p1,p2 in combos:
   a,b=data[p1],data[p2];pairs=a[3].overlap(b[3])
   if pairs:
    q=a[2][np.array(pairs)[:,0]]
    bad[fr,p1,p2]=len(pairs)
    print(fr,p1,p2,len(pairs),q.mean(0).round(1),q.min(0).round(1),q.max(0).round(1),flush=True)
 return bad
def gapcheck():
 rest=body15._read(o.data.vertices)
 for fr in [171,1,85]:
  sc.frame_set(fr);C.view_layer.update();p,f,c,bvh=get('0972');print('Frame',fr)
  for s,pid in [('L','0938'),('R','0939')]:
   if fr==85 and s=='R':continue
   root,R=body15._frame(a,s);x,y,h=((rest-root)@R).T
   active=(h>72.)&(h<153.)&(np.hypot(x,y)<46.)
   q=np.vstack([p[active],c[active[f].all(1)]])
   for name in [pid,'0940','Dress']:
    bvh=get(name)[3]
    ds=np.array([bvh.find_nearest(pos)[3] for pos in q])
    print(name,np.round(np.percentile(ds,[0,1,5]),2),np.round(q[np.argmin(ds)],2))
if __name__=='__main__':
 opt=sys.argv[sys.argv.index('--')+1:]
 if opt and opt[0]!='base':print(body15.apply(sc,ob,'B2',*map(float,opt)))
 gapcheck()
 test([171],extra=True)
