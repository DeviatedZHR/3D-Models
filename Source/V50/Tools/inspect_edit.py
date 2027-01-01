"""Blender inspection only. Never saves a Blender file, even for a changed input."""
from pathlib import Path
import sys, bpy, json, argparse, hashlib, numpy as np
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Blender'))
import common49 as common

def hash_items(*parts):
    h=hashlib.sha256()
    for part in parts:
        if not isinstance(part,(bytes,bytearray,memoryview,np.ndarray)):
            part=json.dumps(part,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
        h.update(len(part).to_bytes(8,'little'));h.update(part)
    return h.hexdigest()

def values(seq,attr,size=1,kind='f'):
    data=np.empty(len(seq)*size,kind)
    if data.size:seq.foreach_get(attr,data)
    return data

def info(o):
    mesh=o.data
    keys=mesh.shape_keys
    weights=[(v.index,w.group,w.weight) for v in mesh.vertices for w in v.groups]
    return dict(vertices=len(mesh.vertices),polygons=len(mesh.polygons),
        topology=hash_items(values(mesh.loops,'vertex_index',1,'i'),values(mesh.polygons,'loop_start',1,'i'),values(mesh.edges,'vertices',2,'i')),
        position=hash_items(values(mesh.vertices,'co',3),np.asarray(o.matrix_basis,'f').ravel()),
        weights=hash_items([g.name for g in o.vertex_groups],np.asarray(weights,dtype='f').ravel()),
        uv=hash_items([(u.name,hash_items(values(u.data,'uv',2))) for u in mesh.uv_layers]),
        shapes=hash_items([(k.name,hash_items(values(k.data,'co',3))) for k in keys.key_blocks] if keys else []),
        material_slots=hash_items([m.name if m else None for m in mesh.materials],values(mesh.polygons,'material_index',1,'i')),
        modifiers=hash_items([(m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers]),
        parent=[o.parent.name if o.parent else None, o.parent_type,o.parent_bone])

def inspect(source,role):
    s=common.load(source)
    s.frame_set(1)
    ob={o.name:info(o) for o in s.objects if o.type=='MESH' and not o.name.startswith('WGT-')}
    armature=common.pose_signature(s)
    props=common.read(ROOT/'Motion/Blender'/(role+'-bindings.json'))
    driven={v[0] for v in props['meshes'].values()}
    targets=[r['owner'] for r in props['bindings'] if not getattr(bpy.data,r['collection']).get(r['owner'])]
    packed={i.name:hash_items(*[bytes(p.packed_file.data) for p in i.packed_files]) for i in bpy.data.images if i.packed_files}
    return dict(role=role,sha256=common.digest(source),skeleton=hash_items(armature),objects=ob,
                cached_meshes=sorted(driven),missing_bindings=targets,packed=packed,external_images=[
                    i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.users>0])

def compare(a,b):
    changed={}
    for n in sorted(a['objects'].keys()|b['objects'].keys()):
        x,y=a['objects'].get(n),b['objects'].get(n)
        fields=['added_or_removed'] if not x or not y else [k for k in x if x[k]!=y[k]]
        if fields:changed[n]=fields
    touched=sorted(set(changed).intersection(a['cached_meshes']))
    rig=a['skeleton']!=b['skeleton']
    bindings=b['missing_bindings']
    critical={'position','weights','topology','shapes','modifiers','parent','added_or_removed'}
    if rig or bindings:level='RETARGET_OR_REBIND'
    elif any(critical.intersection(changed[n]) for n in touched):level='REBUILD_MAPPING_OR_PHYSICS'
    elif changed:level='CHECK_MESH_AND_CONTACT'
    elif a['sha256']!=b['sha256']:level='CHECK_APPEARANCE_AND_EXPORT'
    else:level='IDENTICAL_FILE'
    return dict(result=level,baseline=a['sha256'],candidate=b['sha256'],skeleton_changed=rig,
                missing_action_owners=bindings,affected_cached_objects=touched,changed_objects=changed,
                changed_packed_images=sorted(k for k in a['packed'].keys()|b['packed'].keys() if a['packed'].get(k)!=b['packed'].get(k)),
                external_images=b['external_images'],
                scope='Stored main-scene mesh, UV, shape, rest skeleton, modifier names and flags, group weights, slots, packed image bytes. Shader node parameters, defaults, custom normals, constraints and gameplay semantics require separate visual review.')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('role',choices=['master','game'])
    ap.add_argument('--capture',action='store_true')
    ap.add_argument('--file',type=Path)
    ap.add_argument('--report',type=Path)
    a=ap.parse_args(common.args())
    base=ROOT/'Model/Blender'/(a.role+'.blend')
    baseline=ROOT/'Rig/Blender'/(a.role+'-edit-baseline.json')
    if a.capture:
        if a.file or a.report or baseline.exists():raise ValueError('Capture requires a clean reference folder')
        if common.digest(base)!=common.read(ROOT/'Motion/Blender'/(a.role+'-bindings.json'))['model_sha256']:raise ValueError('Original base required')
        out=baseline
        data=inspect(base,a.role)
        print('CAPTURE',a.role,len(data['objects']),len(data['cached_meshes']),flush=True)
    else:
        data=compare(common.read(baseline),inspect((a.file or base).resolve(),a.role))
        print(json.dumps(data,ensure_ascii=False,indent=2))
        if not a.report:return
        out=a.report.resolve()
        if not any(out.is_relative_to(ROOT/d) for d in ('Temp','Validation','Edits')) or out.suffix.lower()!='.json':
            raise ValueError('Write a new JSON in Temp, Edits or Validation')
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf8') as fp:json.dump(data,fp,ensure_ascii=False,indent=2)
if __name__=='__main__':main()
