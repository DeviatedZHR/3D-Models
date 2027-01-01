"""Non-destructive bone comparison. Blender in background, -P Tools/bones_ref536.py. All mm."""
import sys, pathlib, json, hashlib, bpy, numpy as np
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[1]
P=R.parent
sys.path.insert(0,str(P/'V52.9/Tools/ref529'))
from pm import pm
f=next((P/'V53.5/Blender').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='T1')
bpy.context.window.scene=s
s.frame_set(0);bpy.context.view_layer.update()
ar=next(o for o in s.objects if o.type=='ARMATURE')
B=ar.data.bones
N=[b.name for b in B]
rest=np.array([ar.matrix_world@b.head_local for b in B])*1000.
base=np.array([ar.matrix_world@ar.pose.bones[n].head for n in N])*1000.
obj={o.name.rsplit(' / ',1)[-1]:o for o in s.objects if o.type=='MESH'}
x=obj['0972']
orig=np.array([a.value for a in x.data.attributes['X1_vertex'].data])
pt=np.array([v.co[:] for v in x.data.vertices])*1000
assert np.array_equal(orig,np.load(P/'V53.4/Temp/result.npz')['src'])
def weighted(o):
 valid={g.index:g.name for g in o.vertex_groups if g.name in N}
 names=sorted(set(valid[c.group] for v in o.data.vertices for c in v.groups if c.group in valid and c.weight>1e-6))
 return dict(n=len(names),names=names)
def vec(v):return np.ravel(v).astype(float).round(4).tolist()
def norm(x):return float(np.linalg.norm(x))
def joint(x):
 lens=np.linalg.norm(np.diff(x,axis=0),axis=1)
 return vec(lens)
report=dict(units='mm',conditions='PMX converted to the project coordinates preserving axes, neck=1386.6 mm as V52.9; Blender world coordinates on V53.5-T1. Location error in bind poses differs from segment length error.',T1=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),count=len(B),weighted={n:weighted(obj[n])for n in ['0972','0973','0937','0938','0939','0940','Dress','0538','0010','0959'] if n in obj},skin=len(x.data.vertices),PMX_source_indices=int(sum(orig>=0)),no_index=int(sum(orig<0)),unique_source_indices=len(set(orig[orig>=0].tolist()))))
ref={}
for k in 'XD':
 c=np.load(P/'V52.9/Temp/ref'/(k+'.npz'))
 m=pm(k)
 assert m['sha']==str(c['sha']) and np.array_equal(m['loc'],c['loc']) and np.array_equal(c['parents'],[b['par']for b in m['bones']])
 names=m['n'];loc=m['loc'];par=c['parents'];sel=c['part']==9;w=c['ws'];ids=c['ids']
 relevant=np.unique(ids[(w>1e-6)&sel[:,None]])
 used=np.unique(ids[w>1e-6])
 detail=dict(title=m['title'],sha256=m['sha'],neck_scale=m['scale'],count=len(names),skin_vertices=int(sum(sel)),weighted_skin_bones=len(relevant),weighted_all_bones=len(used),bones_named_same_as_T1=len(set(names)&set(N)),pivots={},lengths={},skin_weights=[names[v]for v in relevant])
 for cn,en in [('上半身','Spine'),('上半身1','RibCage'),('上半身2','Chest'),('首','Neck'),('頭','Head')]+[(z+a,b+'.'+side) for z,side in zip('左右','LR') for a,b in [('肩','Shoulder'),('腕','UpperArm_1'),('ひじ','Forearm_1'),('手首','Wrist'),('足','Thigh_1'),('ひざ','Knee_1'),('足首','Foot'),('つま先','Toes')]]:
  i=names.index(cn);j=N.index('DEF-'+en)
  detail['pivots'][en]=dict(PMX=cn,PMX_mm=vec(loc[i]),PMX_parent=names[par[i]],T1_rest=vec(rest[j]),T1_frame_zero=vec(base[j]),T1_parent=B[j].parent.name if B[j].parent else '',rest_dist=norm(loc[i]-rest[j]),frame0_dist=norm(loc[i]-base[j]))
 for z,side in zip('左右','LR'):
  for region,pnames,bnames in [('upperArm_forearm',['腕','ひじ','手首'],['UpperArm_1','Forearm_1','Wrist']),('thigh_shin',['足','ひざ','足首'],['Thigh_1','Knee_1','Foot'])]:
   j=[N.index('DEF-'+key+'.'+side) for key in bnames]
   p=loc[[names.index(z+name) for name in pnames]]
   angles=[]
   for a,b in zip(np.diff(p,axis=0),np.diff(rest[j],axis=0)):
    angles.append(np.degrees(np.arccos(np.clip(a.dot(b)/(norm(a)*norm(b)),-1,1))))
   detail['lengths'][region+'.'+side]=dict(PMX=joint(p),T1_rest=joint(rest[j]),segment_angle_diff_deg=vec(angles))
 ref[k]=(c,m)
 report[k]=detail
