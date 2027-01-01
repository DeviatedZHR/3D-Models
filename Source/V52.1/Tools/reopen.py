from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
b=read(D/'Audit/build.json');assert b['sha256']==sha(dst)
portable='--portable' in sys.argv
if portable:
 for f,h in read(D/'Mapping/handoff.json')['control_arrays'].items():assert sha(D/f)==h
else:assert b['source_sha256']==sha(src)
for p,s in b['inputs'].items():assert sha(D/p)==s
open_scene(dst)
q0=dict(np.load(D/'Mapping/fit-V52.npz' if portable else R/'V52/Fit/fit-V52.npz'));a=dict(np.load(D/'Tailor/outer.npz'));a.update(dict(np.load(D/'White/white.npz')))
ref=np.load(D/'Mapping/fit-E2.npz' if portable else R/'V51.2/Temp/fit-E2.npz')
assert np.array_equal(q0[gam(972)],ref[gam(972)])
report=dict(blender=bpy.app.version_string,sha=sha(dst),E2_vertices=len(ref[gam(972)]),packed=[i.name for i in B.images if i.packed_file],missing_images=[i.name for i in B.images if i.users and i.source=='FILE'and not i.packed_file],libraries=len(B.libraries),stats={})
assert not report['missing_images'] and not report['libraries']and len(B.scenes)==7
def width(p,f):
 v=p[f].reshape(-1,3);t=p[f[:,[1,2,0]]].reshape(-1,3);h=1.340573213824
 j=(v[:,2]>h)!=(t[:,2]>h);s=v[j];r=t[j]-s
 return s[:,0]+r[:,0]*(h-s[:,2])/r[:,2]
for key in ('white','side','coat','S1','S2','S3','V52'):
 sc=B.scenes[labels[key]]
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 dg=C.evaluated_depsgraph_get()
 alt=key if key in ('S1','S2','S3')else 'S2'
 orig=dict(np.load(D/'Shoulder'/(alt+'.npz')))
 p={};f={};diffs={};objs=[]
 for o in sc.objects:
  if o.type!='MESH'or o.hide_render:continue
  n=o.name
  if n.startswith('V521_'):
   idx=n[5:];expected=a[idx+'_p']
  elif 'Game_' in n:
   idx=int(n[-4:])
   expected=(q0[gam(idx)]if key=='V52' else a['coat'] if idx==940 else orig[gam(idx)])
  else:
   assert key=='V52';continue
  assert idx not in p
  obj=o.evaluated_get(dg);m=obj.data
  v=np.zeros((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel());wm=np.array(obj.matrix_world);v=v@wm[:3,:3].T+wm[:3,3]
  diffs[n]=float(np.linalg.norm(v-expected,axis=1).max()*1000)
  m.calc_loop_triangles()
  indices=np.zeros((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',indices.ravel())
  p[idx]=v;f[idx]=indices;objs.append(n)
 assert max(diffs.values())<.001 and 972 in p and len(sc.objects['Keystone'].data.bones)==156
 item={'meshes_checked':len(diffs),'max_eval_error_mm':max(diffs.values()),'meshes':objs,'uv_outline':'original except new panels'}
 if 938 in p:
  sw=width(p[938],f[938]).max()-width(p[939],f[939]).min()
  item['principal_sleeve_width_mm']=float(sw*1000)
 if key!='V52':
  assert not any(i in p for i in [944,945,946,947,951,975])and 'Dress'in p
  if key=='white':assert set(p)=={i for i in p if i=='Dress' or 9<=i<=558 or 959<=i<=966 or i in (972,973)}
  if key not in ('white','side','coat'):
   assert all(k in p for k in (937,938,939,940,943,974,952,953))
  trees={i:BVHTree.FromPolygons(x.tolist(),f[i].tolist(),all_triangles=True)for i,x in p.items()}
  pairs=set()
  for i in ['Dress','Cascade','Middle','Turn']:
   if i not in p:continue
   for k in p:
    pairs.add(tuple(sorted([i,k],key=str)))
  for i in (935,936,937,938,939,940,943,974):
   if i in p:pairs.add((i,972))
  if 940 in p:pairs.update([(940,j)for j in (952,953)if j in p])
  hits={}
  for i,k in pairs:
   h=trees[i].overlap(trees[k])
   if i==k:h=[(x,y)for x,y in h if x<y and not set(f[i][x]) & set(f[i][y])]
   if h:hits[str(i)+'/'+str(k)]=len(h)
  item['static_pairs']=len(pairs);item['hits']=hits
 print(key,{x:y for x,y in item.items()if x!='meshes'},flush=True)
 report['stats'][key]=item
if not portable:(D/'Audit/reopen.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
assert not any(r.get('hits')for r in report['stats'].values())


if portable:
 old=read(D/'Audit/reopen.json')
 assert old['sha']==report['sha'] and set(old['packed'])==set(report['packed'])
 for key,item in report['stats'].items():
  orig=old['stats'][key]
  for field in ['meshes_checked','static_pairs','hits']:assert item.get(field)==orig.get(field)
  assert abs(item.get('principal_sleeve_width_mm',0)-orig.get('principal_sleeve_width_mm',0))<.001
 print('PORTABLE OK',len(B.scenes),'scenes',len(report['packed']),'embedded images')
