import numpy as np,shapely as sh
def intersects(t,pair):
 a,b=pair
 def sat(p,q):
  e=np.roll(p,-1,axis=1)-p
  d=q[:,None]-p[:,:,None]
  ax=(e[:,:,None,0]*d[:,:,:,1]-e[:,:,None,1]*d[:,:,:,0])
  return (ax.max(2)>1.e-15).all(1)
 return sat(t[a],t[b])&sat(t[b],t[a])
def pairs(t):
 boxes=sh.box(*t.min(1).T,*t.max(1).T)
 i,j=sh.STRtree(boxes).query(boxes)
 keep=i<j
 i,j=i[keep],j[keep]
 print('pairs',len(i),flush=True)
 hits=[]
 for k in range(0,len(i),40000):
  p=np.array([i[k:k+40000],j[k:k+40000]])
  hits.append(p[:,intersects(t,p)])
 return np.concatenate(hits,1)
if __name__=='__main__':
 t=np.load('Temp/uvtri.npy')
 out=pairs(t);print(out.shape,out[:,:15])
 np.save('Temp/uvpairs.npy',out)
