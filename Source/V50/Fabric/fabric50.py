"""Use inside Blender after opening a local V50 derivative. This function does not save files."""
from pathlib import Path
import hashlib
navy=[((n/255+0.055)/1.055)**2.4 for n in (32,49,108)]+[1.0]
def apply():
    import bpy
    here=Path(__file__).resolve().parent
    path=here/'Material_upper_body.png'
    oldimgs=[im for im in bpy.data.images if 'material_upper_body' in im.name.lower()]
    assert len(oldimgs)==1,[x.name for x in oldimgs]
    old=oldimgs[0]
    blob=path.read_bytes()
    if not old.packed_file or bytes(old.packed_file.data)!=blob:
        oldname=old.name
        new=bpy.data.images.load(str(path),check_existing=False)
        assert tuple(new.size)==(4096,4096)
        new.colorspace_settings.name='sRGB'
        new.filepath_raw='//Material_upper_body.png'
        new.pack(data=blob,data_len=len(blob))
        new.use_fake_user=old.use_fake_user
        old.user_remap(new)
        bpy.data.images.remove(old)
        new.name=oldname
    else:new=old
    assert new.packed_file and hashlib.sha256(new.packed_file.data).digest()==hashlib.sha256(blob).digest()
    m=next(x for x in bpy.data.materials if '肩缝 / 藏蓝衬布' in x.name)
    m.diffuse_color=navy
    for n in m.node_tree.nodes:
        if n.type=='EMISSION':n.inputs['Color'].default_value=navy
        elif n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=navy
    # Material preview/solid viewport tints are distinct from the atlas and are only
    # consulted in Solid mode. The rendering graph already matches the coat in Blender.
    coat=next(x for x in bpy.data.materials if x.name.endswith(' / coat'))
    sleeve=next(x for x in bpy.data.materials if x.name.endswith(' / sleeve'))
    sleeve.diffuse_color=coat.diffuse_color
    new['V50_SHA256']=hashlib.sha256(blob).hexdigest()
    print('V50 Fabric',new.name,list(new.size),new.filepath,new['V50_SHA256'],m.name,list(m.diffuse_color))
    return new
