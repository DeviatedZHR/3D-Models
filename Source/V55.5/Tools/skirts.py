from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
D={}
obs={'dress':next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render),'trim':next(o for o in s.objects if o.name.startswith('S1 / ') and not o.hide_render)}
obs.update({k:obj(k)for k in ['Cascade','Middle','Turn','0940','0972','0973','0953','0952']})
for n,o in obs.items():
 print(n,o.name,len(o.data.vertices),[m.name for m in o.modifiers] if n not in ['0940','0972'] else '...', [g.name for g in o.vertex_groups][:14])
for f in [354,372,382,387,391,393,395,398,403,408,412,417,420,422,429,466]:
 s.frame_set(f)
 for n,o in obs.items():
  m=evaluate(o);R=np.array(m.matrix_world);v=np.empty((len(m.data.vertices),3),'f');m.data.vertices.foreach_get('co',v.ravel())
  D[n+str(f)]=v@R[:3,:3].T+R[:3,3]-np.array(bpy.data.objects['N1 · 步行位移'].location)
  if f==354:
   D[n+'t']=np.array([p.vertices[:]for p in m.data.loop_triangles])
   print(n,len(v),'xyz',np.round(v.min(0),3),np.round(v.max(0),3))
np.savez(base/'Temp/skirts.npz',**D)
