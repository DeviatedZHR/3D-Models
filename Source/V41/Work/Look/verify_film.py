from pathlib import Path
import cv2,numpy as np,hashlib, json
p=Path(__file__).resolve().parent;dest=p/'film'
cf={};indices=range(701,1277)
for i in indices:
 source=dest/('f%04d.png'%i)
 digest=hashlib.sha256(source.read_bytes()).hexdigest()
 img=cv2.imread(str(source));assert img.shape==(954,816,3)
 bg=np.array([74,55,39],dtype='uint8')
 assert np.max(np.abs(img[0,0].astype('i')-bg))<=1
 mask=np.max(np.abs(img.astype('i')-bg),axis=-1)>4
 y,x=np.nonzero(mask)
 edge=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
 assert mask.mean()>.01
 cf[i]={'sha256':digest,'bbox':edge,'visible':int(mask.sum())}
print('WARP',len(cf),'distinct',len(set(c['sha256']for c in cf.values())),'boundary',[(i,c['bbox'])for i,c in cf.items()if c['bbox'][0]==0 or c['bbox'][1]==0 or c['bbox'][2]==815 or c['bbox'][3]==953][:12])
(p/'film.json').write_text(json.dumps({'frames':cf,'fps':24,'main_light_az_el':[-27,31],'ortho':True,'wh':[816,954],'msaa':4,'source':'Full.fbx, D3D11 WARP, V41 Radiance.hlsl. Unity not used.'},indent=1),'utf8')

