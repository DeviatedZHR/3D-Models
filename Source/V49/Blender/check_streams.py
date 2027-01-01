"""Launch an isolated Blender process per take, aggregate its measured verification result."""
from pathlib import Path
import argparse,sys,subprocess,os,hashlib,json,shutil
root=Path(__file__).resolve().parents[1]
out=root/'Validation/Blender'
def read(path):return json.loads(path.read_bytes())
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--blender',default=os.getenv('BLENDER_EXE') or shutil.which('blender'))
 parser.add_argument('--summarize',action='store_true')
 args=parser.parse_args()
 clips={r['id']:r for r in read(root/'Motion/catalog.json')['clips'] if r['id']!='legacy'}
 files={}
 if not args.summarize and not args.blender:parser.error('Specify --blender')
 for clip,entry in clips.items():
  if not args.summarize:
   subprocess.run([args.blender,'--background','--factory-startup','--offline-mode','--disable-autoexec','-t','4','--python-exit-code','1','-P',str(root/'Blender/compose.py'),'--','game','--clip',clip,'--stream','--check','--in-memory'],check=True)
  record=read(out/('game-'+clip+'-stream.json'))
  if record['clip']!=clip or not record['all_match'] or record['frames']!=entry['frames']:raise ValueError(clip)
  files[clip]=dict(frames=record['frames'],different=record['frame_differences'],sha256=entry['sha256'])
 full={r:read(out/(r+'-all.json')) for r in ('game','master')}
 assert all(x['all_match'] and x['frames']==2611 and x['reopened'] for x in full.values())
 summary=dict(clips=files,frames=sum(r['frames'] for r in files.values()),all_streams_match=True,
              reopened_both={r:dict(frames=x['frames'],mesh_count=x['mesh_count'],vertex_count=x['vertices'],item_differences=x['item_differences'],spot_checks=len(x['mesh_shots'])) for r,x in full.items()})
 assert len(files)==20 and summary['frames']==1938
 (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')
 print('PASS: 20 independent takes, 1938 samples; both full projects, 2611 samples each.')
if __name__=='__main__':main()
