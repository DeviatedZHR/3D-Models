"""Check the two derived static assets against V50's own witnessed mesh, key, UV and image hashes."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
V=D.parent.parent/'V50'
sys.path.insert(0,str(V/'Tools'))
from inspect_edit import inspect,compare,common
for role in ('game','master'):
 base=common.read(V/'Rig/Blender'/(role+'-edit-baseline.json'))
 assert base['sha256']==common.digest(V/'Model/Blender'/(role+'.blend'))
 new=inspect(D/(role+'.blend'),role)
 a=compare(base,new)
 b=common.read(D/(role+'-build.json'))
 a['inspected_objects']=len(new['objects'])
 a['packed_images']=len(new['packed'])
 a['unexpected_changes']={name:fields for name,fields in a['changed_objects'].items()if name not in b['edits'] or not set(fields).issubset({'position','weights','shapes'})}
 a['protected_ok']=not(a['unexpected_changes'] or a['skeleton_changed'] or a['missing_action_owners'] or a['changed_packed_images'] or a['external_images'])
 common.write(D/(role+'-locked.json'),a)
 print(role,a['protected_ok'],a['inspected_objects'],a['packed_images'],a['unexpected_changes'],flush=True)

