import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'));sys.dont_write_bytecode=True
from start529 import *
sc=original()
r=next(o for o in sc.objects if o.type=='ARMATURE')
print("DRIVERS",r.animation_data.action,len(r.animation_data.drivers),len(r.animation_data.nla_tracks))
for f in [0,1,7,13,19,25,29,31,33,35,36,37,79,85,91,97,103]:
 apply_pose(sc,f);md=read_meshes(sc,{'0538','0010','0938','0939','0937','0000','0954','0972','0940','Dress'})
 trees={k:bvh(p)for k,p in md.items()};hits={i+'-'+j:l for i in ['0538','0010','0972']for j in ('0938','0939','0937','0000','0954','0940','Dress') if (l:=len(trees[i].overlap(trees[j])))}
 print('POSE',f,hits,[(r.pose.bones['DEF-'+k+'.R'].head*1000).to_tuple(0)for k in ('UpperArm_1','Forearm_1','Wrist')],flush=True)
