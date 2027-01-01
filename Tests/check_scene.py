"""Background edit round-trip against the pilot copy. No writes to the tagged .blend."""
from pathlib import Path
import sys,json,bpy,hashlib
initial,step=sys.argv[sys.argv.index('--')+1:]
where=Path.cwd().parent
assert where.name.startswith('job-') and where.parent.parent.name=='Build'
out=where/'edit-roundtrip.blend'
record=where/'model.json'
if step=='edit':assert not out.exists()
bpy.ops.wm.open_mainfile(filepath=initial if step=='edit' else str(out),load_ui=False,use_scripts=False)
sc=next(x for x in bpy.data.scenes if x.get('trial')=='B1')
bpy.context.window.scene=sc
camera=sc.camera or next(o for o in sc.objects if o.type=='CAMERA')
mesh=[o for o in sc.objects if o.type=='MESH' and not o.hide_render]
bones=sorted(len(o.data.bones) for o in sc.objects if o.type=='ARMATURE')
assert len(mesh)==146 and 156 in bones and 833 in bones
stats={'blender':bpy.app.version_string,'visible_meshes':len(mesh),'bones':bones,'actions':len(bpy.data.actions),'scene':sc.name,'camera':camera.name,'frames':{}}
for n in (354,5700,6083):
    sc.frame_set(n);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    stats['frames'][str(n)]=sum(len(o.evaluated_get(dg).data.vertices) for o in mesh)
    assert stats['frames'][str(n)]==108102
assert len(bpy.data.libraries)==0
if step=='edit':
    # Camera data may be keyed. Change sensor width and insert an independent scene note.
    before=camera.data.sensor_width
    camera.data.sensor_width=before+0.625
    sc['Keystone_local_check']='lens-test'
    assert bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True)=={'FINISHED'}
    record.write_text(json.dumps({'stats':stats,'before_mm':before,'edited_mm':camera.data.sensor_width},ensure_ascii=False,indent=2),'utf8')
else:
    assert step=='reopen'
    info=json.loads(record.read_bytes())
    assert stats==info['stats'] and sc['Keystone_local_check']=='lens-test'
    assert abs(camera.data.sensor_width-info['edited_mm'])<1.e-5
    assert abs(camera.data.sensor_width-info['before_mm']-.625)<1.e-4
    info['roundtrip']=True
    info['saved_bytes']=out.stat().st_size
    record.write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
