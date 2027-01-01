"""Blender 5.3.1 -- output/root gait-tags. Reconstruct arm FK alongside the calibrated foot matcher."""
from pathlib import Path
import sys
project=Path(__file__).resolve().parents[3]
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args.pop(0)).resolve()
assert args and out.parents[1]==project
sys.argv=['leg70','--']+args
scope={'__file__':str(project/'V69/Tools/soft_export.py')}
exec((project/'V69/Tools/soft_export.py').read_text('utf8').replace('exec(script)',''),scope)
source=scope['script'].replace("here=Path(__file__).resolve().parents[1]","here=Path("+repr(str(out))+")").replace("project=here.parent;","project=here.parents[1];")
source=source.replace("here/'Tools/leg65_seated.py'","project/'V65/Tools/leg65_seated.py'")
extra="""
a=motion.index("   swing=d['swing'+code]")
b=motion.index('   for n in fingers:',a)
motion=motion[:a]+'''   # Arm directions are in the local anatomical chest frame.
   for k in ('肩','腕','腕捩','ひじ','手捩','手首'):
    key=side+k
    dt[key]=Q(d['arm:'+key][i])
'''+motion[b:]
a=motion.index("    tracks.append((label,np.zeros_like") if "    tracks.append((label,np.zeros_like" in motion else motion.index("    tracks.append((label,d['root']")
b=motion.index('    continue',a)
motion=motion[:a]+'''    seated_poses=seated(d,rig,A,idle,local,delta)
    # Filter the measured vertical travel over 1/6 second. The chair
    # pressure changes over only a few samples and is unsuitable for limb blending.
    k=np.exp(-.5*(np.arange(-12,13)/4.)**2)
    pressure=np.convolve(np.pad(np.clip(d['drop'],0.,1.),12,mode='edge'),k/k.sum(),mode='valid')
    for i,pose in enumerate(seated_poses):
     # Preserve the calibrated lap support at full seat depth, use the
     # source in free space and blend according to thigh loading.
     w=smooth((float(pressure[i])-.047)/.932)
     for side in '左右':
      for k in ('肩','腕','腕捩','ひじ','手捩','手首'):
       key=side+k
       pose[key]=Q(d['arm:'+key][i]).slerp(pose[key],w)
    tracks.append((label,d['root']*[0.,0.,1.],d['yaw']*0.,seated_poses,np.zeros(len(d['yaw'])),d))
'''+motion[b:]
"""
source=source.replace('exec(motion)',extra+'\nexec(motion)')
source=source.replace(' head=[];blink=[];eyes=[];shoes=[]',' head=[];blink=[];eyes=[];shoes=[];joints68=[]')
source=source.replace('  head.append(','''  joints68.append({k:list(rig.matrix_world@rig.pose.bones[k].head) for k in ('DEF-Spine','DEF-Neck','DEF-Head','DEF-Thigh_1.L','DEF-Thigh_1.R','DEF-Knee_1.L','DEF-Knee_1.R','DEF-Shoulder.L','DEF-Shoulder.R','DEF-Wrist.L','DEF-Wrist.R','DEF-UpperArm_1.L','DEF-UpperArm_1.R','DEF-ForeArm_1.L','DEF-ForeArm_1.R') if k in rig.pose.bones})
  head.append(''').replace(' row.update(head=head',' (ledger/("joints68-"+key+".json")).write_text(json.dumps(joints68),"utf8")\n row.update(head=head')
assert source.count('sample(354)')==1
source=source.replace('sample(354)',"exec((project/'V69/Folds/panel69.py').read_text('utf8'))\nsample(354)")
source=source.replace(' row.update(first=lo,', " row.update(panel69=hashlib.sha256((project/'V69/Folds/panel69.py').read_bytes()).hexdigest(),first=lo,")
exec(source,scope)
