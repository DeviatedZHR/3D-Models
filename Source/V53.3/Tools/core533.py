from pathlib import Path
import bpy,sys,hashlib,json,math,time,numpy as np
sys.dont_write_bytecode=True
T=Path(__file__).resolve().parent
D=T.parent
U=D/'Temp';P=D/'Blender/V53.3-基石少女.blend';Q=D.parent/'V53.2/Blender/V53.2-基石少女.blend'
sys.path[:0]=[str(T),str(D.parent/'V53.2/Tools'),str(D.parent/'V53/Tools'),str(D.parent/'V52.14/Tools'),str(D.parent/'V52.13/Tools'),str(D.parent/'V52.12/Tools'),str(D.parent/'V52.11/Tools'),str(D.parent/'V52.10/Tools'),str(D.parent/'V52.8/Tools'),str(D.parent/'V52.9/Tools')]
import rig as rr
import poses10, pin10,morph10
C=bpy.context;B=bpy.data
args=rr.args
frames=[0,1,13,25,37,85,120,130,140,150,160]
tag=rr.get
ids=lambda sc:{tag(o):o for o in sc.objects if o.type=='MESH' and not o.get('surface53')}
rigof=lambda sc:next(o for o in sc.objects if o.type=='ARMATURE')
def activate(sc,f):
 if C.window.scene!=sc:C.window.scene=sc
 sc.frame_set(f);C.view_layer.update()
def sequence(sc,path):
 arm=rigof(sc);r=[];h=[];t=[]
 for f in frames:
  activate(sc,f);bs=arm.pose.bones
  r.append([np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3(),'d')for b in bs])
  h.append([np.array(b.head,'d')*1000 for b in bs]);t.append([np.array(b.tail,'d')*1000 for b in bs])
 np.savez(path,bn=[b.name for b in bs],r=r,h=h,t=t,f=frames,pose_sha=rr.sha(D.parent/'V52.10/Tools/poses10.py'))
 activate(sc,1)

keys=['S0','S1']
def source():
 assert rr.sha(Q)=='0d6e9386fb74101aa89b1c5431240b2b3e970f88546328c108ec441d54917df7'
 rr.load(Q);return {sc['trial']:sc for sc in B.scenes}
