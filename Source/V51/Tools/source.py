"""Extract the unposed surface from the master, game and comparison models."""
import sys,bpy,numpy as np,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]
R=D.parent
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files={'master':R/'V49/Edits/V51/master.blend','game':R/'V49/Model/Blender/game.blend','g1':R/'V50.1/Blender/game.blend'}
if __name__=='__main__':
 rec={}
 for key,file in files.items():
  bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
  s=bpy.context.scene
  name='47 · 连续基础身体' if key=='master' else 'Game_0972'
  ob=s.objects[name]
  assert np.max(np.abs(np.array(ob.matrix_world)-np.eye(4)))<1e-7
  m=ob.data
  q=np.array([p.co[:] for p in m.vertices],np.float32)
  tri=np.array([p.vertices[:] for p in m.loop_triangles],np.int32)
  r=np.array([v.value for v in m.attributes['v47_region'].data])
  np.savez_compressed(D/'Audit'/f'{key}-rest.npz',q=q,tri=tri,r=r)
  if key=='master':q0=q
  assert np.array_equal(q,q0)
  rec[key]={'path':file.relative_to(R).as_posix(),'sha256':h(file),'vertex_count':len(q),'rest_hash':hashlib.sha256(q.tobytes()).hexdigest()}
  if key=='game':
   a=s.objects['Keystone']
   bones=[dict(name=bo.name,head=[x*1000 for x in a.matrix_world@bo.head_local],tail=[x*1000 for x in a.matrix_world@bo.tail_local]) for bo in a.data.bones]
   assert len(bones)==156
   (D/'Audit'/'bones.json').write_text(json.dumps(bones,indent=1,ensure_ascii=False),encoding='utf8')
 (D/'Audit'/'source.json').write_text(json.dumps(rec,indent=1),encoding='utf8')
 print('Common neutral body',rec)
