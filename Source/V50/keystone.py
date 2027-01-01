"""One entry point for the local V50 project. The original V48 branch is not loaded."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True

def blender():
    candidates=[os.environ.get('BLENDER_EXE'),shutil.which('blender')]
    if sys.platform=='win32':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT,r'Applications\blender.exe\shell\open\command') as key:
                s=winreg.QueryValue(key,None)
                candidates.append(s.split('"')[1] if s.startswith('"') else s.split(' ')[0])
        except OSError:pass
        candidates+= [r'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe',
                      r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe']
    for s in candidates:
        if s and Path(s).is_file():return s
    raise SystemExit('未找到 Blender 5.3。请用 BLENDER_EXE 指向本机 blender.exe。')

def run(command):
    return subprocess.run([str(x) for x in command]).returncode
def bkg(script,params):
    return run([blender(),'--factory-startup','--offline-mode','-b','-t','5','--disable-autoexec','--python-exit-code','1','-P',ROOT/script,'--',*params])
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def check():
    from Physics.status import audit
    from Runtime.serve import check_catalog, resolve_files
    print(check_catalog(resolve_files()))
    test=audit(ROOT)
    print('Physics:',test['tracks'],test['frames'],'stale:',test['stale'])
    errors=list(test['stale'])
    for role in ('master','game'):
        info=json.loads((ROOT/f'Motion/Blender/{role}-bindings.json').read_bytes())
        for p,k in [(ROOT/f'Model/Blender/{role}.blend','model_sha256'),(ROOT/f'Motion/Blender/{role}-actions.blend','bank_sha256')]:
            if sha(p)!=info[k]:errors.append(str(p))
    manifest=ROOT/'Baseline.sha256'
    if not manifest.is_file() or not manifest.stat().st_size:
        errors.append('Baseline.sha256')
    else:
        for row in manifest.read_text('utf8').splitlines():
            ref,name=row.split('  ',1)
            f=ROOT/name
            if not f.resolve().is_relative_to(ROOT) or not f.is_file() or sha(f)!=ref:errors.append(name)
    if errors:
        print('Changed or missing baseline resources:',*errors,sep='\n');return 1
    print('OK: V50 model, action banks, streams, runtime and physics cache.');return 0

def main():
    cli=argparse.ArgumentParser(description='基石少女 V50 本地工程')
    cli.add_argument('task',choices=['list','edit','inspect','preview','replay','check','solve','retarget','trial'])
    cli.add_argument('args',nargs=argparse.REMAINDER)
    args=cli.parse_args()
    key=args.task
    if key=='list':
        for a in json.loads((ROOT/'Motion/catalog.json').read_bytes())['clips']:
            print(a['id'].ljust(11),str(a['frames']).rjust(4),'f',a['label'],a['timeline'])
        return 0
    if key=='edit':
        ap=argparse.ArgumentParser()
        ap.add_argument('--role',choices=('master','game'),default='master')
        ap.add_argument('--name',default=datetime.datetime.now().strftime('edit-%Y%m%d-%H%M%S'))
        ap.add_argument('--open',action='store_true')
        e=ap.parse_args(args.args)
        if not re.fullmatch(r'[\w-]{1,64}',e.name):ap.error('请输入短名称，不含斜杠或空格。')
        src=ROOT/'Model/Blender'/(e.role+'.blend')
        dest=ROOT/'Edits'/e.name
        if not dest.resolve().is_relative_to(ROOT):ap.error('无效路径')
        base=json.loads((ROOT/'Motion/Blender'/(e.role+'-bindings.json')).read_bytes())['model_sha256']
        if sha(src)!=base:raise ValueError('The baseline changed. Check the model before starting an edit.')
        dest.mkdir(exist_ok=False,parents=True)
        other=dest/src.name
        with src.open('rb') as a,other.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
        if sha(other)!=base:raise ValueError('Copy check failed')
        info=dict(project='V50',source='V49',role=e.role,model_sha256=base,
                  rig_sha256=sha(ROOT/'Rig/rig156.json'),catalog_sha256=sha(ROOT/'Motion/catalog.json'),
                  physics_reference_sha256=sha(ROOT/'Validation/Physics/recompute.json'))
        with (dest/'origin.json').open('x',encoding='utf8') as f:json.dump(info,f,indent=2)
        print(other)
        if e.open:
            subprocess.Popen([blender(),'--disable-autoexec',str(other)])
        return 0
    if key=='inspect':return bkg('Tools/inspect_edit.py',args.args)
    if key=='replay':return bkg('Blender/compose.py',args.args)
    if key=='check':return check()
    entry={'solve':'Physics/solve.py','preview':'Runtime/serve.py','trial':'Runtime/preview_solve.py','retarget':'Motion/new_take.py'}[key]
    if key=='retarget' and '--blender' not in args.args:args.args+=['--blender',blender()]
    return run([sys.executable,'-B',ROOT/entry,*args.args])
if __name__=='__main__':sys.exit(main())
