"""Local-space anatomical relief for the upper limbs of V53.2-R1. F000 millimetres.
The reference profiles guide broad width only. No vertex or texture transfer.
"""
import numpy as np

def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-9)
def ramp(t,a,b):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)
def g(t,centre,width): return np.exp(-((t-centre)/width)**2)
def frame(a,b):
    z=unit(b-a);x=unit(np.cross(z,[0.,1.,0.]))
    return np.stack([x,np.cross(x,z),z],axis=1)
def refine(p,edge,j):
    # Use a mirrored rest coordinate system, and taper strictly inside the deltoid.
    sign=np.where(p[:,0]>0,1.,-1.)
    q=p.copy();q[:,0]=abs(q[:,0])
    shoulder,elbow,wrist,hand=j
    axes=frame(elbow,wrist)
    u,v,t=((q-elbow)@axes).T
    armcoord=(q-shoulder)@unit(elbow-shoulder)/np.linalg.norm(elbow-shoulder)
    mask=ramp(armcoord,.28,.50)*ramp(q[:,0],144,166)*ramp(np.hypot(u,v),69,47)
    # Match the reference's forearm bulge and medial taper, without translating the joint.
    uu=u-np.interp(t,[-150,-90,-55,-10,0,60,140,200,245],[6,1,-1,0,1,5.5,5.5,8,7])
    vv=v-np.interp(t,[-150,-90,-55,-10,0,60,140,200,245],[-12,3,5,5,5,3,3,3,3])
    rad=np.maximum(1.,np.hypot(uu,vv));x=uu/rad;y=vv/rad
    inner=ramp(x,.10,-.98);outer=ramp(x,-.10,.98)
    front=ramp(y,-.02,-.97);back=ramp(y,.02,.97)
    du=-(.5-.5*x)**1.55*(5.93*g(t,49,41)+3.91*g(t,126,65)+1.46*g(t,204,36))
    du*=1.-.86*ramp(t,84.,135.)*(1.-ramp(t,168.,221.))
    du+=1.17*x*g(t,-92,35)+.76*x*g(t,-38,38)+.18*outer*g(t,140,30)
    du-=outer*(.63*g(t,82,51)+3.31*g(t,211,30)+1.68*g(t,236,16))
    dv=-y*(.59*g(t,65,49)+1.22*g(t,212,31)+1.01*g(t,-86,58)+.42*g(t,-29,24))
    # Soft biceps and triceps. A shallow diagonal cubital crease and round olecranon.
    d=(1.32*g(t,-83,46)-1.19*g(t,-5-6*x,12))*front
    d+=(.91*g(t,-62,44)-.34*g(t,-27,14)+2.02*g(t,1,12)*g(x,.08,.52))*back
    d+=.91*g(t,-4,11)*(inner+outer)-.52*g(t,11,11)*outer
    # Brachioradialis arcs into a tapered forearm. Styloid processes flank the wrist.
    d+=1.12*g(t,59,47)*g(x,.63-.004*t,.43)*front
    d+=.95*g(t,76,61)*g(x,-.44+.0023*t,.42)*back
    d-=.58*g(t,114,58)*g(x,-.13+.002*t,.24)*front
    d+=.88*g(t,226,11)*back+1.11*g(t,236,10)*front
    d-=.62*g(t,244+3*y,7)*inner
    delta=np.column_stack([du+x*d,dv+y*d,np.zeros(len(x))])@axes.T
    delta*=((1.-ramp(t,229.,253.))*mask)[:,None]
    # Dorsal metacarpal ridges grow into knuckles. The palm has a central hollow.
    palm=frame(wrist,hand);a,b,h=((q-wrist)@palm).T
    visible=ramp(q[:,0],345.,381.)*ramp(h,-10.,10.)
    dorsal=ramp(a,2.,12.);volar=ramp(a,4.,-5.)
    dp=volar*(.96*g(h,42,18)*g(b,6,13)-1.18*g(h,31,15)*g(b,-13,10)-.83*g(h,37,20)*g(b,19,8))
    dp+=.68*volar*g(h,60+0.14*b,4)*g(b,6,21)
    dp-=.51*dorsal*g(h,13,7)*g(b,-10,8)
    for yc,z0,z1,z2,end,sl in [(-15,67,93,111,126,.17),(1,69,98,115,131,.25),(16,66,91,109,125,.32),(28,63,83,99,112,.21)]:
        # Finger paths are evaluated in oblique palm coordinates, along their fan.
        yy=yc*(.63+.37*ramp(h,10,70))+.4
        dp+=dorsal*(.56*g(h,42,23)*g(b,yy,4.4)+1.05*g(h,z0,6.9)*g(b,yy,5.2))
        middle=yc+.105*np.maximum(h-72,0)*(yc>0)+sl*np.maximum(h-z2+6,0)
        centre=np.interp(h,[78,100,115,130],[9.6,12.0,14.4,20.8])-3.*(yc==16)-7.6*(yc==28)
        face=ramp(a-centre,0.,3.6);pad=ramp(a-centre,0.,-3.4)
        dp+=g(b,middle,4.0)*((.49*face+.36*pad)*(g(h,z1,3.9)+.8*g(h,z2,3.2))-.35*pad*g(h,end-7,4.9))
        # Low rounded terminal plate on the existing distal loops.
        dp+=face*g(b,middle,3.3)*(.37*g(h,end-6.,4.5)-.18*g(h,end-11.,2.1))*ramp(h,end-1.,end-4.)
    dp-=.52*g(a,-17,7)*g(h,55,5)*g(b,-33,8)
    dp+=.39*g(a,-22,5)*g(h,72,6)*g(b,-42,7)
    delta+=((dp*visible)[:,None]*palm[:,0])
    delta[:,0]*=sign
    # One neighbour pass attenuates sampling noise without shrinking mesh volume.
    i,l=edge.T;I=np.r_[i,l];J=np.r_[l,i]
    avg=np.zeros_like(q);np.add.at(avg,I,delta[J]);avg/=np.maximum(1,np.bincount(I,minlength=len(q)))[:,None]
    delta+=.20*(avg-delta)
    delta[(armcoord<.28)|(q[:,0]<144)]=0.
    return delta

