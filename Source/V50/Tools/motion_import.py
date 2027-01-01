"""Migrate control channels and a BVH retargeter, keeping the reference installation immutable."""
from import_v48 import SRC, ROOT, write, save, copy, sha
import json
def main():
    refs={}
    for location in ['Motion','Check','Research/moves','Blind']:
        for f in (SRC/location/'control').glob('*'):
            if f.is_file() and f.suffix in {'.npz','.json'}:
                copy(f,ROOT/'Motion/Controls'/f.name)
        for rec in json.loads((SRC/location/'clips.json').read_bytes()):
            refs.setdefault(rec['id'],dict(origin=location,source_record=rec))
    save('Motion/records.json',refs)
    copy('Motion/split.lock.json','Motion/split.lock.json')
    copy('Motion/bvh385.py','Motion/bvh385.py')
    p=(SRC/'Motion/retarget.py').read_text('utf-8-sig').split("if __name__=='__main__':")[0]
    p=p.replace("ROOT/'rig.json'","ROOT.parent/'Rig/rig.json'").replace("ROOT/'shoe.npz'","ROOT.parent/'Rig/shoe.npz'")
    write('Motion/retarget.py',p.encode())
    p=(SRC/'Motion/export.py').read_text('utf-8-sig')
    i=p.index('else:\n masters=')
    j=p.index('bpy.ops.wm.open_mainfile',i)
    p=p[:i]+"""else:
 master=base/'Model/Blender/master.blend'
if target==p:
 raise ValueError('Specify a new --output with control channels')
"""+p[j:]
    p=p.replace("p/'rig156.json'","base/'Rig/rig156.json'").replace("p/'bind.npz'","base/'Rig/bind.npz'")
    p=p.replace("if l.name.startswith('37 · 表情与视线'):","if l.name.startswith('37 · 表情与视线') and l.animation_data:")
    p=p.replace("r.animation_data.action=None","if not r.animation_data:r.animation_data_create()\nr.animation_data.action=None")
    p=p.replace(' anim.tofile(target/(key+\'.bin\'))',""" if (target/(key+'.bin')).exists():raise FileExistsError(key)
 anim.tofile(target/(key+'.bin'))""")
    write("Motion/export.py",p.encode())
    p=(SRC/'Motion/new_take.py').read_text('utf-8-sig').replace('Defaults to local V48.', 'Defaults to the detached V49 master.').replace('V45 development','original development')
    p=p.replace("a=ap.parse_args()","""a=ap.parse_args()
 if a.id.lower() in {c['id'].lower() for c in json.loads((P/'catalog.json').read_bytes())['clips']}:ap.error('Existing shared clip ID')
 if a.output.resolve().is_relative_to(P.parent) and not a.output.resolve().is_relative_to(P.parent/'Temp'):
  ap.error('Choose a new take folder under Temp/ for local testing')""")
    p=p.replace("'--factory-startup','-b','-t','6'","'--factory-startup','--offline-mode','-b','-t','3'")
    write("Motion/new_take.py",p.encode())
if __name__=='__main__':main()
