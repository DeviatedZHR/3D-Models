from pathlib import Path
__file__=str(Path("V61/Tools/adapt61.py").resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
def sample_bones():
 t=time.time();v=[]
 for f in range(4486,4505):
  s.frame_set(f)
  e=evaluate(ks)
  v.append(np.array([e.matrix_world]+[b.matrix for b in e.pose.bones]))
 print('elapsed',time.time()-t,flush=True)
 return np.asarray(v)
a=sample_bones()
visible=[o for o in s.objects if o.type=='MESH' and not o.hide_viewport]
for o in visible:o.hide_viewport=True
update()
b=sample_bones()
for o in visible:o.hide_viewport=False
update()
c=sample_bones()
print('deltas',np.abs(a-b).max(),np.abs(a-c).max())
