"""Apply the same relaxed neutral shoulder correction to the idle loop and the non-gesturing arm."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parents[1];project=here.parents[1]
greeting='greet' in sys.argv
s=(project/'V64/Tools/idle.py').read_text('utf8').replace("project=here.parent\n","project=here.parents[1]\n")
if greeting:
 s=s[:s.index("exec(tool('stance62')")]+"""exec(tool('stance62'))
exec(tool('wave62'))
first=7600
sample(354)
module=tool('hello')
exec(module)
n=384
notes=install_hello()['notes']
"""+s[s.index("sample(354)\nsource="):]
 s=s.replace("key='poise' if poise else 'idle'", "key='greet'").replace("role='listen'", "role='greet'")
else:
 sys.argv+=['poise']
 s=s.replace("key='poise' if poise else 'idle'", "key='idle'")
s=s.replace("exec(tool('wave62')", """wave=tool('wave62').replace('-sign*(2.12+.32*sign+.35*sway+.41*air)','sign*(9.36-.32*sign-.35*sway-.41*air)')
exec(wave""")
s=s.replace('first=7600',"exec((project/'V69/Folds/panel69.py').read_text('utf8'))\nfirst=7600")
s=s.replace("exec(source[source.index('obs=sorted')",'''source=source.replace(" head=[];blink=[];eyes=[];shoes=[]"," head=[];blink=[];eyes=[];shoes=[];joints68=[]")
source=source.replace("  head.append(","  joints68.append({k:list(rig.matrix_world@rig.pose.bones[k].head) for k in ('DEF-Spine','DEF-Neck','DEF-Head','DEF-Thigh_1.L','DEF-Thigh_1.R','DEF-Knee_1.L','DEF-Knee_1.R','DEF-Shoulder.L','DEF-Shoulder.R','DEF-Wrist.L','DEF-Wrist.R','DEF-UpperArm_1.L','DEF-UpperArm_1.R','DEF-Forearm_1.L','DEF-Forearm_1.R') if k in rig.pose.bones})\\n  head.append(").replace(" row.update(head=head"," (here/'Audit'/('joints68-'+key+'.json')).write_text(json.dumps(joints68),'utf8')\\n row.update(head=head")
exec(source[source.index('obs=sorted')''')
s=s.replace("exec('if True:", """row['panel69']=hashlib.sha256((project/'V69/Folds/panel69.py').read_bytes()).hexdigest()
if key=='greet':
 wave_source=json.loads((project/'V62/Tools/wave62.json').read_bytes())
 fp=project/'V45/Motion/sources/bandai'/wave_source['source']
 assert hashlib.sha256(fp.read_bytes()).hexdigest()==wave_source['sha256']
 row.update(path=fp.relative_to(project).as_posix(),sha256=wave_source['sha256'],credit='© 2022 Bandai Namco Research Inc. All Rights Reserved. CC BY-NC 4.0. X2 rig, sampled right-arm gesture and procedural attention.')
exec('if True:""")
exec(s)
