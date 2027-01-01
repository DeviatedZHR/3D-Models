from pathlib import Path
import sys,numpy as np,json,bpy,hashlib
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import ridgeFinish
tag=sys.argv[-1]
s,o=load541('B1',out)
v0=np.load(T/'rollFinalB1.npy');expected=v0+np.load(T/'ridgeB.npz')['delta']
before=json.loads((R/'Audit/collarAnim.json').read_text(encoding='utf8'))
ridgeFinish.apply(s,o);b16.activate(s,171)
objs=['0972','Facing','0940','Dress','0943']
d=dict(base_hash=hashlib.sha256(out.read_bytes()).hexdigest(),scope='All 172 frames, 0937 evaluated after ridgeFinish. 0937 self, skin, Facing, 0940, Dress, 0943, 0943 distinct (>0.0005mm), 0943 self.',frames={})
vals=np.zeros_like(v0);n0=np.load(T/'ridgeGeomB1.npz')
for j in dict.fromkeys([171,37,130,16,145,150,160,*range(172)]):
 s.frame_set(j);dg=C.evaluated_depsgraph_get()
 verts={};fs={};tr={}
 for k in ['0937',*objs]:
  verts[k],fs[k]=b16.geom(o[k],dg);tr[k]=b16.tree(verts[k],fs[k])
 v,f=verts['0937'],fs['0937'];vals[j]=v
 x=np.asarray(b16.hits(tr['0937'],tr['0943']),int).reshape(-1,2)
 D=np.linalg.norm(v[f[x[:,0]]][:,:,None]-verts['0943'][fs['0943'][x[:,1]]][:,None,:],axis=3)
 checks=[len(b16.selfcheck(tr['0937'],f)),*[len(b16.hits(tr['0937'],tr[k]))for k in objs[:-1]],len(x),int(np.sum(D.min((1,2))>.0005)),len(b16.selfcheck(tr['0943'],fs['0943']))]
 if j in [171,37,130,160,150] or before['frames']['B1'][str(j)]!=checks:print('sample',j,checks,'max residual mm',np.max(abs(v-expected[j])),flush=True)
 d['frames'][str(j)]=checks
 if j==171:
  me=o['0937'].evaluated_get(dg).data
  np.savez(T/f'ridgeFrame{tag}.npz',p=v,f=f,n=np.asarray([a.normal[:] for a in me.vertices]),a=np.asarray([x.vector[:]for x in me.attributes['V523_Roll'].data]),fN=np.array([a.vector[:] for a in me.corner_normals]),l=np.array([x.vertex_index for x in me.loops]))
d['total']=np.sum(list(d['frames'].values()),axis=0).tolist()
d['changed_frames']=[j for j,row in d['frames'].items()if before['frames']['B1'][j]!=row]
d['max_pred_err_mm']=float(np.max(np.abs(vals-expected)))
d['max_delta_mm']=float(np.linalg.norm(vals-v0,axis=2).max())
d['max_three_rows_delta_mm']=float(np.linalg.norm(vals[:,[129,133,138,142,146,151,219,220,223,227,229,236,132,137,141,145,149,833,218,222,225,226,234,365,139,143,147,150,158,834,221,224,230,228,363,366]]-v0[:,[129,133,138,142,146,151,219,220,223,227,229,236,132,137,141,145,149,833,218,222,225,226,234,365,139,143,147,150,158,834,221,224,230,228,363,366]],axis=2).max())
np.save(T/f'ridgeAnim{tag}.npy',vals)
(T/f'ridgeSelf{tag}.json').write_text(json.dumps(d,indent=1),'utf8')
del d["frames"];print(d,flush=True)

