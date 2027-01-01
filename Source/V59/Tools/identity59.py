"""V59 · U1 Blender read-only audit, adapted from V58/Tools/identity.py.

blender -b --factory-startup --disable-autoexec --offline-mode -t 5 --python-exit-code 1 -P V59/Tools/identity59.py
Optional -- alternative.blend, -- U1, or -- SELF to compare two independent T1 reads.
No file is saved from Blender. The JSON report is written to V59/Audit.
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy, json, numpy as np, os, sys

base = Path(__file__).resolve().parents[1]
root = base.parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)<=1, 'Expected zero arguments, SELF, U1, or a single .blend path'
target = args[0] if args else 'U1'
parent = (root/'V58/Blender/基石少女-V58-T1.blend').resolve(strict=True)
default = base/'Blender/基石少女-V59-U1.blend'
candidate = parent if target=='SELF' else default if target=='U1' else Path(target)
candidate = candidate.resolve(strict=True)
assert candidate.suffix.lower()=='.blend'
control = candidate.samefile(parent)
tag = 'SELF' if control else 'U1'
first = 4350
master = root/'基石少女-v34-三渲二材质.blend'
ep = root/'V42/Eyes'
report = base/'Audit'/f'identity59-{tag}.json'
baseline = json.loads((root/'V58/Audit/identity-T1.json').read_bytes())
B,C = bpy.data,bpy.context
neutral = [0,37,85,130,160,171]
frames = neutral + [180,202,229,265,354,360,382,410,445,465,483,501,515,531,540,559,588,612,635,648,666,687,701,723,735,747,761,771,781,797,810,826,846,863]
frames += [870,917,965,966,1013,1061,1062,1109,1157,1158,1220,1298,1315,1316,1371,1426,1427,1476,1522,1523,1591,1618,1619,1675,1729,1730,1814,1890]
frames += [1900,1950,1988,2003,2021,2075,2091,2135,2159,2160,2208,2255,2256,2290,2351,2352,2400,2447]
frames += [2460,2500,2541,2542,2598,2628,2670,2690,2691,2750,2802,2851,2852,2876,2877,2920,2956,2957,3020,3124,3125,3190,3240,3320,3321,3450,3520,3521,3665,3739]
# Add T1 motion entrances, peaks and exits. Keep all legacy samples in their original order.
assert frames==baseline['legacy_world_frames']
frames += [3750,3767,3797,3833,3834,3866,3883,3929,3930,3961,3968,4014,4015,4050,4065,4096,4097,4162,4199,4278,4279,4298,4311,4321]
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
    for f in frames:
        s.frame_set(f)
        C.view_layer.update()
        for k,o in objs.items():
            xyz,m = evaluated(o)
            h = sha256(xyz)
            h.update(buf(m.loops,'vertex_index',1,'i'))
            h.update(buf(m.polygons,'material_index',1,'i'))
            data['protected_world'][f'{f}/{k}'] = h.hexdigest()
            if f in neutral and k in eyes: data['samples'].setdefault(f,{})[str(int(k))] = xyz
    data['new_motion_samples'] = {}
    data['selection'] = dict(scene=s.name,frame_end=s.frame_end,preview=[s.frame_preview_start,s.frame_preview_end],
                             use_preview=s.use_preview_range,fps=s.render.fps/s.render.fps_base)
    data['new_expr'] = {}
    if not control and path==candidate:
        end = s.frame_end
        tests = sorted(set(np.linspace(first,end,49,dtype=int).tolist()+[first,end])) if end>=first else []
        for f in tests:
            s.frame_set(f)
            C.view_layer.update()
            sample = {}
            for key,ob in objs.items():
                xyz,m=evaluated(ob)
                assert len(xyz)>0 and not ob.hide_render
                sample[key]=[len(xyz), len(m.polygons),float(np.linalg.norm(np.ptp(xyz,axis=0)))]
            data['new_motion_samples'][str(f)]=sample
            face = objs['0010'].evaluated_get(C.evaluated_depsgraph_get()).data.shape_keys
            if face is None: face=objs['0010'].data.shape_keys
            if face is not None:
                for key in face.key_blocks:
                    if key.name in {'Blink','LookLeft','LookRight','LookUp','LookDown','Smile','Joy','LidArc','HappyLid'}:
                        data['new_expr'].setdefault(key.name,[]).append(key.value)
    print('inspected',path.name,len(meshes),'meshes,',len(actions),'actions',flush=True)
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
                vs_V34_mapped=measurements,max_stat_delta_vs_T1_mm=delta)

paths = {'T1':parent,tag:candidate,'V34':master,'V42_map':ep/'mapping.npz','V42_game_samples':ep/'42game_samples.npz'}
files = {k:sha(p) for k,p in paths.items()}
assert files['T1']==baseline['files_sha256']['T1']=='38b5f069f6a7776aa47fcedbf1c456be7b33d8b744aadf9557c1d6638db5b74e'
assert baseline['checks_ok']
assert all(files[k]==baseline['files_sha256'][k] for k in ('V34','V42_map','V42_game_samples'))
a,b = inspect(parent),inspect(candidate)
def changed(k): return sorted(n for n,v in a[k].items() if b[k].get(n)!=v)
def added(k): return sorted(set(b[k])-set(a[k]))
out = dict(control=control,new_motion_samples=b['new_motion_samples'],tag=tag,blender=bpy.app.version_string,files_sha256=files,dependencies=b['dependencies'],packed_images=len(b['images']),
           original_mesh_objects=len(a['meshes']),original_shape_blocks=sum(len(m[1]) for m in a['meshes'].values()),
           original_action_keys=sum(q[2] for q in a['actions'].values()),protected_ids=hair+eyes,legacy_world_frames=frames,
           new_geometry_nodes=added('geometry_nodes'),eyes=compare_eyes(b['samples']))
sections = ['objects','meshes','rigs','images','materials','material_bindings','nla','actions','head','protected_world']
out['original'] = {k:dict(count=len(a[k]),sha256=digest(a[k]),changed=changed(k)) for k in sections}
out['new_objects'] = {n:b['objects'][n] for n in added('objects')}
out['new_actions'] = added('actions')
out['new_nla'] = {n:b['nla'][n][-1] for n in added('nla')}
out['selection']=b['selection']
out['candidate']=str(candidate)
out['new_expression_sampled_ranges']={n:[min(v),max(v)] for n,v in b['new_expr'].items()}
out['removed_geometry_nodes']=sorted(set(a['geometry_nodes'])-set(b['geometry_nodes']))
out['candidate_counts']={k:len(b[k]) for k in sections}
out['legacy_coverage']={'through_S1':len(baseline['legacy_world_frames']), 'T1':len(frames)-len(baseline['legacy_world_frames'])}
out['protect_scope']='All original mesh arrays, custom shape blocks, actions, NLA strips, materials, packed image bytes and rig rest matrices. Protected hair/head vertices in world space compared only at legacy poses. New expressions may change evaluated geometry.'
out['checks'] = dict(
    unchanged=not any(changed(k) for k in sections),
    self_contained=not any(b['dependencies'].values()) and len(b['images'])>=26,
    new_tracks_after_T1=control or all(st[1]>=first and st[9]=='NOTHING' for n,strips in out['new_nla'].items() if n.split('/')[0] not in {'CAMERA','LIGHT'} and not any(n.startswith('OBJECT/'+ob+'/') for ob in out['new_objects']) for st in strips),
    new_objects_scoped=all(t in {'EMPTY','CAMERA','LIGHT'} for t in out['new_objects'].values()),
    new_clip=control or bool(out['new_nla'] and out['new_actions'] and b['new_motion_samples']),
    original_groups_preserved=not out['removed_geometry_nodes'],
    verified_parent=all(v['count']<=len(a[k]) for k,v in baseline['original'].items()) and len(a['actions'])==baseline['original']['actions']['count']+len(baseline['new_actions']),
    original_eyes=out['eyes']['max_stat_delta_vs_T1_mm']<1e-6,
    read_only=all(sha(p)==files[k] for k,p in paths.items()))
out['checks_ok'] = all(out['checks'].values())
out['material_reference_camera']='Q1 · 动态实测 @ F0 (both scenes, unsaved)'
report.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False),'utf8')
print('identity',tag,out['checks'],{k:changed(k)[:5] for k in sections if changed(k)},flush=True)
assert out['checks_ok'],report
