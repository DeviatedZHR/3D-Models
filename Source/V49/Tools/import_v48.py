"""One-way V48 -> modular working set. Run with python -B. Never write into the release."""
from pathlib import Path
import hashlib,json,shutil,gzip
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT.parent/'V48'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(rel,b):
    p=ROOT/rel
    if not p.resolve().is_relative_to(ROOT):raise ValueError(p)
    if p.exists():
        if p.read_bytes()!=b:raise FileExistsError(f'Edited or mismatched input: {p}')
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    return p
def copy(src,dst):
    return write(dst,(SRC/src).read_bytes())
def save(p,s):
    return write(p,(json.dumps(s,indent=2,ensure_ascii=False)+'\n').encode())
def main():
    for d,e in [('SolverOutput','Cache/SolverOutput'),('Anatomy/Delta','Cache/Anatomy/Delta'),('Motion/sources','Motion/sources')]:
        for f in sorted((SRC/d).rglob('*')):
            if f.is_file():copy(f,Path(e)/f.relative_to(SRC/d))
    for f in ('sequence48.json','extension48.json','built48_master.json','built48_game.json'):
        copy('Studio/'+f,'Validation/Reference/'+f)
    for f in ('rig156.json','rig.json','bind.npz','shoe.npz'):
        copy('Motion/'+f,'Rig/'+f)
    catalog=[]
    for d,b in [('lab','Motion'),('cross','Check'),('moves','Research/moves'),('trial','Blind')]:
        for clip in json.loads((SRC/'Site/assets'/d/'clips.json').read_bytes()):
            name=clip['id']
            p=copy(f'{b}/{name}.bin',f'Motion/Clips/{name}.bin')
            assert sha(p)==clip['sha256'] and p.stat().st_size==clip['frames']*156*7*4
            catalog.append((d,clip))
    copy('Show/legacy.bin','Motion/Clips/legacy.bin')
    routes={}
    for f in sorted((SRC/'Site/assets').rglob('*')):
        if not f.is_file():continue
        a=f.relative_to(SRC/'Site/assets')
        if a.parts[0] in ('v46','v47','legacy.json','mesh.gz','support.gz','character.glb.gz','full.json','model.json'):continue
        if len(a.parts)>1:
            if f.name=='clips.json':dst='Motion/Groups/'+a.parts[0]+'.json'
            elif '-' not in f.name:dst='Motion/Clips/'+f.name
            elif f.name.endswith('-body.gz'):dst='Cache/Web/'+f.name
            else:dst='Cache/SolverOutput/'+f.name
        elif f.name in ['full.gz','turn.gz','motion.gz']:dst='Motion/Clips/'+f.name
        elif f.name.endswith(('-contact.gz','-overlay.gz','-body.gz')) or f.name=='contacts.gz':dst='Cache/Web/'+f.name
        else:dst='Model/Web/'+f.name
        copy(f,dst)
        routes[a.as_posix()]=dst
    from static_web import split
    split()
    routes.update({'character.glb.gz':'Model/Web/character-static.glb.gz', 'full.json':'Model/Web/static-full.json', 'model.json':'Model/Web/static-model.json'})
    routes={k:routes[k] for k in sorted(routes,key=Path)}
    save('Runtime/routes.json',routes)
    rig=ROOT/'Rig/rig156.json'
    timeline=json.loads((SRC/'Studio/built48_game.json').read_bytes())['frames']
    ids={s[0]:s[1:] for s in timeline}
    entries=[]
    for d,c in catalog:
        n=c['id']
        base=ROOT/'Motion/Clips'
        assert gzip.decompress((base/(n+'.gz')).read_bytes())==(base/(n+'.bin')).read_bytes()
        assert ids[n][1]-ids[n][0]+1==c['frames']
        entries.append(dict(id=n,label=c['label'],group=d,frames=c['frames'],fps=c['fps'],timeline=[ids[n]],sha256=c['sha256'],path=f'Motion/Clips/{n}.bin'))
    entries.append(dict(id='legacy',label='历史两段',group='legacy',frames=673,fps=24,timeline=[[701,1276],[1301,1397]],sha256=sha(ROOT/'Motion/Clips/legacy.bin'),path='Motion/Clips/legacy.bin'))
    assert len(entries)==21 and sum(c['frames'] for c in entries)==2611
    save('Motion/catalog.json',dict(version=1,rig_sha256=sha(rig),encoding='little endian float32 [frames,156,7] XYZW + XYZ',clips=entries))
    print('Imported',len(routes),'routes,',len(entries),'clip groups.')
if __name__=='__main__':main()
