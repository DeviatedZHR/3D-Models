"""Blender -- INPUT.blend REPORT.json; reads V34 physical master, V42 transfer and user model; never saves a .blend.
Comparison uses a single 3-D similarity per frame determined exclusively by non-eye skin vertices.
"""
from pathlib import Path
import bpy, numpy as np, json, hashlib, sys
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)==2 and args[0].lower().endswith('.blend'):
 src,dst=map(lambda x:Path(x).resolve(),args)
else:
 tag=args[0] if args else 'N1'
 assert tag.replace('-','').replace('_','').isalnum()
 mode=args[2] if len(args)>2 else 'read'
 assert mode in ('read','temp')
 src=(base/'Blender'/('基石少女-V55.5-'+tag+'.blend') if mode=='read' else base/'Temp'/(tag+'.blend'))
 dst=base/'Audit'/('eyes-'+tag+'.json')
assert dst.parent==(base/'Audit').resolve()
dst.parent.mkdir(exist_ok=True)

assert dst.suffix.lower()=='.json' and src.suffix.lower()=='.blend'
root=Path(__file__).resolve().parents[2]
ep=root/'V42/Eyes'
old=root/'基石少女-v34-三渲二材质.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out={'input_sha256':sha(src),'V34_sha256':sha(old),'V42_map_sha256':sha(ep/'mapping.npz'),'V42_game_samples_sha256':sha(ep/'42game_samples.npz'),'blender':bpy.app.version_string}
C=bpy.context
def load(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 s=next(s for s in bpy.data.scenes if (s.name.startswith('01') if p==old else s.get('trial')=='B1'))
 C.window.scene=s;s.frame_set(1 if p==old else 0);C.view_layer.update()
 return s
def extract(o):
 e=o.evaluated_get(C.evaluated_depsgraph_get());m=e.to_mesh()
 try:
  X=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',X.ravel())
  M=np.array(e.matrix_world,'f');x=X@M[:3,:3].T+M[:3,3]
  t=np.array([(*t.vertices[:],t.material_index) for t in m.loop_triangles],dtype='i')
  return x,t
 finally:e.to_mesh_clear()
def sample(obs):
 d={}
 for k,o in obs.items():d[k+'_base'],d[k+'faces']=extract(o)
 return d
def vid(t,materials):return np.unique(t[np.isin(t[:,3],materials),:3])
def stats(x,y):
 m=np.linalg.norm(x.astype('d')-y,axis=1)*1000
 return {'n':len(m),'rms_mm':float(np.sqrt(np.mean(m*m))),'p95_mm':float(np.percentile(m,95)),'max_mm':float(np.max(m))}
def align(x,y):
 a=x.astype('d');b=y.astype('d');mu=a.mean(0);mv=b.mean(0);a-=mu;b-=mv
 u,s,v=np.linalg.svd(a.T@b);Q=u@v;assert np.linalg.det(Q)>0
 k=s.sum()/(a*a).sum()
 return lambda pts:((pts-mu)@Q)*k+mv,k
s=load(old)
obs={'10':s.objects['S_actor_endminf_face_01_lod0'],'422':s.objects['眼睫 · 13 .R'],'423':s.objects['眼睫 · 13 .L']}
v=sample(obs);archive=np.load(ep/'V34_samples.npz')
out['V34_vs_V42_record_mm']={q:stats(v[q+'_base'],archive[q+'_base']) for q in obs}
for q in ('422','423'):
 for m in obs[q].modifiers:
  if m.type=='SUBSURF':m.levels=0
C.view_layer.update();cage=sample(obs)
mapping=np.load(ep/'mapping.npz');game=np.load(ep/'42game_samples.npz')
ref={k:cage[k+'_base'] for k in obs}
ref['10']=(v['10_base'][mapping['10i']]*mapping['10w'][:,:,None]).sum(1)
out['shapes']={q:[len(v[q+'_base']),len(ref[q]),len(game[q+'_base'])] for q in obs}
print('Actual V34 vs archive',out['V34_vs_V42_record_mm'],out['shapes'],flush=True)
s=load(src)
obs={str(int(o['id524'])):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.get('id524') in ('0010','0422','0423')}
assert len(obs)==3
base=sample(obs)
keys={}
for k,o in obs.items():
 keys[k]={x.name:hashlib.sha256(np.asarray([tuple(p.co) for p in x.data],dtype='f').tobytes()).hexdigest() for x in o.data.shape_keys.key_blocks}
out['local_shape_f32']=keys
out['V42_same_material_vertex_sets']={k:all(np.array_equal(vid(base[k+'faces'],[m]),vid(game[k+'faces'],[m])) for m in np.unique(game[k+'faces'][:,3])) for k in obs}
regions={'iris':('10',[1]),'sclera':('10',[6]),'ink':('10',[2,4,7,8,9]),'upper_R':('422',[1]),'upper_L':('423',[1]),'all_lash_R':('422',range(8)),'all_lash_L':('423',range(8))}
groups={k:(q,vid(game[q+'faces'],ids)) for k,(q,ids) in regions.items()}
skin=vid(game['10faces'],[0])
Y=game['10_base']
skin=skin[(Y[skin,1]<-.022)&(Y[skin,2]>1.435)&(np.abs(Y[skin,0])<.062)&((Y[skin,2]<1.484)|(Y[skin,2]>1.54))]
out['method']='Positive isotropic similarity per pose from V42 game non-eye frontal skin only (Y < -0.022, Z > 1.435, abs(X)<0.062, omit Z=1.484–1.540). V34 native evaluated mesh at F1, plus unsubdivided eyelash cage and V42 barycentric transfer of face, no changes to files. All lengths in V34 scale, mm.'
out['frames']={}
for f in [0,37,85,130,160,171]:
 s.frame_set(f);C.view_layer.update();sampled=sample(obs);fn,scale=align(sampled['10_base'][skin],Y[skin])
 d={k:fn(a) if k.endswith('_base') else a for k,a in sampled.items()}
 diff={r:stats(d[q+'_base'][i],game[q+'_base'][i]) for r,(q,i) in groups.items()}
 direct={r:stats(d[q+'_base'][i],ref[q][i]) for r,(q,i) in groups.items()}
 out['frames'][str(f)]={'scale_to_reference':float(scale),'skin_alignment':stats(d['10_base'][skin],Y[skin]),'vs_V42_game':diff,'vs_V34_mapped':direct}
 print(f,scale,out['frames'][str(f)]['skin_alignment'],'vs42', {r:round(z['max_mm'],6) for r,z in diff.items()},'vs34',{r:round(z['max_mm'],6) for r,z in direct.items()},flush=True)
 if f==171:neutral=d
# Reuse archived V42 measurement on aligned geometry using ordinary Python in place of JIT.
script=(ep/'measure42.py').read_text('utf8')
code='def arc('+script.split('def arc(',1)[1].split('def main()',1)[0].replace('@njit','')
namespace={'np':np}
exec(compile(code,'V42/measure42.py','exec'),namespace)
out['metrics']={}
for name,sample in [('V34',v),('V42game',game),('candidate_F171',neutral)]:
 out['metrics'][name]={k:namespace['eye'](sample,side,'base') for k,side in [('L',1),('R',-1)]}
 print(name,out['metrics'][name]['L'],flush=True)
assert sha(src)==out['input_sha256'] and sha(old)==out['V34_sha256']
dst.write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=1),'utf8')
old_report=json.loads((root/'V55.3/Audit/eyes-L1.json').read_bytes())
assert old_report.pop('input_sha256')=='8a1fc75bec0686391b36b19c415fd8a6dc62d4c72d62d02b809ef788c17ed49d'
report=json.loads(dst.read_bytes());report.pop('input_sha256')
differences=[k for k in old_report if old_report[k]!=report[k]]
assert not differences,differences
print('N1 vs L1 eye measurements and shape keys identical.',flush=True)
