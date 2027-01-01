from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
V=D.parent
V50=V.parent/'V50'
sys.path.insert(0,str(V50/'Blender'))
from sew50 import *
from compose import install_actions
K=[937,938,939,940,943,946,947,974,975]
BN=[b['name'] for b in read(root/'Rig/rig156.json')]
cfg=read(root/'Rig/cloth50.json')
def mapper(k):
 return np.asarray(cfg['mapping'][str(k)],dtype=int) if str(k) in cfg['mapping'] else np.arange({974:43,975:1722}[k])
def additional(s,role,k):
 out=[part(s,role,k)]
 if role=='master' and k<974:
  out.append(bpy.data.objects[('50' if k==943 else '47')+' · 运行索引 · Game_%04d'%k])
 return out

for role in ['master','game']:
 s=load(models/(role+'.blend'))
 report={}
 for k in K:
  for o in additional(s,role,k):
   m=o.data
   wnames=[q.name for q in o.vertex_groups]
   active={wnames[g.group] for v in m.vertices for g in v.groups if g.weight>0}
   report[o.name]=dict(n=len(m.vertices),matrix_world=np.array(o.matrix_world).round(5).tolist(),nmat=len(m.materials),shape_count=len(m.shape_keys.key_blocks) if m.shape_keys else 0,mods=[[m.name,m.type,m.show_render,m.show_viewport,m.object.name if m.type=='ARMATURE' else '']for m in o.modifiers], active=sorted(active),extra=sorted(active-set(BN)),groupNames=wnames,first=[[wnames[g.group],g.weight]for g in m.vertices[0].groups])
 report['armatures']={o.name:[len(o.data.bones),sorted(set(BN)-set(o.data.bones.keys()))]for o in s.objects if o.type=='ARMATURE'}
 report['ctrl']={k:str(v)for k,v in s.objects[ctrl].items()}
 write(D/(role+'-probe.json'),report)
 print(role,report['armatures'].keys())

