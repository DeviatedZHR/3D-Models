"""Prepare a new non-overlapping motion sample from preselected, frozen HOLD source frames.
Use the original V39.5 validation path and no V39.6 data. Regenerating this intermediate is optional.
Inputs _work/v385/B.blend/rig.json/retarget.py + HOLD source, and _work/v395 scripts.
"""
import sys,runpy,json,bpy,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
q=p.parents[1]/'v385';v=p.parents[1]/'v395'
def use(n):return runpy.run_path(str(v/(n+'.py')))
def snapshot(name):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(name+'.blend')),compress=True,relative_remap=False)
def first():
 global r,ns,L
 bpy.ops.wm.open_mainfile(filepath=str(q/'B.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda sc:sc.name);bpy.context.window.scene=s;s.frame_set(1)
 r=s.objects['RIG_FEMEND']
 A=np.load(p/'speed396.npz');ns=list(A['names'])
 L=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 txt=(q/'compose.py').read_text('utf8')
 exec(txt[txt.index('def create('):txt.index('def save(')],globals())
 info=json.loads((p/'speed396.json').read_text('utf8'))
 pos=A['Bpos'].copy();quat=A['Bquat'].copy()
 for i,n in enumerate(ns):
  if n.startswith('IK-Foot.'):
   pos[:,i]=A['Cpos'][:,i];quat[:,i]=A['Cquat'][:,i]
 pos=np.vstack([np.array([r.pose.bones[n].location[:] for n in ns])[None],pos]);quat=np.vstack([np.array([r.pose.bones[n].rotation_quaternion[:] for n in ns])[None],quat])
 ac=create('39.5 D · validation · 396 independent',pos,quat,700,info)
 for l in ac.layers:
  for st in l.strips:
   for bg in st.channelbags:
    for c in bg.fcurves:
     c.keyframe_points[0].co.x=1
     c.update()
 activate(r,ac);r.update_tag()
 lo=701;hi=lo+len(A['Bpos'])-1;s.frame_start=lo;s.frame_end=hi;s.frame_set(lo)
 use('lap/garments')['adapt'](s,{'speed396':[lo,hi]})
 use('arm/adapt')['apply'](s,lo,hi)
 use('arm/compress')['apply'](s,lo,hi)
 use('hand/adapt')['apply'](s,lo,hi,recalc=True)
 fn=use('elbow')['apply'];fn.__globals__['v']=p
 fn(s,lo,hi,True)
 s.frame_set(1)
 snapshot('pole396')
 sys.argv=['blender','--',str(p/'pole396'),str(p/'sample396'),','.join(map(str,range(lo,hi+1)))]
 use('samplecloth')
def last():
 sys.argv=['blender','--',str(p/'pole396')]
 code=(v/'install.py').read_text('utf8').replace("mod('lap/patch')['apply'](s)","")
 env={'__file__':str(v/'install.py'),'__name__':'private'}
 exec(code,env)
 env['install'](str(p/'cage396'))
 env['s'].frame_set(701);snapshot('final_speed396')
if sys.argv[-1]=='sample':first()
elif sys.argv[-1]=='finish':last()
else:raise ValueError('sample or finish')

