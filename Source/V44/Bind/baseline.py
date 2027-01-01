"""Read all evaluated pose matrices, stock cloth and fit weights, never alter source."""
import bpy, json,numpy as np,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p));import collar,split
frames=np.r_[1,701:1277,1301:1398].astype('i')
mapping=json.loads((p/'names.json').read_text('utf8'))
names=['Game_%04d'%i for i in [948,940,944,946,947,951,952,953,938,939,941,942]]
def poses(arms):
 a=[]
 for ar in arms:
  x=np.empty((len(ar.pose.bones),16),'f')
  try:ar.pose.bones.foreach_get('matrix',x.ravel());x=x.reshape(-1,4,4).transpose(0,2,1)
  except:x=np.array([b.matrix[:]for b in ar.pose.bones],'f')
  a.append((np.array(ar.matrix_world,'f')@x))
 return np.concatenate(a)
def dataset(isorig,role,small=False):
 G='游戏' in role
 root=(p.parents[1]/'V43') if isorig else p/'Frames' if '--trial' in sys.argv else p.parent
 src=next(root.glob('*'+role+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith(('01','40')))
 s.frame_set(1)
 arms=sorted([o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)>10],key=lambda o:o.name)
 print('RIGS',[(o.name,len(o.pose.bones))for o in arms],flush=True)
 bones=[o.name+'/'+b.name for o in arms for b in o.pose.bones]
 items={n:s.objects[n if G else mapping[n]] for n in names}
 allm=json.loads((p.parent/'Site/assets/model.json').read_bytes())
 if G:
  blocks={o.name+'_'+b.name:b for o in s.objects if o.type=='MESH' and o.data.shape_keys for b in list(o.data.shape_keys.key_blocks)[1:]}
  fit=[blocks[n] for n in allm['fitNames']]
 else:fit=[]
 args=([1,701,719,750,793,844,893,1058,1065,1192,1301,1344,1397] if small else frames)
 return s,arms,bones,items,fit,args
def baseline(role):
 test='--small' in sys.argv
 s,arms,bones,items,fit,args=dataset(True,role,test)
 result={n:[]for n in names};ms=[];fs=[]
 for i,f in enumerate(args):
  s.frame_set(int(f));gs=bpy.context.evaluated_depsgraph_get()
  ms.append(poses([o.evaluated_get(gs)for o in arms]));fs.append([x.value for x in fit])
  for n,o in items.items():result[n].append(collar.world(o))
  if i%100==0:print(role,i,f,len(ms[-1]),np.round(result[names[0]][-1].mean(0),3),flush=True)
 assert np.isfinite(ms).all() and np.ptp(np.ravel(ms))>0
 tag='game' if '游戏' in role else 'master'
 np.savez(p/'Frames'/('baseline_'+tag+str(int(test))+'.npz'),frames=args,pose=ms,fit=fs,bones=bones,**result)
if __name__=='__main__':
 for name in ['游戏运行版','制作母版']:baseline(name)