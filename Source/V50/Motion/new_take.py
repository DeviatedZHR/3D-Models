"""Build an isolated raw take, preserving the original development and validation partition."""
from pathlib import Path
import argparse, hashlib, json, subprocess, shutil, re
from bvh385 import Bvh
from retarget import prepare
P=Path(__file__).resolve().parent

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('bvh',type=Path,help='Original BVH in the supported skeleton family')
 ap.add_argument('output',type=Path,help='New directory, must not exist')
 ap.add_argument('--master',type=Path,help='Optional explicit master for controlled compatibility tests. Defaults to the detached V49 master.')
 ap.add_argument('--id',required=True,help='New short name, letters/numbers/dash/underscore')
 ap.add_argument('--label')
 ap.add_argument('--first',type=int,help='Zero-based, inclusive (default first motion sample)')
 ap.add_argument('--last',type=int,help='Zero-based, inclusive (default last motion sample)')
 ap.add_argument('--family',choices=('bandai','cmu','hold'),help='Optional override for a renamed BVH')
 ap.add_argument('--blender',default=shutil.which('blender'),help='Blender 5.3 executable, defaults to PATH')
 ap.add_argument('--credit',default='',help='Source, author and licence notes')
 a=ap.parse_args()
 if a.id.lower() in {c['id'].lower() for c in json.loads((P/'catalog.json').read_bytes())['clips']}:ap.error('Existing shared clip ID')
 if a.output.resolve().is_relative_to(P.parent) and not a.output.resolve().is_relative_to(P.parent/'Temp'):
  ap.error('Choose a new take folder under Temp/ for local testing')
 if not a.blender:ap.error('Specify --blender if Blender 5.3 is not on PATH')
 if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,47}',a.id):ap.error('Invalid take ID')
 if a.id.lower() in {c['id'].lower() for c in json.loads((P/'split.lock.json').read_bytes())}:ap.error('Take ID reserved by the frozen study')
 if a.output.exists():ap.error('Output must be a new directory')
 src=Bvh(a.bvh);family=a.family or src.mode
 first=max(int(family=='cmu'),a.first if a.first is not None else 0)
 last=a.last if a.last is not None else src.count-1
 if not (first<last<src.count and (last-first)*src.dt>=1/24):ap.error('Invalid source range or too short')
 rec=dict(id=a.id,label=a.label or a.id,split='extra',source=family+'/'+a.bvh.name,inclusive=[first,last],sha256=src.sha,credit=a.credit)
 dest=a.output.resolve();dest.mkdir(parents=True,exist_ok=False)
 saved=dest/'sources'/rec['source'];saved.parent.mkdir(parents=True);shutil.copyfile(a.bvh,saved)
 info=prepare(rec,dest)
 (dest/'clips.json').write_text(json.dumps([info],ensure_ascii=False,indent=2),'utf8')
 subprocess.run([a.blender,'--factory-startup','--offline-mode','-b','-t','3','--disable-autoexec','--python-exit-code','1','-P',str(P/'export.py'),'--','--output',str(dest)]+(['--master',str(a.master.resolve())]if a.master else []),check=True)
 b=(dest/(a.id+'.bin')).read_bytes()
 if len(b)!=info['frames']*156*7*4:raise ValueError('Invalid exported pose stream')
 (dest/'receipt.json').write_text(json.dumps(dict(**rec,output_frames=info['frames'],output_sha256=hashlib.sha256(b).hexdigest()),ensure_ascii=False,indent=2),'utf8')
 print('Raw only. Validate skeleton and floor contact before adding this take to a new project.',flush=True)
if __name__=='__main__':main()
