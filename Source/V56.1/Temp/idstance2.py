"""Knee pole clearance in the character frame. Retains lengths, root motion and both ankle transforms."""
def correct_stance(d,rig):
    import numpy as np
    if not all(k in d for k in ('KL','KR','thighL','thighR','shinL','shinR')):return d
    def norm(v):return np.linalg.norm(v,axis=-1)
    def dot(v,w):return np.sum(v*w,axis=-1,keepdims=True)
    def unit(v):return v/np.maximum(norm(v)[...,None],1.e-12)
    gap=d['KL']-d['KR']
    width=norm(rig['legL'][0]-rig['legR'][0])*.78
    
    # The knee is restricted to a circle perpendicular to the hip-ankle line.
    # Use the lateral derivative of that circle as a leverage estimate.
    parts=[]
    for s,sg in [('L',1.),('R',-1.)]:
        a,b,c,_=rig['leg'+s]
        A,B=norm(b-a),norm(c-b)
        K=d['K'+s]
        H=K-A*d['thigh'+s]
        F=K+B*d['shin'+s]
        axis=unit(F-H)
        ray=K-H-axis*dot(K-H,axis)
        tangent=np.cross(ray,axis)*sg
        lift=np.clip(d.get('flight'+s,np.zeros(len(K)))/.04,0.,1.)
        weight=.6+.4*lift*lift*(3.-2.*lift)
        parts.append((s,A,B,K,H,F,ray,tangent,np.maximum(0.,sg*tangent[:,0]),weight))
    deficit=np.maximum(0.,width-norm(gap))
    denom=sum(v*v*w for *_,v,w in parts)
    # Smooth lookahead with finite support. Broadening the pole rotation in
    # angle space prevents one-frame knee pops without sliding a planted shoe.
    for s,A,B,K,H,F,ray,tangent,v,w in parts:
        raw=np.minimum(.46,deficit*v*w/np.maximum(denom,1.e-10))
        sg=1 if s=='L' else -1
        excess=np.maximum(0.,-sg*(K-H)[:,0]-.063)
        fallback=np.minimum(np.maximum(excess/np.maximum(v,.025),0.),.59)
        raw=np.maximum(raw,fallback)
        smooth=raw.copy()
        for i in range(1,min(9,len(K))):
            q=np.exp(-.5*(i/2.45)**2)
            smooth[i:]=np.maximum(smooth[i:],raw[:-i]*q)
            smooth[:-i]=np.maximum(smooth[:-i],raw[i:]*q)
        angle=smooth[:,None]
        M=K+ray*(np.cos(angle)-1.)+tangent*np.sin(angle)
        active=(angle>0)
        d['K'+s]=M
        d['thigh'+s]=np.where(active,(M-H)/A,d['thigh'+s])
        d['shin'+s]=np.where(active,(F-M)/B,d['shin'+s])
        assert norm((M-H)/A).max()<1.000005 and norm((F-M)/B).max()<1.000005
        assert norm(H+A*d['thigh'+s]+B*d['shin'+s]-F).max()<1.e-6
    return d
