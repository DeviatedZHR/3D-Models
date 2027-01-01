from pathlib import Path
p=Path(__file__).resolve().parent
exec((p/'seamCapture.py').read_text('utf8').split('sample=')[0])
exec((p/'seamAudit.py').read_text('utf8').replace("t={k:a[k+'t'] for k in keys}","""s.frame_set(354);dg=bpy.context.evaluated_depsgraph_get()
t={}
for k in keys:
 m=obj[k].evaluated_get(dg).data
 tri=t[k]=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
 np.save(out/('seamTri'+k+'.npy'),tri)
""").replace("'seam'+sys.argv","'seamFixed'+sys.argv"))
