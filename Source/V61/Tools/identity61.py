"""V61 independent read-only comparison to V60-V2. Reuses V59's V34 mapping and hash definitions.
CLI -- W1 0 read [all] / -- SELF 0 read
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy, json, numpy as np, os, sys
base=Path(__file__).resolve().parents[1]
root=base.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=args[0] if args else 'W1'
parent=(root/'V60/Blender/基石少女-V60-V2.blend').resolve(strict=True)
control=target=='SELF'
candidate=parent if control else (Path(target) if target.lower().endswith('.blend') else base/('Temp' if target.startswith('D') else 'Blender')/('基石少女-V61-'+target+'.blend'))
candidate=candidate.resolve(strict=True)
assert candidate.suffix.lower()=='.blend'
tag='SELF' if control else 'W1' if target.lower().endswith('.blend') else target
first=4350
master=root/'基石少女-v34-三渲二材质.blend'
ep=root/'V42/Eyes'
report=base/'Temp'/'observer-control.json' if control else base/'Audit'/f'identity-{tag}.json'
prior=root/'V60/Audit'
baseline=json.loads((prior/'identity60-V2.json').read_bytes())
scan=json.loads((prior/'scan-V2.json').read_bytes())
clip=json.loads((prior/'build-V2.json').read_bytes())
assert len(scan)==528 and clip['sha256']==baseline['files_sha256']['V2']
B,C=bpy.data,bpy.context
neutral=[0,37,85,130,160,171]
extensive='all' in args
frames=sorted(set(baseline['legacy_world_frames'][::7]+neutral+[354,3833,4015,4162,4321]))
tests=sorted(set(list(range(first,4878,35))+[4350,4489,4502,4575,4613,4739,4827,4877]))
new=clip if control else json.loads((base/'Audit'/('build-'+tag+'.json')).read_bytes())
start=4350 if control else 4900
count=528 if control else int(new['performance']['count'])
end=start+count-1
assert set(new['cameras'])>={'face','full'} and count>1
hair = ['0538','0539','F1.SideLocks']
eyes = ['0010','0422','0423']
def sha(p):
    with p.open('rb') as stream:
        h = sha256()
        for block in iter(lambda:stream.read(2**20),b''): h.update(block)
    return h.hexdigest()
def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,allow_nan=False).encode()).hexdigest()
def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    assert not C.preferences.filepaths.use_scripts_auto_execute
    s = next(q for q in B.scenes if (q.name.startswith('01') if path==master else q.get('trial')=='B1'))
    C.window.scene = s
    s.frame_set(1 if path==master else 0)
    C.view_layer.update()
    return s
def buf(seq,key='co',n=3,dtype='f'):
    a = np.empty((len(seq),n),dtype=dtype)
    if a.size: seq.foreach_get(key,a.ravel())
    return a

def mesh(m):
    h = sha256(buf(m.vertices))
    for data,k,n in [(m.edges,'vertices',2),(m.polygons,'loop_start',1),(m.loops,'vertex_index',1),(m.polygons,'material_index',1)]:
        h.update(buf(data,k,n,'i'))
    keys = [] if not m.shape_keys else [(k.name,k.relative_key.name if k.relative_key else '',k.vertex_group,
                k.mute,k.slider_min,k.slider_max,sha256(buf(k.data)).hexdigest()) for k in m.shape_keys.key_blocks]
    for uv in m.uv_layers:
        h.update(uv.name.encode())
        h.update(buf(uv.uv,'vector',2))
    return h.hexdigest(),keys

def action(a):
    h = sha256()
    curves = keys = 0
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for f in bag.fcurves:
                    pts = f.keyframe_points
                    curves += 1
                    keys += len(pts)
                    h.update(digest([bag.slot_handle,f.data_path,f.array_index,f.extrapolation,f.mute,len(pts)]).encode())
                    for prop in ('co','handle_left','handle_right'): h.update(buf(pts,prop,2))
                    h.update(buf(pts,'interpolation',1,'i'))
    return h.hexdigest(),curves,keys

def tracks():
    rows = {}
    for o in B.all_ids:
        ad = getattr(o,'animation_data',None)
        if not ad or not ad.nla_tracks: continue
        for i,t in enumerate(ad.nla_tracks):
            rows[f'{o.id_type}/{o.name}/{i}'] = [t.name,t.mute,t.is_solo,ad.use_nla,
                [[st.action.name if st.action else '',st.frame_start,st.frame_end,st.action_slot_handle,
                  st.action_frame_start,st.action_frame_end,st.scale,st.repeat,st.blend_type,st.extrapolation,
                  st.blend_in,st.blend_out,st.mute,st.use_reverse,st.use_animated_influence,st.use_animated_time]
                 for st in t.strips]]
    return rows

def dependencies():
    ids = list(B.all_ids)
    norm = lambda p:os.path.normcase(os.path.normpath(bpy.path.abspath(str(p))))
    weak = Counter(norm(i.library_weak_reference.filepath) for i in ids if i.library_weak_reference and i.library_weak_reference.filepath)
    raw = Counter(norm(p) for p in bpy.utils.blend_paths(absolute=False,packed=False,local=False) if p)
    d = dict(libraries=[s.name for s in B.libraries],missing=sorted(i.name_full for i in ids if i.is_missing),
             linked=sorted(i.name_full for i in ids if i.library),external=dict(raw-weak),missing_groups=[],external_scripts=[],
             bad_images=[],auto_scripts=[t.name for t in B.texts if t.use_module])
    for t in list(B.node_groups)+[i.node_tree for i in ids if getattr(i,'node_tree',None)]:
        for node in t.nodes:
            if node.type=='SCRIPT' and node.mode=='EXTERNAL': d['external_scripts'].append(t.name)
            if node.type=='GROUP' and not node.node_tree: d['missing_groups'].append(t.name)
    images = {}
    for i in B.images:
        if i.source in ('GENERATED','VIEWER'): continue
        size,n = list(i.size),len(i.pixels)
        packed = [sha256(k.packed_file.data).hexdigest() for k in i.packed_files]
        if not (packed and min(size)>0 and n and all(np.isfinite(i.pixels[j]) for j in (0,n//2,n-1))): d['bad_images'].append(i.name)
        images[i.name] = [size,i.colorspace_settings.name,packed]
    return d,images

def evaluated(o):
    ob = o.evaluated_get(C.evaluated_depsgraph_get())
    m,M = ob.data,np.asarray(ob.matrix_world,'f')
    world = buf(m.vertices)@M[:3,:3].T + M[:3,3]
    assert np.isfinite(world).all()
    return world,m

def value(x):
    if x is None or isinstance(x,(int,float,bool,str)):return x
    if isinstance(x,bpy.types.ID):return [x.id_type,x.name]
    try:return [value(item) for item in x]
    except TypeError:return [type(x).__name__]

def material_data():
    # Compare shader layout independent of node editor positions and selection.
    # Embedded texture bytes, bindings and UV coordinates are checked separately.
    cache={}
    def tree(t):
        if t is None:return None
        if t in cache:return cache[t]
        cache[t]=t.name
        rows={}
        for n in t.nodes:
            sockets=[[(p.identifier,p.bl_idname,value(getattr(p,'default_value',None))) for p in group] for group in (n.inputs,n.outputs)]
            state={k:value(getattr(n,k)) for k in ('bl_idname','mute','operation','blend_type','data_type','interpolation','extension','projection','uv_map','attribute_name','image','use_clamp','is_active_output','vector_type','space','convert_from','convert_to') if hasattr(n,k)}
            if hasattr(n,'color_ramp'):
                ramp=n.color_ramp
                state['ramp']=[ramp.interpolation,ramp.color_mode,[(p.position,list(p.color)) for p in ramp.elements]]
            rows[n.name]=[state,sockets,tree(getattr(n,'node_tree',None))]
        links=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier,l.is_muted] for l in t.links)
        cache[t]=digest([rows,links])
        return cache[t]
    materials={m.name:digest([list(m.diffuse_color),m.metallic,m.roughness,m.use_backface_culling,m.surface_render_method,tree(m.node_tree)]) for m in B.materials}
    slots={o.name:[[a.link,a.material.name if a.material else None] for a in o.material_slots] for o in B.objects if o.type=='MESH'}
    return materials,slots

def inspect(path):
    s = load(path)
    d,images = dependencies()
    # The textile shader uses the active camera's pixels/mm. Compare all values
    # (including the driven sockets) with the same retained Q1 camera on both files.
    original_camera=s.camera
    bound=[(m,m.camera) for m in s.timeline_markers if m.camera]
    for m,_ in bound:m.camera=None
    setting=(s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=810,1080,100
    s.camera=B.objects['Q1 · 动态实测'];s.frame_set(0);C.view_layer.update()
    assert s.camera==B.objects['Q1 · 动态实测']
    print('material reference',path.name,s.camera.name,s.camera.data.ortho_scale,flush=True)
    materials,slots = material_data()
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=setting
    for m,c in bound:m.camera=c
    s.camera=original_camera;s.frame_set(0);C.view_layer.update()
    meshes = {o.name:mesh(o.data) for o in B.objects if o.type=='MESH'}
    rigs = {o.name:digest([(b.name,b.parent.name if b.parent else '',b.use_deform,np.array(b.matrix_local).tolist())
                           for b in o.data.bones]) for o in B.objects if o.type=='ARMATURE'}
    actions = {a.name:action(a) for a in B.actions}
    objs = {o.get('id524'):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.get('id524') in hair+eyes}
    assert set(objs)==set(hair+eyes)
    # Capture additional structure affecting head silhouette and control. Vertex groups
    # are intentionally scoped to the protected meshes so garment changes remain possible.
    head = {}
    for key,ob in objs.items():
        h = sha256()
        h.update(digest([g.name for g in ob.vertex_groups]).encode())
        weights = [(v.index,g.group,g.weight) for v in ob.data.vertices for g in v.groups]
        h.update(np.asarray(weights, dtype='<f8').tobytes())
        mods = [(md.name,md.type,md.show_viewport,md.show_render,
                 getattr(getattr(md,'object',None),'name',None),
                 getattr(getattr(md,'node_group',None),'name',None)) for md in ob.modifiers]
        head[key]=[h.hexdigest(),mods,[sl.name for sl in ob.material_slots]]
    data = dict(head=head,dependencies=d,images=images,materials=materials,material_bindings=slots,meshes=meshes,rigs=rigs,actions=actions,nla=tracks(),
                objects={o.name:o.type for o in B.objects},geometry_nodes=sorted(g.name for g in B.node_groups if g.type=='GEOMETRY'),
                protected_world={},samples={})
    # Confirm that nothing leaks from the new NLA strips onto the historic poses.
    rig=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
    extras='0001 0002 0003 0004 0005 0006 0007 0008 0612 0635 0658 0681 0704 0729 0752 0775 0798 0821 0948 0949 0950 0972 0940 Cascade Middle Turn'.split()
    legacy={n:next(o for o in s.objects if o.type=='MESH' and not o.hide_render and
                 (o.name=='K2 / '+n or o.name.startswith('K2 / '+n+'.'))) for n in extras}
    for key,prefix in [('Dress','B1 / Dress'),('Trim','S1 / ')]:
        legacy[key]=next(o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith(prefix))
    data['legacy_body_and_costume']={}
    for f in frames:
        s.frame_set(f)
        C.view_layer.update()
        r=rig.evaluated_get(C.evaluated_depsgraph_get())
        data['legacy_body_and_costume'][f'{f}/rig']=sha256(np.array([r.matrix_world]+[b.matrix for b in r.pose.bones],dtype='f')).hexdigest()
        for k,o in legacy.items():
            data['legacy_body_and_costume'][f'{f}/{k}']=sha256(evaluated(o)[0]).hexdigest()
        for k,o in objs.items():
            xyz,m = evaluated(o)
            h = sha256(xyz)
            h.update(buf(m.loops,'vertex_index',1,'i'))
            h.update(buf(m.polygons,'material_index',1,'i'))
            data['protected_world'][f'{f}/{k}'] = h.hexdigest()
            if f in neutral and k in eyes: data['samples'].setdefault(f,{})[str(int(k))] = xyz
    data['new_motion_samples']={}
    data['selection']=dict(scene=s.name,frame_end=s.frame_end,preview=[s.frame_preview_start,s.frame_preview_end],
                         use_preview=s.use_preview_range,fps=s.render.fps/s.render.fps_base)
    data['all_mods']={o.name:[(md.name,md.type,md.show_viewport,md.show_render,
                getattr(getattr(md,'object',None),'name',None),getattr(getattr(md,'node_group',None),'name',None))for md in o.modifiers]for o in B.objects if o.type=='MESH'}
    data['new_expr']={}
    data['all_pose']={}; data['hair_positions']={}
    data['max_camera_err']=data['max_gaze_err']=0.
    fulltest=False
    data['replay_count']=528 if fulltest else len(tests)
    for f in tests:
        s.frame_set(f)
        C.view_layer.update()
        dg=C.evaluated_depsgraph_get()
        item=scan[str(f)]
        for code,name in clip['cameras'].items():
            cam=B.objects[name].evaluated_get(dg)
            c0=item['cams'][code]
            q=np.array(cam.rotation_quaternion)
            v=max(np.max(np.abs(np.array(cam.location)-c0[0])),min(np.linalg.norm(q-c0[1]),np.linalg.norm(q+c0[1])),abs(cam.data.lens-c0[2]))
            data['max_camera_err']=max(float(v),data['max_camera_err'])
            assert cam.data.type=='PERSP' and abs(cam.data.sensor_height-36)<1.e-6 and cam.data.sensor_fit=='VERTICAL' and cam.data.shift_x==cam.data.shift_y==0.
        face=objs['0010'].data.shape_keys
        delta=max(abs(face.key_blocks[k].value-v) for k,v in item['keys'].items())
        data['max_gaze_err']=max(delta,data['max_gaze_err'])
        for k,o in legacy.items():
            data['legacy_body_and_costume'][f'{f}/{k}']=sha256(evaluated(o)[0]).hexdigest()
        sample={}
        for key,ob in objs.items():
            xyz,m=evaluated(ob)
            assert len(xyz)>0
            if key in hair:
                data['hair_positions'][f'{f}/{key}']=xyz
            else:
                sample[key]=sha256(xyz).hexdigest()
        data['new_motion_samples'][str(f)]=sample
        r=rig.evaluated_get(dg)
        mats=[np.asarray(r.matrix_world,dtype='f')]+[np.asarray(b.matrix,dtype='f')for b in r.pose.bones]
        data['all_pose'][str(f)]=sha256(np.asarray(mats,dtype='f')).hexdigest()
        for k in ('Blink','LookLeft','LookRight','LookUp','LookDown','Smile','Joy','LidArc','HappyLid'):
            data['new_expr'].setdefault(k,[]).append(float(face.key_blocks[k].value))
    if path==candidate:data['new_performance']=check_motion(s,rig,objs)
    print('inspected',path.name,len(meshes),'meshes,',len(actions),'actions',data['max_camera_err'],data['max_gaze_err'],flush=True)
    return data
def compare_eyes(samples):
    # V34 native, mapped face and unsubdivided lash cages. No eye vertices participate in fitting.
    s = load(master)
    obs = {'10':s.objects['S_actor_endminf_face_01_lod0'],'422':s.objects['眼睫 · 13 .R'],'423':s.objects['眼睫 · 13 .L']}
    for k in ('422','423'):
        for m in obs[k].modifiers:
            if m.type=='SUBSURF': m.levels=0
    C.view_layer.update()
    ref = {k:evaluated(o)[0] for k,o in obs.items()}
    mapping = np.load(ep/'mapping.npz')
    ref['10'] = (ref['10'][mapping['10i']]*mapping['10w'][:,:,None]).sum(1)
    game = dict(np.load(ep/'42game_samples.npz'))
    def vid(q,slots):
        t = game[q+'faces']
        return np.unique(t[np.isin(t[:,3],slots),:3])
    regions = {'iris':('10',[1]),'sclera':('10',[6]),'ink':('10',[2,4,7,8,9]),'upper_R':('422',[1]),
               'upper_L':('423',[1]),'all_lash_R':('422',range(8)),'all_lash_L':('423',range(8))}
    Y = game['10_base']
    i = vid('10',[0])
    i = i[(Y[i,1]<-.022)&(Y[i,2]>1.435)&(np.abs(Y[i,0])<.062)&((Y[i,2]<1.484)|(Y[i,2]>1.54))]
    measurements,delta = {},0.
    for f,x in samples.items():
        a,b = x['10'][i].astype('d'),Y[i].astype('d')
        mu,mv = a.mean(0),b.mean(0)
        a-=mu
        b-=mv
        U,S,V = np.linalg.svd(a.T@b)
        Q = U@V
        assert np.linalg.det(Q)>0
        aligned = {k:(v-mu)@Q*(S.sum()/(a*a).sum())+mv for k,v in x.items()}
        row = measurements[f] = {}
        for name,(q,ids) in regions.items():
            idx = vid(q,ids)
            dist = np.linalg.norm(aligned[q][idx]-ref[q][idx],axis=1)*1000
            item = row[name] = dict(n=len(idx),max_mm=float(dist.max()),rms_mm=float(np.sqrt(np.mean(dist*dist))))
            prior = baseline['eyes']['vs_V34_mapped'][str(f)][name]
            delta = max(delta,*(abs(v-prior[k]) for k,v in item.items()))
    return dict(neutral_frames=neutral,non_eye_skin_anchors=len(i),method='V42 barycentric transfer of V34 face, native lash cages, positive similarity fitted to non-eye skin',
                vs_V34_mapped=measurements,max_stat_delta_vs_V2_mm=delta)


def check_motion(s,rig,objs):
    # Project the actual evaluated meshes through both camera lenses.
    # The iris diagnostic tests only hair and doesn't infer visual quality from occlusion alone.
    from mathutils import Vector
    fps=s.render.fps/s.render.fps_base
    full='0972 0935 0936 0937 0938 0939 0940 0941 0942 0948 0949 0950 0959 0960 0961 0962 0963 0964 0612 0635 0658 0681 0704 0729 0752 0775 0798 0821'.split()
    extra={k:next(o for o in s.objects if o.type=='MESH' and not o.hide_render and (o.name=='K2 / '+k or o.name.startswith('K2 / '+k+'.')))for k in full}
    extra['Dress']=next(o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('B1 / Dress'))
    step=1 if extensive else 9
    sample=set(range(start,end+1,step))|{start,end}
    keys=objs['0010'].data.shape_keys
    controls=['Blink','LookLeft','LookRight','LookUp','LookDown','Joy','Smile','HappyLid']
    # Find expression peaks using the new strips, then re-evaluate at those actual frames.
    limits={}
    for nl in keys.animation_data.nla_tracks:
        for st in nl.strips:
            if st.frame_start!=start or st.frame_end<end or not st.action.layers:continue
            for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves:
                key=next((k for k in controls if '"'+k+'"' in fc.data_path),None)
                if key is None:continue
                v=np.array([fc.evaluate(st.action_frame_start+i/st.scale) for i in range(count)])
                sample|={start+int(v.argmin()),start+int(v.argmax())}
                if key=='Blink':
                    peaks=np.flatnonzero((v>0.65)&(v>=np.r_[v[0],v[:-1]])&(v>np.r_[v[1:],v[-1]]))
                    sample|={start+int(i)for i in peaks}
                limits[key]=[float(v.min()),float(v.max())]
    W,H=s.render.resolution_x,s.render.resolution_y
    triangles={};rows={};meta=new['cameras'];cover={};headdir=[]
    for f in sorted(sample):
        s.frame_set(f)
        C.view_layer.update()
        dg=C.evaluated_depsgraph_get()
        R=rig.evaluated_get(dg)
        b=R.pose.bones['DEF-Head']
        head=R.matrix_world@b.matrix@b.bone.matrix_local.inverted()
        front=head.to_quaternion()@Vector((0,-1,0))
        r=R.pose.bones
        hair_angles=[float(b.matrix_basis.to_quaternion().angle) for b in r if b.name.startswith('Hair_') and not b.name.endswith('_1')]
        roots=[float(b.matrix_basis.to_quaternion().angle) for b in r if b.name.startswith('Hair_') and b.name.endswith('_1')]
        cams={}
        row=dict(values={k:float(keys.key_blocks[k].value)for k in controls},
                hair_deg=float(np.degrees(max(hair_angles))),root_deg=float(np.degrees(max(roots))),
                camera={},margins={},iris={})
        for view in ('full','face'):
            cam=B.objects[meta[view]].evaluated_get(dg)
            p=cam.calc_matrix_camera(dg,x=W,y=H,scale_x=s.render.pixel_aspect_x,scale_y=s.render.pixel_aspect_y)
            clipmatrix=np.array(p@cam.matrix_world.inverted())
            assert np.all(np.isfinite(clipmatrix))
            cams[view]=clipmatrix
            row['camera'][view]=[list(cam.matrix_world.translation),list(cam.matrix_world.to_quaternion()),cam.data.lens]
        boxes={view:np.full(4,1.e9) for view in cams}
        hp={}
        for k,o in {**objs,**extra}.items():
            xyz,m=evaluated(o)
            if k=='0010':
                if not rows:
                    idx=np.unique([v for p in m.polygons if p.material_index==1 for v in p.vertices])
                    xx=(xyz[idx]@np.array(head.inverted())[:3,:3].T+np.array(head.inverted())[:3,3])[:,0]
                    iris=[idx[xx<0],idx[xx>0]]
                    assert all(len(t)>100 for t in iris)
                aim=Vector(row['camera']['face'][0])-Vector(xyz[idx].mean(0))
                row['face_tilt_deg']=float(np.degrees(front.angle(aim)))
            if k in hair and not rows:triangles[k]=buf(m.loop_triangles,'vertices',3,'i')
            for view,M in cams.items():
                if view=='face' and k not in objs:continue
                u=xyz@M[:,:3].T+M[:,3]
                assert (u[:,3]>0).all()
                xy=u[:,:2]/u[:,3:]
                bounds=np.array([W*(1+xy[:,0].min()),W*(1-xy[:,0].max()),H*(1-xy[:,1].max()),H*(1+xy[:,1].min())])*.5
                boxes[view]=np.minimum(boxes[view],bounds)
                if view=='face':
                    hp[k]=np.column_stack(((xy[:,0]+1)*W*.5,(xy[:,1]+1)*H*.5,u[:,2]/u[:,3]))
        row['margins']={k:v.round(3).tolist()for k,v in boxes.items()}
        # Rasterize sparse 3x3 interior probes at each iris against the hair surface.
        for i,ids in enumerate(iris):
            xyz=hp['0010'][ids]
            ctr=xyz.mean(0);sz=np.ptp(xyz[:,:2],axis=0)
            box=np.array([ctr[:2]-.24*sz,ctr[:2]+.24*sz])
            probes=np.array([ctr[:2]+sz*[a,b]for a in (-.22,0,.22)for b in (-.22,0,.22)])
            mask=np.zeros(len(probes),dtype=bool)
            for key,tr in triangles.items():
                P=hp[key]
                right=(P[:,0]>box[1,0]);left=(P[:,0]<box[0,0])
                above=(P[:,1]>box[1,1]);below=(P[:,1]<box[0,1]);behind=P[:,2]>=ctr[2]
                ok=np.ones(len(tr),bool)
                for ab in [right,left,above,below,behind]:
                    ok&=~(ab[tr[:,0]]&ab[tr[:,1]]&ab[tr[:,2]])
                if not ok.any():continue
                A,B0,C0=P[tr[ok]].transpose(1,0,2)
                ab=B0-A;ac=C0-A
                cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
                det=cross(ab,ac);good=np.abs(det)>1.e-8;det[~good]=1.
                q=probes[:,None,:]-A[:,:2]
                uu=cross(q,ac)/det;vv=cross(ab,q)/det
                mask|=np.any(good&(uu>=0)&(vv>=0)&(uu+vv<=1)&(A[:,2]+uu*ab[:,2]+vv*ac[:,2]<ctr[2]),axis=1)
            row['iris']['left_of_screen' if i==0 else 'right_of_screen']=dict(center=ctr[:2].round(2).tolist(),width_height_px=sz.round(2).tolist(),hair_occluded=int(mask.sum()),center_blocked=bool(mask[4]))
        rows[str(f)]=row
    vals=list(rows.values())
    minimum={k:np.min([r['margins'][k] for r in vals],axis=0).tolist()for k in ('face','full')}
    minima={k:[int(i)for i in np.array(list(rows))[np.argmin([r['margins'][k]for r in vals],axis=0)]]for k in minimum}
    root=max(r['root_deg']for r in vals)
    ranges={k:[min(r['values'][k]for r in vals),max(r['values'][k]for r in vals)]for k in controls}
    bad=[f for f,r in rows.items() if r['values']['Blink']<.5 and all(v['center_blocked']for v in r['iris'].values())]
    return dict(start=start,end=end,fps=fps,frame_count=count,samples=len(vals),size=[W,H],
            visibility='Screen bounds left/right/top/bottom. Face includes the entire head mesh and hair. 9 depth probes per iris against hair only. Closed lids excluded in both_centers_occluded.',
            margin_min_px=minimum,margin_min_frame=minima,max_tilt_deg=max(r['face_tilt_deg']for r in vals),
            hair_relative_peak_deg=max(r['hair_deg']for r in vals),max_root_deg=root,
            both_centers_occluded=bad,expression_ranges=ranges,strip_limits=limits,rows=rows)

paths={'V2':parent,tag:candidate,'V34':master,'V42_map':ep/'mapping.npz','V42_game_samples':ep/'42game_samples.npz'}
files={k:sha(p)for k,p in paths.items()}
assert files['V2']==baseline['files_sha256']['V2']=='811262447799791327072dc5dfd13ad929529557f99f09aacc1fe55556812544'
assert files[tag]==new['sha256']
assert baseline['checks_ok'] and all(files[k]==baseline['files_sha256'][k]for k in ('V34','V42_map','V42_game_samples'))
a,b=inspect(parent),inspect(candidate)
def changed(k):return sorted(n for n,v in a[k].items() if b[k].get(n)!=v)
def added(k):return sorted(set(b[k])-set(a[k]))
out=dict(control=control,tag=tag,blender=bpy.app.version_string,files_sha256=files,dependencies=b['dependencies'],packed_images=len(b['images']),
         original_mesh_objects=len(a['meshes']),original_shape_blocks=sum(len(m[1])for m in a['meshes'].values()),
         original_action_keys=sum(q[2]for q in a['actions'].values()),protected_ids=hair+eyes,legacy_world_frames=frames,
         new_geometry_nodes=added('geometry_nodes'),eyes=compare_eyes(b['samples']))
sections=['objects','meshes','rigs','images','materials','material_bindings','nla','actions','head','protected_world','all_mods','new_motion_samples','all_pose','legacy_body_and_costume']
out['original']={k:dict(count=len(a[k]),sha256=digest(a[k]),changed=changed(k)) for k in sections}
out['new_objects']={n:b['objects'][n]for n in added('objects')}
out['new_actions']=added('actions')
out['new_nla']={n:b['nla'][n][-1] for n in added('nla')}
out['selection']=b['selection']
out['candidate']=str(candidate)
out['removed_geometry_nodes']=sorted(set(a['geometry_nodes'])-set(b['geometry_nodes']))
out['candidate_counts']={k:len(b[k])for k in sections}
out['sampled_V60_motion_frames']=tests
out['max_err_camera_V60']=b['max_camera_err']
out['max_err_gaze_V60']=b['max_gaze_err']
out['V60_hair_delta_world_mm']={}
for key in hair:
    v=[np.linalg.norm(b['hair_positions'][f'{f}/{key}']-a['hair_positions'][f'{f}/{key}'],axis=1)*1000 for f in tests]
    p=np.array(v)
    out['V60_hair_delta_world_mm'][key]={'peak':float(p.max()),'peak_frame':tests[int(np.argmax(p.max(1)))],'rms':float(np.sqrt(np.mean(p*p)))}
m=out['new_performance']=b['new_performance']
out['protect_scope']='Mesh coordinates, UVs, shape geometry, protected head skinning, rig rest pose, original action curves and strips. Legacy poses and the previous performance are sampled. Shader parameters may change. Hair motion is permitted in the new clip.'
stable=['objects','meshes','rigs','images','nla','actions','head','protected_world','new_motion_samples','all_pose','legacy_body_and_costume']
out['checks']=dict(
    unchanged=not any(changed(k) for k in stable) and not any(q['peak']>1e-4 for q in out['V60_hair_delta_world_mm'].values()),
    self_contained=not any(b['dependencies'].values()) and len(b['images'])>=26,
    new_tracks_after_V60=control or all(((st[1]>4877 and st[2]<=end) or ('extra' in new and st[1]>=5400 and st[2]<=5651)) and st[9]=='NOTHING' for n,strips in out['new_nla'].items()for st in strips),
    new_objects_scoped=all(t in {'EMPTY','CAMERA','LIGHT'} for t in out['new_objects'].values()),
    expected_motion=control or bool(out['new_nla'] and out['new_actions'] and m['hair_relative_peak_deg']>.001),
    original_groups_preserved=not out['removed_geometry_nodes'],
    verified_parent=all(v==len(a[k]) for k,v in baseline['candidate_counts'].items() if k not in ['protected_world','new_motion_samples','all_pose','legacy_body_and_costume']),
    original_eyes=out['eyes']['max_stat_delta_vs_V2_mm']<1e-6,
    original_cameras=b['max_camera_err']<.0001,
    original_gaze=b['max_gaze_err']<.00001,
    preview_clip=bool(b['selection']['use_preview'] and b['selection']['preview']==[start,end] and b['selection']['fps']==24.),
    new_framing=min(m['margin_min_px']['full']+m['margin_min_px']['face'][:3])>=0.,
    new_face_visible=not m['both_centers_occluded'] and m['max_tilt_deg']<89.,
    new_eyes=all(np.ptp(m['expression_ranges'][k])>.02 for k in ('Blink','Smile')),
    root_bones_fixed=m['max_root_deg']<.001,
    read_only=all(sha(p)==files[k]for k,p in paths.items()))
out['checks_ok']=all(out['checks'].values())
out['material_reference_camera']='Q1 · 动态实测 @ F0 (both scenes, unsaved)'
report.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False),'utf8')
print('identity',tag,out['checks'],{k:changed(k)[:3] for k in sections if changed(k)},flush=True)
print('new',tag,m['samples'],m['margin_min_px'],m['both_centers_occluded'],m['max_tilt_deg'],m['hair_relative_peak_deg'],m['max_root_deg'],flush=True)
assert out['checks_ok'],report
