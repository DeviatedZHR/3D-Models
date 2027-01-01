"""Run a new continuous HOLD segment against the same Blender outfit and report contact candidates.
python -X utf8 -B V56.1/Tools/test_walk.py --source S0_normal_walk_0.bvh --first 2100 --samples 96 --tag T230
Only for the HOLD 120 Hz setup used here. No modifications to the Q1 or R1 project or evaluation manifest.
"""
from pathlib import Path
import subprocess,sys,json,re,hashlib,argparse,os
base=Path(__file__).resolve().parents[1];tools=base/'Tools'
p=argparse.ArgumentParser()
p.add_argument('--source',required=True)
p.add_argument('--first',type=int,required=True)
p.add_argument('--samples',type=int,default=96)
p.add_argument('--tag',required=True)
p.add_argument('--blender',default=r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe')
a=p.parse_args()
assert re.fullmatch(r'T[0-9]{3,6}',a.tag)
assert a.samples>=36 and a.first>=0
name='new'+a.tag
work=base/'Temp';source=base.parent/'V49/Motion/sources/hold'/a.source
assert source.is_file() and source.name==a.source and source.suffix=='.bvh'
blend=work/('基石少女-V56.1-'+a.tag+'.blend')
report=base/'Audit'/('check-'+a.tag+'.json')
reg=base/'Audit'/(name+'.json')
assert not any(q.exists()for q in (blend,report,reg,tools/(name+'.npz')))
reg.write_text(json.dumps({name:[a.source,a.first,a.first+5*(a.samples-1),hashlib.sha256(source.read_bytes()).hexdigest()]},indent=1),'utf8')
env=dict(os.environ,TEMP=str(work),TMP=str(work),PYTHONDONTWRITEBYTECODE='1')
def run(argv):
 subprocess.run(list(map(str,argv)),check=True,cwd=base.parent,env=env)
run([sys.executable,'-X','utf8','-B',tools/'stride56.py',name,reg])
cmd=[a.blender,'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','5','--python-exit-code','1','-P']
run(cmd+[tools/'build.py','--',a.tag,'15','test',name])
run(cmd+[tools/'check56.py','--',blend,a.tag,1900,1899+a.samples,1,1900])
r=json.loads(report.read_bytes())['summary']
print('检测结果',report,'\n相交帧区间',json.dumps({key:r[key] for key in ['hits','inner','seam']},ensure_ascii=False),'\n缝点数',r['anchors'],'\n双足离地',r['airborne'])
