"""Build clips using the tagged Blender source and rotation tracks, inside a private job."""
from pathlib import Path
import os,shutil,sys,json,hashlib,subprocess
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
def blender():
    for p in [os.getenv('BLENDER_EXE'),shutil.which('blender'),r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe',r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe']:
        if p and Path(p).is_file():return str(Path(p).resolve())
    raise FileNotFoundError('请将 BLENDER_EXE 指向 Blender 5.3.1 的 blender.exe')
def environment(job):
    temp=job/'tmp';temp.mkdir(exist_ok=True)
    return dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',TMP=str(temp),TEMP=str(temp),TMPDIR=str(temp),
                BLENDER_USER_RESOURCES=str(job/'user'),BLENDER_USER_CONFIG=str(job/'user/config'),BLENDER_USER_SCRIPTS=str(job/'user/scripts'),
                PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',NUMBA_CACHE_DIR=str(temp/'numba'))
def run(job, label, *args):
    src=job/'Source'
    print(' •',label,flush=True)
    with (job/(label+'.log')).open('wb') as log:
        r=subprocess.run([str(a) for a in args],cwd=src,env=environment(job),stderr=subprocess.STDOUT,stdout=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if r.returncode:
        print((job/(label+'.log')).read_text('utf-8',errors='replace')[-1800:],flush=True)
        raise RuntimeError(label+' 运行失败，详见 '+str(job/(label+'.log')))
def init(root,job):
    src=job/'Source'
    shutil.copytree(root/'Source',src)
    for v in ['V62','V63','V64','V65','V68','V68/Motion','V69','V69/Motion','V70','V70/Motion']:
        for d in ('Temp','Audit'):(src/v/d).mkdir(exist_ok=True,parents=True)
def jobs(v):
    greet=('greet','V63/Tools/greet.py','')
    idle=('idle','V64/Tools/idle.py','poise')
    if v=='V62':
        return [('x1','V62/Tools/capture.py','X1 0 read')]
    if v=='V63':
        return [greet,('four','V63/Tools/takes_export.py','raise guide squat bow')]
    if v=='V64':
        return [greet,('three','V64/Tools/takes_export.py','raise guide squat'),
                ('bow','V64/Tools/bow64_courtesy.py','courtesy2'),idle]
    if v in ('V65','V68'):
        upper=[('upper','V65/Tools/upper65_export.py','cross reach talk')] if v=='V65' else [
                ('upper','V68/Motion/Tools/export68.py','V68/Motion cross reach talk'),
                ('bend','V68/Motion/Tools/export68.py','V68/Motion bend')]
        return upper+[('turn','V65/Tools/leg65_export.py','turn'),('seat','V65/Tools/leg65_export.py','seat'),idle,greet]
    if v=='V69':
        return [('upper','V69/Motion/Tools/export69.py','V69/Motion drink talk'),
                ('bow','V69/Motion/Tools/export69.py','V69/Motion bow'),
                ('bend','V69/Motion/Tools/export69.py','V69/Motion bend'),
                ('soft','V69/Tools/soft_export.py','soft'),
                ('turn','V65/Tools/leg65_export.py','turn'),
                ('seat','V65/Tools/leg65_export.py','seat'),
                ('idle','V64/Tools/idle.py','poise'),
                ('greet','V63/Tools/greet.py','')]
    if v=='V70':
        return [('upper','V70/Motion/Tools/export70.py','V70/Motion bow drink talk bend'),
                ('leg','V70/Motion/Tools/leg70.py','V70/Motion soft turn'),
                ('seat','V70/Motion/Tools/leg70.py','V70/Motion seat'),
                ('idle','V70/Motion/Tools/quiet70.py','idle'),
                ('greet','V70/Motion/Tools/quiet70.py','greet')]
    raise ValueError(v)
def retarget(job,v):
    sub=f'{v}/Motion/Tools'
    for f in [f'transfer{v[1:]}.py',f'bandai{v[1:]}.py']+(['legprep70_primary.py'] if v=='V70' else []):
        run(job,'prepare-'+Path(f).stem,sys.executable,'-B','-X','utf8',f'{sub}/{f}')
def export(job,v,only=None):
    src=job/'Source'
    for label,script,spec in jobs(v):
        if only and label not in only:continue
        run(job,label,blender(),'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','6','--python-exit-code','1','-P',src/script,'--',*spec.split())
        if label=='greet' and v in ('V64','V65','V68','V69'):shutil.copyfile(src/'V63/Temp/greet.npy',src/'V64/Temp/greet.npy')
def diagnose(root,job):
    result={}
    tag=read(root/'version.json')['tag']
    if tag=='V62':
        f=job/'Source/V62/Temp/xyz-X1.npy'
        expected=read(root/'Source/V62/Tools/inputs.json')[f.name]
        actual=sha(f)
        result['X1']={'ok':actual==expected,'sha256':actual,'expected':expected,'poses':384}
    for clip in read(root/'Data/web.json').get('clips',[]):
        name=clip['name']
        if tag=='V63':rel='V63/Temp/'+('greet.npy' if name=='greet' else 'takes-'+name+'.npy')
        elif tag=='V64':rel='V64/Temp/'+clip['input']
        else:rel=clip['input']
        f=job/'Source'/rel
        got=sha(f) if f.is_file() else None
        result[clip['name']]={'ok':got==clip['sha'],'sha256':got,'expected':clip['sha'],'poses':clip['count']}
    (job/'samples.json').write_text(json.dumps(result,indent=2),'utf-8')
    print('采样复核',[(k,v['ok']) for k,v in result.items()],flush=True)
    return result
def pack(job,v,tag):
    # Do not copy compressed packets from earlier releases.
    name='pack.py' if v in ('V63','V64','V65') else 'pack'+v[1:]+'.py'
    source=job/'Source'/v/'Tools'/name
    s=source.read_text('utf-8')
    if int(v[1:])>=65:
        old=[line for line in s.splitlines() if line.startswith("prior=read(")]
        if len(old)!=1:raise ValueError('无法确认历史缓存入口')
        s=s.replace(old[0],"prior=dict(meta, clips=[])")
    rebuilt=source.with_name('repack.py')
    rebuilt.write_bytes(s.encode('utf-8'))
    args=['--courtesy2','--poise'] if v=='V64' else []
    run(job,'pack',sys.executable,'-B','-X','utf8',rebuilt,*args)
    folder=source.parents[1]/'Temp'
    if v!='V62':order_metadata(folder,tag)
    return folder
def order_metadata(folder,tag):
    # Preserve the earlier writer's key order, which depended on cache hits.
    # Reuse only key names, never motion values or an earlier payload.
    orders=read(folder.parent/'Tools/clip-keys.json')
    p=folder/'web.json'
    meta=read(p)
    if tag in ('V66','V67'):
        meta['version']=tag[1:]
        meta['seat']['y']=.278
    for i,clip in enumerate(meta['clips']):
        keys=orders.get(clip['name'],[])
        if set(keys)==set(clip):
            meta['clips'][i]={key:clip[key] for key in keys}
    p.write_bytes(json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode('utf8'))
def compare(root,folder):
    return [f.name for f in (root/'Data').iterdir() if f.is_file() and (not (folder/f.name).is_file() or sha(f)!=sha(folder/f.name))]

