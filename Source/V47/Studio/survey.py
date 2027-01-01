import bpy,json,hashlib,collections
from pathlib import Path
p=Path(__file__).resolve().parents[1]; proj=p.parent
for f in [proj/'References'/(n+'.blend') for n in ('Perlica','Endministrator-F')]+list((proj/'V44').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=min(bpy.data.scenes,key=lambda x:x.name);s.frame_set(1)
 doc={'digest':hashlib.sha256(f.read_bytes()).hexdigest(),'scene':s.name,'arm':{},'geo':{}}
 def fc(a):
  d=a.animation_data
  if not d or not d.action:return []
  return [(x.data_path,x.array_index,x.evaluate(1397)) for l in d.action.layers for t in l.strips for u in t.channelbags for x in u.fcurves]
 for a in s.objects:
  if a.type=='ARMATURE' and len(a.data.bones)>5:
   doc['arm'][a.name]={'count':len(a.data.bones),'def':sum(b.use_deform for b in a.data.bones),'hierarchy':{b.name:b.parent.name if b.parent else '' for b in a.data.bones},'fcurves':fc(a)}
  if a.type!='MESH' or not a.vertex_groups or a.name.startswith('WGT'):continue
  rigs=[m.object for m in a.modifiers if m.type=='ARMATURE' and m.object]
  if not rigs:continue
  names=[g.name for g in a.vertex_groups];use={b.name for r in rigs for b in r.data.bones if b.use_deform}
  w=collections.Counter();h=collections.Counter();joint=collections.Counter()
  for v in a.data.vertices:
   ww=[(names[j.group],j.weight) for j in v.groups if j.weight>1e-5 and names[j.group] in use]
   h[len(ww)]+=1
   for n,u in ww:w[n]+=u
   if any('UpperArm' in q[0] for q in ww) and any('Shoulder' in q[0] or 'Chest' in q[0] or 'Clavicle' in q[0] for q in ww):joint['shoulder']+=1
  doc['geo'][a.name]={'n':len(a.data.vertices),'used':dict(w),'count':dict(h),'mixed':dict(joint),'rig':[x.name for x in rigs],'mod':[m.name for m in a.modifiers]}
 dest=p/'Notes'/(f.stem+'.json');dest.write_text(json.dumps(doc,ensure_ascii=False),'utf8')
 print(f.name,s.name,list(doc['arm']),len(doc['geo']),flush=True)
