"""Compare reloaded V42 and V43 games, all evaluated meshes, all 576 action samples."""
from pathlib import Path
import bpy, hashlib, json, csv
import numpy as np
p=Path(__file__).resolve().parent
skipped={'Game_0560','Game_0561'}
def xyz(c,attr='co',n=3):
    a=np.empty((len(c),n),'f')
    c.foreach_get(attr,a.ravel())
    return a
def capture(v):
    path=next((p.parents[1]/v).glob('*-游戏运行版.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.window.scene=next(q for q in bpy.data.scenes if q.name.startswith('40'))
    s.frame_set(1)
    assert all((name in s.objects)==(v=='V42') for name in skipped)
    objs=sorted((o for o in s.objects if o.type=='MESH' and o.name not in skipped),key=lambda o:o.name)
    def fixed(o):
        m=o.data
        keys=[] if not m.shape_keys else list(m.shape_keys.key_blocks.keys())[1:]
        attrs=[u.name for u in m.uv_layers]
        h=hashlib.sha256()
        for uv in m.uv_layers:h.update(xyz(uv.data,'uv',2))
        h.update(xyz(m.vertices))
        data=np.empty(len(m.loops),np.int32)
        m.loops.foreach_get('vertex_index',data);h.update(data)
        h.update(np.asarray([[g.group,g.weight]for vt in m.vertices for g in vt.groups],dtype='f'))
        h.update(np.asarray([len(vt.groups)for vt in m.vertices],dtype='i'))
        return dict(count=len(m.vertices),triangles=len(m.loop_triangles),materials=[x.name for x in m.materials if x],modifiers=[(x.name,x.type,x.show_viewport,x.show_render)for x in o.modifiers],shapeKeys=keys,uv=attrs,hash=h.hexdigest())
    checks={o.name:fixed(o)for o in objs}
    rigs={o.name:[(b.name,b.parent and b.parent.name) for b in o.data.bones] for o in s.objects if o.type=='ARMATURE'}
    textures={m.name:hashlib.sha256(m.packed_file.data).hexdigest() for m in bpy.data.images if m.packed_file}
    print(v,len(objs),'meshes',len(textures),'packed images',flush=True)
    poses=[]
    for f in range(701,1277):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        h=hashlib.sha256();k=hashlib.sha256();fit={}
        for o in objs:
            ev=o.evaluated_get(dg)
            h.update(np.ascontiguousarray(ev.matrix_world,'f'));h.update(xyz(ev.data.vertices))
            sh=ev.data.shape_keys
            if sh:
                for key in list(sh.key_blocks)[1:]:
                    k.update(np.float32(key.value).tobytes())
                    if key.name.startswith('Fit_'):fit[key.name]=float(key.value)
        poses.append((f,h.hexdigest(),k.hexdigest(),*['%.8g'%fit[q] if q in fit else '-' for q in ('Fit_0938_01','Fit_0538_01','Fit_0946_00','Fit_0538_00')]))
        if f%80==0:print(v,f,flush=True)
    return checks,rigs,textures,poses
a,b,c,d=capture('V42')
e,f,g,h=capture('V43')
recs=[]
for x,y in zip(d,h):
    assert x[0]==y[0]
    recs.append([*x,*y[1:3],int(x==y)])
with (p/'576.csv').open('w',encoding='utf8',newline='')as fp:
    w=csv.writer(fp)
    w.writerow(['frame','v42_matrix_xyz_sha256','v42_keys_sha256','Fit_0938_01','Fit_0538_01','Fit_0946_00','Fit_0538_00','v43_matrix_xyz_sha256','v43_keys_sha256','identical'])
    w.writerows(recs)
result=dict(commonMeshCount=len(a), commonVertices=sum(q['count'] for q in a.values()),triangles=sum(q['triangles']for q in a.values()),morphs=sum(len(q['shapeKeys'])for q in a.values()),fit=sum(k.startswith('Fit_')for q in a.values()for k in q['shapeKeys']),rigBones={k:len(v)for k,v in b.items()},images=len(c),textureIdentical=c==g,rigIdentical=b==f,meshIdentical=a==e,meshDiff=[k for k in a if a[k]!=e.get(k)],identicalFrames=sum(y[-1]for y in recs),samples=len(recs),nonIdentical=[k[0] for k in recs if not k[-1]])
(p/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
(p/'inventory.json').write_text(json.dumps({'V43':e,'rig':f,'textures':g},ensure_ascii=False,indent=1),'utf8')
print(result,flush=True)
assert a==e and b==f and c==g and d==h
