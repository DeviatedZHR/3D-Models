"""Locate high strains relative to nearby rest edges in both displacement layers."""
from groups import *
from geometry import skin
from supplement import edges,dist
def test(mode,c,frames):
    select(c,mode)
    model.A=site
    z=model.load()
    select(c,mode)
    b=model.decoded(c)
    t=z['collision'][0]
    p=z['p'];o=z['obj']
    for f in frames:
        i=f-1
        M=model.matrices(c,z)[i]
        raw=skin(p,z['ids'],z['w'],M)
        for k in [946,940,944]:
            v=raw.copy()
            s=np.flatnonzero(o==k)
            e=edges(t[o[t[:,0]]==k]);L=dist(p,e);e=e[L>=1.];L=L[L>=1.]
            print('F%03d '%f,k,'vertices',len(s),'edges',len(e))
            for ids,d in b[i]:
                if o[ids[0]]!=k:continue
                model.apply(v,[(ids,d)])
                ratio=dist(v,e)/L
                i0=ratio.argmax()
                pair=e[i0]
                print(' count >2',int((ratio>2).sum()),'peak',round(ratio[i0],2),'L',round(L[i0],2),'at',pair-s[0],'rest',p[pair].round(1),'skin',raw[pair].round(1),'target',v[pair].round(1),'n',len(ids))
                uniq,ix=np.unique(np.round(p[s],3),axis=0,return_inverse=True)
                low=np.full_like(uniq,np.inf)
                high=np.full_like(uniq,-np.inf)
                np.minimum.at(low,ix,v[s]);np.maximum.at(high,ix,v[s])
                gap=np.linalg.norm(high-low,axis=1)
                print(' gap',round(gap.max(),3),'count>1',int((gap>1).sum()))
if __name__=='__main__':test('V46',main[0],[int(x)for x in sys.argv[1:]] or [107])

