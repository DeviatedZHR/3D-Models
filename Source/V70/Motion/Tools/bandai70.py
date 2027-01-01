"""Normalize Bandai Namco BVH node names and hand axes before the common transfer."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import transfer70 as adapter
from transfer70 import here,root,sha,np,Bvh
class BandaiToCommon(Bvh):
 def resample(self,*args):
  p,q=super().resample(*args)
  for side,letter,s in [('Left','L',1),('Right','R',-1)]:
   for local,bone in [('UpLeg','UpperLeg'),('Foot','Foot'),('Arm','UpperArm'),('ForeArm','LowerArm'),('Hand','Hand'),('Shoulder','Shoulder')]:
    self.idx[side+local]=self.idx[bone+'_'+letter]
   # Bandai Hand:End has zero length and no digit channels. Reconstruct
   # the hand basis from its recorded rotation, following V58/arms58.py.
   h=self.idx[side+'Hand']
   for name,k in [('FingerBase',0),('Thumb',1)]:
    self.idx[side+name]=p.shape[1]
    p=np.concatenate([p,(p[:,h,:]+s*q[:,h,:,k])[:,None,:]],axis=1)
  return p,q
def main():
 path=root/'V45/Motion/sources/bandai/dataset-1_bow_happy_001.bvh'
 raw=Bvh(path)
 adapter.Bvh=BandaiToCommon
 try:ch,info=adapter.transfer(path,0,raw.count-1)
 finally:adapter.Bvh=Bvh
 out=here/'Temp/takes-bow.npz'
 np.savez(out,**ch)
 key='bow'
 source=here/'Audit/upper65-sources.json'
 data=json.loads(source.read_bytes()) if source.exists() else {}
 data[key]=dict(title='开心鞠躬',frames=info['frames'],fps=24,source=path.name,path=path.relative_to(root).as_posix(),range=[0,raw.count-1],source_fps=1/raw.dt,sha256=sha(path),retarget_sha256=sha(out),method='V45 Bandai Namco full recording, normalized BVH names and virtual finger axes, common V70 transfer',adapter=sha(Path(adapter.__file__)),ingest=sha(Path(__file__)),credit='© 2022 Bandai Namco Research Inc. All Rights Reserved.',license='CC BY-NC 4.0',url='https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset',info=info)
 source.write_text(json.dumps(data,indent=1,ensure_ascii=False),'utf8')
 print(info['frames'],info['torso_pitch_before_deg'],info['torso_pitch_after_deg'],info['chest_approach'])
if __name__=='__main__':main()
