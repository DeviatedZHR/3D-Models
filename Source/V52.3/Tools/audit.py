"""Reopen V52.3 in background Blender, check evaluated geometry and export snapshots.

    blender -b --factory-startup --disable-autoexec --offline-mode -t 6 --python-exit-code 1 -P Tools/audit.py
    ... -P Tools/audit.py -- --verify
    ... -P Tools/audit.py -- --draft base [--verify]

The verification pass neither writes files nor consults any other version folder.
"""
from pathlib import Path
import argparse, hashlib, itertools, re, sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import studio
assert Path(studio.__file__).resolve() == HERE/'studio.py'
from studio import (bpy, B, D, names, dst, np, BVHTree, sha, read, openfile,
                    savejson, getid, meshdata)

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('--draft')
cli.add_argument('--verify', action='store_true')
opt = cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if opt.draft:
    assert re.fullmatch(r'[A-Za-z0-9_-]+', opt.draft)
    prefix = D/'Temp'/opt.draft
    target, build = prefix.with_suffix('.blend'), prefix.with_suffix('.json')
    auditfile = prefix.with_name(prefix.name+'-reopen.json')
    def snapshot(k): return prefix.with_name(prefix.name+'-'+k+'.npz')
else:
    target, build = dst, D/'Audit/build.json'
    auditfile = D/'Audit/reopen.json'
    def snapshot(k): return D/'Mapping'/(k+'.npz')

meta = read(build)
assert sha(target) == meta['sha256']
assert meta['source']=='3fded6bd52ccfcd5a7f6f070f1e5b26d00faf81ec8bae584b4216c1f5872a764'
for path,h in meta['inputs'].items():
    rel = D/path
    assert rel.resolve().is_relative_to(D) and sha(rel)==h, path
assert 'Hybrid/G0.npz' in meta['inputs']
with np.load(D/'Hybrid/G0.npz',allow_pickle=False) as h:
    hybrid = dict(h)
scenes = meta['scenes']
assert set(scenes) <= set(names) and (opt.draft or set(scenes)==set(names))
if not opt.draft: assert all(names[k]==n for k,n in scenes.items())
openfile(target)
assert set(B.scenes.keys()) == set(scenes.values()) and len(B.scenes)==len(scenes)
assert not B.libraries
assert all(i.packed_file for i in B.images if i.users and i.source=='FILE')
prior = read(auditfile) if opt.verify else None
if opt.verify:
    assert prior['blend']==meta['sha256'] and set(prior['scenes'])==set(scenes)

# All torso and arm panels, inner cuffs, sleeve accessories, clasp and star details.
baseline = set('0000 0937 0938 0939 0940 0943 0954 0958 0972 0974 Dress'.split())
features = baseline | set('0935 0936 0941 0942 0955 0956 0957 0969 0970'.split())
solo = {'CF':'F2','C0':'G0','DF':'F2','D0':'G0'}
subtests = {'B90':'G2','B85':'G2','M':'G2'}
report = dict(blender=bpy.app.version_string,blend=sha(target),
              scenes=scenes,packed=sorted(i.name for i in B.images if i.packed_file),
              features=sorted(features),stats={},layers={},units='m',
              contact_filter='Ignore index-adjacent self faces. Keep raw triangles and a second count excluding pairs with vertices within 0.002 mm.',
              reference='new compares each model to F2 in the same pose. pose_new compares R to its own A. Each key describes a mesh pair.')

def err(a,b):
    assert a.shape==b.shape
    return float(np.linalg.norm(a.astype(float)-b,axis=1).max()*1000)

def fingerprint(meshes,ids):
    h=hashlib.sha256()
    for n in sorted(ids):
        p,f=meshes[n]
        h.update(n.encode())
        h.update(np.asarray(p,'<f4').tobytes())
        h.update(np.asarray(f,'<i4').tobytes())
    return h.hexdigest()

def delta(meshes,reference):
    result={}
    for n,(p,f) in meshes.items():
        assert n in reference and np.array_equal(f,reference[n][1]), (key,n,'topology')
        d=err(p,reference[n][0])
        if d>=.001: result[n]=d
    return result

def source_check(key,meshes):
    # The original F2 coordinates are pinned to V52.2/Mapping/F2.npz as a digest
    # of all eleven key meshes. Reopening the portable archive needs no V52.2.
    if key=='AF2':
        original=fingerprint(meshes,baseline)
        assert original=='4cd89843927458b234f08710a03d0952ed440c2cf430aa01a37aaefb21b60149',original
        report['F2_control']=original
        return {}
    errors={}
    for n,label in [('0972','Body'),('Dress','Dress')]:
        assert np.array_equal(meshes[n][1],hybrid[label+'_f'])
        errors[n]=err(meshes[n][0],hybrid[label+'_p'])
    code=key[1:]
    lapel=subtests.get(code,code)
    if lapel!='G0':
        rel='Lapel/'+lapel+'.npz'
        assert rel in meta['inputs'],rel
        with np.load(D/rel,allow_pickle=False) as data:
            for item in data.files:
                if not item.startswith('Game_'): continue
                n=item[-4:]
                errors[n]=err(meshes[n][0],data[item])
        assert '0937' in errors
    assert max(errors.values())<.001,(key,errors)
    return errors

def tree(m):
    p,f=m
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

