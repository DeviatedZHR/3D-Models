import sys
sys.path.insert(0,r"D:\model\V52.7\Tools")
from rig import *
load(src)
sc=next(s for s in B.scenes if s['trial']=='RP2')
ob=next(o for o in sc.objects if o.type=='ARMATURE')
print([(b.name,b.parent.name if b.parent else '',[round(t,3) for t in b.head]) for b in ob.pose.bones if any(t in b.name.lower() for t in ['spine','chest','body','hip','neck','腰','上半身','center'])])
print(len(sc.collection.children),[len(c.children) for c in sc.collection.children],[(o.name,len(o.modifiers))for o in sc.objects if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers)][:12])
for n in ['0972','Dress','0937','0940','Metal','0948','0949','0950']:
 o=piece(sc,n);print(n,len(o.data.vertices),[(x.name,round(x.value,2)) for x in o.data.shape_keys.key_blocks if x.value>0][:15] if o.data.shape_keys else '',[(m.type,m.name) for m in o.modifiers])
