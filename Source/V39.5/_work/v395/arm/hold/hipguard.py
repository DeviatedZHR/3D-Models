"""V39.5 regression, reproduce master finish.py's rest-Z gate without any time envelope.
Blender -b -t 3 --disable-autoexec --python hipguard.py -- [wavefull turnleft sit32 rise32]
Requires the independent final_<clip>.blend, final_<clip>.json. In-memory only.
No changes in any B or D pose channel, auxiliary contact solve, source model or original blind test.
"""
from pathlib import Path
import hashlib,time
p=Path(__file__).resolve().parent
code=(p/'run.py').read_text('utf8').split('for name in (args[1:]')[0]
# Hair geometry isn't affected by this independent skirt test. Keep source contact tests unmodified.
code=code.replace("if name=='wavefull' or max(Q[:2,2])>Q[9,2]-90:","if False:")
exec(code,globals())
test=['wavefull','turnleft','sit32','rise32']
def sha(fp):
 h=hashlib.sha256()
 with fp.open('rb')as r:
  while b:=r.read(1024*1024):h.update(b)
 return h.hexdigest()
def gate(s):
 env={'__file__':str(v/'common.py'),'s':s}
 exec((v/'common.py').read_text('utf8'),env)
 master=(v/'finish.py').read_text('utf8')
 formula=next(l.strip()for l in master.splitlines()if l.strip().startswith('W=smooth((x[:,2]'))
 assert formula=='W=smooth((x[:,2]-810)/91)*smooth((1090-x[:,2])/92)'
 def smooth(x):
  x=np.clip(x,0,1);return x*x*(3-2*x)
 env['at'](1)
 stats={}
 for n in ('挂颈内裙','侧裙','钴蓝','下摆铆钉'):
  o=env['sel']('31 · '+n);x=env['P'](o);sk=o.data.shape_keys
  W=smooth((x[:,2]-810)/91)*smooth((1090-x[:,2])/92)
  if n=='下摆铆钉':W[:]=0
  base=np.empty_like(x,dtype='f');sk.key_blocks[0].data.foreach_get('co',base.ravel())
  m=0
  for k in sk.key_blocks:
   if not k.name.startswith('39.5 · 衣压')or not W.any():continue
   assert k.relative_key==sk.key_blocks[0]
   co=np.empty_like(base);k.data.foreach_get('co',co.ravel())
   k.data.foreach_set('co',np.ascontiguousarray(co+(base-co)*W[:,None],'f').ravel())
   m+=1
  sk.update_tag();o.data.update()
  stats[n]={'keys':m,'vertices':len(W),'affected':int((W>0).sum()),'guard_one':int((W==1).sum()),'Wsha':hashlib.sha256(W.tobytes()).hexdigest()}
 bpy.context.view_layer.update()
 return stats
def eval_clip(name):
 t=time.monotonic();fp=p/('final_'+name+'.blend')
 h=sha(fp)
 old=json.loads(fp.with_suffix('.json').read_text('utf8'))
 bpy.ops.wm.open_mainfile(filepath=str(fp),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda m:m.name);bpy.context.window.scene=s
 group=gate(s);a,b=old['summary']['first'],old['summary']['last']
 new=samples(s,a,b,name)
 mids={}
 joints=np.array([d['j']for d in old['D'].values()]);act=np.array([d['j']for d in new.values()])
 for k,d in new.items():
  x=d['cuts'];mids[k]={q:x.get(q,0)for q in ('hand_clothing','cuff_clothing','leg_skirt','hand_leg','chair')}
 delta=float(np.linalg.norm(joints-act,axis=-1).max())
 check=(sha(fp)==h);assert check
 raw={'clip':name,'file_sha256':h,'unchanged':check,'peak_joint_delta_mm':delta,'mask':group,'cuts':mids,'first':a,'last':b}
 (p/('guard_'+name+'.json')).write_text(json.dumps(raw,ensure_ascii=False,indent=1),'utf8')
 print('DONE',name,'seconds',round(time.monotonic()-t,2),'max joint delta',delta,'groups',[(k,q['keys'])for k,q in group.items()],flush=True)
for name in (args or test):eval_clip(name)