def contacts(meshes):
    trees={n:tree(m) for n,m in meshes.items()}
    count=0
    raw,filtered,examples={},{},{}
    for i,j in itertools.combinations_with_replacement(sorted(meshes),2):
        if i not in features and j not in features: continue
        count+=1
        pairs=trees[i].overlap(trees[j])
        if not pairs: continue
        if i==j:
            f=meshes[i][1]
            pairs=[(a,b) for a,b in pairs if a<b and not set(f[a]).intersection(f[b])]
            if not pairs: continue
        name=i+'/'+j
        raw[name]=len(pairs)
        x,y=np.asarray(pairs).T
        a=meshes[i][0][meshes[i][1][x]]
        b=meshes[j][0][meshes[j][1][y]]
        # Sewn boundaries and UV islands often duplicate the same vertices.
        d=a[:,:,None,:]-b[:,None,:,:]
        keep=np.sum(d*d,axis=3).min((1,2))>4e-12
        if keep.any():
            filtered[name]=int(keep.sum())
            examples[name]=np.column_stack([x[keep],y[keep]]).tolist()
            examples[name]=sorted(examples[name])[:3]
    return count,raw,filtered,examples

def additions(hits,prev):
    return {n:v for n,v in hits.items() if n not in prev}

def increase(hits,prev):
    return {n:v for n,v in hits.items() if n in prev and v>prev[n]}

def write_or_verify(key,meshes):
    arrays={n+s:v for n in sorted(features) for s,v in zip(('_p','_f'),meshes[n])}
    p=snapshot(key)
    if not opt.verify:
        np.savez_compressed(p,**arrays)
    with np.load(p,allow_pickle=False) as f:
        assert set(f.files)==set(arrays)
        for n,v in arrays.items():
            assert np.array_equal(v,f[n]) if n.endswith('_f') else err(v,f[n])<.001,(key,n)

def links(scene):
    result=[]
    for o in scene.objects:
        if o.type!='MESH': continue
        for md in o.modifiers:
            if md.type=='ARMATURE' and md.show_render and md.object:
                assert md.object.name in scene.objects,(scene.name, o.name,md.name)
            if md.type!='NODES' or not md.show_render or not md.node_group or not md.name.startswith('50'): continue
            for nd in md.node_group.nodes:
                for pin in nd.inputs:
                    if pin.type!='OBJECT' or not pin.default_value or pin.default_value.type!='MESH': continue
                    obj=pin.default_value
                    assert obj.name in scene.objects,(scene.name,o.name,obj.name)
                    result.append([getid(o),getid(obj)])
    return sorted(result)

stats=report['stats']
for pose in 'AR':
    cache={}
    for key in names:
        if key not in scenes or key[0]!=pose:continue
        code=key[1:]
        scene=B.scenes[scenes[key]]
        g=meshdata(scene)
        assert all(np.isfinite(p).all() for p,f in g.values())
        rigs=[o for o in scene.objects if o.type=='ARMATURE']
        assert len(rigs)==1 and len(rigs[0].data.bones)==156,key
        if code in solo:
            ref=solo[code]
            assert '0972' in g and (('Dress' in g)==code.startswith('D'))
            differences=delta(g,cache[ref])
            assert not differences,(key,ref,differences)
            report['layers'][key]=dict(reference=pose+ref,matched=len(g),geometry=fingerprint(g,g))
            if opt.verify: assert prior['layers'][key]==report['layers'][key],key
            continue
        assert len(g)==126 and features<=set(g),(key,len(g),features-set(g))
        if code in ['F2','G0','G2']:cache[code]=g
        ref=cache['F2']
        assert set(g)==set(ref)
        changes=delta(g,ref)
        if code=='G0' and pose=='A':assert set(changes)=={'0972','Dress'},changes
        if code in subtests:
            dif=delta(g,cache['G2'])
            if code=='M':assert not dif,(key,dif)
            else:
                assert set(dif)=={'0957'},(key,dif)
                if pose=='A':
                    p0=cache['G2']['0957'][0]
                    p1=g['0957'][0]
                    assert np.max(abs(p0[:,1:]-p1[:,1:]))<1e-6
                    expected=meta['wings'][code]
                    assert abs(expected['width']/expected['old_width']-expected['ratio'])<.001
        else:dif={}
        comparison=source_check(key,g) if pose=='A' else {}
        count,raw,hits,samples=contacts(g)
        same_pose=stats[pose+'F2']['hits'] if code!='F2' else hits
        rest=stats['A'+code]['hits'] if pose=='R' else hits
        new=additions(hits,same_pose)
        pose_new=additions(hits,rest)
        r=dict(meshes=len(g),checked=count,raw_overlap=raw,hits=hits,
               new=new,increased=increase(hits,same_pose),pose_new=pose_new,pose_increased=increase(hits,rest),
               body_self=hits.get('0972/0972',0),dress_self=hits.get('Dress/Dress',0),
               self_hits={k:v for k,v in hits.items() if k.split('/')[0]==k.split('/')[1]},
               new_examples={k:samples[k] for k in sorted(set(new)|set(pose_new))},
               changes=changes,difference_from_G2_mm=dif,source_errors_mm=comparison,
               seam_targets=links(scene),geometry=fingerprint(g,g))
        stats[key]=r
        write_or_verify(key,g)
        if opt.verify:
            for field in ['checked','raw_overlap','hits','new','increased','pose_new','pose_increased','seam_targets','geometry']:
                assert prior['stats'][key][field]==r[field],(key,field)
        print(key,'checks',count,'hits',len(hits),'new',new,'from_A',pose_new,flush=True)

assert len(stats)+len(report['layers'])==len(scenes)
if not opt.verify:savejson(auditfile,report)
print('Verified' if opt.verify else 'Checked',len(scenes),'scenes,',len(stats),'complete outfits.')
