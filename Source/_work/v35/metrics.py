import json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
p=Path(__file__).resolve().parent;b=p.parent/'v34';r=p.parent/'shared/v31'
root=p.parents[1]
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def J(f):return json.loads(f.read_text('utf-8-sig'))
meta=J(r/'source.json')
orig=root/'References/Keystone_MMD_Original/白毛少女/白毛少女.pmx'
assert meta['sha256']==H(orig)
D=dict(original_PMX=dict(sha256=H(orig),vertices=meta['vertices'],triangles=meta['triangles']),perlica_source=H(root/'References/Perlica.blend'),stand={},frame={})
N=J(b/'final.json')['names'][2][1:16]
for k,f in [('V34',b),('V35',p)]:
 x=J(f/'final.json');assert H(f/'master.blend')==x['file']
 assert not any(x[key] for key in ['hair_skin','hair_cloth','clothes_skin','metal_body','hair_hair'])
 side={a:h for a,h in x['internal'].items()if all(v in N for v in a.split(' / '))}
 D['stand'][k]={'sha256':x['file'],'pieces':N,'internal_pairs':sum(side.values()),'self_pairs':sum(x['self_pairs'][n] for n in N),'all_legacy_interobject':sum(x['internal'].values()),'tape_contacts':sum(a['pairs']for a in x.get('tape_cloth_inc_joins',{}).values())}
 R=np.load(f/'final.npz')
 for item in ['S_actor_endminf_face_01_lod0','双腿 · 原始轮廓','肩颈 · 挂领内侧','手掌与前臂.R','手掌与前臂.L']:
  D['stand'][k][item]=np.ptp(R[item],axis=0).round(3).tolist()
for name in ['front','back','L30','R30','L45','R45','L90','R90','over','under','face','sideL','sideR','hip','underhair','hood','stitch','hem']:
 masks=[np.asarray(Image.open(p/'views'/tag/(name+'.png')))[:,:,3]>127 for tag in ['V34','V35']]
 iou=(masks[0]&masks[1]).sum()/(masks[0]|masks[1]).sum()
 def box(a):
  y,x=np.where(a);return [int(x.min()),int(y.min()),int(x.max()),int(y.max())]
 D['frame'][name]=dict(silhouette_iou=round(float(iou),6),V34=box(masks[0]),V35=box(masks[1]))
print(D['frame']['front'],D['frame']['sideL'])
print({key:D['stand'][key]['internal_pairs'] for key in ['V34','V35']})
print('unchanged',[(k,v)for k,v in D['stand']['V34'].items() if k!='pieces'and D['stand']['V35'][k]==v])
(p/'review.json').write_text(json.dumps(D,ensure_ascii=False,indent=1),'utf8')
