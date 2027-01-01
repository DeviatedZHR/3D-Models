from pathlib import Path
import bpy,sys,hashlib,json,math,time,numpy as np
sys.dont_write_bytecode=True
T=Path(__file__).resolve().parent
D=T.parent
U=D/'Temp';P=D/'Blender/V52.10-基石少女.blend';Q=D.parent/'V52.9/Blender/V52.9-基石少女.blend'
sys.path[:0]=[str(T),str(D.parent/'V52.8/Tools'),str(D.parent/'V52.9/Tools')]
import rig as rr
import poses10, pin10,morph10
C=bpy.context;B=bpy.data
args=rr.args
frames=[0,1,13,25,37,85,120,130,140,150,160]
tag=rr.get
ids=lambda sc:{tag(o):o for o in sc.objects if o.type=='MESH'}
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
 np.savez(path,bn=[b.name for b in bs],r=r,h=h,t=t,f=frames,pose_sha=rr.sha(T/'poses10.py'))
 activate(sc,1)
def source():
 assert rr.sha(Q)=='d4d63075ae19e845b537c045bbfecdb21f75ec6e31bc7f0d76918a3381b78a9d'
 rr.load(Q);sc=C.scene
 assert sc['trial']=='E2'and len(ids(sc))==126
 return sc
if __name__=='__main__':
 s=source();poses10.add(s);sequence(s,U/'seqA0.npz')
