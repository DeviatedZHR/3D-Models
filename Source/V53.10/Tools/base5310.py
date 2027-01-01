import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
T=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(T/'Tools'),str(T.parent/'V53.9/Tools')]
from base539 import *
R10=Path(__file__).resolve().parents[1];U10=R10/'Temp';A10=R10/'Audit';O10=R10/'Review'
p10=R10/'Blender/基石少女-V53.10-贴合与全身形变.blend'
def original():
 assert hashlib.sha256(p9.read_bytes()).hexdigest()=='1a686f20915d3cf6bee376065d7c2d5b3859773ed694b77a9c5e9a46fe5931f0'
 return begin(p9,'W2')
if __name__=='__main__':
 s,oo,src=original()
 print([(sc.name,sc.get('trial'),len(sc.objects),sc.frame_current) for sc in B.scenes],flush=True)
 activate(s,171);dg=C.evaluated_depsgraph_get()
 for n,o in oo.items():
  p,t=geom(o,dg)
  if not len(p):continue
  if max(p[:,2])<1095 or min(p[:,2])>1410:continue
  print(n,o.name,len(p),p.min(0).round(),p.max(0).round(),len(o.data.vertices),[m.name for m in o.modifiers]if n in ('0940','Dress') else '',flush=True)
 oo0=parts(oo,dg,['Dress','0972','0940'])
 for n in ('Dress','0940'):
  v,f,mp=indexed(oo[n],dg);print(n,len(v),len(f),len(mp),np.unique(mp).size)
  tr=tree(*oo0['0972' if n=='Dress'else 'Dress'])
  close=np.array([tr.find_nearest(p)[0][:] for p in v])
  np.savez(U10/(n+'.npz'),v=v,t=f,mp=mp,close=close)
 print([ (o.name,len(o.data.bones))for o in s.objects if o.type=='ARMATURE'])

