"""Read-only V56 audit. Blender --factory-startup --disable-autoexec --offline-mode -P identity56.py -- T1 (or Q1). SELF reloads P1 twice as a control.
Adapted from V55.6/Tools/identity556.py. Only the identity JSON is written.
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy, json, numpy as np, os, sys

base = Path(__file__).resolve().parents[1]
root = base.parent
tag, = sys.argv[sys.argv.index('--')+1:]
control = tag=='SELF'
assert control or (tag.startswith(('Q','T')) and tag[1:].isdigit())
candidate = base/('Temp' if tag.startswith('T') else 'Blender')/f'基石少女-V56-{tag}.blend'
parent = root/'V55.6/Blender/基石少女-V55.6-P1.blend'
if control:candidate=parent
master = root/'基石少女-v34-三渲二材质.blend'
ep = root/'V42/Eyes'
report = base/'Audit'/f'identity-{tag}.json'
baseline = json.loads((root/'V55.6/Audit/identity-P1.json').read_bytes())
B,C = bpy.data,bpy.context
neutral = [0,37,85,130,160,171]
frames = neutral + [180,202,229,265,354,360,382,410,445,465,483,501,515,531,540,559,588,612,635,648,666,687,701,723,735,747,761,771,781,797,810,826,846,863]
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

def inspect(path):
    s = load(path)
    d,images = dependencies()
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
    data = dict(head=head,dependencies=d,images=images,meshes=meshes,rigs=rigs,actions=actions,nla=tracks(),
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
    if not control and path==candidate:
        end = s.frame_end
        assert end >= 870
        tests = sorted(set(np.linspace(870,end,13,dtype=int).tolist()+[870,end]))
        for f in tests:
            s.frame_set(f)
            C.view_layer.update()
            sample = {}
            for key,ob in objs.items():
                xyz,m=evaluated(ob)
                assert len(xyz)>0 and not ob.hide_render
                sample[key]=[len(xyz), len(m.polygons),float(np.linalg.norm(np.ptp(xyz,axis=0)))]
            data['new_motion_samples'][str(f)]=sample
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
                vs_V34_mapped=measurements,max_stat_delta_vs_P1_mm=delta)

paths = {'P1':parent,tag:candidate,'V34':master,'V42_map':ep/'mapping.npz','V42_game_samples':ep/'42game_samples.npz'}
files = {k:sha(p) for k,p in paths.items()}
assert files['P1']==baseline['files_sha256']['P1']=='27fd3277304d778add6f9c9ecdf3a7117ba2e15e56c4950f5ffcd490a48ceffa'
assert all(files[k]==baseline['files_sha256'][k] for k in ('V34','V42_map','V42_game_samples'))
a,b = inspect(parent),inspect(candidate)
def changed(k): return sorted(n for n,v in a[k].items() if b[k].get(n)!=v)
def added(k): return sorted(set(b[k])-set(a[k]))
out = dict(control=control,new_motion_samples=b['new_motion_samples'],tag=tag,blender=bpy.app.version_string,files_sha256=files,dependencies=b['dependencies'],packed_images=len(b['images']),
           original_mesh_objects=len(a['meshes']),original_shape_blocks=sum(len(m[1]) for m in a['meshes'].values()),
           original_action_keys=sum(q[2] for q in a['actions'].values()),protected_ids=hair+eyes,legacy_world_frames=frames,
           new_geometry_nodes=added('geometry_nodes'),eyes=compare_eyes(b['samples']))
sections = ['objects','meshes','rigs','images','nla','actions','head','protected_world']
out['original'] = {k:dict(count=len(a[k]),sha256=digest(a[k]),changed=changed(k)) for k in sections}
out['new_objects'] = {n:b['objects'][n] for n in added('objects')}
out['new_actions'] = added('actions')
out['new_nla'] = {n:b['nla'][n][-1] for n in added('nla')}
out['checks'] = dict(
    unchanged=not any(changed(k) for k in sections),
    self_contained=not any(b['dependencies'].values()) and len(b['images'])>=26,
    new_tracks_after_P1=control or (bool(out['new_nla']) and all(st[1]>=870 for n,strips in out['new_nla'].items() if 'P1 · 坐垫中心' not in n for st in strips)),
    new_objects_scoped=all(n.startswith('Q1') or t=='CAMERA' for n,t in out['new_objects'].items()),
    original_eyes=out['eyes']['max_stat_delta_vs_P1_mm']<1e-6,
    read_only=all(sha(p)==files[k] for k,p in paths.items()))
out['checks_ok'] = all(out['checks'].values())
report.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False),'utf8')
print('identity',tag,out['checks'],{k:changed(k)[:5] for k in sections if changed(k)},flush=True)
assert out['checks_ok'],report
