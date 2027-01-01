"""Drop only confirmed dangling legacy drivers owned solely by B1. No re-binding or new default values."""
import bpy,math
def _owned():
 # Every ID reachable from a scene, including disabled modifiers. Never follow another scene via a driver.
 B=bpy.data
 children={}
 for dep,parents in B.user_map().items():
  if isinstance(dep,bpy.types.Scene):continue
  for parent in parents:children.setdefault(parent,set()).add(dep)
 def roots(sc):
  ids={sc,*sc.objects};stack=list(ids)
  while stack:
   a=stack.pop()
   extra=set(children.get(a,()))
   if getattr(a,'node_tree',None):extra.add(a.node_tree)
   for m in getattr(a,'modifiers',()):
    if m.type=='NODES' and m.node_group:extra.add(m.node_group)
   for n in getattr(a,'nodes',()):
    if n.type=='GROUP' and n.node_tree:extra.add(n.node_tree)
   stack.extend(extra-ids);ids.update(extra)
  return ids
 return {s:roots(s) for s in B.scenes}
def _current(a,path,index):
 v=a.path_resolve(path)
 return float(v) if isinstance(v,(float,bool,int))else float(v[index])
def apply(s,o):
 assert s.get('trial')=='B1' and o['0937'] in set(s.objects)
 C=bpy.context;C.window.scene=s;s.frame_set(s.frame_current,subframe=s.frame_subframe);C.view_layer.update()
 own=_owned()
 assert any(x.get('trial')=='A1' for x in own)
 shared=set().union(*(v for x,v in own.items() if x!=s));targets=own[s]-shared
 ids={a.node_tree:a.name for a in bpy.data.materials if a.node_tree}
 kept=[];drop=[]
 known={'HeadLightX','HeadLightY','HeadLightZ','KeyX34','KeyY34','KeyZ34','StudioBacklight','VioletSky','blink','gazeX','gazeY','开襟与腰饰','长袖与袖口'}
 allowed={'["'+name+'"]' for name in known}|{'matrix_world[2]['+str(i)+']'for i in range(3)}
 for a in targets:
  if not isinstance(a,bpy.types.NodeTree)or a.library:continue
  owner=ids.get(a,a.name)
  if not owner.startswith(('12 · ','13 · ','34 · ','37 · ','44 · 服装','V533 · 肩袖共同收弧')):continue
  for f in getattr(getattr(a,'animation_data',None),'drivers',()):
   if f.driver.is_valid or f.mute or not f.is_valid:continue
   args=[x for var in f.driver.variables for x in var.targets]
   if not args or any(x.id is not None for x in args):continue
   if not all(x.data_path in allowed or (not x.data_path and x.bone_target in ('DEF-Wrist.L','DEF-Wrist.R')) for x in args):continue
   path=f.data_path;ind=f.array_index
   if not path.startswith('nodes[') or not path.endswith('.default_value'):continue
   value=_current(a,path,ind)
   if not math.isfinite(value):raise RuntimeError('Non-finite socket default')
   drop.append((a,f,owner,path,ind,value))
 report=[]
 for a,f,owner,path,index,value in drop:
  report.append({'owner':owner,'path':path,'index':index,'default':value,'expression':f.driver.expression,'targets':[x.data_path for v in f.driver.variables for x in v.targets]})
  a.animation_data.drivers.remove(f)
  assert _current(a,path,index)==value
  a.update_tag()
 C.view_layer.update()
 for a,f,owner,path,index,value in drop:assert _current(a,path,index)==value
 return sorted(report,key=lambda v:(v['owner'],v['path'],v['index']))

