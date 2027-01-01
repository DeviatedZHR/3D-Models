"""Measure evaluated local mesh positions over all active samples after V49 reassembly."""
from pathlib import Path
import sys,time
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common49 import *
def compare(s,role,clip,ranges,name,dest):
 start=time.monotonic();refs={};info=read(motion/(role+'-bindings.json'))
 for fn in ('sequence48.json','extension48.json'):
  q=read(root/'Validation/Reference'/fn)
  assert q['keys']==keys and not q['differences'] and q[roles[role]]==info['source_sha256']
  refs.update(q['sha256'])
 assert len(refs)==2611
 objs=targets(s,role)
 bufs=[np.empty(len(o.data.vertices)*3,'f') for o in objs]
 rows=[];badframes=0;baditems=0
 rec=dict(role=role,clip=clip,source=info['source_sha256'],model=info['model_sha256'],motion=info['bank_sha256'],reopened=dest is not None,mesh_count=len(objs),vertices=sum(len(t)//3 for t in bufs),tracks={},examples=rows)
 def log():
  rec.update(seconds=round(time.monotonic()-start,2),frame_differences=badframes,item_differences=baditems)
  write(valid/(name+'.json'),rec)
 count=0
 for track,seq in ranges.items():
  wrong_count=0
  for frame in seq:
   frame=int(frame);s.frame_set(frame)
   dg=bpy.context.evaluated_depsgraph_get()
   expected=refs[str(frame)]
   wrong=[]
   for k,o,t,h in zip(keys,objs,bufs,expected):
    q=o.evaluated_get(dg)
    q.data.vertices.foreach_get('co',t)
    if hashlib.sha256(t).hexdigest()!=h:wrong.append(k)
   count+=1
   if wrong:
    wrong_count+=1;badframes+=1;baditems+=len(wrong)
    if len(rows)<12:rows.append([frame,wrong])
   if count==1 or count%250==0:print('CHECK',role,count,badframes,round(time.monotonic()-start,1),wrong[:3],flush=True)
  rec['tracks'][track]=dict(frames=len(seq),different=wrong_count)
  rec['frames']=count;log()
 raw=read(valid/(role+'-source-shots.json'))
 shots=meshshots(s,[int(f)for f in raw if clip=='all' or int(f) in ranges[clip]])
 errors={f:[k for k in set(row)|set(raw[f]) if row.get(k)!=raw[f].get(k)]for f,row in shots.items()}
 rec['mesh_shots']={f:dict(tested=len(shots[f]),different=bad)for f,bad in errors.items()}
 rec['all_match']=not badframes and not any(errors.values())
 log()
 print('FINISHED',role,count,badframes,baditems,{f:bad[:5]for f,bad in errors.items() if bad},flush=True)
 assert rec['all_match'],str(rec['examples'][:1])
if __name__=='__main__':
 role,clip,name=args()
 file=temp/(name+'.blend')
 info=read(motion/(role+'-bindings.json'))
 ranges={'legacy':np.r_[701:1277,1301:1398]}
 ranges.update({n:np.arange(a,b+1)for n,a,b in info['tracks']})
 if clip!='all':ranges={clip:ranges[clip]}
 compare(load(file),role,clip,ranges,name,file)
