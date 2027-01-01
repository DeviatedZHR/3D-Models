import numpy as np,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.11/FoldStudy/Tools'));from measure import k
from scipy.spatial import cKDTree
def metrics():
 db=json.loads((R/'Audit/accessory15.json').read_text('utf8'))
 B=np.load(R/'Temp/disk/B1.npy',mmap_mode='r');C=np.load(R/'Temp/C1.npy',mmap_mode='r')
 L=lambda x:np.linalg.norm(x,axis=-1)
 ids=lambda key:np.flatnonzero(k.lab==key)
 q=ids('0943');vv=np.load(R/'Temp/C1_coat.npz')['p'];vv0=np.load(R/'Temp/disk/B1_coat.npz')['p']
 din=L(C[:,q]-B[:,q]);mv=din.max(0)>.0001
 fr,j=np.unravel_index(din.argmax(),din.shape)
 out={'units':'mm','frames':len(C),'measured_motion':'C1 minus B1, mesh 0943','count':len(q),'moving_vertices':int(mv.sum()),'peak_index':int(j),'peak_frame':int(fr),'peak_vector':(C[fr,q[j]]-B[fr,q[j]]).tolist(),'F171_norm_max':float(din[171].max()),'peak_norm':float(din.max()),'peak_one_axis':float(abs(C[:,q]-B[:,q]).max()),'mean_all_per_frame':din.mean(1).tolist(),'peak_all_per_frame':din.max(1).tolist()}
 for tag,ref,base in [('B1',vv0,B),('C1',vv,C)]:
  ds=[];joint=[]
  for n in range(len(C)):
   d,i=cKDTree(ref[n]).query(base[n,q])
   ds.append(d[mv]);joint.append(int(i[j]))
  out[tag+'_max_mismatch_nearest_coat_vertex_over_moving_seam']=float(np.max(ds))
  out[tag+'_coat_vertex_for_peak_seam_across_frames']=sorted(set(joint))
 other=np.asarray([n for n in range(len(k.v))if k.lab[n] not in ['Dress','0940','0943']])
 out['other_mesh_count']=int(len(np.unique(k.lab[other])))
 out['other_max_mm']=max(float(L(B[i,other]-C[i,other]).max())for i in range(len(C)))
 for label in ['position','topology','modifiers']:
  out['changed_'+label]=[n for n in db['B1']if db['B1'][n][label]!=db['C1'][n][label]]
 import re
 def norm(item):return re.sub(r'\.\d{3}(?=")', '',json.dumps(item,ensure_ascii=False))
 out['changed_modifier_structure_ignoring_copy_suffix']=[n for n in db['B1']if norm(db['B1'][n]['modifiers'])!=norm(db['C1'][n]['modifiers'])]
 out['seam_source']='V53.6 双边接缝跟随. U1_match selects target; U1_seamrest reprojects to evaluated nearest rest point on 0937/0938/0939/0940.'
 db['verification']=out
 print({k:v for k,v in out.items()if 'per_frame'not in k})
 (R/'Audit/accessory15.json').write_text(json.dumps(db,ensure_ascii=False,indent=1),'utf8')
if '--metric'in sys.argv:
 metrics()
 sys.exit(0)
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=next((R/'Blender').glob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
db={'sha':hashlib.sha256(p.read_bytes()).hexdigest()}
for tag in ('B1','C1'):
 sc=next(a for a in bpy.data.scenes if a.get('trial')==tag)
 bpy.context.window.scene=sc;sc.frame_set(171)
 obs={a.get('id524',a.get('id523','')):a for a in sc.objects if a.type=='MESH'and not a.hide_render}
 def capture(o):
  m=o.data;mods=[]
  for j in o.modifiers:
   refs=[]
   if j.type=='NODES':
    for g in j.node_group.nodes:
     if g.type=='OBJECT_INFO':
      a=g.inputs[0].default_value
      if a:refs.append(a.get('id524',a.get('id523',a.name)))
   mods.append([j.name,j.type,refs])
  h=lambda ar:hashlib.sha256(ar.tobytes()).hexdigest()
  co=np.array([x.co[:]for x in m.vertices],'f');v=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',v)
  return dict(object=o.name,vertices=len(co),position=h(co),topology=h(v),materials=[s.material.name if s.material else '-'for s in o.material_slots],modifiers=mods,attr=[z.name for z in m.attributes])
 db[tag]={k:capture(obs[k])for k in ['0943','0974','0937','0938','0939','0940','Pin','Metal','0948','0949','0950','0953','0958','0954','0008']}
 print(tag,db[tag]['0943'],flush=True)
(R/'Audit/accessory15.json').write_text(json.dumps(db,ensure_ascii=False,indent=1),'utf8')




