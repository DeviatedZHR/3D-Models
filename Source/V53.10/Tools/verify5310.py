from pathlib import Path
import bpy,json,hashlib,sys,numpy as np
P=Path(__file__).resolve().parents[1]
F=next((P/'Blender').glob('*V53.10*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(F),load_ui=False)
b=bpy.data
data={'sha256':hashlib.sha256(F.read_bytes()).hexdigest(),'scenes':{},'unpacked_images':[i.name for i in b.images if i.source=='FILE' and not i.packed_file and i.users],'linked_libraries':list(b.libraries.keys())}
def raw(o):
 a=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',a)
 return a.reshape(-1,3)
def mesh(s):
 return next(o for o in s.objects if o.type=='MESH' and len(o.data.vertices)==12003)
samples={}
for s in b.scenes:
 tag=s.get('trial')
 bpy.context.window.scene=s
 obj=mesh(s)
 key=samples[tag]={}
 r=data['scenes'][s.name]={'tag':tag,'objects':len(s.objects),'saved_frame':s.frame_current,'main_body':obj.name,'rest':hashlib.sha256(raw(obj).tobytes()).hexdigest()}
 for i in [0,37,130,150,160,171]:
  s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get()
  key[i]=raw(obj.evaluated_get(dg))
 r['invalid_body_drivers']=[d.data_path for d in obj.animation_data.drivers if not d.driver.is_valid] if obj.animation_data else []
 print(s.name,r,flush=True)
for n in ['W2','X1']:
 print('frames',n,[a.shape for a in samples[n].values()])
 print('gray',n,[a.shape for a in samples['G'+n].values()])
assert len({r['rest']for r in data['scenes'].values()})==1
assert len(samples)==4 and not data['unpacked_images'] and not data['linked_libraries']
(P/'Audit'/'verify5310.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')

