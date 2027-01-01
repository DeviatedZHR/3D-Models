"""Reopen and check shared editorial, runtime and viewer data at integer samples."""
from pathlib import Path
import sys,bpy,numpy as np,json,hashlib
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from make48 import root,rig,all_tracks,names,skin,under,digest,pack,prop,unpack,cols
def points(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 a=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',a.ravel())
 M=np.asarray(ev.matrix_world)
 return a@M[:3,:3].T+M[:3,3]
def palette(a):
 q=a[:,:4].astype('d');q/=np.linalg.norm(q,axis=1,keepdims=True)
 x,y,z,w=q.T
 return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],axis=1).reshape(-1,3,3)
def maximum(a,b):return float(1000*np.max(np.linalg.norm(a-b,axis=1)))
def calculate(a,mesh):
 R=palette(a);B=a[:,4:].astype(float)
 bind=np.array([o['pivot']for o in rig])
 pred=0
 for j in range(4):
  k=mesh['ids'][:,j];v=mesh['pos']-bind[k]
  pred=pred+(np.einsum('jab,jb->ja',R[k],v)+B[k])*mesh['weights'][:,j,None]
 return pred
def check(game,full,gref):
 tag='game'if game else'master'
 role='游戏运行版' if game else '制作母版'
 file=next(root.glob('*V48-'+role+'.blend'))
 assert digest(file)==json.loads((p/('built48_'+tag+'.json')).read_bytes())['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 c=s.objects[pack.CONTROL];s.frame_set(2180)
 assert s['KeystoneVersion']=='48' and s.frame_end==all_tracks()[-1][1]+all_tracks()[-1][0]['frames']-1
 O=[s.objects[n]for n in (['Game_0972','Game_0973']if game else[skin,under])]
 assert all(s.objects.get(k)==None for k in (['Game_0559','Game_0844','Game_0848','Game_0849','Game_0850','Game_0971']if game else['肩颈 · 挂领内侧','手掌与前臂.L','手掌与前臂.R','双腿 · 原始轮廓','35 · 安全裤 · 靛蓝贴身内层','46 · 靛蓝贴身内衬']))
 meshes=[]
 for o,k in zip(O,['body','shorts']):
  m=dict(np.load(root/'Anatomy'/(k+'.npz')))
  v=np.empty_like(m['pos']);o.data.vertices.foreach_get('co',v.ravel())
  assert np.array_equal(v,m['pos'])
  faces=np.array([q.vertices[:] for q in o.data.polygons],dtype='i')if game else None
  if game:assert np.array_equal(faces,m['faces'])
  weight=np.zeros((len(v),156),'f')
  number={bone['name']:i for i,bone in enumerate(rig)}
  for a in o.data.vertices:
   for g in a.groups:weight[a.index,number[o.vertex_groups[g.group].name]]=g.weight
  wanted=np.zeros_like(weight);np.add.at(wanted,(np.arange(len(v))[:,None],m['ids']),m['weights'])
  assert np.max(np.abs(weight-wanted))<1.e-6
  meshes.append(m)
 mode=s.objects['Keystone'if game else'47 · 运行姿态参考 156']
 heads=[mode.data.bones[h['name']].head_local[:] for h in rig]
 report=dict(role=role,sha256=digest(file),scenes=[t.name for t in bpy.data.scenes],samples=[],counts=[[len(o.data.vertices),len(o.data.polygons),len(o.vertex_groups)]for o in O],
             rest_max_mm=maximum(np.array(heads),np.array([h['pivot']for h in rig])),layout_and_weights=True)
 report['missing_images']=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).is_file()]
 report['active_Fits']=sum(sum(1 for l in o.data.shape_keys.key_blocks if l.name.startswith('Fit')) for o in s.objects if o.type=='MESH' and o.data.shape_keys)
 if not game:
  for key in [pack.GW,pack.GT,pack.GS,prop]:c[key]=0.
  c.update_tag();s.frame_set(2181);bpy.context.view_layer.update()
  report['native_edit']=[(m.name,m.show_viewport,m.show_render)for m in O[0].modifiers]
  assert O[0].modifiers[0].show_viewport and not O[0].modifiers[1].show_viewport and np.isfinite(points(O[0])).all()
  for key in [pack.GW,pack.GT,pack.GS,prop]:c[key]=1.
  c.update_tag();s.frame_set(2180);bpy.context.view_layer.update()
  assert not O[0].modifiers[0].show_viewport and O[0].modifiers[1].show_viewport
 A={k:s.objects[k if game else names[k]]for k in names}
 for rec,start,folder in all_tracks()+[({'id':'legacy','frames':673,'folder':'Show'},0,None)]:
  key=rec['id'];n=rec['frames'];D=dict(np.load(root/'Anatomy/Delta'/(key+'.npz')))
  a=np.fromfile(root/rec['folder']/(key+'.bin'),'<f4').reshape(-1,156,7)
  frames=([0,n//2,n-1]if full else [n//2])
  if full and key=='seat':frames=sorted(set(frames+[4,15,63,86,105,106,116,124]))
  if key=='legacy':frames=[0,473,492,575,576,672] if full else [473]
  for i in frames:
   fn=start+i if folder else (701+i if i<576 else 1301+i-576)
   s.frame_set(fn);bpy.context.view_layer.update();errs=[]
   for part,k in enumerate(['body','shorts']):
    pred=calculate(a[i],meshes[part]);pred[D[k+'_idx']]+=D[k][i]
    errs.append(maximum(pred,points(O[part])))
   X={k:points(o)for k,o in A.items()}
   if game:gref[fn]=X
   comp={k:maximum(x,gref[fn][k])for k,x in X.items() if len(x)==len(gref[fn][k])}
   report['samples'].append(dict(id=key,index=i,frame=fn,body_mm=errs[0],shorts_mm=errs[1],cloth_comparison_mm=comp))
   print('V48',tag,key,fn,*np.round(errs,6),round(max(comp.values(),default=-1),4),flush=True)
  del D
 for k in ['body_mm','shorts_mm']:report[k]=max(x[k] for x in report['samples'])
 report['cloth_mm']=max(max(x['cloth_comparison_mm'].values(),default=-1)for x in report['samples'])
 if full:(p/('verified48_'+tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
 print('V48_RESULT',json.dumps({k:v for k,v in report.items()if k!='samples'},ensure_ascii=False),flush=True)
 return report
if __name__=='__main__':
 gref={}
 data=[check(role,'short'not in sys.argv,gref)for role in [True,False]]
 assert all(r['cloth_mm']<.01 for r in data)
 assert all(r['body_mm']<.10 and r['shorts_mm']<.10 and not r['missing_images']for r in data)

