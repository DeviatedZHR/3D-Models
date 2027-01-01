from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom
R=ROOT541;T=R/'Temp'
h=hashlib.sha256(out.read_bytes()).hexdigest()
print(h,flush=True)
tag=sys.argv[sys.argv.index('--')+1]
assert tag.isalnum()
s,o=load541('A1' if tag=='A1' else 'B1',out)
if tag.startswith('try'):
 import roll541
 roll541.apply(s,o)
b16.activate(s,171);dg=C.evaluated_depsgraph_get()
vv=[];ff=[];names=[];ii=[];start=0
for ob in s.objects:
 if ob.type!='MESH' or ob.hide_render or ob.get('stool5311'):continue
 p,f=geom(ob,dg)
 if not len(f) or p[:,2].max()<1090:continue
 name=next((key for key,x in o.items() if x==ob),ob.name)
 print(name,ob.name,len(f),flush=True)
 vv.append(p);ff.append(f+start);start+=len(p)
 ii.extend([len(names)]*len(f));names.append(name)
np.savez(T/f'id541data_{tag}.npz',sha=h,p=np.vstack(vv),f=np.vstack(ff),keys=np.array(names),id=np.array(ii))
