"""Read-only V53.8 PMX transfer challenge. Synthetic independent inputs, NOT game clips.
From the V53.8 project root (Blender 5.3.1):
blender -b --factory-startup --disable-autoexec -P Tools/native538.py -- --path Blender/...blend --trials W0 W1
No source mesh or animation data are written. Includes fixed shoulder, arm, elbow, hip and knee sweeps on each side.
"""
import sys,pathlib,os,json,math
import bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion
R=pathlib.Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'V53.7/Tools'))
from case537 import activate,ids,parts,checks,std
def setup(sc,f):
 activate(sc,f);oo=ids(sc);arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE' and len(m.object.data.bones)==156);src=next(a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700)
 return oo,arm,src

import argparse,hashlib,zipfile,collections
def sources():
 out={'pmx':{},'blend':{},'native_motion_used':False,'provenance':'Synthetic rotations of PMX source bones over held project poses. Do not label this as native game animation.'}
 for z in sorted((pathlib.Path.home()/'Downloads').glob('*终末地*茶叶味香皂*.zip')):
  if not ('小刻'in z.name or '女管理员'in z.name):continue
  with zipfile.ZipFile(z)as archive:
   suffixes=collections.Counter(pathlib.Path(j).suffix.lower()for j in archive.namelist() if not j.endswith('/'))
   sha=[hashlib.sha256(archive.read(j)).hexdigest()for j in archive.namelist() if j.lower().endswith('.pmx')]
   out['pmx'][z.name]={'counts':dict(suffixes),'pmx_sha':sha}
 for z in sorted((P/'References').glob('*.blend')):
  with bpy.data.libraries.load(str(z))as (a,b):out['blend'][z.name]=list(a.actions)
 return out
def maxima(a,b):
 assert a.shape==b.shape,(a.shape,b.shape)
 return round(float(np.linalg.norm(a-b,axis=1).max()),6)
def angle_err(a,b):
 d=(a.T@b);return round(math.degrees(math.atan2(np.linalg.norm(d-d.T)/math.sqrt(2),np.trace(d)-1)),7)
def mat(b):
 return np.asarray(b.matrix.to_quaternion().to_matrix(),float)