def apply(sc,ob):
    m=ob['0972'].data
    p=np.empty((len(m.vertices),3),'f')
    m.shape_keys.key_blocks[0].data.foreach_get('co',p.ravel())
    edge=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',edge.ravel())
    arm=next(a for a in sc.objects if a.type=='ARMATURE')
    j=np.array([arm.pose.bones['DEF-'+b+'.L'].head[:]for b in ('UpperArm_1','Forearm_1','Wrist','Finger_Middle1')])*1000.
    dx=refine(p.astype('d')*1000.,edge,j)
    for key in m.shape_keys.key_blocks:
        key.data.foreach_get('co',p.ravel());p+=dx*.001
        key.data.foreach_set('co',p.ravel())
    # Local compression under a raised sleeve at the outer biceps. No alteration of wrist or fingers.
    for side,sg in [('L',1),('R',-1)]:
        key=ob['0972'].shape_key_add(name='V533 · 上臂抬举收束 '+side,from_mix=False)
        m.shape_keys.key_blocks[0].data.foreach_get('co',p.ravel())
        weight=(1-ramp(p[:,0]*sg,.226,.273))*ramp(p[:,0]*sg,.111,.157)
        p-=dx*(.00086*weight[:,None])
        key.data.foreach_set('co',p.ravel())
        dr=key.driver_add('value').driver;dr.type='SCRIPTED'
        for nm,bone in [('s','UpperArm_1'),('e','Forearm_1')]:
            v=dr.variables.new();v.name=nm;v.type='TRANSFORMS';t=v.targets[0];t.id=arm
            t.bone_target='DEF-'+bone+'.'+side;t.transform_type='LOC_Z';t.transform_space='WORLD_SPACE'
        dr.expression='smoothstep(0.04,0.135,e-s)'
    m.shape_keys.update_tag();m.update()
    length=np.linalg.norm(dx,axis=1)
    return dict(changed=int((length>.001).sum()),max_mm=round(float(max(length)),4),mean_mm=round(float(length[length>.001].mean()),4))
