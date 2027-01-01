import sys,os,pathlib,json,hashlib
import numpy as np,bpy
R=pathlib.Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(P/'V53.9/Tools')]
from base539 import begin,p9,activate,C
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
path=pathlib.Path(args[0]).resolve() if args else p9
tag=args[1] if args else 'W2'
sc,oo,src=begin(path,tag)
arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')

sys.path.insert(0,str(R/'Tools'))
import toe5310
from mathutils import Quaternion,Vector
from case537 import parts,hits,tree,selfcheck
labels=['0972','0961','0962','0963','0964','0959','0960']
def get():return parts(oo,C.evaluated_depsgraph_get(),labels)
def tests():
 v=get();L={}
 for n in labels:
  p,f=v[n];sel=f[(p[f,2]<265.).all(1)]
  if n=='0972':sel=f[(p[f,2]<290.).all(1)]
  if len(sel):L[n]=tree(p,sel),sel,p
 out={}
 for n,m in [('0972',q) for q in labels[1:]]+[('0961','0962'),('0963','0964'),('0959','0961'),('0960','0963')]:
  if n in L and m in L:out[n+'_'+m]=int(len(hits(L[n][0],L[m][0])))
 for n,(t,f,p) in L.items():
  h=selfcheck(t,f)
  if len(h):h=h[np.linalg.norm(p[f[h[:,0]]][:,:,None]-p[f[h[:,1]]][:,None],axis=3).min((1,2))>.0005]
  out[n]=len(h)
 return out
def shoe():
 v=get()
 return np.vstack([v[n][0]for n in labels[1:5]])
def poses():
 result=[]
 for f in range(172):
  activate(sc,f)
  result.append(shoe())
 return np.array(result)
before=tests();before0=shoe()
toe5310.apply(sc,oo,src)
activate(sc,171)
v0=shoe();base=tests()
rows=[]
for jp in ['左','右']:
 sb=src.pose.bones[jp+'つま先'];q=sb.rotation_quaternion.copy()
 ax=sb.matrix.to_quaternion().inverted()@Vector((1.,0,0))
 for angle in [-5,-10,-15,5,10,15,0]:
  sb.rotation_quaternion=q@Quaternion(ax,np.radians(angle));C.view_layer.update()
  diff=np.linalg.norm(shoe()-v0,axis=1)
  v=tests()
  rows.append([jp,angle,float(diff.max()),{k:x for k,x in v.items() if x>base.get(k,0)}])
  print(rows[-1],flush=True)
 sb.rotation_quaternion=q;C.view_layer.update()
print('base',before,base,flush=True)
result=dict(tag=tag,F0=before,F171=base,probe=rows)
if tag=='W2':
 after=poses()
 s,o,z=begin(path,'W2');sc,oo,src=s,o,z;prior=poses()
 result.update(shoe_peak_mm=float(np.linalg.norm(after-prior,axis=-1).max()),sole_floor_shift_mm=float(np.abs(after[:,:,2].min(1)-prior[:,:,2].min(1)).max()))
 print('shoe',result['shoe_peak_mm'],result['sole_floor_shift_mm'],flush=True)
(R/'Audit'/('rigtoe'+tag+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