print(report['T1']['weighted']['0972']['n'],report['X']['lengths'],flush=True)
print('counts',[(k,report[k]['count'],report[k]['weighted_all_bones'])for k in 'XD'])
print('source',report['T1']['PMX_source_indices'],report['T1']['no_index'])
X=ref['X'][0];D=ref['D'][0]
report['D_X']=dict(first82_names_equal=bool(np.array_equal(X['n'][:82],D['n'][:82])),first82_parent_indices_equal=bool(np.array_equal(X['parents'][:82],D['parents'][:82])),all_names_in_common=len(set(X['n'])&set(D['n'])))
report['recommendation']='Retain T1 rig. Normalize bind angles before any retarget. Express PMX twist and IK controls by corresponding T1 transforms. Preserve bindings for garment/hair controls. Missing PMX source indices on reconstructed vertices require independent weighting.'
def shell(p,f,offsets=[20,35,50,65,80],zs=[900,950,1000,1050,1080,1150,1200,1240,1280,1320,1350]):
 r={}
 t=p[f].astype('d');a=t[:,0];b=t[:,1]-a;c=t[:,2]-a
 den=b[:,0]*c[:,2]-b[:,2]*c[:,0];ok=np.abs(den)>1e-8;den[~ok]=1
 for z in zs:
  front=[];back=[]
  for x0 in offsets:
   for x in (-x0,x0):
    u=((x-a[:,0])*c[:,2]-(z-a[:,2])*c[:,0])/den
    v=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])/den
    hit=ok&(u>=0)&(v>=0)&(u+v<=1)
    y=a[hit,1]+u[hit]*b[hit,1]+v[hit]*c[hit,1]
    front.append(float(-y.min()) if len(y)>0 and y.min()<-10 else np.nan)
    back.append(float(y.max()) if len(y)>0 and y.max()>0 else np.nan)
  def group(arr):
   seq=np.array(arr);seq=seq[np.isfinite(seq)];return [round(float(np.median(seq)),2) if len(seq) else None, len(seq)]
  r[z]=[group(front),group(back)]
 return r
def refshells():
 stats={}
 for k in 'DX':
  d=np.load(P/'V53.3/Temp'/('refs'+k+'.npz'));assert d['frames'][0]==0
  f0=d['f'];v0=d['v'][0];fl=d['part'][f0[:,0]]
  stats[k]=shell(v0,f0[fl==10]);stats[k+' skin']=shell(v0,f0[fl==9])
 d=np.load(P/'V53.3/Temp/S1.npz')
 f0=d['f'];fl=d['ids'][d['part'][f0[:,0]]]
 t=np.load(P/'V53.5/Temp/film.npy',mmap_mode='r')[0]
 for k,p in [('S1',d['v'][0]),('T1',t)]:
  for name in ['Dress','0940']:
   stats[k+' '+name]=shell(p,f0[fl==name])
 stats['S1 skin']=shell(d['v'][0],f0[fl=='0972'])
 stats['T1 skin']=shell(t[len(d['v'][0]):][:12003],np.load(P/'V53.4/Temp/result.npz')['f'])
 return stats

report['section_note']='F000 posed reference geometry from V53.3/Temp/refsD or refsX; reference Cloth1 only. Measurements at X=±20, ±35, ±50, ±65, ±80 mm, at each Z. Per plane [[median forward depth (-Y), n rays hit], [median rear depth (Y), n rays hit]]. Forward accepts Y below -10, rear above zero. Missing skin, layered clothing and styles differ, no direct body thickness inference for cutaway source meshes. Same frame and camera-independent world coordinates for all. Medians are aggregate coordinates, not ray-by-ray garment gap.'
report['sections']=refshells()
# F000 joint positions in retargeted A, preserving line of sight for non-equivalent raw starts.
comp={}
for k in 'DX':
 d=np.load(P/'V53.3/Temp'/('refs'+k+'.npz'))
 vu=d['joints'][0]
 idx=([1,2,3,4,5,63,64,66,68,109,111,113,114,36,37,39,41,101,103,105,106])
 refs=vu[[0,1,2,3,4,5,6,7,8,10,11,12,13,14,15,16,17,19,20,21,22]]
 assert [N[i]for i in idx[-7:]]==['DEF-UpperArm_1.L','DEF-Forearm_1.L','DEF-Wrist.L','DEF-Thigh_1.L','DEF-Knee_1.L','DEF-Foot.L','DEF-Toes.L']
 comp[k]=dict(zip([N[i] for i in idx],vec(np.linalg.norm(refs-base[idx],axis=1))))
 for side,ii in [('L',[15,16,17]),('R',[6,7,8])]:
  src=vu[ii]
  u=base[[N.index('DEF-'+part+'.'+side)for part in ['UpperArm_1','Forearm_1','Wrist']]]
  comp[k]['angle_aligned_shoulder_anchor_'+side+'_mm']=vec(np.linalg.norm((src-src[0])-(u-u[0]),axis=1))
report['F000_normalized_A_source']='V53.3/Temp/refsD,X F000 A-pose joint positions retargeted to S1 standard angles vs actual evaluated V53.5 T1 F000 bone heads. Raw PMX rest differences are separate. Last two arrays remove shoulder offset.'
report['F000_normalized_A_mm']=comp
print(comp['X']['angle_aligned_shoulder_anchor_L_mm'],comp['X']['DEF-Wrist.L'])
out=R/'Audit/bones_ref536.json'
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
