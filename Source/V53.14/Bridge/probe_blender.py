"""Inspect material networks only, disabled autoload and no open_mainfile execution."""
import bpy,sys,hashlib,json
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
which=sys.argv[sys.argv.index('--')+1]
blend=(ROOT/'References/Endministrator-F.blend' if which=='D' else next((ROOT/('V53.13' if which=='A1' else 'V53.14')/'Blender').glob('*.blend')))
print('Inspecting',blend.name,bpy.app.version_string,flush=True)
def fingerprint():return hashlib.sha256(blend.read_bytes()).hexdigest()
source_hash=fingerprint()
def nodes(t):
 return {key:list(getattr(t,key))for key in ['materials','meshes','texts','node_groups','objects','images'] if hasattr(t,key)}
with bpy.data.libraries.load(str(blend),link=False) as (a,b):
 names=nodes(a)
 if which=='D':b.materials=a.materials
 else:b.scenes=[n for n in a.scenes if n.startswith('01 ')]
if which=='D':ms=b.materials
else:
 scene=b.scenes[0];assert scene.get('trial')==which
 ms=sorted(set(m for ob in scene.objects if ob.type=='MESH' and not ob.hide_render for m in ob.data.materials if m),key=lambda m:m.name)
def val(p):
 if isinstance(p,(int,float,bool,str)):return p if not isinstance(p,float) else round(p,5)
 if p and hasattr(p,'__len__'):
  try:return [round(float(x),5) for x in p]
  except:pass
 return None
def network(t):
 details={'images':[],'groups':[],'uv_layers':[],'attributes':[],'types':{},'top_level':[]}
 if t is None:return details
 stack=set();track=set()
 def scan(t,ns,depth):
  if t is None:return
  while ns:
   node=ns.pop()
   key=node.as_pointer()
   if key in track:continue
   track.add(key);kind=node.type
   details['types'][kind]=details['types'].get(kind,0)+1
   for socket in node.inputs:
    for edge in socket.links:
     if not edge.is_muted:ns.append(edge.from_node)
   if kind=='GROUP' and node.node_tree:
    g=node.node_tree;details['groups'].append(g.name)
    outs=[k for k in g.nodes if k.type=='GROUP_OUTPUT' and k.is_active_output]
    scan(g,outs,depth+1)
    if depth==0:
     ins={}
     for p in node.inputs:
      if p.is_linked:ins[p.name]=[x.from_node.name+' / '+x.from_socket.name for x in p.links]
      elif hasattr(p,'default_value'):ins[p.name]=val(p.default_value)
     details['top_level'].append(dict(group=g.name,inputs=ins))
   if kind=='TEX_IMAGE' and node.image:
    im=node.image;details['images'].append(dict(name=im.name,packed=bool(im.packed_file),packed_sha256=hashlib.sha256(im.packed_file.data).hexdigest() if im.packed_file and ('endminf_cloth' in im.name or 'endminf_body' in im.name or 'endminf_face' in im.name) else None,colorspace=im.colorspace_settings.name,interpolation=node.interpolation,output=[s.name for s in node.outputs if s.is_linked],dest=[(e.to_node.label or e.to_node.name)+' / '+e.to_socket.name for s in node.outputs for e in s.links],source=Path(im.filepath.replace(chr(92),'/')).name))
   if kind=='UVMAP':details['uv_layers'].append(node.uv_map)
   if kind=='ATTRIBUTE':details['attributes'].append(node.attribute_name)
 scan(t,[n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output],0)
 return details
mats={m.name:network(m.node_tree) for m in ms if m}
subset={n:d for n,d in mats.items()if d['images']}
ims=sorted(set(x['name']for v in subset.values()for x in v['images']))
q={'source':blend.name,'source_hash':source_hash,'blender':bpy.app.version_string,'scope':'all material library entries'if which=='D'else 'standalone non-hidden MESH material slots in '+which,'counts':{k:len(v)for k,v in names.items()},'script_markers':[n for n in names['texts']if 'CMB' in n or '女管理员' in n],'cmb_name_markers':[s for a in names.values()for s in a if 'CMB_' in s.upper()or 'CHARACTER_MATERIAL_BRIDGE'in s.upper()],'materials_count':len(mats),'with_images_count':len(subset),'distinct_images':ims,'materials':mats}
if which!='D':
 q['scene_name']=scene.name;q['parts']={}
 for o in scene.objects:
  if o.type!='MESH' or o.hide_render:continue
  piece=o.get('id524',o.get('id523',''))
  q['parts'][o.name]={'key':piece,'uv':[u.name for u in o.data.uv_layers],'slots':[m.name for m in o.data.materials if m]}
assert source_hash==fingerprint()
print(which,len(mats),len(subset),len(ims),q['script_markers'])
for n,d in subset.items():
 print(n,len(d['images']),[x['name']for x in d['images']][:8],d['groups'][:2])
(R/(which+'_network.json')).write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')

