import bpy,numpy as np,hashlib
from pathlib import Path
def inspect(path,version):
    bpy.ops.wm.open_mainfile(filepath=str(Path("Temp",path).resolve()))
    sc=next(s for s in bpy.data.scenes if s.get('trial')=='S1')
    bpy.context.window.scene=sc
    keylist=['0972','0973','Dress','0937','0938','0939','0940','0941','0942']
    obs={o.name.split(' / ')[-1]:o for o in sc.objects if o.type=='MESH'}
    record={}
    for frame in [0,37,130,171]:
        sc.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        for k in keylist:
            m=obs[k].evaluated_get(dg).data
            h=hashlib.sha256()
            p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
            h.update(p.tobytes())
            li=np.empty((len(m.loops),),'i');m.loops.foreach_get('vertex_index',li)
            h.update(li.tobytes())
            record[frame,k]=h.hexdigest()
            if not version:continue
            uv=m.uv_layers['Skin54' if k=='0972' else 'Weave54']
            m.calc_loop_triangles()
            a=np.array([u.uv[:]for u in uv.data])
            t=np.array([tri.loops[:]for tri in m.loop_triangles])
            v=a[t]
            det=np.linalg.det(v[:,1:]-v[:,:1])
            print(k,frame,len(det),int((det<=0).sum()),int((abs(det)<1e-12).sum()),det.min(),flush=True)
    return record
a=inspect('all5.blend',0)
b=inspect('testM1.blend',1)
print('MESH F0,F37,F130,F171',a==b,[key for key in a if a[key]!=b[key]])