def run(sc):
 oo,arm,src=setup(sc,171);v=bpy.context.view_layer
 labels=std+['0972','0959','0960','0961','0963','0958','0954','0000']
 def read():
  v.update();return parts(oo,bpy.context.evaluated_depsgraph_get(),labels)
 def coll(a):
  from case537 import selfcheck
  err,tri,log=checks(a,True);trace={}
  for n in std:
   if not err[n]:continue
   p,t=a[n];z=selfcheck(tri[n],t);l,h=t[z[:,0]],t[z[:,1]]
   z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
   trace[n]={'evaluated_triangles':t[z[:15]].tolist(),'centroids_mm':p[t[z[:15]]].mean(-2).round(2).tolist()}
  return {k:int(x) for k,x in err.items() if x},trace
 # Additional rotations about armature-space axes. The held project action supplies the reference posture only.
 # Left and right are tested separately without advancing the timeline or interpolating between new fixed poses.
 probes=[('clavicle',171,'肩','Shoulder','UpperArm_1',1,-5),('upper_arm',171,'腕','UpperArm_1','Forearm_1',1,-16),('elbow',37,'ひじ','Forearm_1','Wrist',0,-10),('hip',140,'足','Thigh_1','Knee_1',0,-6),('knee',160,'ひざ','Knee_1','Foot',0,10)]
 batches=[]
 for tag,f,sname,tname,ename,axis,amount in probes:
  for jp,s,sign in [('左','.L',1),('右','.R',-1)]:
   activate(sc,f);v.update()
   sb=src.pose.bones[jp+sname];tb=arm.pose.bones['DEF-'+tname+s];tip=arm.pose.bones['DEF-'+ename+s]
   assert sb.rotation_mode=='QUATERNION'
   q0=sb.rotation_quaternion.copy();source0=mat(sb);target0=mat(tb);P0=np.asarray(tb.head,dtype=float);E0=np.asarray(tip.head,dtype=float)
   org=read();initial=coll(org)[0];rows=[]
   inc=amount*(sign if axis==1 else 1)
   unit=Vector(source0.T[:,axis]);unit.normalize()
   for factor in (0.25,0.50,0.75,1.0,0.75,0.50,0.25,0.0):
    angle=factor*inc
    sb.rotation_quaternion=q0@Quaternion(unit,math.radians(angle)) if factor else q0
    a=read();actual=mat(tb)@target0.T;command=np.asarray(Matrix.Rotation(math.radians(angle),3,'XYZ'[axis]),float)
    head=np.asarray(tb.head,dtype=float);end=np.asarray(tip.head,dtype=float)
    pred=P0+command@(E0-P0)
    move={k:maxima(orig[0],a[k][0]) if len(orig[0])==len(a[k][0])else None for k,orig in org.items()}
    hits,trace=coll(a)
    rows.append(dict(input_deg=angle,source_error_deg=angle_err(mat(sb)@source0.T,command),target_error_deg=angle_err(actual,command),pivot_drift_mm=round(float(np.linalg.norm(head-P0)*1000),6),endpoint_mm=round(float(np.linalg.norm(end-E0)*1000),6),endpoint_error_mm=round(float(np.linalg.norm(end-pred)*1000),6),surface_mm=move,hits=hits,trace=trace))
   batch=dict(probe=tag,base_frame=f,axis='XYZ'[axis],source=sb.name,target=tb.name,tip=tip.name,initial=initial,steps=rows)
   batches.append(batch)
   print(sc['trial'],tag,s,'MAX',rows[3]['endpoint_mm'],rows[3]['endpoint_error_mm'],rows[3]['target_error_deg'],rows[3]['surface_mm']['0972'],'restore',max(v for v in rows[-1]['surface_mm'].values()if v is not None),'issues',[q['hits']for q in rows[:4]],flush=True)
 states=[r for b in batches for r in b['steps']];changed=[r for r in states if r['input_deg']]
 summary={k:max(r[k] for r in states)for k in ('source_error_deg','target_error_deg','pivot_drift_mm','endpoint_error_mm')}
 summary.update(peak_surface_restore_mm=max(v for b in batches for v in b['steps'][-1]['surface_mm'].values()if v is not None),steps=len(states),nonzero_steps=len(changed),hit_steps=sum(bool(r['hits'])for r in changed),distinct_inputs=4*len(batches),distinct_inputs_with_hits=sum(bool(r['hits'])for b in batches for r in b['steps'][:4]))
 assert min(b['steps'][3]['endpoint_mm'] for b in batches)>1
 print('summary',summary,flush=True)
 return dict(source=src.name,sha256=src.get('sha256'),target=arm.name,summary=summary,probes=batches)
def main():
 a=argparse.ArgumentParser();a.add_argument('--path',type=pathlib.Path);a.add_argument('--trials',nargs='+',default=['W0','W1']);a.add_argument('--report',default='native538')
 opt=a.parse_args(sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [])
 out=sources()
 path=opt.path.resolve()if opt.path else next((R/'Blender').glob('*.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 out['file']=path.name;out['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 out['trials']={}
 for t in opt.trials:
  sc=next(sc for sc in bpy.data.scenes if sc.get('trial')==t)
  sys.path.insert(0,str(R/'Tools'))
  import front538,cloth538,knee538,aux538
  oo,arm,src=setup(sc,0)
  for mod in [front538,knee538,cloth538,aux538]:mod.apply(sc,oo,src)
  out['trials'][t]=run(sc)
 target=R/('Audit' if opt.report=='native538'else 'Temp')/(opt.report+'.json')
 target.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()

