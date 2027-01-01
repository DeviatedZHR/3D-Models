"""Candidate C shares the readback schema. dataC's second slot B always denotes C."""
from bake import *
def run():
 target=P/'dataC';target.mkdir()
 history={};s=refs()
 for clip,groups in windows.items():
  cases=[];history[clip]=[]
  pad=np.load(P/'tempo'/(clip+'.npz'))['padded']
  for anim,(lo,hi,phase) in zip(pad,groups):
   z,t=make(anim);cases.append(z);history[clip].append(t)
   print(clip,lo,t['seconds'],flush=True)
  src=np.load(P/'data'/(clip+'.npz'))
  d={k:src[k] for k in src.files if k.startswith('A_') or k in ('anim_orig','frames')}
  d['anim']=np.concatenate([a[margin:-margin]for a in pad])
  d.update({'B_'+k:v for k,v in group(cases).items()})
  d['slot_B']=np.array('E3-C')
  np.savez_compressed(target/(clip+'.npz'),**d)
 log(target/'times.json',history)
 assert refs()==s
if __name__=='__main__':run()
