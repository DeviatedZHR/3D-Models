"""Local arm volume compensation, preserving the original rest mesh and rig."""
import numpy as np
def smooth(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)
def _read(data):
    p=np.empty((len(data),3),'f');data.foreach_get('co',p.ravel())
    return p.astype('d')*1000.
def _frame(arm,s):
    anchor,elbow=[np.asarray(arm.data.bones['DEF-'+b+'.'+s].head_local)*1000. for b in ('UpperArm_1','Forearm_1')]
    d=elbow-anchor;d/=np.linalg.norm(d)
    x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x)
    if s=='R':x*=-1.
    y=np.cross(x,d)*(1 if s=='L'else -1)
    return anchor,np.stack([x,y,d],axis=1)
def _write(o,key,delta):
    m=o.data;sk=m.shape_keys
    tmp=np.empty((len(key.data),3),'f');key.data.foreach_get('co',tmp.ravel())
    use=np.linalg.norm(delta,axis=1)>.0001
    tmp[use]+=delta[use]*.001
    key.data.foreach_set('co',tmp.ravel());sk.update_tag();m.update();o.update_tag()
    return int(use.sum())
def apply(sc,ob,k,inner=.35,outer=7.2):
    arm=next(t for t in sc.objects if t.type=='ARMATURE')
    o=ob['0972'];sk=o.data.shape_keys
    key=sk.key_blocks['V523_RelaxFit'];p=_read(sk.key_blocks[0].data);fit=_read(key.data)-p
    out={};delta=np.zeros_like(p)
    weights=np.array([sum(g.weight for g in t.groups if o.vertex_groups[g.group].name.startswith('DEF-UpperArm_')) for t in o.data.vertices])
    for s,pid in [('L','0938'),('R','0939')]:
        root,R=_frame(arm,s);x,y,h=((p-root)@R).T
        # In the A2 source pose the inner arc was pulled 22.7 mm outwards by
        # the old relaxed-arm key alone. Recover clearance on both sides,
        # keeping the compressed deltoid and elbow transitions independent.
        region=smooth((weights-.5)/.32)*smooth((57.-np.hypot(x,y))/10.)
        inside=region*smooth((h-34.)/44.)*smooth((160.-h)/40.)*smooth((12.-x)/27.)
        outside=region*smooth((h-40.)/57.)*smooth((162.-h)/48.)*smooth((x-4.)/28.)
        v=-inner*inside[:,None]*fit+outer*outside[:,None]*R[:,0]
        delta+=v
        if s=='L':
            # F73 to F110 blends RelaxFit into an independent left-arm hold.
            wave=sk.key_blocks.get('529 · 左臂保留垂放')
            if wave is not None:out['wave_changed']=_write(o,wave,v)
        out[s]={'peak_mm':float(np.linalg.norm(v,axis=1).max()),'vertices':int((np.linalg.norm(v,axis=1)>.0001).sum())}
    out['changed']=_write(o,key,delta)
    return out
