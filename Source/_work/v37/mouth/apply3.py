"""V37. Procedural controls for existing facial skeleton, local shape keys on the original face."""
import bpy
import numpy as np
KEYS=('smile','joy','surprise','puzzled','focus','aa','ee','oh')

def apply(s,ctrl):
    face=s.objects['S_actor_endminf_face_01_lod0']
    rig=s.objects['RIG_FEMEND_HEAD']
    W=np.array(face.matrix_world)
    basis=face.data.shape_keys.key_blocks[0]
    pts=np.array([x.co[:] for x in basis.data])
    world=(pts@W[:3,:3].T+W[:3,3])*1000
    brow=np.array(sorted({i for f in face.data.polygons if f.material_index==5 for i in f.vertices}))
    lips=np.where((abs(world[:,0])<27)&(abs(world[:,2]-1453)<19)&(world[:,1]<-46))[0]
    report=dict(shape_keys={},bone_drivers={},brow_count=len(brow),mouth_count=len(lips))
    # Delineate the stock tongue, oral lining and teeth without changing UV or vertex indices.
    assert len(pts)==2537
    tooth_top=set(range(6,68))|set(range(189,201))|set(range(317,362))
    tooth_bottom=set(range(201,317))
    tongue=set(range(6))|set(range(68,113))|set(range(1781,1824))
    cavity=set(range(113,189))
    for label,indices,col in [('Palate',cavity,(.090,.015,.034)),('Tongue',tongue,(.46,.105,.13)),('Enamel',tooth_top,(.80,.63,.60)),('Lower enamel',tooth_bottom,(.30,.09,.11))]:
        mat=bpy.data.materials.new('V37 · '+label);mat.use_nodes=True
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        sh=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        sh.inputs['Base Color'].default_value=(*col,1)
        sh.inputs['Roughness'].default_value=.70
        sh.inputs['Specular IOR Level'].default_value=.07
        sh.inputs['Emission Color'].default_value=(*col,1)
        sh.inputs['Emission Strength'].default_value=.74
        mat.diffuse_color=(*col,1)
        j=len(face.data.materials);face.data.materials.append(mat)
        for f in face.data.polygons:
            if f.material_index==0 and set(f.vertices)<=indices:f.material_index=j
        report[label]=sum(f.material_index==j for f in face.data.polygons)
    def driver(fcurve,coef):
        dr=fcurve.driver;dr.type='SCRIPTED';terms=[]
        for i,(name,num) in enumerate(zip(KEYS,coef)):
            if not num:continue
            var=dr.variables.new();var.name='v'+str(i);var.type='SINGLE_PROP'
            var.targets[0].id=ctrl;var.targets[0].data_path='["'+name+'"]'
            terms.append(f'{num:.9g}*{var.name}')
        dr.expression='min(1,max(-1,'+'+'.join(terms)+'))'
    # Keep native jaw, lip lining, teeth and tongue; preserve rest offsets.
    for name,mm in {
        'JawOpen':          [0,-2.0,-1.6,0,0,-3.6,-0.9,-2.3],
        'LipControlTop':    [0,-1.65,-1.1,0,0,-1.6,-0.95,-1.2],
        'LipControlBottom': [0,-5.15,-3.6,0,0,-6.6,-2.15,-4.25]
    }.items():
        b=rig.pose.bones['ACT-'+name]
        d=b.driver_add('location',2)
        driver(d,np.array(mm)*.001)
        report['bone_drivers'][b.name]=mm
    for slot,name in enumerate(KEYS):
        k=face.shape_key_add(name='V37 · '+name+' · Brows & lips',from_mix=False)
        ds=np.zeros_like(world)
        x,y,z=world[brow].T
        t=np.clip((abs(x)-19)/55,0,1)
        arch=4*t*(1-t)
        dz=[.9+1.1*arch,.95+2*arch,3.6+2.0*arch,
            np.where(x<0,4.0-3*t+1.25*arch,-2.2+3.9*t),
            -4.45+6.4*t,.3*arch,.1*arch,.4*arch][slot]
        ds[brow,2]=dz
        ds[brow,1]=-abs(dz)*.14
        x,y,z=world[lips].T
        w=np.clip((26-np.abs(x))/14,0,1)*np.clip((18-np.abs(z-1453))/14,0,1)*np.clip((-y-46)/13,0,1)
        w=w*w*(3-2*w)
        u=np.clip(abs(x)/11.4,0,1)
        c=u*u*(2-u)
        ds[lips,2]=w*c*np.array([1.8,2.25,-2.7,-1.65,-2.3,-1.3,.25,-2.4])[slot]
        if slot==3:ds[lips,2]+=w*c*np.sign(x)*1.05
        ds[lips,0]=w*x*np.array([.10,.21,-.37,-.025,-.04,.015,.23,-.39])[slot]
        ds[lips,1]=w*c*np.array([.4,.65,-1.4,0,0,0,.65,-1.8])[slot]
        # Compensate lip-line centre crossover of the stock line joint when the mandible lowers.
        if slot in (1,2,5,6,7):
            top,low,tt,end,up,down={
                1:(.45,-7.6,-7.2,2.1,1.,-7.05), 2:(1.4,-6.5,-8.6,-3.85,.58,-5.36),
                5:(.5,-10.4,-9.3,-4.5,.65,-9.23), 6:(.1,-4.0,-5.3,.5,.6,-2.98),
                7:(1.4,-7.6,-8.9,-4.55,.48,-6.35)
            }[slot]
            for group,zshift in ((tooth_top,top),(tooth_bottom,low),(tongue,tt)):
                ii=list(group);ds[ii]=0;ds[ii,2]=zshift
            line=np.arange(1481,1515)
            sign=np.where(line<1498,1.,-1.)
            ds[line,0]+=sign*np.maximum(0,1-abs(world[line,0])/11.3)*(-down)*.166
            ds[line,2]+=np.clip(1-abs(world[line,0])/10,0,1)*.07
            if slot in (2,5,7):
                rim=np.arange(1481,1515)
                u=np.clip(abs(world[rim,0])/11.65,0,1)
                ds[rim,2]+=np.array([0,0,2.0,0,0,.1,0,2.05])[slot]*(u**2.65)
                if slot in (2,7):
                    # A rounded oral opening retains the upper / lower corner controls.
                    factor=np.array([max(0,min(1,sum(g.weight for g in face.data.vertices[i].groups if face.vertex_groups[g.group].name.startswith('DEF-Lip_Lower'))*1.28)) for i in lips])
                    v=np.clip(abs(world[lips,0])/11.65,0,1)
                    ds[lips,2]+=2.2*w*(v**1.62)*factor
                    ds[lips,2]-=1.32*w*(v**1.62)*(1-factor)
                    ds[rim,2]-=1.65*u**2.6
                    ds[rim,1]+=.35*u
                if slot==5:
                    ds[rim,0]+=1.0*sign*u
                    ds[rim,2]+=1.6*u**2.2
                ds[rim,1]+=np.clip(.15-u,0,1)
            # Preserve cheek support and prevent lip-liner dips near the corners.
        delta=(ds*.001)@np.linalg.inv(W[:3,:3]).T
        k.data.foreach_set('co',(pts+delta).astype('f').ravel())
        driver(k.driver_add('value'),[int(i==slot) for i in range(len(KEYS))])
        report['shape_keys'][name]=k.name
    bpy.context.view_layer.update()
    return report
