import sys,os
from pathlib import Path
R=Path(__file__).resolve().parents[1];U=R/"Temp";A=R/"Audit"
sys.path[:0]=[str(R/"Tools"),str(R.parent/"V53.8/Tools")]
from ctx538 import *
R9=Path(__file__).resolve().parents[1];U9=R9/'Temp';A9=R9/'Audit';O9=R9/'Review'
p9=R9/'Blender/基石少女-V53.9-贴身衣层与动作校准.blend'
def get():
 assert hashlib.sha256(p8.read_bytes()).hexdigest()=='066ccddff2a7463fdc9e02b5a698c6266a73c212bc369d4251be4a678d18849b'
 return begin(p8,'W1')
def calc(obj,save=False):
 results={}
 for lab,inner in [('Dress','0972'),('0940','Dress')]:
  t=tree(*obj[inner]);v,f=obj[lab]
  x,y,z=v.T;x=abs(x)
  where={'all':(z>1095)&(z<1340)&(x<132),'front':(x<97)&(y<-73)&(z>1150)&(z<1320),'side':(x>=97)&(x<=140)&(y<-10)&(z>1130)&(z<1310),'back':(x<107)&(y>0)&(z>1130)&(z<1345),'neck':(x<64)&(y<-36)&(z>1320)&(z<1400)}
  d=np.array([t.find_nearest(p)[3]for p in v]);results[lab]={n:np.percentile(d[w],[0,50,90,100]).round(2).tolist() for n,w in where.items() if w.any()}
  if save:
   np.savez(U9/('orig'+lab+'.npz'),v=v,f=f,d=d,b=np.array([t.find_nearest(p)[0][:]for p in v]))
 return results
if __name__=='__main__':
 sc,oo,src=get()
 for f in [0,171,37,130]:
  activate(sc,f);dg=C.evaluated_depsgraph_get();obj=parts(oo,dg,['0972','Dress','0940'])
  print(f,calc(obj,f==0),flush=True)
  if f==0:
   for name in ['0972','Dress','0940']:
    print(name,oo[name].matrix_world)
   g=B.node_groups.new('NodeCheck','GeometryNodeTree')
   for n in ['GeometryNodeProximity','GeometryNodeBlurAttribute','GeometryNodeObjectInfo','GeometryNodeSampleNearestSurface']:
    t=g.nodes.new(n);print(n,[(i.name,i.type)for i in t.inputs],[(i.name,i.type)for i in t.outputs])

