"""Refresh the V48 post-skin layers in an independent copy. Never overwrites an edition."""
from pathlib import Path
import bpy,sys,json,numpy as np
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import make48 as s
new=s.root/'Scratch/Repack';new.mkdir(exist_ok=True,parents=True)
def renew(game):
 role='游戏运行版' if game else '制作母版'
 src=next(s.root.glob('*V48-'+role+'.blend'))
 dest=new/src.name
 if dest.exists():raise FileExistsError(dest)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 scene=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 ctrl=scene.objects[s.pack.CONTROL]
 O=[scene.objects[k]for k in (['Game_0972','Game_0973']if game else [s.skin,s.under])]
 names=[k if game else v for k,v in s.names.items()]
 for obj in O+[scene.objects[k] for k in names]:
  for m in list(obj.modifiers):
   if m.name.startswith(('48 · 01','48 · 02','48 · 03')):
    g=m.node_group;obj.modifiers.remove(m)
    if g.users==0:bpy.data.node_groups.remove(g)
  for name in ('c4801','c4802','c4803'):
   a=obj.data.attributes.get(name)
   if a:obj.data.attributes.remove(a)
 sample=s.all_tracks();oldframes=np.r_[701:1277,1301:1398]
 assert sample[-1][1]+sample[-1][0]['frames']-1==scene.frame_end
 receipt={'body':s.finished_skin(scene,ctrl,O,sample,oldframes),'clothing':s.garments(scene,ctrl,game,sample,oldframes)}
 scene.frame_set(2180);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 receipt['sha256']=s.digest(dest)
 (new/(role+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 for name in ['game','master']:
  if name in sys.argv:renew(name=='game')
