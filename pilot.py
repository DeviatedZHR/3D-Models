"""Local tagged character pilot. Run from a Git checkout. All builds go under Build/."""
from pathlib import Path
import json,sys,os,subprocess,shutil,tempfile,argparse
sys.dont_write_bytecode=True
import recipe as r
ROOT=Path(__file__).resolve().parent
V=r.read(ROOT/'version.json')
TAG=V['tag']
if TAG not in {f'V{n}' for n in range(62,72)} or V['motion']!={'V66':'V65','V67':'V65','V71':'V70'}.get(TAG,TAG):raise ValueError('未知快照')
def output():
    folder=ROOT/'Build'/TAG
    if not folder.resolve().is_relative_to(ROOT):raise ValueError('Build 路径越界')
    folder.mkdir(exist_ok=True,parents=True)
    return folder
def verify():
    rows=r.read(ROOT/'files.json')
    bad=[]
    for rel,expected in rows.items():
        f=ROOT/rel
        if not f.is_file() or not f.resolve().is_relative_to(ROOT) or r.sha(f)!=expected:bad.append(rel)
    if bad:raise RuntimeError('与历史快照不同或 LFS 内容未就绪，首批差异为 '+str(bad[:7])+'。编辑后请使用 preview 或 develop。')
    print(TAG,'快照文件已核对',len(rows),flush=True)
def bundle(job,data,kind,exact):
    result=job/'page.html'
    target=output()/(kind+'.html')
    if target.is_symlink() or target.is_junction():raise ValueError('输出文件不能为链接')
    subprocess.run([sys.executable,'-B','-X','utf8',str(ROOT/'Web'/'bundle.py'),str(data),str(result)],
                   cwd=ROOT,env=r.environment(job),check=True)
    info={'tag':TAG,'sha256':r.sha(result),'bytes':result.stat().st_size,'expected':V['sha256'],'kind':kind}
    info['identical']=info['sha256']==V['sha256'] and info['bytes']==V['size']
    print(json.dumps(info,ensure_ascii=False),flush=True)
    if exact and not info['identical']:raise RuntimeError('与原版校验不符，保留现有成品')
    os.replace(result,target)
    f=job/'result.json';f.write_text(json.dumps(info,indent=2),'utf-8')
    os.replace(f,output()/(kind+'.json'))
    print('已生成',target,flush=True)
    return target
def main():
    parser=argparse.ArgumentParser(description='基石少女本地版本试点 '+TAG)
    parser.add_argument('action',choices=['verify','build','preview','rebuild','develop','qa','model-test'])
    parser.add_argument('--retarget',action='store_true',help='重新计算站姿重定向及适用的手臂轨道')
    parser.add_argument('--keep',action='store_true',help='保留独立解算目录，便于检查或复用')
    parser.add_argument('--worker',action='store_true',help='在 V71 网页的临时测试副本上检查后台解算')
    parser.add_argument('--preview',action='store_true',help='检查 preview.html 而非 index.html')
    opt=parser.parse_args()
    if opt.retarget and V['motion'] not in ('V69','V70'):parser.error('此版从已校准轨道开始，--retarget 适用于 V69 至 V71')
    if opt.retarget and opt.action not in ('rebuild','develop'):parser.error('--retarget 仅配合 rebuild 或 develop')
    if (opt.worker or opt.preview) and opt.action!='qa':parser.error('--worker 和 --preview 只用于 qa')
    if opt.action in ('verify','build','rebuild','model-test'):verify()
    if opt.action=='verify':return
    if sys.flags.optimize:raise RuntimeError('请关闭 Python -O 优化，保留数据检查')
    folder=output()
    job=Path(tempfile.mkdtemp(prefix='job-',dir=folder))
    print('独立工作目录',job,flush=True)
    success=False
    try:
        if opt.action in ('build','preview'):
            strict=opt.action=='build'
            bundle(job,ROOT/'Data','index' if strict else 'preview',strict)
        elif opt.action in ('rebuild','develop'):
            strict=opt.action=='rebuild'
            r.init(ROOT,job)
            if opt.retarget:r.retarget(job,V['motion'])
            r.export(job,V['motion'])
            samples=r.diagnose(ROOT,job)
            shutil.copyfile(job/'samples.json',folder/(opt.action+'-samples.json'))
            if strict and not all(t['ok'] for t in samples.values()):raise RuntimeError('Blender 重新采样与原版不一致。参见 samples.json')
            data=r.pack(job,V['motion'],TAG)
            changes=r.compare(ROOT,data)
            print('与原始数据不同的文件数',len(changes),flush=True)
            if strict and changes:raise RuntimeError(str(changes[:8]))
            bundle(job,data,'rebuilt' if strict else 'development',strict)
        elif opt.action=='model-test':
            model=ROOT/'Source/V62/Blender/基石少女-V62-X2.blend'
            (job/'Source').mkdir()
            for stage in ('edit','reopen'):
                r.run(job,stage,r.blender(),'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','6','--python-exit-code','1','-P',ROOT/'Tests/check_scene.py','--',model,stage)
            assert r.sha(model)==V['source']
            print((job/'model.json').read_text('utf8'),flush=True)
            shutil.copyfile(job/'model.json',folder/'model-test.json')
        elif opt.action=='qa':
            from Tests import browser
            name='preview' if opt.preview else 'index'
            f=folder/(name+'.html')
            if not f.exists():raise FileNotFoundError('请先运行 '+('preview' if opt.preview else 'build'))
            if not opt.preview and r.sha(f)!=V['sha256']:raise ValueError('页面版本不同')
            if opt.worker and TAG!='V71':raise ValueError('仅 V71 采用 Worker')
            data=browser.test(f,job,TAG,opt.worker,r.environment(job))
            data['sha256']=r.sha(f)
            (folder/(name+('-worker.json' if opt.worker else '-qa.json'))).write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
            print(data.get('eventChecks',data.get('report')),flush=True)
        success=True
    finally:
        if not opt.keep and success:
            assert job.resolve().parent==folder.resolve() and job.name.startswith('job-') and not job.is_junction()
            shutil.rmtree(job)
        else:print('保留诊断目录',job,flush=True)
if __name__=='__main__':main()
