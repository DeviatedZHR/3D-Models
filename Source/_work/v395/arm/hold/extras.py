from pathlib import Path
import sys,runpy,bpy,hashlib,datetime
p=Path(__file__).resolve().parent
root=p.parent.parent
for name,F,L in [('turnleft',701,782),('sit32',911,964),('rise32',911,961),('wavefull',701,858)]:
 print('BEGIN',name,datetime.datetime.now(),flush=True)
 sys.argv=['Blender','--','arm/hold/'+name,'arm/hold/sample_'+name,','.join(map(str,range(F,L+1)))]
 ns={'__file__':str(root/'samplecloth.py'),'__name__':'hold_test'}
 a=(root/'samplecloth.py').read_text('utf8')
 a=a.replace('names=[',f"""el=mod('elbow')
fn=el['apply'];fn.__globals__['v']=Path({repr(str(p))})
fn(s,{F},{L},True)
(v/'arm/hold/pole.npy').replace(v/'arm/hold/pole_{name}.npy')
at(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'arm/hold/pole_{name}.blend'),compress=True,relative_remap=False)
names=[""",1)
 exec(a,ns)
 print('SAMPLED',name,datetime.datetime.now(),flush=True)
