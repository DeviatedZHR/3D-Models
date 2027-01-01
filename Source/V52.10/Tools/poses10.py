"""Diagnostic FK poses for V52.10. Millimetre checks, pelvis motion on Root.
Any pose with knee flexion has two-bone foot targets; in-betweens are not a solved gait.
"""
import bpy
from math import radians,sqrt
from mathutils import Vector,Matrix,Quaternion
I=Matrix.Identity(3)
def rot(a,axis='X'): return Matrix.Rotation(radians(a),3,axis)
def aim(v,d):return Vector(v).normalized().rotation_difference(Vector(d).normalized()).to_matrix()
def legshape(hip,knee,ank,target,root):
    # Planar two-link solve. Preserve sagittal-plane offsets and boot orientation.
    a=knee-hip;b=ank-knee;p=target-root-hip
    L=sqrt(a.y*a.y+a.z*a.z);M=sqrt(b.y*b.y+b.z*b.z)
    e=Vector((0,p.y,p.z));d=e.length
    assert abs(L-M)<d<L+M+1e-6,(L,M,d)
    e.normalize()
    t=(L*L-M*M+d*d)/(2*d)
    u=e*t+Vector((0,e.z,-e.y))*sqrt(max(0,L*L-t*t))
    u.x=a.x
    return aim(a,u),aim(b,p-u)
def add(sc):
    C=bpy.context
    if C.window.scene!=sc:C.window.scene=sc
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    bs=arm.pose.bones
    sc.frame_end=170
    def rest(n):return bs[n].bone.head_local.copy()
    def mat(n):return bs[n].bone.matrix_local.to_3x3().normalized()
    def frame(f):sc.frame_set(f);C.view_layer.update()
    def snap(n):return (bs[n].rotation_quaternion.copy(),bs[n].location.copy())
    bones=[p.name for p in bs if p.name=='Root' or p.name.startswith(('DEF-','Drape_'))]
    # Preserve existing shape animations. Hold neutral endpoint in the new pose block.
    keys=[]
    for o in sc.objects:
        if o.type=='MESH' and o.data.shape_keys:
            keys.extend(k for k in o.data.shape_keys.key_blocks if k.name.startswith(('529 ·','V523_RelaxFit')))
    snapshots={}
    for f in [0,1,109]:
        frame(f);snapshots[f]=({n:snap(n) for n in bones},[k.value for k in keys])
    frame(0)
    previous={n:snapshots[109][0][n][0] for n in bones}
    targets={}
    for f,label in [(109,None),(110,'A 字复位'),(120,'屈肘'),(130,'前交臂'),(140,'迈步'),(150,'屈膝'),(160,'坐姿'),(170,'垂臂')]:
        base=109 if f==109 else 1 if f==170 else 0
        state,vals=snapshots[base];state=dict(state)
        changed=f in (120,130,140,150,160)
        roll={120:0,130:3,140:-2,150:14,160:7}.get(f,0)
        # Center of mass translates backward on knee flexion.
        hip0=rest('DEF-Thigh_1.L');kn0=rest('DEF-Knee_1.L');ank0=rest('DEF-Foot.L')
        drop=(hip0.z-ank0.z)-(ank0-kn0).length-.014
        root=Vector({140:(0,.002,-.033),150:(0,.140,-.161),160:(0,.136,-drop)}.get(f,(0,0,0)))
        def put(n,v,parent=I,delta=None):
            m=mat(n)
            state[n]=((m.transposed()@parent.transposed()@v@m).to_quaternion(),m.transposed()@parent.transposed()@delta if delta is not None else Vector())
        if changed:
            put('Root',I,I,root)
            spine=rot(0)
            rib=rot(roll*.60)@rot(3 if f==140 else 0,'Z')
            chest=rot(roll)@rot(6 if f==140 else 0,'Z')
            neck=rot(roll*.5)
            for n,v,par in [('Spine',spine,I),('RibCage',rib,spine),('Chest',chest,rib),('Neck',neck,chest),('Head',rot(roll*.24),neck)]:
                put('DEF-'+n,v,par)
            targets[f]={}
            for side,g in (('L',1),('R',-1)):
                N=lambda n:'DEF-'+n+'.'+side
                h,k,a=[rest(N(n))for n in ('Thigh_1','Knee_1','Foot')]
                offset=Vector((0,({140:-g*.173,160:-.194}).get(f,0),0))
                dst=a+offset;targets[f][side]=list(dst*1000)
                if f>=140:
                    T,K=legshape(h,k,a,dst,root)
                    put(N('Thigh_1'),T,spine);put(N('Knee_1'),K,T);put(N('Foot'),I,K)
                    # Advect existing skirt helpers around the hip rather than the seam.
                    # This analytical follow is shared by all four candidates.
                    for n in bones:
                        if not ((n.startswith('Drape_') and n.endswith('_1')) or n.startswith('DEF-clothes_yifu')):continue
                        p=rest(n)
                        if (p.x>=0)!=(g>0):continue
                        gain=(1.0 if p.y<-.035 else (.86 if p.y<.05 else .65))
                        if f==140:gain*=.84
                        R=I.to_quaternion().slerp(T.to_quaternion(),gain).to_matrix()
                        put(n,R,spine,(R-I)@(p-h))
                UA,FA,WR=[N(n) for n in ('UpperArm_1','Forearm_1','Wrist')]
                upper=rest(FA)-rest(UA);lower=rest(WR)-rest(FA)
                # Keep space between forearms and the chest, and stagger their heights.
                uv,fv={
                    120:((g*.52,-.1,-.90),(-g*.13,-.95,.32)),
                    130:((g*.43,-(.81 if g>0 else .96),-(.52 if g>0 else .06)),(-g*.78,-.86,(-.20 if g>0 else .20))),
                    140:((g*.56,.40*g,-.88),(g*.36,.36*g-.32,-.87)),
                    150:((g*.48,-.82,-.43),(-g*.12,-.97,.12)),
                    160:((g*.75,-.22,-.86),(g*.09,-.90,-.37))
                }[f]
                S=chest@rot((-9 if f==130 else -3 if f==150 else 0)*g,'Z')
                U=aim(upper,uv)
                F=aim(U@lower,fv)@U
                put(N('Shoulder'),S,chest);put(UA,U,S);put(FA,F,U)
                W=aim(F@(rest(N('Finger_Middle1'))-rest(WR)),fv)@F
                put(WR,W,F)
                for finger,d in [('Index',4),('Middle',6),('Ring',8),('Pinky',10)]:
                    for j,k in enumerate([.7,1.,.67],1):put(N('Finger_'+finger+str(j)),rot(g*d*k,'Y'))
        for n,(q,l) in state.items():
            o=bs[n];o.rotation_mode='QUATERNION'
            if previous[n].dot(q)<0:q=-q
            previous[n]=q
            o.rotation_quaternion=q;o.keyframe_insert(data_path='rotation_quaternion',frame=f,group=n)
            if n=='Root' or n.startswith(('Drape_','DEF-Shoulder','DEF-clothes_yifu')):
                o.location=l;o.keyframe_insert(data_path='location',frame=f,group=n)
        if f!=109:
            for k,v in zip(keys,vals):
                k.value=v;k.keyframe_insert(data_path='value',frame=f)
        if label:sc.timeline_markers.new(label,frame=f)
    frame(1)
    return targets
