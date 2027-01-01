"""Freeze untouched, local raw captures and all transfer parameters before simulation.
Run python -B -X utf8 V63/Tools/takes_prepare.py from D:/model."""
import hashlib,sys,json
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parents[1]
root=here.parent; prev=root/'V58/Tools'
sys.path.insert(0,str(prev))
from arms58 import transfer
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v=here/'Temp'
args={'raise':('双臂上举','V58/Temp/arms-dataset-2_raise-up-both-hands_active_043.bvh'),
      'guide':('展开双臂','V61/Temp/move-dataset-1_guide_happy_001.bvh'),
      'bow':('鞠躬','V49/Motion/sources/bandai/dataset-1_bow_normal_001.bvh')}
audit={}
for key,(title,path) in args.items():
 p=root/path
 ch,m=transfer(p)
 out=v/f'takes-{key}.npz'
 np.savez_compressed(out,**ch)
 audit[key]=dict(title=title,frames=m['frames'],fps=24,source=p.name.removeprefix('arms-').removeprefix('move-'),path=path,range=[0,m['source_count']-1],source_fps=m['source_rate_hz'],sha256=m['sha256'],retarget_sha256=sha(out),method='Unchanged V58/Tools/arms58.py transfer, complete capture, torso and arms, common endpoint fades.',adapter=sha(prev/'arms58.py'),credit='© 2022 Bandai Namco Research Inc. All Rights Reserved.',license='CC BY-NC 4.0',url='https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset',info=m)
# Supply only the source interval. Redirect V58's output locations into the current temporary directory.
text=(prev/'knees.py').read_text('utf8')
text=text.replace("base/'Tools'/(key+variant+'.npz')","outpath/(key+variant+'.npz')").replace("base/'Audit'/(key+variant+'.json')","outpath/(key+variant+'-source.json')")
ctx={'__file__':str(prev/'knees.py'),'__name__':'hold','outpath':v}
exec(text,ctx)
ctx['sources']={'takes-squat':('squatting_001',1075,1550)}
ctx['track']('takes-squat')
m=json.loads((v/'takes-squat-source.json').read_bytes())
audit['squat']=dict(title='屈膝蹲起',frames=m['frames'],fps=24,source=m['source'],path='V58/Motion/'+m['source'],range=m['range'],source_fps=120,sha256=m['sha256'],method='V58/Tools/knees.py and sitting.py, unaltered bilateral shoe contact and hip transfer. Second squat.',retarget_sha256=sha(v/'takes-squat.npz'),adapter=sha(prev/'knees.py'),credit='RAI Institute and Boston Dynamics',license='CC BY 4.0',url='https://github.com/rai-opensource/hold/tree/main/data/bvh/100_percent_scale',info=m)
for key,m in audit.items():
 assert m['sha256']==sha(root/m['path'])
 print(key,m['frames'],m['source'])
(here/'Audit/takes-sources.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),'utf8')
