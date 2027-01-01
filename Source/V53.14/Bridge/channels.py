"""Compare paired source PNG data in memory. No pixel or texture exports."""
from pathlib import Path
import json,numpy as np,zipfile,hashlib,io
from PIL import Image
R=Path(__file__).resolve().parent
db=json.loads((R/'pmx_slots.json').read_text('utf8'))
dn=json.loads((R/'D_network.json').read_text('utf8'))
def digest(blob):return hashlib.sha256(blob).hexdigest()
def pixels(blob):
 with Image.open(io.BytesIO(blob)) as image:
  assert image.mode=='RGBA'
  return np.asarray(image)
out={}
for k in ['D','X']:
 q=db[k]
 for pkg in (Path.home()/'Downloads').glob('*终末地*'+('女管理员'if k=='D'else '小刻')+'*茶叶味香皂*.zip'):
  with zipfile.ZipFile(pkg)as z:
   if digest(z.read(q['file']))==q['sha256']:break
 else:raise FileNotFoundError
 pair={};sample={};equiv={}
 with zipfile.ZipFile(pkg)as z:
  for path in q['linked_images']:
   src=z.read(path);aux=z.read('other tex/'+Path(path).name)
   a=pixels(src);b=pixels(aux)
   p={'file_sha_equal':digest(src)==digest(aux),'same_size':a.shape==b.shape}
   if p['same_size']:
    p.update({'RGB_fraction_different':round(float(np.any(a[:,:,:3]!=b[:,:,:3],axis=-1).mean()),7),'alpha_fraction_different':round(float((a[:,:,3]!=b[:,:,3]).mean()),7)})
   pair[Path(path).name]=p
  for tex in q['actor_cloth']:
   path=tex['name'];base=Path(path).name;raw=z.read(path);a=pixels(raw)
   info={'min':a.min((0,1)).tolist(),'max':a.max((0,1)).tolist(),'nonzero':[round(float((a[:,:,i]>0).mean()),5)for i in range(4)]}
   sample[base]=info
   if k=='D':
    matches=[x for m in dn['materials'].values()for x in m['images'] if x['name']==base]
    equiv[base]={'same_image_name':bool(matches),'exact_packed_file_sha_match':any(x['packed_sha256']==digest(raw)for x in matches)}
 out[k]={'main_vs_other_tex':pair,'cloth_channels':sample}
 if k=='D':out[k]['comparison_to_tech_blend']=equiv
 print(k,pair)
 print(k,equiv)
(R/'channel_check.json').write_text(json.dumps(out,indent=1),'utf8')

