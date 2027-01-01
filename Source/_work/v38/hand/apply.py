import bpy,numpy as np,math
from mathutils import Euler
FING=[[78,54,63],[79,55,66],[74,53,64],[79,48,52]]
TH=[[4,-7,6],[23,0,-5],[36,0,0]]
def key_fist(s,frame,strength=1.0,sides='LR'):
    R=s.objects['RIG_FEMEND'];B=R.pose.bones
    for side in sides:
        sig=1 if side=='L' else -1
        for j,digit in enumerate(('Index','Middle','Ring','Pinky','Thumb')):
            for i,a in enumerate((FING+[TH])[j],1):
                x,y,z=a if j==4 else (a,0,0)
                pb=B['FK-Finger_'+digit+str(i)+'.'+side]
                pb.rotation_quaternion=Euler(tuple(math.radians(t)*strength for t in (x,y*sig,z*sig)),'XYZ').to_quaternion()
                pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=pb.name)
    s.frame_set(s.frame_current)
def apply(s):
    r=s.objects['RIG_FEMEND'];B=r.pose.bones
    report={'finger_angles':FING,'thumb_angles':TH,'sides':{}}
    for side in 'LR':
        o=s.objects['手掌与前臂.'+side];q=B['DEF-Wrist.'+side]
        dg=bpy.context.evaluated_depsgraph_get()
        R0=r.matrix_world@q.bone.matrix_local
        pivot=R0.translation
        axis=(R0.to_3x3()@__import__('mathutils').Vector((0,1,0))).normalized()
        group=o.vertex_groups.new(name='V38 · 腕侧缓冲.'+side)
        n=0
        for i,v in enumerate(o.data.vertices):
            t=(o.matrix_world@v.co-pivot).dot(axis)*1000.
            f=np.clip((40.-abs(t-1.))/28,0,1)
            if f>0:
                group.add([i],float(f*f*(3.-2*f)),'REPLACE');n+=1
        sub=o.modifiers[-1];assert sub.type=='SUBSURF'
        mod=o.modifiers.new('38 · 腕部压缩与体积补偿','CORRECTIVE_SMOOTH')
        mod.vertex_group=group.name;mod.factor=.45;mod.scale=.60;mod.iterations=2;mod.smooth_type='LENGTH_WEIGHTED';mod.use_pin_boundary=True
        mod.rest_source='ORCO'
        o.modifiers.move(len(o.modifiers)-1,len(o.modifiers)-2)
        a=r.convert_space(pose_bone=q,matrix=q.matrix,from_space='POSE',to_space='LOCAL').to_euler('XYZ')
        drv=mod.driver_add('factor').driver
        for k,ax in [('z','ROT_Z')]:
            u=drv.variables.new();u.name=k;u.type='TRANSFORMS';t=u.targets[0]
            t.id=r;t.bone_target=q.name;t.transform_type=ax;t.transform_space='LOCAL_SPACE';t.rotation_mode='XYZ'
        sg=1 if side=='L' else -1
        drv.expression=f'min(.45,max(0.,(z*{sg}-({sg*a.z:.9g})-.003)*2.3))'
        report['sides'][side]=dict(verts=n,driver=drv.expression)
    s.frame_set(s.frame_current)
    return report

