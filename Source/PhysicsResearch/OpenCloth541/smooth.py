"""Low-pass the contact envelopes and export compact correction data."""
from proxy import *
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
import sys
def create(name='guard',factor='1.05'):
 d=dict(np.load(T/'fit.npz'));c=d['coeff'];x=d['features'];ids=d['ids']
 a=gaussian_filter1d(maximum_filter1d(c,3,axis=0),1.04,axis=0,mode='nearest')*float(factor)
 coeff=np.maximum(c,a)
 delta=np.einsum('ij,jkl->ikl',coeff,x[:,ids,:]).astype('f')
 np.savez(T/(name+'.npz'),delta=delta,ids=ids,coeff=coeff,basis=x[:,ids,:],start=0,end=171)
 print('maxima',coeff.max(0).round(3),'n',len(ids),'active',np.flatnonzero(coeff.max(1)>0),'elapsed',d['seconds'])
if __name__=='__main__':create(*sys.argv[1:])