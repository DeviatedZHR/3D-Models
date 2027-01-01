"""Re-use V65's X2 static export. Blender -- <output root> <tag...>."""
from pathlib import Path
import sys
proj=Path(__file__).resolve().parents[3]
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args.pop(0)).resolve()
assert args
sys.argv=['export','--']+args
file=proj/'V65/Tools/upper65_export.py'
scope=dict(__file__=str(file),__name__='__main__')
exec(file.read_text('utf8').replace('exec(export)',''),scope)
source=scope['export']
source=source.replace("here=Path(__file__).resolve().parents[1]","here=Path("+repr(str(out))+")").replace("project=here.parent;","project=here.parents[1];")
assert "here=Path("+repr(str(out))+")" in source and 'temp=here/'in source
s=scope['stance65']
s=s[:s.index('  proj=')]+"""  drive,heading,hinge,fold,swl,swr=trace[i]
  spineRoll,hipTurn,hipZ,lower=manifest[tag]['info']['support68'][i]
  # Support transfer in the ground plane. The pelvis counterbalances
  # anterior excursion as weight travels laterally between the two feet.
  press=-.32+.36*g+.83*drive+.13*math.sin(w-.15)+.083*math.sin(2*w+.22)
  dx=(.126+.046*math.sin(hinge)**2)*math.sin(hinge)
  X=.034*press-dx*math.sin(heading)
  Y=.002-.006*g+.0017*air+dx*math.cos(heading)+.30*hipZ
  roll=-.0187*press+.0017*air+.18*spineRoll
  yaw=.005+.012*press+.003*math.sin(1.4*w+.23)+.52*hipTurn+.175*heading
  pitch=.003*air+(.52+.044*math.sin(hinge)**4)*hinge
  pel=Euler((pitch,roll,yaw),'XYZ').to_quaternion()
"""+s[s.index("  for key in ('上半身'"):]
s=s[:s.index('  dip=')]+"""  dip=.00172+.00044*air+.0055*max(0.,g-lift)+.017*math.sin(hinge)**2+.075*math.tanh(lower/.106)
  pose.z=cap-dip
"""+s[s.index("  result['carrier']"):]
scope['stance65']=s
p=scope['performance']
# Pelvis, lumbar and thoracic axes all contribute. The final thoracic
# target is unchanged and the waist takes only the residual rotation.
p=p.replace("   p['上半身1']=local('上半身1',offset)@p['上半身1']", """   k1,k2='上半身1','上半身2'
   swing=offset@net(p,k1)@net(p,k2)
   waist=Q().slerp(swing,.70)
   p[k1]=local(k1,waist)
   p[k2]=local(k2,waist.inverted()@swing)""")
scope['performance']=p.replace('relax=1.-.97*lift','relax=.22*(1.-.97*lift)')
source=source.replace(' head=[];blink=[];eyes=[];shoes=[]',' head=[];blink=[];eyes=[];shoes=[];joints68=[]')
source=source.replace('  head.append(','''  joints68.append({k:list(rig.matrix_world@rig.pose.bones[k].head) for k in ('DEF-Spine','DEF-Neck','DEF-Head','DEF-Thigh_1.L','DEF-Thigh_1.R','DEF-Knee_1.L','DEF-Knee_1.R','DEF-Shoulder.L','DEF-Shoulder.R','DEF-Wrist.L','DEF-Wrist.R','DEF-UpperArm_1.L','DEF-UpperArm_1.R','DEF-Elbow_1.L','DEF-Elbow_1.R') if k in rig.pose.bones})
  head.append(''').replace(' row.update(head=head',' (ledger/("joints68-"+key+".json")).write_text(json.dumps(joints68),"utf8")\n row.update(head=head')
assert source.count('sample(354)')==1
source=source.replace('sample(354)',"exec((project/'V69/Folds/panel69.py').read_text('utf8'))\nsample(354)")
source=source.replace(' row.update(first=lo,', " row.update(panel69=hashlib.sha256((project/'V69/Folds/panel69.py').read_bytes()).hexdigest(),first=lo,")
exec(source,scope)
