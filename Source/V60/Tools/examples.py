from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
infos={}
for k in s.objects:
 if k.type!='MESH' or k.hide_render:continue
 for m in k.data.materials:
  if m and m.node_tree and ('54.1' in m.name or any(n.label in ('衣褶明暗','分区着色') for n in m.node_tree.nodes)):
   infos[m.name]=[k.name, [n.label for n in m.node_tree.nodes if n.type=='EMISSION']]
print(infos,flush=True)
ex={}
for name in ('Endministrator-F','Perlica','Si-LOD0'):
 with bpy.data.libraries.load(str(root/('References/'+name+'.blend')),link=False) as (a,b):
  ex[name]={q:list(getattr(a,q))[:100] for q in ('materials','node_groups')}
(base/'Audit'/'local.json').write_text(json.dumps(ex,ensure_ascii=False,indent=2),'utf8')
