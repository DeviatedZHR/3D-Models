"""Capture evaluated W1+pose539 deform keychain at frames 149-170 and frame 0."""
from pathlib import Path
import sys,numpy as np,bpy
R=Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(R/'Tools'),str(P/'V53.8/Tools')]
import pose539 as pose
from ctx538 import begin,p8
if '--' in sys.argv:
 arg=sys.argv[sys.argv.index('--')+1:];sc,oo,src=begin(Path(arg[0]),arg[1])
else:
 sc,oo,src=begin(p8,'W1');pose.apply(sc,oo,src)
arm=pose.armature(oo)
frames=[0,*range(149,171)]
bones=list(arm.pose.bones);names=[p.name for p in bones]
heads=[];tails=[];ro=[]
for f in frames:
 sc.frame_set(f)
 rig=arm.evaluated_get(bpy.context.evaluated_depsgraph_get());world=rig.matrix_world
 ps=[rig.pose.bones[n]for n in names]
 heads.append([list((world@p.head)*1000.) for p in ps])
 tails.append([list((world@p.tail)*1000.) for p in ps])
 ro.append([np.array((world@p.matrix@p.bone.matrix_local.inverted()).to_quaternion().to_matrix())for p in ps])
out=R/'Temp/poseAction.npz';np.savez(out,bn=names,h=heads,t=tails,r=ro,f=frames)
print('wrote',out,flush=True)