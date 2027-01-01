"""Build an independent, single-clip V48 laboratory from Motion/new_take.py output."""
from pathlib import Path
import argparse,sys,subprocess,hashlib,json,shutil,re
root=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('take',type=Path,help='Directory made by Motion/new_take.py')
    parser.add_argument('output',type=Path,help='A new directory. The original 17 clips are never edited.')
    args=parser.parse_args()
    source=args.take.resolve()
    dest=args.output.resolve()
    if dest.exists():parser.error('Select a new output directory')
    if dest.is_relative_to(root/'Site') or dest.is_relative_to(root/'Engine') or dest.is_relative_to(source):
        parser.error('Output would overlap a source tree')
    clips=json.loads((source/'clips.json').read_bytes())
    receipt=json.loads((source/'receipt.json').read_bytes())
    if len(clips)!=1 or clips[0]['split']!='extra':parser.error('Expected one independent extra take')
    clip=clips[0];tag=clip['id']
    if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,47}',tag) or tag!=receipt['id']:
        parser.error('Unexpected take identifier')
    if tag.lower() in {v['id'].lower()for key in ('lab','moves','cross','trial')for v in json.loads((root/'Site/assets'/key/'clips.json').read_bytes())}|{'legacy','interactive','motion','full','turn','clips','body','shorts','anatomy','support','model','surface'}:parser.error('Use a new identifier')
    filename=tag+'.bin'
    data=(source/filename).read_bytes()
    if len(data)!=clip['frames']*156*7*4 or hashlib.sha256(data).hexdigest()!=receipt['output_sha256']:
        parser.error('Track integrity check failed')
    if clip['fps']!=24 or clip['frames']<2:parser.error('Expected a 24 Hz take with at least two samples')
    dest.mkdir(parents=True,exist_ok=False)
    for folder in ['Engine','Motion','WebDev','Anatomy']:(dest/folder).mkdir()
    for name in ['clips.json','receipt.json',filename]:shutil.copyfile(source/name,dest/'Motion'/name)
    for name in ['assemble48.py','bundle48.py','pack47.py']:shutil.copyfile(root/'WebDev'/name,dest/'WebDev'/name)
    for name in ['form.py','inspect47.py','drive.py','body.npz','shorts.npz','rings.npz']:shutil.copyfile(root/'Anatomy'/name,dest/'Anatomy'/name)
    for script in (root/'Engine').glob('*.py'):shutil.copyfile(script,dest/'Engine'/script.name)
    def ignore(folder,names):
        relative=Path(folder).relative_to(root/'Site')
        if relative==Path('.'):return {'offline'}
        if relative==Path('assets'):return {'lab','v45','v46','v47','trial','cross','moves'}
        return set()
    shutil.copytree(root/'Site',dest/'Site',ignore=ignore)
    html=dest/'Site/lab.html'
    html.write_text(html.read_text('utf8').replace('<a id="other" href=', '<a id="other" hidden href=').replace('<a id="new" href=', '<a id="new" hidden href='),'utf8')
    shutil.copyfile(source/'receipt.json',dest/'Site/Credits/imported-take.json')
    for command in [['Anatomy/drive.py',tag],['Engine/build.py','extra'],['WebDev/assemble48.py','--single']]:
        subprocess.run([sys.executable,'-B',*command],cwd=dest,check=True)
    assets=dest/'Site/assets/lab'
    info=json.loads((assets/'clips.json').read_bytes())
    assert info[0]['parts']==['caps','pose','collision','body']
    assert info[0]['sha256']==receipt['output_sha256']
    assert (dest/'Site/offline/lab'/f'{tag}-collision.gz.js').is_file()
    print(dest/'Site/lab.html')
if __name__=='__main__':main()

