"""Continuous shoulder relief from the shoulder elevation and reach drivers.
Co-solve the sleeve, armhole and seam-strip UV copies in posed coordinates.
Use fixed native lengths in the dressed standing pose, without changing that pose.
"""
import numpy as np
from sleeve12 import mesh,points,frame,spin,lengths,clamp
names=['0937','0938','0939','0940','0943','0974']
gain={'外展上举':1.,'肩高展臂':1.,'双肩前伸':.7,'肘窝松量':.85}
def fit(rest,pose,edge,labels,label):
 ident=np.round(np.hstack((rest,pose)),2)
 _,first,i=np.unique(ident,axis=0,return_index=True,return_inverse=True)
 i=i.ravel();m=len(first)
 target=pose[first];point=rest[first];lab=labels[first]
 x,y,z=point.T;x=abs(x)
 reach=clamp((x-80)/24)*clamp((z-1120)/65)*clamp((254-x)/45)*clamp((1370-z)/46)
 reach*=clamp((110-np.abs(y))/35)
 if label=='肘窝松量':reach*=np.isin(lab,['0938','0939'])
 # Leave response room at thin pleat returns and the collar-join overlap.
 guard=[(122,0,1115,23)]
 if label=='外展上举':guard+=[(191,-12,1283,11),(131,62,1340,16)]
 if label=='双肩前伸':guard+=[(129,-72,1284,25),(120,-80,1335,27)]
 if label=='肘窝松量':guard+=[(187,-25,1170,34)]
 for r,s,h,w in guard:
  reach*=clamp((np.sqrt((x-r)**2+(y-s)**2+(z-h)**2)-w)/11.)
 cap=reach*np.where(lab=='0937',.15,np.where(lab=='0943',5.5,9.))
 e,f=np.unique(np.sort(i[edge],1),axis=0).T
 lens=lengths(point[e]-point[f]);mask=(lens>.15)&(cap[e]+cap[f]>.01)
 e=e[mask];f=f[mask];lens=lens[mask]
 def total(a):return np.stack([np.bincount(e,v,minlength=m)-np.bincount(f,v,minlength=m) for v in a.T],1)
 bound=lens*1.314+.025
 weights=np.clip(8./np.maximum(lens,.1),.45,2.5)
 spring=.035*weights
 deg=np.bincount(np.r_[e,f],weights=np.tile(weights+spring,2),minlength=m)
 alpha=.85/np.maximum(2.,deg)
 d=np.zeros_like(target)
 v0=target[e]-target[f]
 for t in range(160):
  diff=d[e]-d[f];v=v0+diff
  w=lengths(v)
  strain=(np.maximum(0.,w-bound)+np.minimum(0.,w-.78*lens)*.2)/np.maximum(.0001,w)
  grad=total(v*(strain*weights)[:,None]+diff*spring[:,None])
  d-=alpha[:,None]*grad+.002*d
  d*=np.minimum(1.,cap/np.maximum(.00001,lengths(d)))[:,None]
 return d[i]

def apply(sc,ob):
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 frame(sc,1)
 offs={};edge=[];labels=[];total=0
 for n in names:
  obj=ob[n];m=obj.data;l=len(m.vertices);offs[n]=slice(total,total+l)
  e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
  edge.append(e+total);labels.extend([n]*l);total+=l
 edge=np.concatenate(edge);labels=np.array(labels)
 coord=lambda:np.concatenate([points(mesh(ob[n]))for n in names])
 rest=coord();writes=[];report={}
 for label,f in [('外展上举',37),('肩高展臂',13),('双肩前伸',130),('肘窝松量',120)]:
  frame(sc,f);pose=coord();delta=fit(rest,pose,edge,labels,label)
  if label=='双肩前伸':
   # Preserve the existing 0943 strip as seam authority. When the arms
   # reach forward, let the coat-side edge follow its collar-side edge.
   # The left lapel needs a small inward reserve to clear the seam fold.
   p=pose[offs['0943']];d=delta[offs['0943']]
   for j in [66,70,18]:
    r=p[j]-p[j+1]
    w=lengths(r);w0=lengths(rest[offs['0943']][j]-rest[offs['0943']][j+1])
    d[j+1]=max(0.,1.-1.6*w0/w)*r*1.12
    if j!=18:d[j+1,1]+=2.2
  report[label]={}
  for n in names:
   if n in ['0974','0937']:continue
   o=ob[n];s=offs[n];M=spin(arm,o)
   iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.002)@M.transpose((0,2,1))
   b=np.einsum('ijk,ik->ij',iv,delta[s])
   b*=np.minimum(1.,16./np.maximum(.0001,lengths(b)))[:,None]*gain[label]
   for side,sgn in [('L',1),('R',-1)]:
    key=o.data.shape_keys.key_blocks.get('V5212 · '+label+' '+side)
    if key is None:continue
    d=b*(rest[s,0]*sgn>0)[:,None]
    writes.append((o,key,d))
    report[label][n+side]=round(float(lengths(d).max()),4)
 frame(sc,0)
 for o,key,d in writes:
  p=np.empty(d.shape,'f');key.data.foreach_get("co",p.ravel());p=p.astype(float)*1000.+d
  key.data.foreach_set('co',np.ascontiguousarray(p*.001,'f').ravel())
  o.data.shape_keys.update_tag();o.data.update()
 frame(sc,0)
 return report
