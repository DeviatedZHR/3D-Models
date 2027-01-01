from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

from sealFinish import motion
s,o=load541('B1',candidate);H=o['0538'].modifiers[0].object
positions=[];p0=[];hair=[];coats=[];skirts=[];headRigid=[];arcs=[];face=[]
for i in range(172):
 s.frame_set(i);dg=C.evaluated_depsgraph_get()
 def part(k):return b16.geom(o[k],dg)
 v,hf=part('0538');a=H.evaluated_get(dg)
 local=np.array((a.matrix_world@a.pose.bones['DEF-Head'].matrix).inverted())
 hair.append(v@local[:3,:3].T+local[:3,3]*1000)
 headRigid.append(local)
 p,f=part('0940');coats.append(p)
 u,uf=part('Dress');skirts.append(u)
 arcs.append(part('0937')[0])
 if i%10==0:print(i,flush=True)
np.savez(T/'sealed'/'motion.npz',hair=np.array(hair).astype('f'),rig=headRigid,coat=coats,skirt=skirts,roll=arcs,f=f,uf=uf,curve=motion()[1]*.84,hash=hashlib.sha256(candidate.read_bytes()).hexdigest())