import bpy,sys,numpy as np,hashlib,json,re,collections
from pathlib import Path
from mathutils import Vector
v=Path(__file__).resolve().parent
def audit(s,tag):
 bpy.context.view_layer.update()
 R=s.objects['RIG_FEMEND']
 dg=bpy.context.evaluated_depsgraph_get()
 rows={};bones={}
 def constraints(o):return [(m.type,m.name,getattr(getattr(m,'target',None),'name',''),getattr(m,'subtarget',None),m.influence,m.mute)for m in o.constraints]
 for o in sorted(s.objects,key=lambda q:q.name):
  if o.type=='ARMATURE':
   bones[o.name]={q.name:dict(deform=q.bone.use_deform,parent=getattr(q.parent,'name',None),h=list(o.matrix_world@q.head),t=list(o.matrix_world@q.tail),constraints=constraints(q),rest=np.array(q.bone.matrix_local).tolist(),basis=np.array(q.matrix_basis).tolist(),pose=np.array(q.matrix).tolist())for q in o.pose.bones}
  if o.type not in ('MESH','CURVE','ARMATURE','EMPTY','SURFACE'):continue
  par=o.parent;w={};un=0;mx=0;cnt=0
  if o.type=='MESH':
   weights=collections.Counter()
   for z in o.data.vertices:
    count=0
    for g in z.groups:
     if g.weight<.000001:continue
     count+=1;weights[o.vertex_groups[g.group].name]+=g.weight
    if not count:un+=1
    mx=max(count,mx)
   w={n:round(q,5)for n,q in weights.most_common()};cnt=len(o.data.vertices)
  box=np.array([o.matrix_world@Vector(p)for p in o.bound_box])*1000
  mods=[(q.type,q.name,getattr(getattr(q,'object',None),'name',None),q.show_viewport,q.show_render)for q in getattr(o,'modifiers',[])]
  rows[o.name]=dict(type=o.type,parent=getattr(par,'name',''),bone=o.parent_bone,mods=mods,cons=constraints(o),verts=cnt,zero=un,mx=mx,weights=w,h=o.hide_render,hide=o.hide_viewport,render=not o.hide_render and o.name in s.view_layers[0].objects and o.type in ('MESH','CURVE','SURFACE')and not o.name.startswith('WGT'),box=np.round([box.min(0),box.max(0)],2).tolist(),keys=[k.name for k in o.data.shape_keys.key_blocks]if getattr(o.data,'shape_keys',None) else [],mat=[sl.name for sl in o.material_slots])
 (v/(tag+'_objs.json')).write_text(json.dumps(rows,ensure_ascii=False),'utf8');(v/(tag+'_bones.json')).write_text(json.dumps(bones,ensure_ascii=False),'utf8')
 print(len(rows),[ (n,len(a)) for n,a in bones.items()][:8],s.frame_current,s.frame_start,s.frame_end)
 print('TEXTS',[(t.name,len(t.lines))for t in bpy.data.texts if '31' in t.name])
 if tag=='v35':
  src={}
  for o in s.objects:
   if not rows.get(o.name,{}).get('render'):continue
   if o.type=='MESH':
    ev=o.evaluated_get(dg);Y=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',Y.ravel());W=np.array(ev.matrix_world);src[o.name]=(Y@W[:3,:3].T+W[:3,3])*1000.
  np.savez(v/'start.npz',**src)
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(v.parent/'v35/master.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda a:a.name);bpy.context.window.scene=s
 audit(s,'v35')