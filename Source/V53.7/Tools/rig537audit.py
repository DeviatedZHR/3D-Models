from pathlib import Path
import bpy,sys,numpy as np,json,time
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]; P=R.parent;U=R/'Temp';A=R/'Audit'
C=bpy.context;B=bpy.data
def load():
 bpy.ops.wm.open_mainfile(filepath=str(next((P/'V53.6/Blender').glob('*.blend'))),load_ui=False)
 sc=next(s for s in B.scenes if s.get('trial')=='U1')
 C.window.scene=sc;sc.frame_set(0);C.view_layer.update()
 a=next(o for o in sc.objects if o.type=='ARMATURE')
 return sc,a
sys.path.insert(0,str(Path(__file__).parent));sys.path.insert(1,str(P/'V53.6/Tools'))
import rig537 as r
from base536 import ids,geom,activate
from hit535 import tree,hits,selfcheck
mode='K1'if 'K1'in sys.argv else 'K2'
sc,a=load();oo=ids(sc);snap=r.sample(sc,a)
src=r.apply(sc,oo,mode)
joints=list(r.mapping())
J=[snap[0].index(n)for n in joints];pm=[r.mapping()[n]for n in joints]
# Actual source-pose edit proof on frame 0; restore before motion audit.
activate(sc,0)
v0=geom(oo['0972'],C.evaluated_depsgraph_get())[0]
p=src.pose.bones['左ひじ'];q0=p.rotation_quaternion.copy();q1=q0.copy()
from mathutils import Quaternion
p.rotation_quaternion=q1@Quaternion((1,0,0),.10);C.view_layer.update()
v1=geom(oo['0972'],C.evaluated_depsgraph_get())[0]
p.rotation_quaternion=q0;C.view_layer.update()
dx=np.linalg.norm(v1-v0,axis=1);dr=np.linalg.norm(geom(oo['0972'],C.evaluated_depsgraph_get())[0]-v0,axis=1)
print('test',mode,'delta',dx.max(),'restore',dr.max(),flush=True)
assert dx.max()>5 and dr.max()<.001
results=[];t0=time.time();na='0972 0973 Dress 0937 0938 0939 0940 0943 0959 0960 0961 0963'.split()
for f in range(172):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 m=np.array([b.matrix for b in a.pose.bones],'d')
 d=np.linalg.norm(m[:,:3,3]-snap[1][f,:,:3,3],axis=1)*1000.
 j={'frame':f,'body_bone_error_mm':float(max(d[J])),'all_bone_error_mm':float(d.max())}
 for x in ['左','右']:
  for n,t in [('手首','Wrist'),('ひじ','Forearm_1'),('足首','Foot'),('ひざ','Knee_1')]:
   tx='DEF-'+t+'.'+('L'if x=='左'else 'R')
   j['raw_'+tx]=float((src.pose.bones[x+n].head-a.pose.bones[tx].head).length*1000)
 gg={}
 for key in na:
  v,t=geom(oo[key],dg);g=gg[key]=tree(v,t)
  if key in ['Dress','0937','0938','0939','0940','0973']:
   z=selfcheck(g,t)
   if len(z):
    l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(v[l[:,:,None]]-v[h[:,None,:]],axis=3).min((1,2))>.0005]
   j[key]=len(z)
 for n,h in [('0972',a0)for a0 in na[1:]]+[('Dress','0940'),('Dress','0973')]:
  j[n+'_'+h]=len(hits(gg[n],gg[h]))
 results.append(j)
 if f%30==0:print(f,round(time.time()-t0,2),max(d[J]),flush=True)
report={k:[sum(row[k]>0 for row in results),sum(row[k]for row in results),max(row[k]for row in results),int(np.argmax([row[k]for row in results]))]for k in results[0] if k!='frame'}
summary={'mode':mode,'motion_source':'V53.6 U1 F000-171 re-expressed in PMX joint coordinates, FK targets for feet; not a game motion clip.','rig':src['sha256'],'pmx':777,'basis':len(joints),'fcurves':a.get('dedicated_fcurves537',0),'perturbation':'local elbow X 0.1 rad at 0, restored before audit','max_mm_edit':float(dx.max()),'restore_mm':float(dr.max()),'stats':report,'frames':results}
(A/('rig537'+mode+'.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
print(mode,{n:r for n,r in report.items()if r[1] and not n.startswith('raw_')},flush=True)
