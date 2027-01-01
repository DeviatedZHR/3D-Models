from pathlib import Path
import json,shutil,cv2,math,numpy as np
root=Path(__file__).resolve().parents[1]
source=root/'Source'
a=root/'Site/assets'
p=root/'Work'
report=[]
for f in (source/'Textures').glob('*.png'):
 if f.stem in ('FaceSDF','Iris'):shutil.copyfile(f,a/f.name)
 if not f.stem.startswith('Material'):continue
 im=cv2.imdecode(np.fromfile(f,np.uint8),-1);print(f.name,im.shape,flush=True)
 if im.shape[2]==4 and im[:,:,3].min()==255:im=im[:,:,:3]
 for edge,q in [(2048,91),(4096,93),(4096,100)]:
  img=cv2.resize(im,(edge,edge),interpolation=cv2.INTER_AREA) if edge<4096 else im
  buf=cv2.imencode('.webp',img,[cv2.IMWRITE_WEBP_QUALITY,q])[1]
  if q!=100:(a/(f.stem+('' if edge<4096 else '-hd')+'.webp')).write_bytes(buf)
  rt=cv2.imdecode(buf,-1);ups=cv2.resize(rt,(4096,4096),interpolation=cv2.INTER_LINEAR) if edge<4096 else rt
  report.append(dict(file=f.name,edge=edge,quality=q,src=f.stat().st_size,bytes=len(buf),psnr=cv2.PSNR(img,rt),psnr4K=cv2.PSNR(im,ups)));print(report[-1],flush=True)
(p/'textures.json').write_text(json.dumps(report))
shutil.copytree(source/'Credits',root/'Site/Credits',dirs_exist_ok=True)

shutil.copy2(source/'Materials.csv',root/'Site/Credits')
