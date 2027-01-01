import runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
exec0=runpy.run_path(str(p/'frames.py'))
cs=exec0['cams'];js=exec0['json'];np=exec0['np']
for f in list(cs):
 if f not in ('1058','1065'):del cs[f];continue
 c=cs[f];z=np.subtract(c['position'],c['target']);z/=np.linalg.norm(z);up=np.array(c['up']);rt=np.cross(up,z)
 offset=(rt*(-12.)-up*44.)*c['height_m']/360
 for field in ['position','target']:c[field]=(np.array(c[field])+offset).tolist()
 c.update(width=1024,height=1024,height_m=.477,ortho_scale=.477)
(exec0['out']/'camera_extra.json').write_text(js.dumps(cs,indent=1),'utf8')
for k in sys.argv[-1]:
 s=exec0['load'](k);exec0['render'](k,s,True)
