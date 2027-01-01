import cv2,numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out={'method':'F171 frontal orthographic fixed lighting Cycles 36 spp fixed seed, 16-bit PNG, 512 x 380 over 240 mm camera. Pan 1 px in eight increments with same resolution, 9 images. RMS of luma residual from linear fit vs shift per pixel, in 8-bit display code units. Includes reflections, lighting and denoise residuals, not just texture. The left blue patch follows a fixed slanted band. No frame warping.','white':'180<=x<258,46<=y<322','blue':'51<=x+0.31*(y-170)<88;171<=y<356'}
y,x=np.indices((380,512))
for tag in ('A1','B1'):
 imgs=[cv2.imread(str(root/'Temp'/f'{tag}_pan{i}.png'),cv2.IMREAD_UNCHANGED) for i in range(9)]
 assert all(a is not None and a.dtype==np.uint16 for a in imgs)
 rgb=np.array(imgs).astype(float)/257
 Y=rgb[...,:3]@np.array([.0722,.7152,.2126])
 out[tag]={}
 for name,mask in [('white',(x>=180)&(x<258)&(y>=46)&(y<322)),('blue',(x+.31*(y-170)>=51)&(x+.31*(y-170)<88)&(y>=171)&(y<356))]:
  u=Y[:,mask];a=np.c_[np.ones(9),np.linspace(-1,1,9)]
  res=u-a@np.linalg.lstsq(a,u,rcond=None)[0]
  out[tag][name]={'n':u.shape[1],'mean':u.mean(),'rms':np.sqrt((res**2).mean()),'abs95':np.percentile(abs(res),95)}
print(out)
(root/'Audit'/'pan541.json').write_text(json.dumps(out,indent=2))

