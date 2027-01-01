"""Rest-space pressure field shared by nearby layers. Interpolate on sparse support nodes."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from pose import length,apply,blur
def kernels(p,r):
 # Compact Wendland weights (C2). Map to and from material centres; seams receive identical impulses.
 _,idx=np.unique(np.rint(p/(r*.64)),axis=0,return_index=True)
 q=p[idx]
 a=cKDTree(p).sparse_distance_matrix(cKDTree(q),r*2.7,output_type='coo_matrix')
 x=a.data/(r*2.7);a.data=(1-x)**4*(1+4*x)
 a=a.tocsr()
 def norm(w):return w.multiply(1/np.maximum(np.asarray(w.sum(1)),1.e-16)).tocsr()
 return norm(a.T),norm(a)
def spread(k,d,power=.5,s=.74):
 u,v=k
 mag=(length(d)+.002)**power
 from scipy.ndimage import gaussian_filter1d
 num=apply(u,d*mag[...,None]);den=(u@mag.T).T
 return blur(apply(v,num/den[...,None]),s)

