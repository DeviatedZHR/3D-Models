"""Re-sample arms at the actual gait samples; use the same solver as the standing gestures."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import transfer70 as t
from bandai70 import BandaiToCommon
from transfer70 import Bvh,np,here,root,sha,unit
def arms_for(data,raw,bandai=None):
 raw=Path(raw)
 key='source_frames'
 times=np.asarray(data[key])
 assert len(times)==len(data['root'])
 class Timed(Bvh):
  def resample(self,lo,hi,fps):
   start=max(self.first,int(np.floor(times.min())))
   end=min(self.count-1,int(np.ceil(times.max())))
   assert times.min()>self.first-1.1 and times.max()<self.count+1.1,(raw,times.min(),times.max(),self.count)
   p,m=self.fk(start,end+1)
   idx=(times-start).clip(0,end-start)
   i=np.floor(idx).astype(int).clip(0,len(p)-2)
   w=(idx-i)[:,None,None]
   p=p[i]*(1-w)+p[i+1]*w
   m=m[i]*(1-w[...,None])+m[i+1]*w[...,None]
   if 'UpperArm_L' not in self.idx:
    for s,side in [(1,'Left'),(-1,'Right')]:
     if side+'FingerBase' not in self.idx:
      h=self.idx[side+'Hand'];e=self.idx[side+'ForeArm']
      for name,T in [('FingerBase',unit(p[:,h]-p[:,e])),('Thumb',m[:,h,:,0])]:
       self.idx[side+name]=p.shape[1]
       p=np.concatenate([p,(p[:,h,:]+T)[:,None,:]],axis=1)
   return p,m
 class BTimed(BandaiToCommon,Timed):pass
 is_bandai='UpperArm_L' in Bvh(raw).idx
 t.Bvh=BTimed if is_bandai else Timed
 try:ch,info=t.transfer(raw,int(times[0]),int(times[-1]))
 finally:t.Bvh=Bvh
 L=info['leadingFrames']
 channels={'arm:'+name:v[L:L+len(times)] for name,v in ch.items() if name[0] in '左右'}
 assert len(channels)==12 and all(len(v)==len(times) for v in channels.values())
 return channels
def main():
 out={}
 for name,folder in [('soft','V69'),('turn','V65'),('seat','V65')]:
  master=root/folder
  d=dict(np.load(master/f'Temp/takes-{name}.npz'))
  row=json.loads((master/'Audit/leg65_sources.json').read_bytes())[name]
  if 'source_frames' not in d:d['source_frames']=np.array(row['metrics']['source_frames'])
  assert sha(root/row['path'])==row['sha256']
  channels=arms_for(d,root/row['path'])
  d.update(channels)
  dst=here/f'Temp/takes-{name}.npz'
  np.savez_compressed(dst,**d)
  row.update(retarget_sha256=sha(dst),adapter=sha(Path(t.__file__)),ingest=sha(Path(__file__)),method='V70 two-segment arm transfer in thorax coordinates, unchanged gait/seat phase and foot contacts')
  out[name]=row
  print(name,len(d['root']))
 (here/'Audit/leg65_sources.json').write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':main()
