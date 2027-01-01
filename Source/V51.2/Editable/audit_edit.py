"""Inspect first-frame, unchanged V50.1 data versus editable V51.2, never save."""
import sys,bpy,numpy as np,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
E=Path(__file__).resolve().parent;R=E.parents[1]
sys.path[:0]=[str(E),str(R/'V50/Tools')]
from inspect_edit import inspect,compare
from derive import paths,targets,read,write,sha,fingerprint,toggle,evaluated,err
def dependencies():
 return dict(actions=sorted(o.name for o in bpy.data.actions),object_names=sorted(o.name for o in bpy.data.objects),material_names=sorted(o.name for o in bpy.data.materials),nodegroups=sorted(o.name for o in bpy.data.node_groups))
roles=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for role in roles or ['game','master']:
 assert role in ('game','master')
 verified=read(E/(role+'-verify.json'))
 assert verified['targets']==fingerprint
 a=inspect(R/'V50.1/Blender'/(role+'.blend'),role);oldeps=dependencies()
 b=inspect(E/(role+'.blend'),role);newdeps=dependencies()
 diff=compare(a,b)
 assert a['sha256']==verified['source_sha256'] and b['sha256']==verified['output_sha256']
 expected={o['name']for o in verified['objects'].values()}
 diff['unexpected_changes']={n:v for n,v in diff['changed_objects'].items() if n not in expected or v!=['shapes']}
 diff['missing_changes']=sorted(expected-set(diff['changed_objects']))
 diff['other_differences']={k:[sorted(set(oldeps[k])-set(newdeps[k])),sorted(set(newdeps[k])-set(oldeps[k]))]for k in oldeps if oldeps[k]!=newdeps[k]}
 diff['checked_objects']=len(b['objects']);diff['images']=len(b['packed'])
 diff['protected_ok']=not any(diff[k] for k in ['unexpected_changes','missing_changes','other_differences','skeleton_changed','missing_action_owners','changed_packed_images','external_images'])
 if role=='game':
  s=bpy.context.scene;objs={n:s.objects[n]for n in targets[0]}
  assert s['V512_Model']==1
  diffs={}
  for i in [1,2,3,4,0,1,0]:
   toggle(s,i);mapping=evaluated(objs)
   errs={n:err(v-targets[i][n])for n,v in mapping.items()}
   diffs[str(i)]={'count':len(objs),'max_mm':max(errs.values()),'name':max(errs,key=errs.get)}
   assert max(errs.values())<.001
  diff['all_128_objects']=diffs
 write(E/(role+'-inspect.json'),diff)
 print(role,diff['protected_ok'],diff['checked_objects'],len(diff['changed_objects']),diff['images'],diff['unexpected_changes'],diff['missing_changes'],diff['other_differences'],diff.get('all_128_objects',{}),flush=True)

 assert diff['protected_ok']
