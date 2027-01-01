import bpy, numpy as np,json,sys,hashlib,math
from pathlib import Path
p=Path(__file__).resolve().parent;r=p.parents[2]
files=[r/'References/Perlica.blend',r/'References/Endministrator-F.blend',next(r.glob('*-V40-游戏运行版.blend'))]
D={}
for t,f in zip(['P','F','K'],files):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(1)
 rec=D[t]={'sha':hashlib.sha256(f.read_bytes()).hexdigest(),'objs':{},'groups':{},'mats':{}}
 for o in s.objects:
  if o.type!='MESH' or o.hide_render:continue
  if t=='K' and o.name not in ['Game_0010','Game_0012','Game_0538','Game_0539','Game_0940']:continue
  if t!='K' and not any(n in o.name.lower()for n in ('hair','face','upper','body','iris','eye')):continue
  u=o.data
  if not len(u.polygons):continue
  u.calc_loop_triangles()
  points=np.array([v.co[:]for v in u.vertices])
  ns=np.array([q.vector[:]for q in u.corner_normals])
  dot=[float(np.dot(q.normal,ns[j]))for q in u.polygons for j in q.loop_indices]
  res=rec['objs'][o.name]=dict(cust=bool(u.has_custom_normals),verts=len(points),direction=np.percentile(np.arccos(np.clip(dot,-1,1))*180/math.pi,[10,50,95]).round(3).tolist(),uv=[x.name for x in u.uv_layers],mat=[a.name for a in o.material_slots],mods=[k.type for k in o.modifiers if k.show_render])
  if t=='K' and u.uv_layers:
   for mi,m in enumerate(u.materials):
    tri=[a for a in u.loop_triangles if a.material_index==mi]
    if len(tri)<2:continue
    ids=np.array([a.vertices[:]for a in tri]);v=points[ids];uv=np.array([[u.uv_layers.active.data[j].uv[:]for j in a.loops]for a in tri])
    d=v[:,1:]-v[:,:1];j=uv[:,1:]-uv[:,:1]
    ok=np.abs(np.linalg.det(j))>1.e-9
    if not np.any(ok):continue
    ax=np.linalg.inv(j[ok])@d[ok];unit=ax/np.maximum(1.e-8,np.linalg.norm(ax,axis=2,keepdims=True))
    bands=[]
    for i in range(2):
     for low in np.arange(0,1,.2):
      ids=(uv.mean(1)[:,i]>=low)&(uv.mean(1)[:,i]<low+.2)
      bands.append([i,round(float(low),3),round(float(np.mean(v[ids,0,2])),4) if ids.any()else None])
    res[m.name]=dict(xyzMin=np.min(v,(0,1)).round(3).tolist(),xyzMax=np.max(v,(0,1)).round(3).tolist(),uvMin=np.min(uv,(0,1)).round(3).tolist(),uvMax=np.max(uv,(0,1)).round(3).tolist(),coverage=float(ok.mean()),vertDir=np.median(abs(unit[:,:,2]),axis=0).round(4).tolist(),bands=bands,normal=np.mean([np.dot(k.normal,k.center)for k in u.polygons if k.material_index==mi]))
  if t=='K' and o.name=='Game_0012':
   arr=np.array([[q.normal[1],q.center[1]]for q in u.polygons]);print('jaw',np.percentile(arr,[10,25,50,75,90],0),flush=True)
  for sm in o.material_slots:
   m=sm.material
   if not m or not m.node_tree:continue
   frontier=[a for a in m.node_tree.nodes if a.type=='OUTPUT_MATERIAL' and a.is_active_output]
   seen=set();groups=[];terms=[]
   while frontier:
    a=frontier.pop()
    if a in seen: continue
    seen.add(a)
    if a.type=='GROUP'and a.node_tree: groups.append(a.node_tree.name)
    if a.type=='TEX_IMAGE' and a.image:terms.append((a.image.name,a.image.colorspace_settings.name))
    for ip in a.inputs:
     frontier.extend(l.from_node for l in ip.links)
   if groups:rec['mats'][m.name]=dict(groups=groups,tex=terms)
 for g in bpy.data.node_groups:
  if 'PBRToon' not in g.name:continue
  rec['groups'][g.name]=dict(n=len(g.nodes),children=[a.node_tree.name for a in g.nodes if a.type=='GROUP'and a.node_tree],maps=[a.image.name for a in g.nodes if a.type=='TEX_IMAGE'and a.image])
 print(t,len(rec['objs']),len(rec['groups']),flush=True)
(p/'LookProbe.json').write_text(json.dumps(D,indent=1,ensure_ascii=False,default=float),'utf8')


