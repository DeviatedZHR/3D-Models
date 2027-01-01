"""Read-only Blender verification after extraction. Tests switches vs independent web packet decoding."""
from pathlib import Path
import sys,bpy,json,numpy as np,hashlib
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from assemble import unpack,cols,names,root,pack
from tracks import clips,spans
def pos(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 x=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',x.ravel())
 return x
def check(role,short):
 game=role=='game'
 src=next(root.glob('*'+('游戏运行版'if game else '制作母版')+'.blend'))
 report={'name':src.name,'digest':hashlib.sha256(src.read_bytes()).hexdigest(),'frames':[]}
 assert report['digest']==json.loads((p/('install_'+role+'.json')).read_bytes())['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 assert s['KeystoneVersion']=='46' and s.frame_end==2437
 c=s.objects[pack.CONTROL]
 O={k:s.objects[k if game else names[k]]for k in names if any(m.name.startswith('46 ·') for m in s.objects[k if game else names[k]].modifiers)}
 assert len(O)==16,len(O)
 def points(a,b):
  c[pack.GT]=a;c[pack.GS]=b;c.update_tag();bpy.context.view_layer.update()
  return {k:pos(o)for k,o in O.items()}
 def difference(x,y,d):
  return max(float(np.max(np.linalg.norm((x[k]-y[k])-d.get(k,0.),axis=1)))*1000 for k in x)
 for f in [701,893,1062,1344,1397]:
  s.frame_set(f)
  assert difference(points(0.,0.),points(1.,1.),{})<.001
 report['legacy_switch']=True
 for rec,start in zip(clips,spans()):
  nn=rec['frames']
  layers=[]
  for label in ['pose','collision']:
   layer={};layers.append(layer)
   for k,rows,col,d in unpack(root/'Site/assets/lab'/(rec['id']+'-'+label+'.gz')):
    layer[k]=(np.array(rows),cols[k][col],d)
  for idx in ([nn//2] if short else [0,nn//3,nn//2,nn-1]):
   s.frame_set(start+idx)
   Y=points(0.,0.);est=[]
   for layer in layers:
    D={}
    for k,(rows,col,d)in layer.items():
     if idx in rows:
      val=D[k]=np.zeros_like(Y[k]);val[col]=d[rows==idx][0].astype('f')*.00001
    est.append(D)
   A=points(1.,0.);B=points(1.,1.)
   e=[difference(A,Y,est[0]),difference(B,A,est[1])]
   print(role,rec['id'],idx,e,flush=True)
   assert max(e)<.005,e
   report['frames'].append([rec['id'],idx,*e])
  collar=s.objects['Game_0947' if game else names['Game_0947']].data.shape_keys
  for k in collar.key_blocks:
   if '44' in k.name:assert abs(k.value)<.00001
 report['images_missing']=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file()]
 report['max_error_mm']=np.max([q[2:] for q in report['frames']])
 return report
short='--short'in sys.argv
results=[check(r,short)for r in ['game','master']]
if not short:(p/'reopened.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
print('V46_CHECK',json.dumps(results,ensure_ascii=False),flush=True)
