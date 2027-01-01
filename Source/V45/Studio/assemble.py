"""V45 Blender authoring in an independent copy. Offline, no embedded Python execution."""
import bpy,sys,json,gzip,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent;sys.path.insert(0,str(p))
from tracks import *
import pack
names=json.loads((p/'names.json').read_bytes());cols=np.load(p/'split.npz')
meta=json.loads((root/'Site/assets/full.json').read_bytes())
def unpack(file):
 b=gzip.decompress(file.read_bytes());i=4+int.from_bytes(b[:4],'little')
 a,z,groups=json.loads(b[4:i])
 for tag,k,rows,n in groups:
  offset=meta['objs'][k][0]
  col=np.frombuffer(b,'<u4',n,i)-offset;i+=n*4
  size=len(rows)*n*3
  d=np.frombuffer(b,'<i2',size,i).reshape(len(rows),n,3);i+=size*3
  yield k,rows,col,d
 assert i==len(b)
def preparation():
 store=root/'Scratch'
 def samples(role):
  return {k:v for prefix in ['base_','hood_'] for k,v in np.load(store/(prefix+role+'.npz')).items()}
 master=samples('master');game=samples('game')
 n=sum(c['frames']for c in clips)
 for mode in ['pose','collision']:
  data={k:np.zeros_like(game[k])for k in game}
  row=0
  for c in clips:
   f=root/'Site/assets/lab'/(c['id']+'-'+mode+'.gz')
   for key,rows,col,d in unpack(f):
    js=cols[key][col]
    data[key][np.ix_(np.asarray(rows)+row,js)]=d.astype('f')*.00001
    assert np.max(abs(data[key][np.ix_(np.asarray(rows)+row,js)]-d.astype('f')*.00001))<.00002,key
   row+=c['frames']
  assert row==n
  np.savez(store/(mode+'.npz'),**data)
 np.savez(store/'align.npz',**{k:np.round(game[k]-master[k],6)for k in game})
def build(game,trial=False):
 role='游戏运行版'if game else '制作母版'
 src=next((root.parent/'V44').glob('*'+role+'.blend'))
 dest=(root/'Scratch' if trial else root)/src.name.replace('V44','V45')
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 t0=extend(s,game)
 frames=np.concatenate([np.arange(a,a+c['frames'])for a,c in zip(t0,clips)])
 ctrl=pack.control(s)
 if game:del ctrl[pack.GW]
 obj=lambda n:s.objects[n if game else names[n]]
 # Static collar refold stays available on original clips. New takes reproduce the unmodified glTF.
 sk=obj('Game_0947').data.shape_keys
 ch=[f for f in sk.animation_data.drivers if any(v.targets[0].id==s.objects['V44 · 接触修正'] for v in f.driver.variables)]
 assert len(ch)==1
 drv=ch[0].driver;drv.type='SCRIPTED';drv.expression='strength if frame < 1400 else 0.0'
 receipt={'edition':role,'v44':hashlib.sha256(src.read_bytes()).hexdigest(),'layers':{}}
 for layer,tag in [('align',pack.GW),('pose',pack.GT),('collision',pack.GS)]:
  if game and layer=='align':continue
  cache=np.load(root/'Scratch'/(layer+'.npz'));info=receipt['layers'][layer]={}
  for k in cache:
   info[k]=pack.apply(obj(k),ctrl,tag,k,frames,cache[k])
   print(role,layer,k,info[k].get('num_vectors',0),flush=True)
  cache.close()
 s['KeystoneVersion']='45';s['GeneralMotion']='Raw → Pose → Collision / 24 fps'
 s.frame_set(1501);s.use_preview_range=True;s.frame_preview_start=1501;s.frame_preview_end=1661
 for item in bpy.data.objects:
  if item.name==ctrl.name: item.show_name=False
 txt=bpy.data.texts.new('00 · V45 使用说明')
 txt.write('基石少女 V45   /   '+role+'\n\n九段追加录制在时间标记处，原始动作仍在 701–1276 和 1301–1397。\n选择 V45 · 通用形变 的自定义属性，01 姿态与 02 接触可独立调节，双关还原重定向。母版可另关 00 以观察高阶原始蒙皮差异。游戏版无此项。旧片保留原 V44 控件。\n各段使用独立求解，片间留空供剪辑。切换演示请用 Site/lab.html。改变轨道后需重新求解。表中不含其他动作的通用解。\n\n'+'\n'.join(f"{a}–{a+c['frames']-1}　{c['label']}" for a,c in zip(t0,clips))+'\n\n限个人本地研究，沿用全部原作者署名与使用限制。')
 bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 receipt['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 (p/('build_'+('game'if game else'master')+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else ['prepare','game','master']
 if 'prepare'in args:preparation()
 for mode in ('game','master'):
  if mode in args:build(mode=='game','trial'in args)
