"""Package release files, avoid stale comparison branches and all experimental paths."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def jsonfile(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def main():
 info=dict(project='基石少女',version='V50',type='garment',baseline='V49 / V48 frozen',date='2026-12-28',joints=156,fps=24,tracks=20,history=673,frames=1938,
         web='Runtime/serve.py',garments=['0937','0938','0939','0940','0943','0946','0947','0974','0975'],archive='Baseline.sha256')
 info['pins']={str(p.relative_to(R).as_posix()):sha(p) for p in [R/'Rig/rig156.json',R/'Model/Blender/master.blend',R/'Model/Blender/game.blend',R/'Model/Web/character-static.glb.gz',R/'Model/Web/garments50.json',R/'Rig/seams50.json',R/'Physics/reference.json',R/'Motion/catalog.json']}
 jsonfile(R/'VERSION.json',info)
 selected=set()
 for d in ['Blender','Model','Rig','Motion','Runtime','Physics','Cache','Lining','Validation/V50','Tailor','Fabric/Compare','Fabric/Source','Review']:
  for f in (R/d).rglob('*'):
   rel=f.relative_to(R).as_posix()
   if not f.is_file() or '__pycache__'in rel or 'edge-' in rel or f.suffix in ('.pyc','.log','.blend1') or rel.startswith(('Review/Frames','Validation/V50/try','Lining/Probes/')):continue
   if rel.startswith('Review/Stills/')and not f.name.startswith(('new-','ref-','detail-','peak-','poster.')):continue
   if rel.startswith('Tailor/')and f.name in ('trial.py','strain_test.py','enable.py','bprobe.py','strip.py','baseline.py','edges.py','openings.py','probe.py'):continue
   if rel in ('Blender/verify49.py','Blender/extract.py'):continue
   if rel.startswith('Review/')and f.suffix in ['.mp4'] and '基石' in f.name:continue
   selected.add(rel)
 for glob in ['*.cmd','Fabric/*.md','Fabric/*.json','Fabric/*.html','Fabric/Mask.png','Fabric/Material_upper_body.png','Fabric/repaint.py','Fabric/fabric50.py','Fabric/verify_fabric.py','Fabric/sample_light.py','Tools/inspect_edit.py','Tools/verify_assets.py','Tools/prepare_release.py','Tools/release50.py','VERSION.json','Lining/Probes/pre_relax.json','Validation/Physics/recompute.json','keystone.py']:
  for f in R.glob(glob):selected.add(f.relative_to(R).as_posix())
 checks=[sha(R/x)+'  '+x for x in sorted(selected)]
 (R/'Baseline.sha256').write_text('\n'.join(checks)+'\n',encoding='utf8')
 print(len(checks),'entries',sum((R/f).stat().st_size for f in selected)/2**20,'MiB')
if __name__=='__main__':main()
