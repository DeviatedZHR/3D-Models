"""Extract the actual armature transforms of S1 in world space.
Run in a dedicated Blender background process. No .blend is saved.
"""
from pathlib import Path
import numpy as np,sys,bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
V=root.parent/'V53.3'
bpy.ops.wm.open_mainfile(filepath=str(V/'Blender/V53.3-基石少女.blend'))
sc=next(s for s in bpy.data.scenes if s.get('trial')=='S1')
bpy.context.window.scene=sc
sc.frame_set(0);bpy.context.view_layer.update()
ar=next(o for o in sc.objects if o.type=='ARMATURE')
body=next(o for o in sc.objects if o.name.endswith(' / 0972'))
print('ARM',ar.matrix_world,body.matrix_world,'mods',[(m.type,getattr(m,'use_deform_preserve_volume',None)) for m in body.modifiers],flush=True)
names=[b.name for b in ar.pose.bones]
deform=np.array([ar.data.bones[n].use_deform for n in names])
M=[];evaluated=[];dur=[0,1,25,37,85,130,160,171];heads=[];tails=[]
for fi in range(172):
    sc.frame_set(fi)
    dg=bpy.context.evaluated_depsgraph_get()
    o=ar.evaluated_get(dg)
    B=np.array(o.matrix_world,dtype='d')@np.array([o.pose.bones[k].matrix for k in names],dtype='d')
    B[:,:3,3]*=1000.
    if fi==0:
        inv=np.linalg.inv(B)
        rest=np.array(o.matrix_world,dtype='d')@np.array([ar.data.bones[k].matrix_local for k in names],dtype='d')
        rest[:,:3,3]*=1000.
        bind=B@np.linalg.inv(rest)
        print('rest error',abs(B-rest).max(),'count',len(names),'deform',deform.sum(),flush=True)
        print('F0 non-rest',[(names[i],round(abs(b-np.eye(4)).max(),4)) for i,b in enumerate(bind) if abs(b-np.eye(4)).max()>.001],flush=True)
    M.append(B@inv)
    if fi in dur:
        ob=body.evaluated_get(dg)
        v=np.zeros((len(ob.data.vertices),3),'f')
        ob.data.vertices.foreach_get('co',v.ravel())
        evaluated.append((v@np.array(ob.matrix_world)[:3,:3].T+np.array(ob.matrix_world)[:3,3])*1000.)
        heads.append(np.array([o.matrix_world@o.pose.bones[k].head for k in names])*1000.)
        tails.append(np.array([o.matrix_world@o.pose.bones[k].tail for k in names])*1000.)
        print('frame',fi,flush=True)
M=np.asarray(M);M[0]=np.eye(4)
assert M.shape==(172,len(names),4,4) and np.isfinite(M).all()
np.savez_compressed(root/'Temp/bones.npz',names=names,M=M,bind=bind,deform=deform,frames=dur,heads=heads,tails=tails,S1=evaluated)

