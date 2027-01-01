from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]/'Temp';q=np.load(P/'collarFormalB1.npz');v=q['collar'];f=np.load(P/'collarraw.npz')['0937f']
for angle,el in [(70,43),(70,40),(68,43),(68,41),(70,38),(72,45)]:
 az,e=np.radians([angle,el]);d=np.array([np.sin(az)*np.cos(e),-np.cos(az)*np.cos(e),np.sin(e)])
 x=np.array([np.cos(az),np.sin(az),0.]);U=np.stack((x,np.cross(d,x),d)).T
 pts=np.stack(np.meshgrid(np.arange(-82.5,-77,.1),np.arange(-82.3,-80,.1)),2).reshape(-1,2)
 pts=np.c_[pts,(pts[:,0]+79)*.9+1313.49]
 values=[]
 for j in range(10):
  V=v.copy();V[129,1]+=j;tr=V[[129,133,132]]@U
  w=np.c_[(pts@U)[:,:2],np.ones(len(pts))]@np.linalg.inv(np.c_[tr[:,:2],np.ones(3)])
  values.append(round(w[:,2].min(),3))
 print(angle,el,values)

